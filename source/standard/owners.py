#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Who owns what on the stack: read from the live cluster once the warm-up is over, written into each arm's record.

The founder's question of 25 December: "We can't have so many managers fighting themselves in one organism to do the same
job, can we?" The stack gives every manager its own piece; this reads the cluster and shows it, object by object:

  copies     every workload whose number of copies a manager sets (an HPA, KEDA through its own HPA); two setters on one
             workload is the fight the founder named, and the arm stops there (never a five-hour run on a native that
             fights itself)
  vpa        every VPA object, its mode and what it sets (memory only where an HPA sets the copies by CPU: one owner a
             resource; a VPA that applies CPU there is a fight and stops the arm)
  placing    every pod and the one scheduler that places it
  machines   every machine and what made it
  overlaps   two managers that act on the same pods or the same work by design, read from their own settings and written
             down, never hidden: the descheduler's LowNodeUtilization (it moves pods onto lightly used machines) beside
             Karpenter's consolidation (it empties lightly used machines and removes them); Kueue's ClusterQueue and the
             capacity plugin's ElasticQuota, both a cap on the same batch pods

Usage: python3 standard/owners.py KUBECTL KUBECONFIG [--descheduler-policy FILE] [--out FILE]   (exit 1: a workload with
two setters). Class S: a real control plane and real managers on KWOK nodes.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import subprocess
import sys


def _items(kubectl, env, kind):
    r = subprocess.run([kubectl, "get", kind, "-A", "-o", "json"], env=env, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None                                   # the kind is not installed in this arm
    return json.loads(r.stdout).get("items", [])


def read(kubectl, env=None, descheduler_policy=None, methods=None, require_keda=False) -> dict:
    env = env or dict(os.environ)
    setters = collections.defaultdict(set)
    hpas = _items(kubectl, env, "hpa")
    scaled = _items(kubectl, env, "scaledobjects.keda.sh")
    if hpas is None or (require_keda and scaled is None):
        raise RuntimeError("cannot verify replica ownership")
    for service in methods or {}:
        ns, name = service.split("/", 1)
        setters[(ns, "Deployment", name)].add("methods")
    hpa_counts = collections.Counter()
    scaled_counts = collections.Counter()
    for h in hpas:
        ref = h["spec"]["scaleTargetRef"]
        hpa_counts[(h["metadata"]["namespace"], ref["kind"], ref["name"])] += 1
        by_keda = any(o.get("kind") == "ScaledObject" for o in h["metadata"].get("ownerReferences", []))
        setters[(h["metadata"]["namespace"], ref["kind"], ref["name"])].add("KEDA" if by_keda else "HPA")
    for s in scaled or []:
        ref = s["spec"]["scaleTargetRef"]
        scaled_counts[(s["metadata"]["namespace"], ref.get("kind", "Deployment"), ref["name"])] += 1
        setters[(s["metadata"]["namespace"], ref.get("kind", "Deployment"), ref["name"])].add("KEDA")
    two = sorted("/".join(k) + ": " + " and ".join(sorted(v)) for k, v in setters.items() if len(v) > 1)
    vpa = _items(kubectl, env, "verticalpodautoscalers.autoscaling.k8s.io") or []
    for kind, counts in (("HPAs", hpa_counts), ("ScaledObjects", scaled_counts)):
        two.extend(f"{'/'.join(k)}: {n} {kind}" for k, n in sorted(counts.items()) if n > 1)
    coupled = []
    # one owner a resource: a VPA that applies and sets CPU on a workload whose copies an HPA sets by CPU is the fight the
    # documentation warns of (VPA set to memory there); VPA in Off mode sets nothing
    for v in vpa:
        mode = (v["spec"].get("updatePolicy") or {}).get("updateMode", "Auto")
        if mode == "Off":
            continue
        ref = v["spec"]["targetRef"]
        res = set()
        for cp in ((v["spec"].get("resourcePolicy") or {}).get("containerPolicies") or [{}]):
            res |= set(cp.get("controlledResources") or ["cpu", "memory"])
        key = (v["metadata"]["namespace"], ref.get("kind", "Deployment"), ref["name"])
        for owner in sorted({"HPA", "methods"} & setters.get(key, set())):
            if "cpu" in res:
                coupled.append("/".join(key) + f": {owner} (copies by CPU) and VPA (CPU requests)")
    r = subprocess.run([kubectl, "get", "pods", "-A", "--no-headers", "-o", "custom-columns=S:.spec.schedulerName"],
                       env=env, capture_output=True, text=True, timeout=300)   # one column: 100 copies hold some 60,000 pods
    placing = collections.Counter(ln.strip() or "default-scheduler" for ln in r.stdout.splitlines()) if r.returncode == 0 else {}
    nodes = _items(kubectl, env, "nodes") or []
    overlaps = []
    if descheduler_policy and os.path.exists(descheduler_policy):
        text = open(descheduler_policy).read()
        pools = _items(kubectl, env, "nodepools.karpenter.sh") or []
        cons = sorted({(p["spec"].get("disruption") or {}).get("consolidationPolicy", "") for p in pools} - {""})
        if "LowNodeUtilization" in text and cons:
            overlaps.append("the descheduler's LowNodeUtilization moves pods onto lightly used machines while Karpenter's "
                            f"consolidation ({', '.join(cons)}) empties lightly used machines and removes them: the same pods, "
                            "opposite directions")
    cqs = _items(kubectl, env, "clusterqueues.kueue.x-k8s.io") or []
    eqs = _items(kubectl, env, "elasticquotas.scheduling.x-k8s.io") or []
    if cqs and eqs:
        overlaps.append(f"Kueue ({len(cqs)} ClusterQueue) and the capacity plugin ({len(eqs)} ElasticQuota) both cap the "
                        "batch pods: nested, the tighter cap binds")
    return {
        "copies": {"workloads": len(setters),
                   "by_owner": dict(collections.Counter("+".join(sorted(v)) for v in setters.values())),
                   "two_setters": two, "cpu_coupling": coupled},
        "vpa": {"objects": len(vpa), "modes": dict(collections.Counter(
            (v["spec"].get("updatePolicy") or {}).get("updateMode", "Auto") for v in vpa)),
                "sets": dict(collections.Counter("+".join(sorted(set().union(*[set(cp.get("controlledResources") or ["cpu", "memory"])
                                                                               for cp in ((v["spec"].get("resourcePolicy") or {}).get("containerPolicies") or [{}])])))
                                                 for v in vpa))},
        "placing": dict(placing),
        "machines": dict(collections.Counter(
            "Karpenter" if any(k.startswith("karpenter.sh/") for k in n["metadata"].get("labels", {})) else "the stack's base"
            for n in nodes)),
        "overlaps": overlaps,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("kubectl")
    ap.add_argument("kubeconfig")
    ap.add_argument("--descheduler-policy", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    rec = read(a.kubectl, dict(os.environ, KUBECONFIG=a.kubeconfig), a.descheduler_policy)
    text = json.dumps(rec, indent=1)
    if a.out:
        open(a.out, "w").write(text + "\n")
    print(text)
    return 1 if rec["copies"]["two_setters"] or rec["copies"]["cpu_coupling"] else 0


if __name__ == "__main__":
    sys.exit(main())
