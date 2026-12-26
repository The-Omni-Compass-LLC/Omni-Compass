# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor's safe installer: the least it needs to run on a buyer's cluster, and nothing more.

  python3 tools/install_v28.py --image REGISTRY/omni-v28:TAG --out DIR [--managers auto] [--prometheus auto]
                               [--queries v28/feed_prom_example_kube.json]
                               [--namespace omni-compass] [--engine cpp|python] [--read-only] [--state emptydir|pvc]

Writes DIR/00-namespace.yaml, 10-rbac.yaml, 20-config.yaml, 30-state.yaml (with --state pvc), 40-deployment.yaml and
DIR/permissions.json (every rule, and where it comes from). Nothing is written to a cluster: the operator reads the files
and applies them (kubectl apply -f DIR). Every permission is derived from the code and the tables, never typed in:

  read     what discovery reads (tools/discover_v28.py QUERIES; every kind it lists must have a rule here, or this
           installer stops), the ConfigMaps its signal table names (v28/discovery_v28.csv), by name only (get, never
           list: listing ConfigMaps would read every one), the pods of kube-system (a Role there, not the cluster), and
           every object kind the chosen managers' wires touch (v28/wires_v28.csv, wires_more_v28.csv): get and list
  patch    only the object kinds those wires write, and only patch: no create, update, delete, no other verb
  never    Secrets (no rule names them, and the test asks the API server), no pods/exec, no nodes, no RBAC objects, no
           impersonation, no wildcard; the pod runs as a non-root user with a read-only root file system, every
           Linux capability dropped, no privilege escalation, the runtime's default seccomp profile; not privileged,
           no host network, no host path

Self-wiring is the default: --managers auto grants what the governor needs to wire, by itself, every manager it can drive
(each manager with a v28 wire built and live-tested, v28/wire_tests_v28.csv, and the scaled services), so a manager the
buyer installs later is wired without installing again; the governor wires only those discovery finds running
(tools/discover_v28.py). --prometheus auto lets the reader find the cluster's own Prometheus (read only: Services and
their EndpointSlices). --managers keda,kueue,... and --prometheus http://... name them by hand instead.

The governor starts in WATCH: the mode ConfigMap (omni-v28-mode, key mode) holds WATCH, and only the operator changes it
to AUTO (kubectl -n NS patch configmap omni-v28-mode -p '{"data":{"mode":"AUTO"}}'); the kubelet brings the change into
the pod within about a minute, and AUTO to WATCH hands every written setting back. --read-only leaves out the patch role
and the switch: the governor watches and can never write. One replica, replaced by Recreate (never two governors), with
120 s to hand everything back when the pod is stopped; a governor killed outright is cleaned up by the watchdog that the
next pod runs before anything else (deploy/v28/entrypoint.sh). The image is built from deploy/v28/Dockerfile.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from discover_v28 import QUERIES  # noqa: E402
from wire_v28 import where, wires_for  # noqa: E402
import wire_v28 as WV  # noqa: E402

SENSED_DIR = None      # --sensed DIR: the wires self-wiring sensed on this body and the operator signed (tools/selfwire_v28.py)
CLUSTER = "omni"       # --cluster: this cluster's name, as the arming token and the sensed wires' signature name it
EXEC_NAMESPACES = []   # --exec-namespaces: where a server's live settings may be read and written through its own command
NODE_AGENT = ""        # --node-agent IMAGE: the node agent's DaemonSet (a machine's own settings), opt in
SENSED_FILES = ("SENSED_WIRES.csv", "SENSED_OBJECTS.csv", "SENSED_TRIED.json", "SENSED_SIGNED.json")

NAME = "omni-v28"
# the owners' annotations on every object the installer writes (omni_v28/notice.py holds the words)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28 import notice as _N  # noqa: E402
OWNERSHIP = {"omni-compass.com/owner": _N.OWNER, "omni-compass.com/license": _N.LICENSE_ID,
             "omni-compass.com/terms": "Evaluation and Simulation use only; any commercial use requires a signed, paid "
                                       "Omni-Compass Enterprise License (or, for a pilot, a signed, paid pilot agreement)",
             "omni-compass.com/rights": "All rights reserved. All patents, copyrights and trademarks filed in the USA. "
                                        "www.omni-compass.com",
             "omni-compass.com/notice-files": "LICENSE, NOTICE and DISCLOSURES.md (in the image under /opt/omni)",
             "omni-compass.com/website": "https://www.omni-compass.com"}
