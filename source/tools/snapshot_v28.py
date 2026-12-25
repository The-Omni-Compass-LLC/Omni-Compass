#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring, step 2: read every reachable muscle's present setting and keep it as the restore point (read only).

  python3 tools/snapshot_v28.py --out snapshot.json [--kubectl PATH]

For each muscle of v28/wires_v28.csv whose setting lives in a Kubernetes object (the pod scaler's HorizontalPodAutoscaler,
KEDA's ScaledObject, Kueue's ClusterQueue, Karpenter's NodePool, Volcano's and KAI's Queue, KubeRay's RayCluster), it reads
the value in every copy and writes it down with the object it came from. A field the operator never set is written down as
not set, so handing back means removing what Omni-Compass wrote, not inventing a value. Settings kept in a process's flags
or a host file (the scheduler, the controller manager, the cluster autoscaler, the card) are listed as read by their own
wire at start (the process's arguments, NVML), not by this step. It lists and gets only; it never writes.

This is the second of the five steps every wire takes (find, read, snapshot, move within range, hand back); the snapshot is
the record that the hand-back, the kill switch and the watchdog restore from.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "tools"))
from wire_v28 import where  # noqa: E402  the object table (v28/wire_objects_v28.csv), one for every tool
NOT_SET = "not set"


def get_path(obj, path):
    """A field from wires_v28.csv's notation: dotted keys, [] for every item, [name] for the item of that name, [Kind]
    for the item whose type is Kind (the HPA's metrics, the policies). Returns a list of the values found."""
    cur = [obj]
    for part in path.replace("].", "]/").replace(".", "/").split("/"):
        if not part:
            continue
        key, sel = (part.split("[", 1) + [None])[:2]
        sel = sel.rstrip("]") if sel is not None else None
        nxt = []
        for c in cur:
            v = c.get(key) if isinstance(c, dict) else None
            if v is None:
                continue
            if sel is None:
                nxt.append(v)
            elif isinstance(v, list):
                for item in v:
                    if sel == "" or (isinstance(item, dict) and sel in (item.get("name"), item.get("type"),
                                                                       (item.get("resource") or {}).get("name"))):
                        nxt.append(item)
        cur = nxt
    return cur


def field_path(obj_kind, field):
    """wires_v28.csv's field, made readable by get_path (the HPA's CPU metric names its resource inside)."""
    if obj_kind == "HorizontalPodAutoscaler" and field == "spec.metrics[cpu].target.averageUtilization":
        return "spec.metrics[cpu].resource.target.averageUtilization"
    return field


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--kubectl", default="kubectl")
    a = ap.parse_args()
    wires = list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))
    cache = {}

    def items(resource, ns="", name=""):
        key = (resource, ns, name)
        if key not in cache:
            if resource == "configmaps":                 # by its name, never listed
                r = subprocess.run([a.kubectl, "get", resource, name, "-n", ns, "-o", "json"], capture_output=True,
                                   text=True, timeout=120)
                cache[key] = [json.loads(r.stdout)] if r.returncode == 0 else None
            else:
                r = subprocess.run([a.kubectl, "get", resource, "-A", "-o", "json"], capture_output=True, text=True,
                                   timeout=120)
                cache[key] = json.loads(r.stdout)["items"] if r.returncode == 0 else None
        return cache[key]

    snap, counts = [], {"read": 0, "not set": 0, "object absent": 0, "kept by its own wire": 0}
    for w in wires:
        wh = where(w)
        res = wh["resource"] if wh else ""
        if not res:
            snap.append({"muscle_id": w["muscle_id"], "object": w["object"], "field": w["field"],
                         "read": "by its own wire at start (process arguments, a host file or the card)"})
            counts["kept by its own wire"] += 1
            continue
        objs = items(res, wh["namespace"], wh["name"])
        body = w["body"]
        target = body.split("/", 1)[1] if "/" in body else None
        app = body.split("-NNN/")[0] if "-NNN/" in body else None
        found = []
        for o in objs or []:
            md = o.get("metadata", {})
            ns = md.get("namespace", "")
            if target is not None:
                ref = (o.get("spec", {}).get("scaleTargetRef") or {}).get("name")
                if ref != target or not (ns.startswith(app + "-") and ns[len(app) + 1:].isdigit()):
                    continue
            vals = get_path(o, wh["prefix"] + field_path(w["object"], w["field"]))
            found.append({"object": f"{ns}/{md.get('name')}" if ns else md.get("name"),
                          "value": vals[0] if vals else NOT_SET})
        if objs is None or not found:
            counts["object absent"] += 1
            snap.append({"muscle_id": w["muscle_id"], "object": w["object"], "field": w["field"], "read": "object absent"})
            continue
        for f in found:
            counts["read" if f["value"] != NOT_SET else "not set"] += 1
        snap.append({"muscle_id": w["muscle_id"], "object": w["object"], "field": w["field"], "values": found})
    doc = {"what": "omni-v28 snapshot: every reachable muscle's setting before any write (read only)",
           "counts (one per muscle and copy)": counts, "muscles": snap}
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(f"snapshot: {counts}")


if __name__ == "__main__":
    main()
