# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every other software the v28 wires reach, put in the organism the same in both arms (the founder's order of 26 December:
everything wired in there, mapped and navigated, native and Omni on top). Each body is the one its own live test ran on
(results/organism_v28/live_wire_*), on the same releases, so what the governor finds here by itself is what was proven:

  CoreDNS          kubeadm's own Corefile in kube-system/coredns and CoreDNS's Deployment; while the arm runs every
                   Corefile seen is kept, and CoreDNS 1.15.0 itself is started on each one afterwards (tools/coredns_v28_check.py)
  Cilium           its ConfigMap kube-system/cilium-config and its agent's DaemonSet (restarted on a new ConfigMap)
  Valkey           a StatefulSet of two pods a copy (cache-NNN); KWOK's Exec objects run each pod's commands as real local
                   processes: valkey-cli built from Valkey 9.2.2's source talking to a real Valkey 9.2.2 server a pod
  the machine      the node agent (omni_node, cpp/v28/node.cpp) on a machine of its own, reached only through its own command
                   in its pod: the kernel's own settings of the machine the arm runs on (sysctl, transparent huge pages) and
                   a kubelet configuration file read and checked by the real kubelet 1.37.4 in place of its restart
  data, front door, mesh, storage, pre-pull: CloudNativePG, Strimzi, Envoy Gateway, Istio, Rook, OpenKruise: the makers'
                   own object definitions at their release tags, their objects a copy (data-NNN) or once (the cluster's),
                   and each operator's Deployment where its install puts it
  llm-d and vLLM   llm-d inference scheduler's configuration (llm-d/llm-d-epp) and a vLLM v0.36.0 server a copy (llm-NNN)
  power            the Intel Kubernetes Power Manager v2.5.0's definitions and objects on the agent's machine

The pods are KWOK's (class S): the operators, CoreDNS, the agents and the servers are not run as real programs, except
Valkey and the node agent, whose commands are. None of these pods carries the plant's service annotation, so the plant's
work and its machines read them only as the room they take, the same in both arms; the agent's machine is not one of
the plant's (its label is not KWOK's machine type).
"""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BODIES = HERE / "bodies"
KWOK = {"nodeSelector": {"type": "kwok"},
        "tolerations": [{"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}]}
AGENT_NODE = "omni-agent-0"
AGENT_NS = "omni-compass"
VALKEY_PORT0 = 7100
# the makers' object definitions, by their release tags (the live tests' own: results/organism_v28/live_wire_data_mesh/
# SOURCES.txt; the Power Manager's at v2.5.0)
RAW = "https://raw.githubusercontent.com"
CRDS = {
    "cloudnative-pg": [f"{RAW}/cloudnative-pg/cloudnative-pg/v1.31.0/config/crd/bases/postgresql.cnpg.io_{k}.yaml"
                       for k in ("clusters", "poolers")],
    "strimzi": [f"{RAW}/strimzi/strimzi-kafka-operator/1.4.0/packaging/install/cluster-operator/{k}.yaml"
                for k in ("040-Crd-kafka", "045-Crd-kafkanodepool")],
    "envoy-gateway": [f"{RAW}/envoyproxy/gateway/v1.10.1/charts/gateway-crds-helm/templates/generated/"
                      f"gateway.envoyproxy.io_{k}.yaml" for k in ("backendtrafficpolicies", "clienttrafficpolicies",
                                                                   "envoyproxies")],
    "istio": [f"{RAW}/istio/istio/1.32.2/manifests/charts/base/files/crd-all.gen.yaml"],
    "rook-ceph": [f"{RAW}/rook/rook/v1.21.5/deploy/examples/crds.yaml"],
    "openkruise": [f"{RAW}/openkruise/kruise/v1.9.3/config/crd/bases/apps.kruise.io_{k}.yaml"
                   for k in ("imagepulljobs", "workloadspreads")],
    "power-manager": [f"{RAW}/intel/kubernetes-power-manager/v2.5.0/config/crd/bases/power.intel.com_{k}.yaml"
                      for k in ("powerprofiles", "powerworkloads", "uncores", "cstates")],
}
# each operator's Deployment where its own install puts it (the discovery signals read these: v28/discovery_v28.csv)
OPERATORS = [("cnpg-system", "cnpg-controller-manager", "ghcr.io/cloudnative-pg/cloudnative-pg:1.31.0"),
             ("strimzi", "strimzi-cluster-operator", "quay.io/strimzi/operator:1.4.0"),
             ("envoy-gateway-system", "envoy-gateway", "docker.io/envoyproxy/gateway:v1.10.1"),
             ("rook-ceph", "rook-ceph-operator", "docker.io/rook/ceph:v1.21.5"),
             ("kruise-system", "kruise-controller-manager", "openkruise/kruise-manager:v1.9.3")]
# the data body's objects that belong to an application (one a copy, data-NNN); the rest are the cluster's (once)
PER_COPY = {"Cluster", "Pooler", "Kafka", "KafkaNodePool", "BackendTrafficPolicy", "ClientTrafficPolicy", "EnvoyProxy",
            "DestinationRule", "ImagePullJob", "WorkloadSpread"}


def _docs(path):
    import yaml
    out = []
    for d in yaml.safe_load_all(Path(path).read_text()):
        if not d:
            continue
        out.extend(d["items"] if d.get("kind") == "List" else [d])
    return out


def _placed(d):
    """A workload's pods on KWOK's machines (a DaemonSet's on every machine, the agent's included)."""
    if d.get("kind") not in ("Deployment", "DaemonSet", "StatefulSet"):
        return d
    spec = d["spec"]["template"].setdefault("spec", {})
    if d["kind"] == "DaemonSet":
        spec.setdefault("tolerations", [{"operator": "Exists"}])
    else:
        for k, v in KWOK.items():
            spec.setdefault(k, v)
    return d


def _apply(arm, name, items, tries=20):
    p = arm.work / f"bodies-{name}.json"
    p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": items}))
    for _ in range(tries):                                 # a new definition may take a moment to be served
        if arm.k_quiet("apply", "--server-side", "--force-conflicts", "-f", str(p)) == 0:
            return
        time.sleep(3)
    arm.k("apply", "--server-side", "--force-conflicts", "-f", str(p))


def _ns(*names):
    return [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": n}} for n in names]


def _crds(arm, fetch):
    d = arm.work / "body-crds"; d.mkdir(exist_ok=True)
    names = []
    for soft, urls in CRDS.items():
        for u in urls:
            f = fetch(u, d / f"{soft}-{Path(u).name}")
            # Envoy Gateway's chart wraps its definitions in two template lines (its values' switch); the definitions
            # are what lies between them, unchanged
            text = "\n".join(x for x in f.read_text().splitlines() if not x.lstrip().startswith("{{"))
            f.write_text(text + "\n")
            arm.k("apply", "--server-side", "--force-conflicts", "-f", str(f))
            names += [x.get("metadata", {}).get("name") for x in _docs(f)
                      if x.get("kind") == "CustomResourceDefinition"]
    for n in names:
        for _ in range(30):
            if arm.k_quiet("wait", "--for=condition=Established", f"crd/{n}", "--timeout=10s") == 0:
                break
            time.sleep(2)
    return len(names)


def _exe(path, text):
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def exec_tools(arm):
    """The commands KWOK's Exec objects run (put on the arm's PATH before the cluster starts, so KWOK finds them): valkey-cli
    for each Valkey pod, by its work directory's name (the server's port), and omni-node for the agent's pod."""
    b = arm.work / "exec-bin"; b.mkdir(exist_ok=True)
    nd = arm.work / "node"; nd.mkdir(exist_ok=True)
    _exe(b / "valkey-cli", f'#!/bin/sh\nexec "{arm.bin}/valkey-cli" -p "$(basename "$PWD")" "$@"\n')
    env = (f'OMNI_NODE_FIELDS="{ROOT}/v28/node_fields_v28.csv" OMNI_NODE_KUBELET_CONFIG="{nd}/config.yaml" '
           f'OMNI_NODE_KUBELET_RESTART="{nd}/restart.sh"')
    # the agent writes the machine's own kernel settings: as root, which the arm's user is not on GitHub's machines
    # (sudo without a password there); the same command and the same table either way
    _exe(b / "omni-node", "#!/bin/sh\n"
         f'if [ "$(id -u)" = 0 ]; then exec env {env} "{arm.bin}/omni_node" "$@"; fi\n'
         f'exec sudo -n env {env} "{arm.bin}/omni_node" "$@"\n')
    # in place of the kubelet's restart: the real kubelet reads and checks the new file, then stops at its lock file, which
    # cannot be taken, before it touches anything (results/organism_v28/live_wire_node/fixture_restart.sh); a file it
    # refuses is put back by the agent
    kb = arm.bin / "kubelet"
    _exe(nd / "restart.sh", "#!/bin/sh\n"
         f'[ -x "{kb}" ] || {{ echo "no kubelet binary" >> "{nd}/kubelet_checks.log"; exit 1; }}\n'
         f'out=$("{kb}" --config="{nd}/config.yaml" --lock-file=/nonexistent-omni-lock-dir/kubelet.lock '
         f'--root-dir="{nd}/kroot" --cert-dir="{nd}/kroot/pki" 2>&1)\n'
         f'sha=$(sha256sum "{nd}/config.yaml" | cut -c1-16)\n'
         'if echo "$out" | grep -q "unable to acquire file lock"; then\n'
         f'  echo "$sha taken" >> "{nd}/kubelet_checks.log"; exit 0\nfi\n'
         f'echo "$sha refused: $(echo "$out" | grep "command failed" | tail -1)" >> "{nd}/kubelet_checks.log"; exit 1\n')
    src = [x for x in (BODIES / "kubelet_config.yaml").read_text().splitlines() if not x.startswith("#")]
    (nd / "config.yaml").write_text("\n".join(src) + "\n")
    return b