# each kind discovery lists -> (API group, resource, where); "kube-system" is read there only
DISCOVERY_RBAC = {
    "crd": ("apiextensions.k8s.io", "customresourcedefinitions", "cluster"),
    "apiservice": ("apiregistration.k8s.io", "apiservices", "cluster"),
    "deploy": ("apps", "deployments", "cluster"),
    "sts": ("apps", "statefulsets", "cluster"),
    "ds": ("apps", "daemonsets", "cluster"),
    "lease": ("coordination.k8s.io", "leases", "cluster"),
    "pod": ("", "pods", "kube-system"),
    "hpa": ("autoscaling", "horizontalpodautoscalers", "cluster"),
    "scaledobject": ("keda.sh", "scaledobjects", "cluster"),
}
HARDENED = {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True, "privileged": False,
            "capabilities": {"drop": ["ALL"]}}


def yaml(v, ind=0):
    """A small YAML writer: maps, lists, and scalars (strings JSON-quoted, which YAML reads as written)."""
    pad = "  " * ind
    if isinstance(v, dict):
        if not v:
            return "{}"
        out = []
        for k, x in v.items():
            if isinstance(x, (dict, list)) and x:
                out.append(f"{pad}{k}:\n{yaml(x, ind + 1)}")
            else:
                out.append(f"{pad}{k}: {yaml(x, 0)}")
        return "\n".join(out)
    if isinstance(v, list):
        if not v:
            return "[]"
        out = []
        for x in v:
            if isinstance(x, dict) and x:
                body = yaml(x, ind + 1).split("\n")
                out.append(f"{pad}- {body[0].lstrip()}" + ("\n" + "\n".join(body[1:]) if len(body) > 1 else ""))
            elif isinstance(x, list) and x:
                out.append(f"{pad}-\n{yaml(x, ind + 1)}")
            else:
                out.append(f"{pad}- {yaml(x, 0)}")
        return "\n".join(out)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return json.dumps(v)
    if v is None:
        return "null"
    return json.dumps(str(v))


def docs(*items):
    return "".join(f"---\n{yaml(d)}\n" for d in items)


def split_resource(full):
    plural, _, group = full.partition(".")
    return group, plural


def wireable():
    """Every manager the governor can wire by itself: the scaled services' scalers and each manager with a v28 wire built
    and live-tested (v28/wire_tests_v28.csv), in the managers table's order."""
    with (ROOT / "v28" / "wire_tests_v28.csv").open() as f:
        tested = {r["manager"] for r in csv.DictReader(f)}
    with (ROOT / "v28" / "managers_v28.csv").open() as f:
        order = [r["manager"] for r in csv.DictReader(f)]
    return ["hpa"] + [m for m in order if m in tested and m != "hpa"]


