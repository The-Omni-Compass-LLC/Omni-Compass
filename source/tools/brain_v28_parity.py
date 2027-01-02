#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 brain's two twins decide the same, tick for tick (omni_v28/brain.py and cpp/v28/brain.hpp).

  python3 tools/brain_v28_parity.py --cpp BUILD/omni_brain [--cases 1500] [--seed 28] [--out results/organism_v28/BRAIN_PARITY.json]

Each case is a body the brain governs: 1 to 40 wires over a handful of parts, its own clock (settling, batches, recheck,
alarm; the rule's own numbers are locked in the engine since the eighteenth stamp, and both twins must refuse a run that
sets one otherwise), and 150 to 700 ticks of senses. The senses come from a small modelled body that answers the Python
brain's own writes (each wire moves machines and response time its own way per step: some give back machines for free,
some cost speed, some buy speed with machines), with load that drifts, bursts past the line, pods that wait, ticks that
go missing and parts that come and go; so trials are kept, refused, re-tested, pulled back, ended by the wall and braked.
The whole stream is then fed to both twins from a file; every decision line must be the same, byte for byte.
Writes the counts of every event kind, so the proof shows which paths it went through.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.brain import Brain, dump  # noqa: E402

PARTS = ["web", "cart", "search", "pay", "feed", "auth", "media", "ads"]


def make_case(rng):
    n_parts = rng.randint(1, 6)
    parts = rng.sample(PARTS, n_parts)
    n = rng.randint(1, 40)
    silos = [f"s{k}" for k in range(rng.randint(1, 8))]
    muscles = []
    for k in range(n):
        part = "body" if rng.random() < 0.4 else rng.choice(parts + ["gone"])
        mu = {"id": f"m{k:03d}", "part": part}
        if rng.random() < 0.85:                    # the silo (the software a wire belongs to); absent: the wire is its own
            mu["silo"] = rng.choice(silos)
        mu["max_more"] = rng.choice([0, 1, 2, 3, 5, 10])
        mu["max_less"] = rng.choice([0, 1, 2, 3, 5, 10])
        muscles.append(mu)
    params = {"settle_s": rng.choice([0, 5, 10, 30]), "batch_ticks": rng.choice([1, 2, 3]),
              "batches": rng.choice([2, 3, 4]), "recheck_s": rng.choice([30.0, 60.0, 300.0]),
              "limit": rng.choice([1.0, 2.0, 3.0]), "settle_floor_s": rng.choice([0.0, 5.0, 10.0]),
              "settle_cap_s": rng.choice([10.0, 30.0, 60.0, 600.0]), "alarm_s": rng.choice([0.0, 30.0, 120.0, 900.0])}
    # each wire's effect per step (+ toward more capacity): machines and response time
    eff = [{"nodes": rng.choice([0.0, 0.0, 0.5, 1.0, -0.5]), "speed": rng.choice([0.0, -0.03, -0.01, 0.02, 0.05])}
           for _ in range(n)]
    return parts, muscles, params, eff