def start(arm, fetch):
    """Every body, after the organism and its managers; returns what ran, for RUN.json."""
    ran = {}
    copies = arm.a.copies
    # the makers' object definitions first
    ran["definitions"] = f"{_crds(arm, fetch)} object definitions at their release tags"
    # the agent's machine: a KWOK machine of its own, kept for the agent alone (its taint), not one of the plant's
    node = {"apiVersion": "v1", "kind": "Node",
            "metadata": {"name": AGENT_NODE, "annotations": {"node.alpha.kubernetes.io/ttl": "0", "kwok.x-k8s.io/node": "fake"},
                         "labels": {"kubernetes.io/hostname": AGENT_NODE, "type": "omni-agent"}},
            "spec": {"taints": [{"key": "omni.io/agent", "value": "only", "effect": "NoSchedule"}]},
            "status": {"allocatable": {"cpu": "4", "memory": "16Gi", "pods": "110"},
                       "capacity": {"cpu": "4", "memory": "16Gi", "pods": "110"}}}
    _apply(arm, "agent-node", [node])
    # CoreDNS: kubeadm's Corefile and CoreDNS's Deployment
    cm = [d for d in _docs(BODIES / "coredns_configmap.yaml")]
    dns = _placed({"apiVersion": "apps/v1", "kind": "Deployment",
                   "metadata": {"name": "coredns", "namespace": "kube-system", "labels": {"k8s-app": "kube-dns"}},
                   "spec": {"replicas": 2, "selector": {"matchLabels": {"k8s-app": "kube-dns"}},
                            "template": {"metadata": {"labels": {"k8s-app": "kube-dns"}},
                                         "spec": {"containers": [{"name": "coredns", "image": "coredns/coredns:1.15.0",
                                                                  "args": ["-conf", "/etc/coredns/Corefile"],
                                                                  "resources": {"requests": {"cpu": "100m",
                                                                                             "memory": "70Mi"}}}]}}}})
    # one DNS service: where the DNS autoscaler already runs CoreDNS's Deployment (its size is the autoscaler's), only the
    # Corefile is added; never a second DNS service, never a second setter of its replicas
    have = subprocess.run([arm.kubectl, "get", "deployment", "coredns", "-n", "kube-system", "-o", "name"], env=arm.env,
                          capture_output=True, text=True).returncode == 0
    _apply(arm, "coredns", cm if have else cm + [dns])
    ran["coredns"] = ("kubeadm's Corefile (kube-system/coredns) on CoreDNS 1.15.0's Deployment"
                      + (", sized by the DNS autoscaler" if have else ", 2 pods"))
    # Cilium
    _apply(arm, "cilium", [_placed(d) for d in _docs(BODIES / "cilium.yaml")])
    ran["cilium"] = "Cilium v1.20.6's ConfigMap kube-system/cilium-config and its agent's DaemonSet"
    # the data, front door, mesh, storage and pre-pull bodies, and each operator's Deployment
    data = _docs(BODIES / "data_mesh.yaml")
    items = _ns(*(f"data-{c:03d}" for c in range(1, copies + 1)), *{ns for ns, _, _ in OPERATORS})
    for d in data:
        if d["kind"] == "Namespace" and d["metadata"]["name"] == "data":
            continue
        if d["kind"] in PER_COPY:
            for c in range(1, copies + 1):
                x = json.loads(json.dumps(d))
                x["metadata"]["namespace"] = f"data-{c:03d}"
                items.append(x)
        else:
            items.append(_placed(d))
    for ns, name, image in OPERATORS:
        items.append(_placed({"apiVersion": "apps/v1", "kind": "Deployment",
                              "metadata": {"name": name, "namespace": ns, "labels": {"app": name}},
                              "spec": {"replicas": 1, "selector": {"matchLabels": {"app": name}},
                                       "template": {"metadata": {"labels": {"app": name}},
                                                    "spec": {"containers": [{"name": "manager", "image": image,
                                                                             "resources": {"requests": {"cpu": "100m",
                                                                                                        "memory": "128Mi"}}}]}}}}))
    _apply(arm, "data", items)
    ran["data"] = (f"CloudNativePG, Strimzi, Envoy Gateway, Istio and OpenKruise objects in {copies} copies (data-NNN), Rook's "
                   "cluster and file system once, each operator's Deployment")
    # llm-d and a vLLM server a copy
    _apply(arm, "llmd", [_placed(d) for d in _docs(BODIES / "llmd.yaml")])
    vl = _docs(BODIES / "vllm.yaml")[0]
    vitems = _ns(*(f"llm-{c:03d}" for c in range(1, copies + 1)))
    for c in range(1, copies + 1):
        x = json.loads(json.dumps(vl))
        x["metadata"]["namespace"] = f"llm-{c:03d}"
        vitems.append(x)
    _apply(arm, "vllm", vitems)
    ran["llm"] = f"llm-d inference scheduler's configuration (llm-d/llm-d-epp) and a vLLM v0.36.0 server in {copies} copies"
    # the Power Manager, on the agent's machine
    _apply(arm, "power", [_placed(json.loads(json.dumps(d).replace("NODE", AGENT_NODE)))
                          for d in _docs(BODIES / "power_manager.yaml")])
    ran["power-manager"] = "Intel Kubernetes Power Manager v2.5.0's profiles, shared pool, uncore and C-states"
    # Valkey: a StatefulSet of two a copy, each pod's commands run against a real Valkey server of its own
    if (arm.bin / "valkey-server").exists() and (arm.bin / "valkey-cli").exists():
        vk = _ns(*(f"cache-{c:03d}" for c in range(1, copies + 1)))
        for c in range(1, copies + 1):
            ns = f"cache-{c:03d}"
            vk.append(_placed({"apiVersion": "apps/v1", "kind": "StatefulSet",
                               "metadata": {"name": "valkey", "namespace": ns},
                               "spec": {"replicas": 2, "serviceName": "valkey", "selector": {"matchLabels": {"app": "valkey"}},
                                        "template": {"metadata": {"labels": {"app": "valkey"}},
                                                     "spec": {"containers": [{"name": "valkey", "image": "valkey/valkey:9.2.2",
                                                                              "ports": [{"containerPort": 6379, "name": "valkey"}],
                                                                              "resources": {"requests": {"cpu": "100m",
                                                                                                         "memory": "128Mi"}}}]}}}}))
            for i in range(2):
                port = VALKEY_PORT0 + 2 * (c - 1) + i
                wd = arm.work / "valkey" / str(port); wd.mkdir(parents=True, exist_ok=True)
                arm.spawn(f"valkey-{port}", [str(arm.bin / "valkey-server"), "--port", str(port), "--bind", "127.0.0.1",
                                             "--save", "", "--appendonly", "no", "--dir", str(wd)])
                vk.append({"apiVersion": "kwok.x-k8s.io/v1alpha1", "kind": "Exec",
                           "metadata": {"name": f"valkey-{i}", "namespace": ns},
                           "spec": {"execs": [{"containers": ["valkey"], "local": {"workDir": str(wd)}}]}})
        _apply(arm, "valkey", vk)
        ran["valkey"] = f"Valkey 9.2.2: {2 * copies} real servers, two a copy (cache-NNN), reached by kubectl exec through KWOK"
    else:
        ran["valkey"] = "not run: no Valkey binaries in the managers' folder"
    # the node agent: its DaemonSet on the agent's machine alone, its pod's commands run as real local processes
    if (arm.bin / "omni_node").exists():
        ds = {"apiVersion": "apps/v1", "kind": "DaemonSet",
              "metadata": {"name": "omni-v28-node", "namespace": AGENT_NS, "labels": {"app.kubernetes.io/name": "omni-v28-node"}},
              "spec": {"selector": {"matchLabels": {"app.kubernetes.io/name": "omni-v28-node"}},
                       "template": {"metadata": {"labels": {"app.kubernetes.io/name": "omni-v28-node"}},
                                    "spec": {"nodeSelector": {"type": "omni-agent"},
                                             "tolerations": [{"operator": "Exists"}],
                                             "containers": [{"name": "omni-node", "image": "omni-v28:node"}]}}}}
        _apply(arm, "node-agent", _ns(AGENT_NS) + [ds])
        pod = ""
        for _ in range(60):
            r = subprocess.run([arm.kubectl, "get", "pods", "-n", AGENT_NS, "-l", "app.kubernetes.io/name=omni-v28-node",
                                "-o", "jsonpath={.items[0].metadata.name}"], env=arm.env, capture_output=True, text=True)
            pod = r.stdout.strip()
            if pod:
                break
            time.sleep(2)
        if pod:
            _apply(arm, "node-exec", [{"apiVersion": "kwok.x-k8s.io/v1alpha1", "kind": "Exec",
                                       "metadata": {"name": pod, "namespace": AGENT_NS},
                                       "spec": {"execs": [{"containers": ["omni-node"],
                                                           "local": {"workDir": str(arm.work / "node")}}]}}])
            ran["node agent"] = (f"omni_node on {AGENT_NODE} (pod {pod}): this machine's kernel settings and a kubelet "
                                 "configuration file checked by the real kubelet 1.37.4")
        else:
            ran["node agent"] = "not run: its pod never appeared"
    else:
        ran["node agent"] = "not run: no omni_node in the managers' folder"
    # CoreDNS's files, kept while the arm runs (read only), started by CoreDNS itself afterwards (check, in collect)
    arm.spawn("coredns-watch", [sys.executable, str(ROOT / "tools" / "coredns_v28_check.py"), "watch", "--kubectl",
                                arm.kubectl, "--out", str(arm.work / "corefiles")])
    return ran