def permissions(managers, read_only, find_prometheus=False):
    kinds = {k for k, _ in QUERIES}
    missing = kinds - set(DISCOVERY_RBAC)
    if missing:
        raise SystemExit(f"install_v28: discovery lists {sorted(missing)} and this installer has no rule for it")
    cluster, kube_system, origin = {}, set(), {}
    for kind in sorted(kinds):
        group, res, scope = DISCOVERY_RBAC[kind]
        if scope == "kube-system":
            kube_system.add((group, res))
        else:
            cluster.setdefault((group, res), set()).update({"get", "list"})
        origin.setdefault(f"{group or 'core'}/{res}", []).append(f"discovery lists {kind}")
    names = []
    with (ROOT / "v28" / "discovery_v28.csv").open() as f:
        for r in csv.DictReader(f):
            if r["signal"] == "configmap" and "/" in r["pattern"]:
                names.append(r["pattern"].split("/", 1)[1])
    names = sorted(set(names))
    if SENSED_DIR:     # the sensed wires the operator signed, and only those: patch on their objects, nothing wider
        WV.SENSED = SENSED_DIR
        WV.SENSED_SIGNED = set(json.loads((SENSED_DIR / "SENSED_SIGNED.json").read_text())["muscles"])
        managers = list(managers) + ["sensed"]
    wires = wires_for(set(managers))
    objects = sorted({w["object"] for w in wires})
    patch, named_patch, deploy_patch, exec_objs = [], [], [], []
    for obj in objects:
        ws = [w for w in wires if w["object"] == obj]
        wh = where(ws[0])
        why = f"{len(ws)} wires of {','.join(sorted(managers))} touch {obj}"
        if wh["resource"] == "configmaps":               # a named ConfigMap: get and patch that name only, never list
            names.append(wh["name"])
            origin.setdefault(f"core/configmaps/{wh['name']}", []).append(why)
            if not read_only:
                named_patch.append(wh["name"])
            if "@" in wh.get("key", ""):                  # a configuration file: its manager's Deployment restarted on it
                dep = wh["key"].split("@", 1)[1]
                cluster.setdefault(("apps", "deployments"), set()).update({"get", "list"})
                origin.setdefault(f"apps/deployments/{dep}", []).append(f"{obj}: its manager restarted on its new file")
                if not read_only:
                    deploy_patch.append(dep)
            continue
        if wh.get("embed") == "exec":                    # a server's live setting, through its own command in its pod:
            cluster.setdefault(("", "pods"), set()).update({"get", "list"})   # its pods found by listing; never patched
            origin.setdefault("core/pods", []).append(why + " (its pods found; the pod objects never written)")
            if not read_only:                            # exec in the namespaces the operator names, and nowhere else
                exec_objs.append(obj)
            continue
        if wh.get("embed") in ("args", "env"):           # a manager's own Deployment: patch that name only
            dep = wh["name"].lstrip("~")                 # a name matched by part ("~karpenter"): its release's own name
            cluster.setdefault(("apps", "deployments"), set()).update({"get", "list"})
            origin.setdefault(f"apps/deployments/{dep}", []).append(why)
            if not read_only:
                deploy_patch.append(dep)
            continue
        group, res = split_resource(wh["resource"])
        cluster.setdefault((group, res), set()).update({"get", "list"})
        origin.setdefault(f"{group or 'core'}/{res}", []).append(why)
        if not read_only:
            patch.append((group, res))
    if find_prometheus:                                  # the reader finds the cluster's own Prometheus (read only)
        for group, res in (("", "services"), ("discovery.k8s.io", "endpointslices")):
            cluster.setdefault((group, res), set()).update({"get", "list"})
            origin.setdefault(f"{group or 'core'}/{res}", []).append("the reader finds the cluster's Prometheus "
                                                                      "(tools/feed_prom_v28.py --prometheus auto)")
    return {"cluster": cluster, "kube_system": kube_system, "configmaps": sorted(set(names)), "patch": sorted(set(patch)),
            "configmaps_patch": sorted(set(named_patch)), "deployments_patch": sorted(set(deploy_patch)), "origin": origin,
            "exec": sorted(set(exec_objs)),
            "wires": len(wires), "objects": objects}


def rules_from(pairs_verbs):
    by_group = {}
    for (group, res), verbs in sorted(pairs_verbs.items()):
        by_group.setdefault((group, tuple(sorted(verbs))), []).append(res)
    return [{"apiGroups": [g], "resources": sorted(rs), "verbs": list(v)} for (g, v), rs in sorted(by_group.items())]


HEAD = ("# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0\n"
        "# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.\n"
        "# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid\n"
        "# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.\n"
        "# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com\n"
        "# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only;\n"
        "# any commercialization or monetization requires a signed, paid Omni-Compass Enterprise License or, for a\n"
        "# pilot, a signed, paid pilot agreement. All patents, copyrights and trademarks filed in the USA.\n"
        "# www.omni-compass.com\n"
        "# Written by tools/install_v28.py for managers {managers}; read before applying.\n")
WHAT = {"00-namespace.yaml": "# the governor's own namespace\n",
        "10-rbac.yaml": "# read: what discovery and the wires read; patch: only the kinds the wires write. No Secrets, no "
                        "wildcard.\n",
        "20-config.yaml": "# the reader's queries (adjust the metric names to this cluster's own); the live switch, WATCH "
                          "at first\n",
        "30-state.yaml": "# the hand-back records and the governor's logs, kept across pods\n",
        "40-deployment.yaml": "# one governor (Recreate, never two), the reader beside it; 120 s to hand everything back "
                              "on a stop\n",
        "50-node-agent.yaml": "# the node agent on every machine (--node-agent, opt in): privileged, no port, no shell; "
                              "it does nothing on its own and is run only by the governor, through kubectl exec, on the "
                              "settings its table names (v28/node_fields_v28.csv): the kubelet's file, sysctls, /sys "
                              "files\n"}