def senses(rng, parts, muscles, params, eff, ticks):
    cpu_channel = rng.random() < 0.6
    offered_channel = rng.random() < 0.5   # the nineteenth stamp's offered-work meter, in half the bodies
    """The modelled body answering the Python brain's writes; returns the sense lines and the Python decisions."""
    brain = Brain(muscles, params)
    depth = {m["id"]: 0 for m in muscles}
    idx = {m["id"]: k for k, m in enumerate(muscles)}
    t = rng.choice([-600.0, -120.0, 0.0, 37.5])
    load = rng.uniform(0.3, 1.0)
    noise = rng.choice([0.0, 0.002, 0.02, 0.08])
    burst_p = rng.choice([0.0, 0.002, 0.01, 0.03])
    lines, decisions = [], []
    present = set(parts)
    for _ in range(ticks):
        t += 5.0 if rng.random() > 0.03 else rng.choice([10.0, 2.5, 30.0, 5.0001])
        load = min(2.0, max(0.05, load + rng.gauss(0, 0.01)))
        nodes, speed = 6.0 * load, 1.0
        for mid, d in depth.items():
            e = eff[idx[mid]]
            nodes += e["nodes"] * d
            speed *= (1.0 + e["speed"] * d)
        nodes = max(1.0, round(nodes))
        base = 150.0 / max(0.05, 1.0 - min(0.9, 0.4 * load)) * speed
        p95 = base * (1.0 + rng.gauss(0, noise))
        fail = 0.0
        pending = 0
        if rng.random() < burst_p:
            p95 = rng.uniform(480.0, 900.0)
            fail = rng.choice([0.0, 0.02])
            pending = rng.choice([0, 0, 3])
        if rng.random() < 0.3:                          # pods waiting outside a burst: a share of the pods there
            pending = rng.choice([1, 2, 5, 40, 400, 4000])
        pods = 0 if rng.random() < 0.1 else int(nodes) * rng.choice([20, 40, 80])
        work = 0.0 if rng.random() < 0.01 else 10000.0 * load * (1.0 + rng.gauss(0, noise))
        if rng.random() < 0.02:
            present ^= {rng.choice(parts)}
        ps = {}
        for name in sorted(present):
            pp = 0.0 if rng.random() < 0.02 else p95 * rng.uniform(0.7, 1.2)
            ps[name] = {"p95": round(pp, 3), "fail": fail}
        s = {"t": round(t, 4), "p95": round(p95, 3), "fail": fail, "nodes": int(nodes),
             "power_w": round(nodes * 100.0 + 200.0 * load * nodes, 2), "pending": pending, "pods": pods,
             "work": round(work, 3), "parts": ps}
        if offered_channel and rng.random() < 0.97:   # the load given, apart from the work done; now and then missing
            s["offered_work"] = round(10000.0 * load * (1.0 + rng.gauss(0, noise / 2.0)), 3)
        if cpu_channel and rng.random() < 0.97:        # the seventeenth stamp's resource channel, now and then missing
            s["resource_costs"] = {"cpu_seconds": round(max(0.0, 0.8 * nodes * load + rng.gauss(0, 0.05)), 4)}
        line = json.dumps(s, separators=(",", ":"))
        lines.append(line)
        out = brain.tick(json.loads(line))
        decisions.append(dump(out))
        for mid, d in out["writes"]:
            depth[mid] = d
    return lines, decisions


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cpp", required=True)
    ap.add_argument("--cases", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=28)
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "BRAIN_PARITY.json"))
    a = ap.parse_args()
    rng = random.Random(a.seed)
    kinds, sides = Counter(), Counter()
    same = ticks = writes = 0
    first_diff = None
    with tempfile.TemporaryDirectory(prefix="brainpar") as tmp:
        tmp = Path(tmp)
        for c in range(a.cases):
            parts, muscles, params, eff = make_case(rng)
            lines, py = senses(rng, parts, muscles, params, eff, rng.randint(150, 700))
            (tmp / "cfg.json").write_text(json.dumps({"params": params, "muscles": muscles}))
            (tmp / "s.jsonl").write_text("\n".join(lines) + "\n")
            # the Python twin's own command line, on the same file, as well as the in-process run above
            pcli = subprocess.run([sys.executable, "-m", "omni_v28.brain", "--config", str(tmp / "cfg.json")],
                                  stdin=open(tmp / "s.jsonl"), capture_output=True, text=True, cwd=ROOT,
                                  check=True).stdout.splitlines() if c < 50 else py
            cpp = subprocess.run([a.cpp, "--config", str(tmp / "cfg.json")], stdin=open(tmp / "s.jsonl"),
                                 capture_output=True, text=True, check=True).stdout.splitlines()
            ok = cpp == py and pcli == py
            same += ok
            ticks += len(py)
            if not ok and first_diff is None:
                k = next((k for k, (x, y) in enumerate(zip(py, cpp)) if x != y), min(len(py), len(cpp)))
                first_diff = {"case": c, "tick": k, "python": py[k] if k < len(py) else None,
                              "cpp": cpp[k] if k < len(cpp) else None}
            for line in py:
                d = json.loads(line)
                writes += len(d["writes"])
                for e in d["events"]:
                    kinds[e["kind"]] += 1
                    if e["kind"] == "trial":
                        sides[e["side"]] += 1
    # the eighteenth stamp's lock: a run that sets a rule number otherwise is refused by both twins, before any decision
    refused = {}
    with tempfile.TemporaryDirectory(prefix="brainlock") as tmp:
        tmp = Path(tmp)
        for k, v in (("center", 0.3), ("cushion", 0.1), ("release", 0.0), ("fail_line", 0.05), ("tol", 0.02),
                     ("allow", 1.0), ("part_cushion", 0.2)):
            (tmp / "cfg.json").write_text(json.dumps({"params": {k: v}, "muscles": [{"id": "m", "part": "body"}]}))
            (tmp / "s.jsonl").write_text('{"t":0,"p95":1,"fail":0,"nodes":1,"work":1}\n')
            py_r = subprocess.run([sys.executable, "-m", "omni_v28.brain", "--config", str(tmp / "cfg.json")],
                                  stdin=open(tmp / "s.jsonl"), capture_output=True, text=True, cwd=ROOT)
            cpp_r = subprocess.run([a.cpp, "--config", str(tmp / "cfg.json")], stdin=open(tmp / "s.jsonl"),
                                   capture_output=True, text=True)
            refused[k] = py_r.returncode == 2 and cpp_r.returncode == 2 and not py_r.stdout and not cpp_r.stdout
    rec = {"what": "the omni-v28 brain, Python (omni_v28/brain.py) against C++ (cpp/v28/brain.hpp): every decision line",
           "cases": a.cases, "identical_cases": same, "ticks": ticks, "writes": writes,
           "events": dict(sorted(kinds.items())), "trials_by_side": dict(sorted(sides.items())),
           "python_command_line_checked_on_cases": min(50, a.cases), "seed": a.seed, "first_difference": first_diff,
           "locked_numbers_refused_by_both": refused}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))
    return 0 if same == a.cases and all(refused.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