def check_corefiles(arm):
    """After the day, while the cluster still runs: CoreDNS 1.15.0 started on every Corefile the arm saw, asked the cluster's
    own name and a name outside it (tools/coredns_v28_check.py check); one line for the log."""
    cd, d = arm.bin / "coredns", arm.work / "corefiles"
    seen = sorted(d.glob("corefile_*.txt")) if d.exists() else []
    if not cd.exists() or not seen:
        return f"corefiles: {len(seen)} seen; CoreDNS check {'not run (no binary)' if not cd.exists() else 'not needed'}"
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "coredns_v28_check.py"), "check", "--coredns", str(cd),
                        "--kubeconfig", str(arm.kubeconfig), "--kubectl", arm.kubectl, "--out", str(d)],
                       env=arm.env, capture_output=True, text=True, timeout=1800)
    try:
        rows = json.loads((d / "COREDNS_CHECK.json").read_text()).get("rows", [])
        ok = sum(1 for x in rows if x.get("result") == "passed")
        return f"corefiles: {len(seen)} seen; CoreDNS 1.15.0 started on each and answered: {ok} of {len(rows)} passed"
    except (OSError, ValueError):
        return f"corefiles: {len(seen)} seen; CoreDNS check gave no record ({(r.stderr or r.stdout).strip()[-160:]})"


if __name__ == "__main__":
    print(__doc__)