def node_agent(ns, image, labels):
    """The node agent's DaemonSet: one pod a machine, privileged (it writes the machine's /proc/sys, /sys and the
    kubelet's file, and restarts the kubelet through the host's PID 1), its host's network (a sysctl under net. is the
    host's own), idle until the governor runs its one command in it; tolerates every taint so every machine has one."""
    sel = {"app.kubernetes.io/name": "omni-v28-node"}
    return {"apiVersion": "apps/v1", "kind": "DaemonSet",
            "metadata": {"name": "omni-v28-node", "namespace": ns, "labels": dict(labels, **sel)},
            "spec": {"selector": {"matchLabels": sel},
                     "template": {"metadata": {"labels": dict(labels, **sel)},
                                  "spec": {"hostNetwork": True, "hostPID": True, "automountServiceAccountToken": False,
                                           "tolerations": [{"operator": "Exists"}],
                                           "containers": [{"name": "omni-node", "image": image,
                                                           "command": ["sleep", "infinity"],
                                                           "securityContext": {"privileged": True},
                                                           "resources": {"requests": {"cpu": "5m", "memory": "8Mi"},
                                                                         "limits": {"memory": "32Mi"}},
                                                           "volumeMounts": [{"name": "kubelet", "mountPath": "/var/lib/kubelet"}]}],
                                           "volumes": [{"name": "kubelet", "hostPath": {"path": "/var/lib/kubelet",
                                                                                        "type": "Directory"}}]}}}}


