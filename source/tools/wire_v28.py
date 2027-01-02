#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The v28 wires against a cluster: watch, recommend, or auto, under the master switch (docs/ORGANISM_V28.md).

  python3 tools/wire_v28.py --managers keda,kueue --mode watch     --state DIR
  python3 tools/wire_v28.py --managers keda,kueue --mode recommend --state DIR --direction more
  python3 tools/wire_v28.py --managers keda,kueue --mode auto      --state DIR --direction more --steps 2 --hold 20
  python3 tools/wire_v28.py --handback DIR/snapshot.json                     put every setting back from a snapshot

watch      reads every setting of the chosen managers (steps 1 to 3) and writes the snapshot; writes nothing to the cluster
recommend  also plans each move (step 4) and prints the patches; writes nothing to the cluster
auto       registers with the master switch (omnicompass/master.py) the commands that put every setting back, then moves
           one step at a time, checking the switch before every write; at the end, on the switch, on SIGTERM or SIGINT it
           hands every setting back (step 5) and reads them again to prove it. If it dies, tools/omni_switch.py watchdog
           runs the registered commands for it.

The direction (more or less capacity) is given here by the operator: this is the wire, not the brain. In the v28 engine the
brain (the compass law and the verdict's trials) chooses it. Only settings kept in a Kubernetes object are moved by this
tool; a setting in a process's flags or on the card has its own wire.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from omnicompass import master  # noqa: E402
from omni_v28.wires import (ptr_key, key_of, yaml_locate, ARGS, ENV, ITEM, YAML, COREFILE, EXEC, EXEC_DIALECTS, exec_argv, exec_container, exec_value, corefile_get, corefile_set, corefile_why, duration_unit, jstr, restart_patch, yaml_get, yaml_keys, yaml_set, NOT_SET, absent_from, embed_doc, embed_patch, field_path, guard_for, list_patch,
                             list_set, list_text, list_value, locate, split_item_field, item_list, item_value, item_set, plan_handback, plan_move, patch_for)  # noqa: E402

OBJECTS = "wire_objects_v28.csv"     # each wired object kind: its API resource; a named object's namespace and name
_ROWS = []
SENSED = None                          # --sensed DIR: the wires self-wiring sensed on this body (tools/selfwire_v28.py)
SENSED_SIGNED = None                   # in a mode that can write: the sensed muscles the operator signed (None: all read)
SENSED_JOINT = []                      # the pairs among them commissioning proved help only together: moved as one
SENSED_ORGANS = {}                     # the autoscalers the operator signed to the six-state organ: {"k8s": [ns/name]}
ORGANS_ON = True                       # the organs on (tools/govern_v28.py --organs): the granted autoscalers are theirs
# the fields of a signed autoscaler the organ takes over (omni_v28/organs.py, tools/selfwire_v28.py: the same)
ORGAN_HPA_TYPE = "sensed horizontalpodautoscalers.autoscaling"
ORGAN_FIELDS = ("spec.minReplicas", "spec.maxReplicas")
NEEDS = "wire_needs_v28.csv"         # a setting its maker lets be set only beside another field (the companion's path)
_NEEDS = {}
COREFILE_DEFAULTS = "corefile_defaults_v28.csv"   # CoreDNS's own values for what a Corefile does not write
_CF = {}


def corefile_defaults():
    """CoreDNS's own value for each Corefile setting the file does not write (v28/corefile_defaults_v28.csv, from each
    plugin's setup.go and README): {machine name: value, "other#n|value", or "" where there is none}."""
    if not _CF:
        with (ROOT / "v28" / COREFILE_DEFAULTS).open(newline="") as f:
            _CF.update({r["field"]: r["default"] for r in csv.DictReader(f)})
    return _CF


def needs_unmet(w, o):
    """Why a setting cannot be moved on this object: a field its maker requires beside it that the operator has not set
    (v28/wire_needs_v28.csv), or "". The wire never creates the companion; the setting stays native until it is set."""
    if not _NEEDS:
        p = ROOT / "v28" / NEEDS
        if p.exists():
            with p.open(newline="") as f:
                for r in csv.DictReader(f):
                    _NEEDS.setdefault(r["muscle_id"], []).append(r["needs"])
        _NEEDS.setdefault("", [])
    for need in _NEEDS.get(w["muscle_id"], []):
        locs = locate(o, need)
        if not locs or all(v == NOT_SET for _, v, _ in locs):
            return f"it needs {need}, which the operator has not set; left native"
    return ""


def where(w):
    """The wire's object, from v28/wire_objects_v28.csv: {"resource", "namespace", "name", "prefix"} (a row for the
    wire's own manager first, else the kind's general row), or None when the table has no row for it."""
    if not _ROWS:
        with (ROOT / "v28" / OBJECTS).open(newline="") as f:
            _ROWS.extend(csv.DictReader(f))
        if SENSED and (SENSED / "SENSED_OBJECTS.csv").exists():      # the objects self-wiring sensed, beside the release's
            with (SENSED / "SENSED_OBJECTS.csv").open(newline="") as f:
                _ROWS.extend(csv.DictReader(f))
    best = None
    for r in _ROWS:
        if r["object"] == w["object"] and r["body"] in ("", w.get("body", "")):
            if best is None or (r["body"] and not best["body"]):
                best = r
    return best


_CLAIMS = []


def claimed():
    """(resource, namespace, name, field) of every setting a wire names its object for: the object a wire names is that
    wire's own for its field, and a kind's general wire leaves that field of that object alone, so no setting is reached
    by two muscles (Kueue's Ray queue: its own quota wires, and the general ClusterQueue wires on every other queue)."""
    if not _CLAIMS:
        rows = [w for t in TABLES if (ROOT / "v28" / t).exists() for w in csv.DictReader((ROOT / "v28" / t).open())]
        if SENSED and (SENSED / "SENSED_WIRES.csv").exists():
            rows += list(csv.DictReader((SENSED / "SENSED_WIRES.csv").open()))
        _CLAIMS.append(set())
        for w in rows:
            wh = where(w)
            if wh and wh["name"] and not wh["name"].startswith("~") and wh["namespace"] != "*":
                _CLAIMS[0].add((wh["resource"], wh["namespace"], wh["name"], w["field"]))
    return _CLAIMS[0]


def organ_holds(w, o):
    """The twenty-fifth stamp: a floor or ceiling of copies on an autoscaler the operator signed to the six-state organ is
    the organ's while the organs are on, object by object; the same wire stays the ladder brain's on every autoscaler
    outside the grant (the twenty-fourth stamp took it from the brain on all of them, and those were left unwired).
    The C++ twin: the grant's claims beside the wires' own (cpp/v28/omni_wire.cpp build_claims)."""
    if not ORGANS_ON or w.get("group") != "sensed setting" or w.get("object") != ORGAN_HPA_TYPE \
            or w.get("field") not in ORGAN_FIELDS:
        return False
    md = o.get("metadata", {})
    return f'{md.get("namespace", "")}/{md.get("name", "")}' in set((SENSED_ORGANS or {}).get("k8s", []))


def embed_of(wh, field):
    """For a setting inside a JSON document in a ConfigMap key: (the key, the field inside the document); else None.
    The key is the table's own, or the field's first part."""
    if (wh or {}).get("embed") != "json":
        return None
    if wh.get("key"):                      # "key#path": the setting sits under that path inside the document
        key, _, under = wh["key"].split("@", 1)[0].partition("#")     # "@deployment": the manager restarted on it
        return key, f"{under}.{field}" if under else field
    key, _, inner = field.partition(".")
    return key, inner


def view(o, key):
    """The object with the document in data[key] read as JSON, so locate() reaches inside it."""
    v = dict(o)
    v["data"] = dict(o.get("data") or {})
    v["data"][key] = embed_doc(v["data"].get(key, ""))
    return v


def entry_patch(cluster, e, old, new):
    """(type, body) for one write: a setting inside a document is read fresh, the field set, and the document written
    back on condition the ConfigMap has not changed since (its resourceVersion); a setting in a manager's start-up: its
    list read fresh, the one item set, written back on condition the list is unchanged; any other setting: patch_for."""
    if e.get("list_kind") == YAML:            # the document read fresh, the one line set, written on condition unchanged
        objs = cluster.items(e["resource"], e["namespace"], e["name"], fresh=True)
        o = objs[0] if objs else {"metadata": {}, "data": {}}
        text = (o.get("data") or {}).get(e["yaml_key"], "")
        new_text = yaml_set(text, yaml_keys(e["field"]), list_text(new, e.get("list_unit", "")))
        if new_text is None:                  # changed since it was read so the setting no longer fits: a test that
            return "json", '[{"op":"test","path":"/metadata/resourceVersion","value":""}]'   # fails; nothing written
        rv = o["metadata"].get("resourceVersion", "")
        meta = '"metadata":{"resourceVersion":' + jstr(rv) + "}," if rv else ""
        return "merge", "{" + meta + '"data":{' + jstr(e["yaml_key"]) + ":" + jstr(new_text) + "}}"
    if e.get("list_kind") == COREFILE:       # the Corefile read fresh, the one word set, written on condition unchanged
        objs = cluster.items(e["resource"], e["namespace"], e["name"], fresh=True)
        o = objs[0] if objs else {"metadata": {}, "data": {}}
        text = (o.get("data") or {}).get(e["yaml_key"], "")
        new_text = corefile_set(text, e["field"], list_text(new), corefile_defaults())
        if new_text is None:                  # changed since it was read so the setting no longer fits: a test that
            return "json", '[{"op":"test","path":"/metadata/resourceVersion","value":""}]'   # fails; nothing written
        rv = o["metadata"].get("resourceVersion", "")
        meta = '"metadata":{"resourceVersion":' + jstr(rv) + "}," if rv else ""
        return "merge", "{" + meta + '"data":{' + jstr(e["yaml_key"]) + ":" + jstr(new_text) + "}}"
    if e.get("list_kind") == ITEM:            # the list read fresh (its default when absent), the one setting set
        items, _ = item_now(cluster, e)
        base = items if items is not None else e.get("list_default")
        nl = item_set(item_list(base, e["item_sel"], e.get("item_template")), e["item_sel"], e["item_field"], new)
        if items is None:                    # the list and its missing parents made by a merge
            return patch_for(e["list_pointer"], False, NOT_SET, nl)
        return list_patch(e["list_pointer"], items, nl)
    if e.get("list_kind"):
        items, _ = list_now(cluster, e)
        return list_patch(e["list_pointer"], items,
                          list_set(e["list_kind"], items, e["field"], list_text(new, e.get("list_unit", ""))))
    if not e.get("embed_key"):
        return patch_for(e["pointer"], e["in_list"], old, new, tuple(e["guard"]) if e.get("guard") else None)
    objs = cluster.items(e["resource"], e["namespace"], e["name"], fresh=True)
    o = objs[0] if objs else {"metadata": {}, "data": {}}
    text = (o.get("data") or {}).get(e["embed_key"], "")
    return "merge", embed_patch(e["embed_key"], text, e["embed_pointer"], new, o["metadata"].get("resourceVersion", ""))


def content_of(resource):
    """What the referee compares on a touched object: a ConfigMap's data, any other object's spec."""
    return "data" if resource == "configmaps" else "spec"


HPA = "horizontalpodautoscalers.autoscaling"
TABLES = ("wires_v28.csv", "wires_more_v28.csv")    # the 251 added muscles' wires, then the kept settings beyond the count


def wires_for(managers):
    rows = [w for t in TABLES if (ROOT / "v28" / t).exists() for w in csv.DictReader((ROOT / "v28" / t).open())]
    if SENSED and (SENSED / "SENSED_WIRES.csv").exists():             # the wires self-wiring sensed ("sensed" in --managers)
        rows += list(csv.DictReader((SENSED / "SENSED_WIRES.csv").open()))
    out = []
    for w in rows:
        if w["group"] == "sensed setting":
            if ("sensed" in managers and where(w) is not None
                    and (SENSED_SIGNED is None or w["muscle_id"] in SENSED_SIGNED)):
                out.append(w)
            continue
        key = w["body"] if w["group"] == "manager setting" else ("hpa" if w["object"] == "HorizontalPodAutoscaler" else "keda")
        if w["object"].startswith("HorizontalPodAutoscaler"):   # every wire on the HPA objects: the pod scaler's
            key = "hpa"
        if key in managers and where(w) is not None:
            out.append(w)
    if "sensed" in managers:
        out += organ_rows(SENSED_ORGANS)
    return out


ORGAN_GROUP = "sensed organ"


def organ_rows(organs):
    """The twenty-fourth stamp: each autoscaler the operator signed to the six-state organ, as one row the organs take
    (omni_v28/organs.py: its engine_wire_today gives it to the Kubernetes organ, its organ_hpa names the autoscaler). With
    the organs off these rows are dropped and the signed wires stay the ladder brain's."""
    import hashlib
    rows = []
    for hpa in sorted((organs or {}).get("k8s", [])):
        rows.append({"muscle_id": "K28-" + hashlib.sha256(hpa.encode()).hexdigest()[:10], "group": ORGAN_GROUP,
                     "software": "the six-state Kubernetes organ (omni_controller/controller.py), signed",
                     "body": hpa, "object": "HorizontalPodAutoscaler", "field": "the replicas muscle",
                     "engine_wire_today": "yes (omni-v27 replicas wire)", "organ_hpa": hpa, "restore": RESTORE_ORGAN})
    return rows


RESTORE_ORGAN = "the organ's own hand-back on SIGTERM and its --restore-only, as every organ's"


class Cluster:
    def __init__(self, kubectl):
        self.kubectl = kubectl
        self.cache = {}

    def items(self, resource, namespace="", name="", fresh=False):
        """Every object of the resource in every namespace; a ConfigMap only by its name, never listed (listing them would
        read every one, and the safe installer grants get and patch on the named ones only)."""
        key = (resource, namespace, name) if resource == "configmaps" else (resource, "", "")
        if fresh or key not in self.cache:
            if resource == "configmaps":
                r = subprocess.run([self.kubectl, "get", resource, name, "-n", namespace, "-o", "json"],
                                   capture_output=True, text=True, timeout=120) if name else None
                self.cache[key] = [json.loads(r.stdout)] if r is not None and r.returncode == 0 else []
            else:
                r = subprocess.run([self.kubectl, "get", resource, "-A", "-o", "json"], capture_output=True, text=True,
                                   timeout=120)
                self.cache[key] = json.loads(r.stdout)["items"] if r.returncode == 0 else []
        return self.cache[key]

    def one(self, resource, namespace, name):
        """One object read fresh by its name: a write's own read, never the whole kind (thousands of objects at 100
        copies). None when it is gone."""
        r = subprocess.run([self.kubectl, "get", resource, name, "-o", "json"] + (["-n", namespace] if namespace else []),
                           capture_output=True, text=True, timeout=120)
        return json.loads(r.stdout) if r.returncode == 0 else None

    def patch_cmd(self, resource, ns, name, ptype, body):
        cmd = [self.kubectl, "patch", resource, name, "--type", ptype, "-p", body]
        return cmd + (["-n", ns] if ns else [])

    def exec_cmd(self, ns, pod, container, argv):
        """A server's own command run inside its pod (kubectl exec): the one command, nothing else, no shell."""
        return [self.kubectl, "exec", "-n", ns, pod, "-c", container, "--"] + list(argv)


def exec_read(cluster, e):
    """A setting read live from its server through its own command: (value or NOT_SET, why it could not be read or "")."""
    r = subprocess.run(cluster.exec_cmd(e["namespace"], e["name"], e["exec_container"], exec_argv(e, "get")),
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return NOT_SET, _refusal(r)
    return exec_value(r.stdout, e["field"]), ""


def objects_for(cluster, w):
    wh = where(w)
    out = []
    anywhere = wh["namespace"] == "*"
    for o in cluster.items(wh["resource"], "" if anywhere else wh["namespace"], "" if anywhere else wh["name"]):
        if anywhere:     # a manager's own Deployment, in whatever namespace its install put it
            nm = o["metadata"]["name"]
            if not (nm == wh["name"] or (wh["name"].startswith("~") and wh["name"][1:] in nm)):
                continue
        elif wh["name"] and (o["metadata"]["name"] != wh["name"] or o["metadata"].get("namespace", "") != wh["namespace"]):
            continue
        elif not wh["name"] and (wh["resource"], o["metadata"].get("namespace", ""), o["metadata"]["name"],
                                 w["field"]) in claimed():
            continue                                        # that field of that object is another wire's own
        elif not wh["name"] and organ_holds(w, o):
            continue                                        # the six-state organ's, by the operator's signed grant
        md = o["metadata"]
        ns = md.get("namespace", "")
        if w["group"] == "scaled service":                  # one service's own object, in every copy
            app, svc = w["body"].split("-NNN/")
            ref = (o.get("spec", {}).get("scaleTargetRef") or {}).get("name")
            if ref != svc or not (ns.startswith(app + "-") and ns[len(app) + 1:].isdigit()):
                continue
        out.append(o)
    return out


def kept_by(o):
    """The controller that builds and keeps this object (an ownerReference with controller: true), as "Kind/name", or "".
    A wire never writes such an object: its owner rebuilds it from its own spec (KEDA's HPA from its ScaledObject), so a
    write there would be a second setter on one field; the owner's own object carries the setting instead."""
    for r in o.get("metadata", {}).get("ownerReferences") or []:
        if r.get("controller"):
            return f"{r.get('kind', '')}/{r.get('name', '')}"
    return ""


# kinds of wiring not built yet: none the table names today (every kind is built and live-tested); a kind added before
# it is built goes here, and its wires are refused before any read and stay native, never written by a path that does
# not fit them
NOT_BUILT_EMBEDS = ()
# the API server rewrites its suggested priority levels to its own defaults unless they carry this annotation "false"
# (k8s.io/apiserver flowcontrol bootstrap: autoupdate-spec): every write to such a level carries it, and the hand-back
# puts the operator's own value back (or removes it, if the level had none)
APF_ANN = "apf.kubernetes.io/autoupdate-spec"


def with_apf(body, value):
    """A merge patch with the priority level's keep-as-written annotation added (value "false" on a write, the
    snapshot's own value or None on the hand-back), in one patch: the level is never written without it."""
    doc = json.loads(body)
    doc["metadata"] = {"annotations": {APF_ANN: None if value == NOT_SET else value}}
    return json.dumps(doc, separators=(",", ":"), ensure_ascii=False)


def not_built(wh):
    """Why a wire's kind of wiring is not built yet, or ""."""
    if wh is None:
        return ""
    if wh.get("resource") == "host":
        return "its setting lives in the machine's own files, reached only through the node agent (omni-node); left native"
    if wh.get("embed") in NOT_BUILT_EMBEDS:
        return f"its kind of wiring ({wh['embed']}) is built next; left native"
    return ""


def set_sensed_signed(key_path, cluster):
    """In a mode that can write (now, or after the live switch turns it to AUTO): only the sensed muscles the operator
    signed are governed, the signature checked with the arming key, for this cluster, in date, on the sensed tables
    exactly as signed (tools/selfwire_v28.py signed_muscles); an unsigned one never enters the governed set."""
    global SENSED_SIGNED, SENSED_JOINT, SENSED_ORGANS
    import selfwire_v28
    from omni_v28 import guard
    ok, joint, organs, why = (selfwire_v28.signed_full(SENSED, guard.read_key(key_path), cluster) if key_path
                              else (set(), [], {}, "no arming key given: the sensed wires are watched, never written"))
    SENSED_SIGNED, SENSED_JOINT, SENSED_ORGANS = ok, joint, organs
    total = sum(1 for _ in csv.DictReader((SENSED / "SENSED_WIRES.csv").open()))
    if len(ok) < total:
        print(f"sensed wires: {len(ok)} signed and written, {total - len(ok)} watched only"
              + (f" ({why})" if why else " (not among those signed)"))
    return ok


def restart_of(key, ns):
    """The workload restarted on a setting that takes effect only at start: "@name" a Deployment, "@ds/name" a DaemonSet
    (each restarted by an annotation on its pod template, removed again on the hand-back), or None."""
    if "@" not in (key or ""):
        return None
    t = key.split("@", 1)[1]
    if t.startswith("ds/"):
        return {"resource": "daemonsets.apps", "namespace": ns, "name": t[3:]}
    return {"resource": "deployments.apps", "namespace": ns, "name": t}


def snapshot(cluster, wires):
    entries, refused = [], []
    suffixes = {o["metadata"].get("namespace", "").rsplit("-", 1)[-1] for o in cluster.items(HPA)}
    copies = len({s for s in suffixes if s.isdigit()}) or 1
    objects = {}
    for w in wires:
        why = not_built(where(w))
        if why:
            refused.append({"muscle_id": w["muscle_id"], "why": why})
            continue
        found = objects_for(cluster, w)
        live = (where(w) or {}).get("embed") == EXEC      # written into the server, never into its pod's object
        objs = [o for o in found if live or not kept_by(o)]
        for o in found:
            if kept_by(o) and not live:
                refused.append({"muscle_id": w["muscle_id"], "object": o["metadata"]["name"],
                                "why": f"kept by its owner ({kept_by(o)}): one field, one setter; left to the owner"})
        if not found:
            refused.append({"muscle_id": w["muscle_id"], "why": "object absent"})
            continue
        held = [(o, needs_unmet(w, o)) for o in objs]
        for o, why in held:
            if why:
                refused.append({"muscle_id": w["muscle_id"], "object": o["metadata"]["name"], "why": why})
        objs = [o for o, why in held if not why]
        if not objs:
            continue
        wh = where(w)
        if wh.get("embed") == YAML:          # a setting in a manager's configuration file, in a ConfigMap key
            key = wh["key"].partition("@")[0]
            for o in objs:
                text = (o.get("data") or {}).get(key)
                md = o["metadata"]
                places = yaml_locate(text or "", w["field"])    # one place, or each list item the field reaches
                if not places:
                    refused.append({"muscle_id": w["muscle_id"], "object": md["name"],
                                    "why": "no list item in the file fits it (or the file cannot be read here); left native"})
                    continue
                for field, val in places:
                    probe = val if val != NOT_SET else w["native_default"].split(" ")[0]
                    if yaml_set(text or "", yaml_keys(field), probe) is None:
                        refused.append({"muscle_id": w["muscle_id"], "object": md["name"],
                                        "why": f"{field} cannot be written in the file without changing anything else; left native"})
                        continue
                    objects[f"{wh['resource']}/{md.get('namespace', '')}/{md['name']}"] = o.get("data", {})
                    entries.append({"muscle_id": w["muscle_id"], "resource": wh["resource"], "namespace": md.get("namespace", ""),
                                    "name": md["name"], "field": field, "path": f"{key}:{field}", "list_kind": YAML,
                                    "yaml_key": key, "yaml_text": text if text is not None else NOT_SET,
                                    "list_unit": duration_unit(w["field"], w["unit"]),
                                    "restart": restart_of(wh["key"], md.get("namespace", "")),
                                    "original": val, "in_list": False, "pointer": "", "guard": None})
                r = entries[-1]["restart"] or {"resource": "deployments.apps", "namespace": "", "name": ""}
                for d in cluster.items(r["resource"]):        # the manager's workload, read again after the hand-back
                    if d["metadata"]["name"] == r["name"] and d["metadata"].get("namespace", "") == r["namespace"]:
                        objects[f"{r['resource']}/{r['namespace']}/{r['name']}"] = d.get("spec", {})
            continue
        if wh.get("embed") == EXEC:          # a setting a server takes live by its own command, inside its pod
            cli, _, kind = wh.get("key", "").partition(":")     # "omni-node:kubelet": the node agent, its kind
            for o in objs:
                md = o["metadata"]
                if cli not in EXEC_DIALECTS:
                    refused.append({"muscle_id": w["muscle_id"], "object": md["name"],
                                    "why": f"no command dialect for {cli!r}; left native"})
                    continue
                if (o.get("status") or {}).get("phase") != "Running":
                    refused.append({"muscle_id": w["muscle_id"], "object": md["name"], "why": "the pod is not running; left native"})
                    continue
                e = {"muscle_id": w["muscle_id"], "resource": wh["resource"], "namespace": md.get("namespace", ""),
                     "name": md["name"], "field": w["field"], "path": f"exec:{w['field']}", "list_kind": EXEC,
                     "exec_cli": cli, "exec_kind": kind, "exec_container": exec_container(o, w["body"]), "restart": None,
                     # the kubelet's file holds Go durations ("10s", "100ms"); a server's own number never takes a unit
                     "list_unit": duration_unit(w["field"], w["unit"]) if kind == "kubelet" else "",
                     "in_list": False, "pointer": "", "guard": None}
                val, why = exec_read(cluster, e)
                if why or (val == NOT_SET and "unset" not in EXEC_DIALECTS[cli]):   # not written: only a tool that
                    refused.append({"muscle_id": w["muscle_id"], "object": md["name"],  # can take it out again writes it
                                    "why": f"its server did not answer: {why}; left native" if why else
                                    "its server does not know this setting; left native"})
                    continue
                e["original"] = val
                objects[f"{wh['resource']}/{md.get('namespace', '')}/{md['name']}"] = o.get("spec", {})
                entries.append(e)
            continue
        if wh.get("embed") == COREFILE:      # a setting inside CoreDNS's Corefile, in its ConfigMap key
            key = wh["key"].partition("@")[0]
            for o in objs:
                text = (o.get("data") or {}).get(key)
                md = o["metadata"]
                why = corefile_why(text or "", w["field"], corefile_defaults())
                if why:                         # not readable, or not written and no one value CoreDNS runs: nothing added
                    refused.append({"muscle_id": w["muscle_id"], "object": md["name"], "why": why})
                    continue
                val = corefile_get(text or "", w["field"], corefile_defaults())
                objects[f"{wh['resource']}/{md.get('namespace', '')}/{md['name']}"] = o.get("data", {})
                entries.append({"muscle_id": w["muscle_id"], "resource": wh["resource"], "namespace": md.get("namespace", ""),
                                "name": md["name"], "field": w["field"], "path": f"{key}:{w['field']}", "list_kind": COREFILE,
                                "yaml_key": key, "yaml_text": text if text is not None else NOT_SET,
                                "list_unit": "", "restart": None,
                                "original": val, "in_list": False, "pointer": "", "guard": None})
            continue
        if wh.get("embed") in (ARGS, ENV):
            for o in objs:
                e = list_entry(w, wh, o)
                if "why" in e:
                    refused.append({"muscle_id": w["muscle_id"], "object": o["metadata"]["name"], "why": e["why"]})
                    continue
                key = f"{wh['resource']}/{o['metadata'].get('namespace', '')}/{o['metadata']['name']}"
                objects[key] = o.get("spec", {})
                entries.append(e)
            continue
        emb = embed_of(wh, w["field"])
        path = wh["prefix"] + (f"{emb[0]}.{emb[1]}" if emb else field_path(w["object"], w["field"]))
        for o in objs:
            ov = view(o, emb[0]) if emb else o            # the document read as JSON; the referee keeps the raw text
            locs = locate(ov, path)
            sp = split_item_field(path) if not emb else None
            if sp and "=" in sp[1] or (not locs and sp):
                e = item_entry(w, wh, o, path)       # a list item, possibly not there yet: read by its documented default
                if e is not None:
                    key = f"{wh['resource']}/{o['metadata'].get('namespace', '')}/{o['metadata']['name']}"
                    objects[key] = o.get(content_of(wh["resource"]), {})
                    entries.append(e)
                    continue
            if not locs:
                refused.append({"muscle_id": w["muscle_id"], "object": o["metadata"]["name"],
                                "why": "not set inside a list: no item to move it in; stays native"})
                continue
            ptr, val, inl = locs[0]
            key = f"{wh['resource']}/{o['metadata'].get('namespace', '')}/{o['metadata']['name']}"
            objects[key] = o.get(content_of(wh["resource"]), {})
            entries.append({"muscle_id": w["muscle_id"], "resource": wh["resource"],
                            "namespace": o["metadata"].get("namespace", ""), "name": o["metadata"]["name"],
                            "field": w["field"], "path": path, "pointer": ptr,
                            "in_list": inl, "original": val,
                            "absent_from": absent_from(ov, ptr) if val == NOT_SET else None,
                            "guard": list(guard_for(ov, ptr)) if inl and guard_for(ov, ptr) else None})
            if wh.get("embed") == "apf":         # a suggested priority level: its keep-as-written annotation as it stands
                entries[-1]["apf_annotation"] = ((o.get("metadata") or {}).get("annotations") or {}).get(APF_ANN, NOT_SET)
            if emb:
                entries[-1].update({"embed_key": emb[0], "embed_pointer": ptr[len(f"/data/{emb[0]}"):],
                                    "embed_text": (o.get("data") or {}).get(emb[0], NOT_SET),
                                    "absent_from": None, "guard": None})
            r = restart_of(wh.get("key", ""), o["metadata"].get("namespace", ""))
            if r:                                # read at start only: its Deployment or DaemonSet restarted on it
                entries[-1]["restart"] = r
                for d in cluster.items(r["resource"]):
                    if d["metadata"]["name"] == r["name"] and d["metadata"].get("namespace", "") == r["namespace"]:
                        objects[f"{r['resource']}/{r['namespace']}/{r['name']}"] = d.get("spec", {})
    return {"copies": copies, "entries": entries, "refused": refused, "objects": objects}


_DEFAULTS = []


def list_default(obj_kind, lst, sel):
    """The documented default of a list, or the template of one item (v28/list_defaults_v28.csv): (kind, value)."""
    if not _DEFAULTS:
        with (ROOT / "v28" / "list_defaults_v28.csv").open(newline="") as f:
            _DEFAULTS.extend(csv.DictReader(f))
    for r in _DEFAULTS:
        if r["object"] == obj_kind and r["list"] == lst and r["item_or_list"] == "list":
            return "list", json.loads(r["json"])
    for r in _DEFAULTS:
        if r["object"] == obj_kind and r["list"] == lst and r["item_or_list"] == "item" and r["selector"] == sel:
            return "item", json.loads(r["json"])
    return None, None


def _at(o, pointer):
    cur = o
    for k in [x for x in pointer.split("/") if x]:
        if isinstance(cur, list) and k.isdigit() and int(k) < len(cur):
            cur = cur[int(k)]
        elif isinstance(cur, dict) and key_of(k) in cur:
            cur = cur[key_of(k)]
        else:
            return None
    return cur


def item_entry(w, wh, o, path):
    """A setting in a list item read by the object's own list, else by the list's documented default; the item made
    from its template when the selector matches none. None when no default is written for the list."""
    lst, sel, rest = split_item_field(path)
    pointer = "/" + "/".join(ptr_key(x) for x in lst.split("."))
    items = _at(o, pointer)
    kind, dflt = list_default(w["object"], lst, sel)
    if items is None and kind != "list":
        return None
    base = items if isinstance(items, list) else dflt
    template = dflt if kind == "item" else None
    eff = item_list(base, sel, template)
    val = item_value(eff, sel, rest)
    if val == NOT_SET:
        return None
    md = o["metadata"]
    return {"muscle_id": w["muscle_id"], "resource": wh["resource"], "namespace": md.get("namespace", ""),
            "name": md["name"], "field": w["field"], "path": path, "list_kind": ITEM, "list_pointer": pointer,
            "list_original": items if isinstance(items, list) else None,
            "list_default": dflt if kind == "list" else None, "item_template": template,
            "item_sel": sel, "item_field": rest, "original": val, "in_list": False, "pointer": "",
            "absent_from": absent_from(o, pointer) if items is None else None, "guard": None}


def _now(cluster, e, fresh):
    """The entry's object: fresh, read by its name; else from the kind's listing already read."""
    if fresh:
        o = cluster.one(e["resource"], e["namespace"], e["name"])
        return [o] if o is not None else []
    return [o for o in cluster.items(e["resource"], "", "") if o["metadata"]["name"] == e["name"]
            and o["metadata"].get("namespace", "") == e["namespace"]]


def item_now(cluster, e, fresh=True):
    objs = _now(cluster, e, fresh)
    if not objs:
        return None, None
    items = _at(objs[0], e["list_pointer"])
    return (items if isinstance(items, list) else None), objs[0]


def _container(o, key):
    """(index, container) of the manager's own container in a Deployment: the one named key, else the first."""
    cs = ((o.get("spec") or {}).get("template") or {}).get("spec", {}).get("containers") or []
    for i, c in enumerate(cs):
        if not key or c.get("name") == key:
            return i, c
    return None, None


def list_entry(w, wh, o):
    """A setting in a manager's start-up, read: the container's argument list (its command when the flags sit there) or
    its environment, the value, the list kept whole for the hand-back."""
    i, c = _container(o, wh.get("key", ""))
    if c is None:
        return {"why": "the manager's container is not in its Deployment; stays native"}
    kind = wh["embed"]
    part = "env" if kind == ENV else ("command" if "args" not in c and any(
        isinstance(x, str) and x.startswith("--") for x in c.get("command") or []) else "args")
    items = c.get(part)
    val = list_value(kind, items, w["field"])
    if val is None:
        return {"why": "read from a secret or a field, not a value; stays native"}
    md = o["metadata"]
    return {"muscle_id": w["muscle_id"], "resource": wh["resource"], "namespace": md.get("namespace", ""),
            "name": md["name"], "field": w["field"], "path": f"{part}:{w['field']}", "list_kind": kind,
            "list_pointer": f"/spec/template/spec/containers/{i}/{part}", "list_original": items,
            "list_container": c.get("name", ""), "list_unit": duration_unit(w["field"], w["unit"]),
            "original": val, "in_list": False, "pointer": "", "guard": None}


def list_now(cluster, e, fresh=True):
    """The list as it stands now in the cluster (None when the container has none), read by the container's name."""
    objs = _now(cluster, e, fresh)
    if not objs:
        return None, None
    i, c = _container(objs[0], e.get("list_container", ""))
    if c is None:
        return None, None
    part = e["list_pointer"].rsplit("/", 1)[-1]
    return c.get(part), objs[0]


def handback_cmds(cluster, e):
    """The commands that put one setting back: its own object's patch, and for a configuration file the restart's
    annotation removed (the manager restarts on its own file); a server's live setting: its own SET at the snapshot's."""
    if e.get("list_kind") == EXEC:
        return [cluster.exec_cmd(e["namespace"], e["name"], e["exec_container"],
                                 exec_argv(e, "unset") if e["original"] == NOT_SET else exec_argv(e, "set", e["original"]))]
    ptype, body = plan_handback(e)
    if "apf_annotation" in e:                  # the level's annotation back as it stood, in the same patch
        body = with_apf(body, e["apf_annotation"])
    cmds = [cluster.patch_cmd(e["resource"], e["namespace"], e["name"], ptype, body)]
    if e.get("restart"):
        r = e["restart"]
        cmds.append(cluster.patch_cmd(r["resource"], r["namespace"], r["name"], "merge", restart_patch(e["muscle_id"], None)))
    return cmds


def write_cmds(cluster, e, old, new):
    """The commands that write one setting: its own object's patch, and for a configuration file the restart; a server's
    live setting: its own SET (a refusal exits non-zero and nothing changes)."""
    if e.get("list_kind") == EXEC:
        return [cluster.exec_cmd(e["namespace"], e["name"], e["exec_container"],
                                 exec_argv(e, "set", list_text(new, e.get("list_unit", ""))))]
    ptype, body = entry_patch(cluster, e, old, new)
    if "apf_annotation" in e:                  # never written without the keep-as-written annotation
        body = with_apf(body, "false")
    cmds = [cluster.patch_cmd(e["resource"], e["namespace"], e["name"], ptype, body)]
    if e.get("restart"):
        r = e["restart"]
        cmds.append(cluster.patch_cmd(r["resource"], r["namespace"], r["name"], "merge",
                                      restart_patch(e["muscle_id"], list_text(new, e.get("list_unit", "")))))
    return cmds


def restore_commands(cluster, snap):
    cmds = []
    for e in snap["entries"]:
        for cmd in handback_cmds(cluster, e):
            if cmd not in cmds:
                cmds.append(cmd)
    return cmds


def run_cmds(cmds):
    bad = 0
    for c in cmds:
        r = subprocess.run(c, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            bad += 1
            print(f"  failed: {' '.join(c[1:4])}: {r.stderr.strip()[:200]}")
    return bad


def reread(cluster, snap):
    """Every snapshot entry read again from the cluster, (muscle_id, object, original, now), and every touched object's
    whole spec compared with the snapshot's (a difference is listed as ("spec", object, "as before", "changed"))."""
    cluster.cache.clear()
    out = []
    for e in snap["entries"]:
        if e.get("list_kind") == YAML:
            objs = cluster.items(e["resource"], e["namespace"], e["name"], fresh=True)
            text = (objs[0].get("data") or {}).get(e["yaml_key"], "") if objs else ""
            out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"], yaml_get(text, yaml_keys(e["field"]))))
            continue
        if e.get("list_kind") == EXEC:
            out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"], exec_read(cluster, e)[0]))
            continue
        if e.get("list_kind") == COREFILE:
            objs = cluster.items(e["resource"], e["namespace"], e["name"], fresh=True)
            text = (objs[0].get("data") or {}).get(e["yaml_key"], "") if objs else ""
            out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"],
                        corefile_get(text, e["field"], corefile_defaults())))
            continue
        if e.get("list_kind") == ITEM:
            items, o = item_now(cluster, e, fresh=False)
            base = items if items is not None else e.get("list_default")
            now = item_value(item_list(base, e["item_sel"], e.get("item_template")), e["item_sel"], e["item_field"]) \
                if o is not None else NOT_SET
            out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"], now))
            continue
        if e.get("list_kind"):
            items, o = list_now(cluster, e, fresh=False)
            now = list_value(e["list_kind"], items, e["field"]) if o is not None else NOT_SET
            out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"], now))
            continue
        objs = [o for o in cluster.items(e["resource"], e["namespace"], e["name"]) if o["metadata"]["name"] == e["name"]
                and o["metadata"].get("namespace", "") == e["namespace"]]
        o = objs[0] if objs else None
        if o is not None and e.get("embed_key"):
            o = view(o, e["embed_key"])
        locs = locate(o, e["path"]) if o is not None else []
        out.append((e["muscle_id"], f"{e['namespace']}/{e['name']}", e["original"], locs[0][1] if locs else NOT_SET))
    for key, spec in snap.get("objects", {}).items():
        res, ns, name = key.split("/", 2)
        objs = [o for o in cluster.items(res, ns, name) if o["metadata"]["name"] == name
                and o["metadata"].get("namespace", "") == ns]
        now = objs[0].get(content_of(res), {}) if objs else None
        if json.dumps(now, sort_keys=True) != json.dumps(spec, sort_keys=True):
            out.append(("spec", key, "as before", "changed"))
    return out


# a step is the engine's own move, the same on every muscle (omni_controller/controller.py COMPASS_UP, COMPASS_DOWN;
# realms/compass_arm.py UP, DOWN): toward more capacity a tenth of the safe range, toward less a fiftieth (fast up, gently
# down), each way out to the whole safe range
STEP = {"more": 0.10, "less": 0.02}
RUNGS = {"more": 10, "less": 50}


def ladder(wire, original, copies, direction):
    """The distinct values one wire takes from its native value outward, one engine move a step (the brain's steps,
    tools/govern_v28.py; the first step each way is the write commissioning tests)."""
    base = plan_move(wire, original, copies, direction, 0.0)
    if "value" not in base:
        return []
    out = []
    for k in range(1, RUNGS[direction] + 1):
        p = plan_move(wire, original, copies, direction, k * STEP[direction])
        if "value" not in p:
            break
        v = p["value"]
        if v == original or v == base["value"] or (out and v == out[-1]):
            continue
        out.append(v)
    return out


def _refusal(r):
    t = (r.stderr or r.stdout).strip()
    return t.splitlines()[-1][:300] if t else "refused"


def commission(cluster, snap, wires, step=0.1):
    """Commissioning, before any write on a live system: for each muscle and each direction, its first object's exact
    first write (the brain's first rung that way) is sent to the API server as a server-side dry-run (kubectl patch
    --dry-run=server): the object, the field, the permission, the schema and the cluster's own admission webhooks all
    judge it, and nothing is changed. A direction the server refuses is barred (the brain never steps that way); a muscle
    refused both ways is left native; a muscle with no rung either way has nothing to turn. One record a muscle, in
    snapshot order: its result and, for each direction tried, the write and the server's answer."""
    wmap = {w["muscle_id"]: w for w in wires}
    seen, out = set(), []
    for e in snap["entries"]:
        m = e["muscle_id"]
        if m in seen:
            continue
        seen.add(m)
        rec = {"muscle_id": m, "object": f"{e['namespace']}/{e['name']}", "field": e["field"], "from": e["original"]}
        tried = {}
        for direction in ("more", "less"):
            rungs = ladder(wmap[m], e["original"], snap["copies"], direction)
            if not rungs:
                continue
            why = ""
            if e.get("list_kind") == EXEC:      # a live command has no dry-run: the channel and the setting read through
                _, why = exec_read(cluster, e)  # it (permission, pod, server); the value is inside the maker's limits
            else:
                for cmd in write_cmds(cluster, e, e["original"], rungs[0]):
                    r = subprocess.run(cmd + ["--dry-run=server"], capture_output=True, text=True, timeout=120)
                    if r.returncode != 0:
                        why = _refusal(r)
                        break
            tried[direction] = {"to": rungs[0], "result": "refused" if why else "passed", **({"why": why} if why else {})}
        rec["directions"] = tried
        ok = [d for d, t in tried.items() if t["result"] == "passed"]
        bad = [d for d, t in tried.items() if t["result"] == "refused"]
        if not tried:
            rec.update({"result": "read only", "why": "no rung either way"})
        elif not ok:
            rec.update({"result": "refused", "why": tried[bad[0]]["why"]})
        elif bad:
            rec.update({"result": "passed", "barred": bad,
                        "why": f"toward {bad[0]} refused: {tried[bad[0]]['why']}"})
        else:
            rec["result"] = "passed"
        out.append(rec)
    return out


SETTLE_S, SETTLE_EVERY_S = 30.0, 5.0


def settled(cluster, snap):
    """The hand-back proved: every entry read again at once and, while anything differs, every 5 s for up to 30 s (a
    native manager may still be answering the hand-back itself: Kueue suspends and re-admits a RayCluster whose groups
    changed size). Returns (the differences at the first read, the differences once settled)."""
    first = [r for r in reread(cluster, snap) if r[2] != r[3]]
    diff, end = first, time.time() + SETTLE_S
    while diff and time.time() < end:
        time.sleep(SETTLE_EVERY_S)
        diff = [r for r in reread(cluster, snap) if r[2] != r[3]]
    return first, diff


def main():
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted():
        print(N.NOTICE)
        return 0
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--managers", default="keda,kueue", help="comma list of managers (hpa, keda, and any manager with rows in v28/wire_objects_v28.csv)")
    ap.add_argument("--mode", choices=["watch", "recommend", "commission", "auto"], default="watch")
    ap.add_argument("--direction", choices=["more", "less"], default="more")
    ap.add_argument("--steps", type=int, default=1)
    ap.add_argument("--step", type=float, default=0.1, help="each step as a share of the safe range")
    ap.add_argument("--hold", type=float, default=10.0, help="seconds between steps (and after the last)")
    ap.add_argument("--state", default=str(Path.home() / ".omni-v28"))
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--handback", help="a snapshot.json to put back, then exit")
    ap.add_argument("--sensed", help="the wires self-wiring sensed on this body (tools/selfwire_v28.py): read beside the "
                    "release's; written only where the operator signed them")
    ap.add_argument("--key", help="the operator's arming key file: the sensed wires' signature is checked with it")
    ap.add_argument("--cluster", default="", help="this cluster's name, as the sensed wires' signature names it")
    a = ap.parse_args()
    N.announce("omni-v28 wire", a.state)                 # the owners' notice on the log and in STATE/NOTICE.txt
    global SENSED
    SENSED = Path(a.sensed) if a.sensed else None
    cluster = Cluster(a.kubectl)

    if a.handback:
        snap = json.loads(Path(a.handback).read_text())
        bad = run_cmds(restore_commands(cluster, snap))
        diff = [r for r in reread(cluster, snap) if r[2] != r[3]]
        print(f"handback: {len(snap['entries'])} settings, {bad} writes refused (a removal of a field never written is "
              f"refused and is already back), {len(diff)} not back")
        sys.exit(1 if diff else 0)

    state = Path(a.state)
    state.mkdir(parents=True, exist_ok=True)
    if a.mode == "auto" and SENSED:
        set_sensed_signed(a.key, a.cluster)
    wires = wires_for(set(a.managers.split(",")))
    snap = snapshot(cluster, wires)
    (state / "snapshot.json").write_text(json.dumps(snap, indent=1) + "\n")
    print(f"{a.mode}: {len(wires)} wires, {len(snap['entries'])} settings read in {snap['copies']} copies, "
          f"{len(snap['refused'])} left native ({sorted({r['why'] for r in snap['refused']})})")
    if a.mode == "watch":
        return
    if a.mode == "commission":
        recs = commission(cluster, snap, wires, a.step)
        (state / "commission.json").write_text(json.dumps(recs, indent=1) + "\n")
        for r in recs:
            print(f"  {r['muscle_id']} {r['object']} {r['field']}: {r['result']}" + (f" ({r['why']})" if r.get("why") else ""))
        n = {k: sum(1 for r in recs if r["result"] == k) for k in ("passed", "refused", "read only")}
        print(f"commission: {len(recs)} muscles, {n['passed']} passed, {n['refused']} refused, {n['read only']} read only; "
              "nothing written")
        return

    wmap = {w["muscle_id"]: w for w in wires}
    current = {i: e["original"] for i, e in enumerate(snap["entries"])}

    def plans():
        out = []
        for i, e in enumerate(snap["entries"]):
            p = plan_move(wmap[e["muscle_id"]], current[i], snap["copies"], a.direction, a.step)
            if "value" in p and p["value"] == plan_move(wmap[e["muscle_id"]], current[i], snap["copies"], a.direction,
                                                        0.0).get("value"):
                # at the end of its range: the step is the present number written again ("0.0" as "0"), which would
                # restart a server that reads it at launch for nothing (the governor's ladders drop it the same way)
                p = {"refused": "at the end of its range: the step changes nothing"}
            out.append((i, e, p))
        return out

    if a.mode == "recommend":
        moved = 0
        for i, e, p in plans():
            if "value" in p and p["value"] != current[i]:
                moved += 1
                print(f"  {e['muscle_id']} {e['namespace']}/{e['name']} {e['field']}: {current[i]} -> {p['value']} "
                      f"(range {p['low']}..{p['high']})")
        print(f"recommend: {moved} moves planned, nothing written")
        return

    master.refuse_if_off("omni-v28 wire")
    restore = []                         # grows before each setting's first write: only what was written is put back
    master.register("omni-v28 wire", restore=restore, stale_s=max(60.0, 3 * a.hold))
    touched = set()
    handed = {"done": False}
    log = []                             # every write so far, saved before any hand-back

    def record_restore(i, e):
        """Put this setting's hand-back command in the master switch's registry, on disk, before its first write.
        Returns False (and the setting is not written) if the record cannot be read back."""
        if i in touched:
            return True
        hb = handback_cmds(cluster, e)
        for cmd in hb:
            if cmd not in restore:
                restore.append(cmd)
        cmd = hb[-1]
        master._ME["rec"]["restore"] = restore
        master.heartbeat()
        try:
            on_disk = json.loads(Path(master._ME["path"]).read_text())["restore"]
        except (OSError, ValueError, KeyError):
            return False
        if cmd in on_disk:
            touched.add(i)
            return True
        return False

    def handback(why):
        if handed["done"]:
            return
        handed["done"] = True
        (state / "writes.json").write_text(json.dumps(log, indent=1) + "\n")
        bad = run_cmds(restore)
        first, diff = settled(cluster, snap)
        rec = {"why": why, "settings": len(snap["entries"]), "written": len(touched), "hand-back commands": len(restore),
               "failed_writes": bad, "not_back": [list(r) for r in diff], "not_back_at_first_read": [list(r) for r in first]}
        (state / "handback.json").write_text(json.dumps(rec, indent=1) + "\n")
        print(f"handback ({why}): {len(snap['entries'])} settings, {bad} failed writes, {len(diff)} not back")

    def on_signal(signum, _frame):
        handback(f"signal {signum}")
        sys.exit(0)

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)
    stopped = set()                        # settings whose server refused a step: they stay at the last value it took
    try:
        for step in range(1, a.steps + 1):
            for i, e, p in plans():
                if master.is_off():
                    handback("master switch OFF")
                    return
                if "value" not in p or p["value"] == current[i] or i in stopped:
                    continue
                if not record_restore(i, e):
                    log.append({"step": step, "muscle_id": e["muscle_id"], "object": f"{e['namespace']}/{e['name']}",
                                "from": current[i], "to": p["value"], "range": [p["low"], p["high"]], "ok": False,
                                "error": "hand-back not recorded on disk; not written"})
                    continue
                for cmd in write_cmds(cluster, e, current[i], p["value"]):
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    if r.returncode != 0:
                        break
                ok = r.returncode == 0
                log.append({"step": step, "muscle_id": e["muscle_id"], "object": f"{e['namespace']}/{e['name']}",
                            "from": current[i], "to": p["value"], "range": [p["low"], p["high"]], "ok": ok,
                            "error": r.stderr.strip()[:200] if not ok else ""})
                if ok:
                    current[i] = p["value"]
                else:                          # refused by the server itself (its own limit; nothing changed)
                    stopped.add(i)
            master.heartbeat()
            (state / "writes.json").write_text(json.dumps(log, indent=1) + "\n")
            print(f"auto step {step}: {sum(1 for x in log if x['step'] == step and x['ok'])} writes")
            end = time.time() + a.hold
            while time.time() < end:
                if master.is_off():
                    handback("master switch OFF")
                    return
                master.heartbeat()
                time.sleep(1.0)
    finally:
        handback("end of run")


if __name__ == "__main__":
    main()
