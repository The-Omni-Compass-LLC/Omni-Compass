# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Omni-Compass's machine lever on the standard organism: scripts/kind_nodepool.sh's rule, unchanged, with one read of
the nodes, the pods and the autoscalers per call instead of one kubectl call per node and scaler (the organism has
hundreds of KWOK nodes and thousands of scalers, where the shell version would take minutes a call).

The rule (kind_nodepool.sh): machines in service never below the floor (MIN_NODES, two) nor above the workers there are;
to give machines back, the open workers carrying the fewest scaled pods (then the least work) are marked
omnicompass.io/idle=true:PreferNoSchedule and their scaled pods marked first to go (pod-deletion-cost -1000 x rank, the
emptiest machine first), so each scale-down takes a whole machine's work and the machine autoscaler removes it once
empty; no pod is moved and none waits. To take machines back, the idled machines with the most work are opened first
(the mark and the costs come off). A machine cordoned by someone else is theirs: its marks come off, it is never
uncordoned here. Usage: python3 standard/node_lever.py N
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

KUBECTL = os.environ.get("KUBECTL", "kubectl")
SEL = os.environ.get("WORKER_SEL", "type=kwok")
IDLE = "omnicompass.io/idle"
COST = "controller.kubernetes.io/pod-deletion-cost"


def kget(*args):
    return json.loads(subprocess.check_output([KUBECTL, "get", *args, "-o", "json"], text=True))["items"]


def run(*args):
    subprocess.run([KUBECTL, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def main(argv) -> int:
    want = int(argv[1])
    nodes = kget("nodes", "-l", SEL)
    pods = [p for p in kget("pods", "-A", "--field-selector", "status.phase!=Succeeded,status.phase!=Failed")
            if p["spec"].get("nodeName")]
    hpas = kget("hpa", "-A")
    targets = {(h["metadata"]["namespace"], h["spec"]["scaleTargetRef"]["name"]) for h in hpas
               if h["spec"]["scaleTargetRef"]["kind"] == "Deployment"}

    def idle(n):
        return any(t.get("key") == IDLE for t in n["spec"].get("taints", []) or [])

    def foreign(n):
        return bool(n["spec"].get("unschedulable"))

    def served(p):
        own = (p["metadata"].get("ownerReferences") or [{}])[0]
        return own.get("kind") == "ReplicaSet" and (p["metadata"]["namespace"], own.get("name", "").rsplit("-", 1)[0]) in targets

    on = {}
    for p in pods:
        if p["status"].get("phase") in ("Running", "Pending") and all(
                o.get("kind") != "DaemonSet" for o in p["metadata"].get("ownerReferences") or []):
            on.setdefault(p["spec"]["nodeName"], []).append(p)
    active = [n["metadata"]["name"] for n in nodes if not foreign(n) and not idle(n)]
    parked = [n["metadata"]["name"] for n in nodes if idle(n) and not foreign(n)]
    for n in nodes:
        if foreign(n) and idle(n):
            name = n["metadata"]["name"]
            run("taint", "node", name, f"{IDLE}:PreferNoSchedule-")
            for p in on.get(name, []):
                run("annotate", "-n", p["metadata"]["namespace"], f"pod/{p['metadata']['name']}", f"{COST}-")
            print(f"left {name}: cordoned by someone else; my idle mark removed, never uncordoned by me")
    total = len(active) + len(parked)
    floor = int(os.environ.get("MIN_NODES", "2"))
    ceiling = max(floor, total - int(os.environ.get("NODE_CUSHION", "0")))
    want = max(floor, min(want, ceiling, total))
    n_open = len(active)
    work = {name: len(on.get(name, [])) for name in active + parked}
    sv = {name: sum(1 for p in on.get(name, []) if served(p)) for name in active + parked}
    if want > n_open:
        for name in sorted(parked, key=lambda x: -work[x])[:want - n_open]:
            run("taint", "node", name, f"{IDLE}:PreferNoSchedule-")
            for p in on.get(name, []):
                run("annotate", "-n", p["metadata"]["namespace"], f"pod/{p['metadata']['name']}", f"{COST}-")
            print(f"wake {name}: open to work")
    elif want < n_open:
        for name in sorted(active, key=lambda x: (sv[x], work[x]))[:n_open - want]:
            run("taint", "node", name, f"{IDLE}=true:PreferNoSchedule", "--overwrite")
            parked.append(name)
            print(f"idle {name}: prefer-not; it idles when its work is gone (no pod moved, no pod waits)")
        closed = sorted([x for x in parked if sv[x] > 0], key=lambda x: sv[x])
        rank = len(closed)
        for name in closed:
            for p in on.get(name, []):
                if served(p):
                    run("annotate", "-n", p["metadata"]["namespace"], f"pod/{p['metadata']['name']}", "--overwrite",
                        f"{COST}={-1000 * rank}")
            rank -= 1
    print(f"open workers: {len(active) - max(0, n_open - want) + max(0, min(want - n_open, len(parked)))} (wanted {want})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