def build(managers, ns, image, prometheus, queries, engine, read_only, state, state_size, helm=False):
    """Every object, by file, each with its condition: None (always), "rw" (only when it may write), "pvc" (only with a
    volume claim). Plain files keep what applies; the Helm chart keeps all and lets its values choose. With helm=True
    the values the chart sets are tokens (__NS__, __IMAGE__, ...) that write_helm turns into template expressions."""
    auto = managers == ["auto"]
    p = permissions(wireable() if auto else managers, read_only and not helm, prometheus in ("auto", "") or helm)
    labels = {"app.kubernetes.io/name": NAME, "app.kubernetes.io/part-of": "omni-compass"}
    # cluster-wide objects carry the namespace in their name, so two installs (say, one read only) never collide
    meta = lambda name, namespaced=True: ({"name": name, "namespace": ns, "labels": labels} if namespaced
                                          else {"name": f"{ns}-{name}", "labels": labels})
    sa = {"kind": "ServiceAccount", "name": NAME, "namespace": ns}
    rbac_api = "rbac.authorization.k8s.io/v1"
    files = {"00-namespace.yaml": [({"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": ns, "labels": labels}},
                                    None)]}
    rbac = [({"apiVersion": "v1", "kind": "ServiceAccount", "metadata": meta(NAME)}, None),
            ({"apiVersion": rbac_api, "kind": "ClusterRole", "metadata": meta(f"{NAME}-read", False),
              "rules": rules_from(p["cluster"]) + ([{"apiGroups": [""], "resources": ["configmaps"],
                                                      "resourceNames": p["configmaps"], "verbs": ["get"]}]
                                                    if p["configmaps"] else [])}, None),
            ({"apiVersion": rbac_api, "kind": "ClusterRoleBinding", "metadata": meta(f"{NAME}-read", False),
              "roleRef": {"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": f"{ns}-{NAME}-read"},
              "subjects": [sa]}, None)]
    if p["kube_system"]:
        rbac += [({"apiVersion": rbac_api, "kind": "Role",
                   "metadata": {"name": f"{ns}-{NAME}-read", "namespace": "kube-system", "labels": labels},
                   "rules": rules_from({k: {"get", "list"} for k in p["kube_system"]})}, None),
                 ({"apiVersion": rbac_api, "kind": "RoleBinding",
                   "metadata": {"name": f"{ns}-{NAME}-read", "namespace": "kube-system", "labels": labels},
                   "roleRef": {"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": f"{ns}-{NAME}-read"},
                   "subjects": [sa]}, None)]
    if p["patch"] or p["configmaps_patch"] or p["deployments_patch"]:
        rbac += [({"apiVersion": rbac_api, "kind": "ClusterRole", "metadata": meta(f"{NAME}-patch", False),
                   "rules": rules_from({k: {"patch"} for k in p["patch"]})
                   + ([{"apiGroups": [""], "resources": ["configmaps"], "resourceNames": p["configmaps_patch"],
                        "verbs": ["patch"]}] if p["configmaps_patch"] else [])
                   # a manager's own Deployment, by its name only: its flags, its environment, a restart on its file
                   + ([{"apiGroups": ["apps"], "resources": ["deployments"], "resourceNames": p["deployments_patch"],
                        "verbs": ["patch"]}] if p["deployments_patch"] else [])}, "rw"),
                 ({"apiVersion": rbac_api, "kind": "ClusterRoleBinding", "metadata": meta(f"{NAME}-patch", False),
                   "roleRef": {"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole",
                               "name": f"{ns}-{NAME}-patch"}, "subjects": [sa]}, "rw")]
    # a server's live settings (Valkey's CONFIG SET through valkey-cli): exec into pods only in the namespaces the operator
    # names (--exec-namespaces), a Role in each; the governor runs there the one command its tables name, nothing else
    exec_ns = list(EXEC_NAMESPACES) + ([ns] if NODE_AGENT and ns not in EXEC_NAMESPACES else [])
    if p["exec"] and not helm:
        for xns in exec_ns:
            rbac += [({"apiVersion": rbac_api, "kind": "Role",
                       "metadata": {"name": f"{ns}-{NAME}-exec", "namespace": xns, "labels": labels},
                       "rules": [{"apiGroups": [""], "resources": ["pods/exec"], "verbs": ["create", "get"]}]}, "rw"),
                     ({"apiVersion": rbac_api, "kind": "RoleBinding",
                       "metadata": {"name": f"{ns}-{NAME}-exec", "namespace": xns, "labels": labels},
                       "roleRef": {"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": f"{ns}-{NAME}-exec"},
                       "subjects": [sa]}, "rw")]
    files["10-rbac.yaml"] = rbac
    files["20-config.yaml"] = [({"apiVersion": "v1", "kind": "ConfigMap", "metadata": meta(f"{NAME}-feed"),
                                 "data": {"queries.json": "__QUERIES__" if helm else queries}}, None)]
    if helm or not read_only:
        files["20-config.yaml"].append(({"apiVersion": "v1", "kind": "ConfigMap", "metadata": meta(f"{NAME}-mode"),
                                         "data": {"mode": "WATCH"}}, "rw"))
    if SENSED_DIR and not helm:    # the sensed tables and the operator's signature, read by the governor at its start
        files["20-config.yaml"].append(({"apiVersion": "v1", "kind": "ConfigMap", "metadata": meta(f"{NAME}-sensed"),
                                         "data": {f: (SENSED_DIR / f).read_text() for f in SENSED_FILES}}, None))
    if helm or state == "pvc":
        files["30-state.yaml"] = [({"apiVersion": "v1", "kind": "PersistentVolumeClaim", "metadata": meta(f"{NAME}-state"),
                                    "spec": {"accessModes": ["ReadWriteOnce"],
                                             "resources": {"requests": {"storage": "__SIZE__" if helm else state_size}}}},
                                   "pvc")]
    common_env = [{"name": "HOME", "value": "/tmp"}, {"name": "PYTHONDONTWRITEBYTECODE", "value": "1"}]
    gov_env = common_env + [
        {"name": "OMNI_ENGINE", "value": "__ENGINE__" if helm else engine},
        {"name": "OMNI_MANAGERS", "value": ",".join(managers)},
        {"name": "OMNI_READ_ONLY", "value": "__READONLY__" if helm else ("1" if read_only else "0")},
        {"name": "OMNI_MASTER_OFF", "value": "/state/switch/OFF"},
        {"name": "OMNI_CLUSTER", "value": CLUSTER},
        {"name": "OMNI_SENSED", "value": "/etc/omni-sensed" if SENSED_DIR and not helm else ""},
        {"name": "OMNI_REGISTRY", "value": "/state/switch/running"}]
    # the mode ConfigMap is mounted as optional: a read-only install has none, and its governor never reads the switch
    mounts_gov = [{"name": "feed", "mountPath": "/feed", "readOnly": True}, {"name": "state", "mountPath": "/state"},
                  {"name": "tmp", "mountPath": "/tmp"}, {"name": "mode", "mountPath": "/etc/omni-mode", "readOnly": True},
                  # the operator's arming key and token: a Secret the operator makes (kubectl -n NS create secret generic
                  # omni-v28-arming --from-file=key=KEY --from-file=token=TOKEN), mounted by the kubelet, readable by the
                  # governor's user alone; no rule lets the governor read any Secret through the API
                  {"name": "arming", "mountPath": "/etc/omni-arming", "readOnly": True},
                  {"name": "sensed", "mountPath": "/etc/omni-sensed", "readOnly": True}]
    state_vol = ({"name": "state", "__STATE__": True} if helm else
                 {"name": "state", "persistentVolumeClaim": {"claimName": f"{NAME}-state"}} if state == "pvc"
                 else {"name": "state", "emptyDir": {}})
    volumes = [{"name": "feed", "emptyDir": {}}, {"name": "tmp", "emptyDir": {}},
               {"name": "queries", "configMap": {"name": f"{NAME}-feed"}}, state_vol,
               {"name": "mode", "configMap": {"name": f"{NAME}-mode", "optional": True}},
               {"name": "arming", "secret": {"secretName": f"{NAME}-arming", "optional": True, "defaultMode": 0o400}},
               {"name": "sensed", "configMap": {"name": f"{NAME}-sensed", "optional": True}}]
    resources = {"requests": {"cpu": "50m", "memory": "64Mi"}, "limits": {"memory": "256Mi"}}
    img = "__IMAGE__" if helm else image
    deploy = {
        "apiVersion": "apps/v1", "kind": "Deployment", "metadata": meta(NAME),
        "spec": {
            "replicas": 1, "strategy": {"type": "Recreate"},
            "selector": {"matchLabels": {"app.kubernetes.io/name": NAME}},
            "template": {
                "metadata": {"labels": labels},
                "spec": {
                    "serviceAccountName": NAME, "terminationGracePeriodSeconds": 120,
                    "hostNetwork": False, "hostPID": False, "hostIPC": False,
                    "securityContext": {"runAsNonRoot": True, "runAsUser": 65532, "runAsGroup": 65532, "fsGroup": 65532,
                                        "seccompProfile": {"type": "RuntimeDefault"}},
                    "containers": [
                        {"name": "reader", "image": img, "imagePullPolicy": "IfNotPresent",
                         "command": ["python3", "/opt/omni/tools/feed_prom_v28.py", "--prometheus",
                                     "__PROM__" if helm else prometheus, "--out", "/feed", "--queries",
                                     "/etc/omni-feed/queries.json"],
                         "env": common_env, "securityContext": HARDENED, "resources": resources,
                         "volumeMounts": [{"name": "feed", "mountPath": "/feed"}, {"name": "tmp", "mountPath": "/tmp"},
                                          {"name": "queries", "mountPath": "/etc/omni-feed", "readOnly": True}]},
                        {"name": "governor", "image": img, "imagePullPolicy": "IfNotPresent",
                         "command": ["/opt/omni/deploy/v28/entrypoint.sh"], "env": gov_env,
                         "securityContext": HARDENED, "resources": resources, "volumeMounts": mounts_gov}],
                    "volumes": volumes}}}}
    files["40-deployment.yaml"] = [(deploy, None)]
    if NODE_AGENT and not helm and not read_only:   # the node agent, only where the operator asks for it
        files["50-node-agent.yaml"] = [(node_agent(ns, NODE_AGENT, labels), "rw")]
    # every object, and every pod it starts, says whose it is and on what terms, where a cluster's own inventory, a
    # license scanner or anyone reading the cluster finds it (26 December 2026: the founder's order that whatever reads
    # a stack learns who owns this software, its license and its terms)
    for objs in files.values():
        for obj, _c in objs:
            obj.setdefault("metadata", {}).setdefault("annotations", {}).update(OWNERSHIP)
            tmpl = (obj.get("spec") or {}).get("template")
            if isinstance(tmpl, dict):
                tmpl.setdefault("metadata", {}).setdefault("annotations", {}).update(OWNERSHIP)
    return files, p


def write_helm(d, managers, queries, prometheus, engine, state_size):
    """The same objects as a Helm chart: its values choose the image, the Prometheus, the engine, read only or not, and
    where the hand-back records live; the permissions are the ones derived here for these managers (write the chart
    again for other managers). The namespace is the release's own (helm install --namespace NS --create-namespace)."""
    import re
    files, _ = build(managers, "__NS__", "", "", "", "", False, "pvc", "", helm=True)
    d.mkdir(parents=True, exist_ok=True)
    (d / "templates").mkdir(exist_ok=True)
    head = HEAD.format(managers=",".join(managers))
    cond = {"rw": "{{- if not .Values.readOnly }}", "pvc": '{{- if eq .Values.state "pvc" }}'}

    def ns_expr(m):
        pre, post = m.group(1), m.group(2)
        return ("{{ .Release.Namespace | quote }}" if not pre and not post
                else '{{ printf "%s%%s%s" .Release.Namespace | quote }}' % (pre, post))

    def template(text):
        text = re.sub(r'"([^"]*)__NS__([^"]*)"', ns_expr, text)
        text = text.replace('"__IMAGE__"', '{{ required "set image: the image built from deploy/v28/Dockerfile, pinned by '
                                           'digest" .Values.image | quote }}')
        text = text.replace('"__PROM__"', "{{ .Values.prometheus | quote }}")
        text = text.replace('"__ENGINE__"', "{{ .Values.engine | quote }}")
        text = text.replace('"__READONLY__"', '{{ ternary "1" "0" .Values.readOnly | quote }}')
        text = text.replace('"__SIZE__"', "{{ .Values.stateSize | quote }}")
        text = text.replace('"__QUERIES__"', "{{ .Values.queries | quote }}")

        def state(m):
            pad = m.group(1)
            return (f'{{{{- if eq .Values.state "pvc" }}}}\n{pad}persistentVolumeClaim:\n{pad}  claimName: "{NAME}-state"\n'
                    f"{{{{- else }}}}\n{pad}emptyDir: {{}}\n{{{{- end }}}}")
        return re.sub(r"(?m)^(\s*)__STATE__: true$", state, text)

    for name in ("10-rbac.yaml", "20-config.yaml", "30-state.yaml", "40-deployment.yaml"):
        body = head + WHAT[name]
        for obj, c in files[name]:
            doc = "---\n" + template(yaml(obj)) + "\n"
            body += (cond[c] + "\n" + doc + "{{- end }}\n") if c else doc
        (d / "templates" / name).write_text(body)
    (d / "Chart.yaml").write_text(head + yaml({
        "apiVersion": "v2", "name": NAME, "type": "application", "version": "0.28.0", "appVersion": "omni-v28",
        "description": "The omni-v28 governor on top of the cluster's own managers: watch first, the least permissions",
        "home": "https://www.omni-compass.com", "sources": ["https://github.com/The-Omni-Compass-LLC/Omni-Compass"],
        "maintainers": [{"name": _N.OWNER, "url": "https://www.omni-compass.com"}],
        "annotations": dict(OWNERSHIP, **{"artifacthub.io/license": _N.LICENSE_ID})})
        + "\n")
    qblock = "\n".join("  " + ln for ln in queries.splitlines())
    (d / "values.yaml").write_text(
        head + "# the image built from deploy/v28/Dockerfile, pinned by digest (required)\n"
        'image: ""\n'
        "# the cluster's Prometheus, reachable from the pod\n"
        f"prometheus: {json.dumps(prometheus)}\n"
        "# cpp (omni_wire) or python (tools/govern_v28.py): the same decisions, line for line\n"
        f"engine: {json.dumps(engine)}\n"
        "# true: no patch role and no switch; the governor only ever watches\n"
        "readOnly: false\n"
        "# pvc: the hand-back records survive the pod (a volume claim); emptydir: they live with the pod only\n"
        'state: "pvc"\n'
        f"stateSize: {json.dumps(state_size)}\n"
        "# the reader's queries (adjust the metric names to this cluster's own)\n"
        f"queries: |-\n{qblock}\n")
    (d / "templates" / "NOTES.txt").write_text(
        "The omni-v28 governor is installed in {{ .Release.Namespace }} and watches: it writes nothing.\n"
        "{{- if not .Values.readOnly }}\n"
        "To let it govern:  kubectl -n {{ .Release.Namespace }} patch configmap omni-v28-mode -p "
        "'{\"data\":{\"mode\":\"AUTO\"}}'\n"
        "Back to watching (every written setting handed back): the same with WATCH.\n"
        "{{- end }}\n"
        "Stop at once (everything handed back): kubectl -n {{ .Release.Namespace }} scale deploy/omni-v28 --replicas=0\n"
        "Its decisions: kubectl -n {{ .Release.Namespace }} exec deploy/omni-v28 -c governor -- tail "
        "/state/gov/decisions.jsonl\n"
        "Read docs/PILOT_MANUAL_V28.md before switching to AUTO.\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--managers", default="auto", help="auto (self-wiring, the default) or the managers by hand")
    ap.add_argument("--image", required=True, help="the image built from deploy/v28/Dockerfile, pinned by tag or digest")
    ap.add_argument("--out", required=True)
    ap.add_argument("--namespace", default="omni-compass")
    ap.add_argument("--prometheus", default="auto", help="auto (find the cluster's own Prometheus) or its address")
    ap.add_argument("--queries", default=str(ROOT / "v28" / "feed_prom_example_kube.json"))
    ap.add_argument("--engine", choices=["cpp", "python"], default="cpp")
    ap.add_argument("--read-only", action="store_true", help="no patch role, no switch: watch only, forever")
    ap.add_argument("--state", choices=["emptydir", "pvc"], default="pvc",
                    help="where the hand-back records live: a volume claim survives the pod (the default)")
    ap.add_argument("--state-size", default="1Gi")
    ap.add_argument("--sensed", help="the sensed wires the operator signed (tools/selfwire_v28.py sense, try, sign): patch "
                    "on their objects only, the tables mounted into the governor")
    ap.add_argument("--cluster", default="omni", help="this cluster's name, as the arming token and the signature name it")
    ap.add_argument("--helm", default="", help="also write a Helm chart of the same objects into this directory")
    ap.add_argument("--node-agent", default="", help="the node agent's image (deploy/v28/Dockerfile.node): its DaemonSet "
                    "on every machine, for the kubelet's and the Linux host's settings; without it those stay native")
    ap.add_argument("--exec-namespaces", default="", help="namespaces where a server's live settings (Valkey's CONFIG SET) "
                    "may be read and written through its own command in its pod (pods/exec there, nowhere else); "
                    "without it those settings stay native")
    a = ap.parse_args()
    global SENSED_DIR, CLUSTER, EXEC_NAMESPACES, NODE_AGENT
    SENSED_DIR, CLUSTER = (Path(a.sensed) if a.sensed else None), a.cluster
    EXEC_NAMESPACES = [n for n in a.exec_namespaces.split(",") if n]
    NODE_AGENT = a.node_agent
    managers = [m for m in a.managers.split(",") if m]
    queries = json.dumps(json.loads(Path(a.queries).read_text()), indent=1)
    files, p = build(managers, a.namespace, a.image, a.prometheus, queries, a.engine, a.read_only, a.state, a.state_size)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    head = HEAD.format(managers=",".join(managers))
    for name in ("00-namespace.yaml", "10-rbac.yaml", "20-config.yaml", "30-state.yaml", "40-deployment.yaml",
                 "50-node-agent.yaml"):
        objs = [o for o, _ in files.get(name, [])]
        if objs:
            (out / name).write_text(head + WHAT[name] + docs(*objs))
        elif (out / name).exists():
            (out / name).unlink()
    perm = {"managers": managers, "read_only": a.read_only, "wires": p["wires"], "objects written": p["objects"],
            "cluster read (get, list)": sorted(f"{g or 'core'}/{r}" for g, r in p["cluster"]),
            "kube-system read (get, list)": sorted(f"{g or 'core'}/{r}" for g, r in p["kube_system"]),
            "configmaps (get, by name)": p["configmaps"],
            "patch": sorted(f"{g or 'core'}/{r}" for g, r in p["patch"]),
            "configmaps (patch, by name)": p["configmaps_patch"],
            "exec (pods/exec, by namespace)": {"objects": p["exec"], "namespaces": EXEC_NAMESPACES if p["exec"] else []},
            "why each": p["origin"]}
    (out / "permissions.json").write_text(json.dumps(perm, indent=1) + "\n")
    if a.helm:
        write_helm(Path(a.helm), managers, queries, a.prometheus, a.engine, a.state_size)
    print(json.dumps({k: perm[k] for k in ("managers", "read_only", "objects written", "patch")}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
