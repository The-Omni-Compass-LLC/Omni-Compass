#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Prove the C++ wire planner (cpp/v28/wire.cpp) plans exactly what omni_v28/wires.py plans.

  python3 tools/wire_v28_parity.py [--binary PATH]

For every one of the 251 added muscles' wires, with present values of every kind a wire meets (integers, numbers with up to
four decimals, plain and unit strings such as "16" and "64Gi", a named choice, "not set"), at 1, 10 and 100 copies, both
directions and four step sizes, it compares the move, the merge and JSON patches that would write it, and the two
hand-backs, byte for byte. Writes results/organism_v28/WIRE_PARITY.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.wires import NOT_SET, patch_for, plan_handback, plan_move  # noqa: E402

VALUES = [50, 30, 0, 15, 300, 1000, 0.5, 0.15, 1.2, 0.9, "16", "500", "64Gi", "8Gi", "2.5", "10m", "LeastAllocated",
          "binpack", NOT_SET, -3, 7, 1.0, "10%", "0s", "720h", "2.5%"]


def python_line(w, value, copies, direction, step):
    move = plan_move(w, value, copies, direction, step)
    if "value" in move:
        pm = list(patch_for("/spec/a/b", False, value, move["value"]))
        pj = list(patch_for("/spec/l/0/v", True, value, move["value"], ("/spec/l/0/name", "cpu")))
    else:
        pm = pj = None
    hm = list(plan_handback({"original": value, "in_list": False, "pointer": "/spec/a/b",
                             "absent_from": "/spec/a" if value == NOT_SET else None}))
    hj = list(plan_handback({"original": value, "in_list": True, "pointer": "/spec/l/0/v",
                             "guard": ["/spec/l/0/name", "cpu"]}))
    return json.dumps([move, pm, pj, hm, hj], separators=(",", ":"), ensure_ascii=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--binary")
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "WIRE_PARITY.json"))
    a = ap.parse_args()
    binary = a.binary
    if not binary:
        binary = str(Path(tempfile.mkdtemp()) / "omni_wire_plan")
        subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", str(ROOT / "cpp/v28/wire.cpp"),
                        "-o", binary], check=True)
    wires = list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))
    rng = random.Random(2812)
    cases = []
    for w in wires:
        for value in VALUES:
            for copies in (1, 10, 100):
                for direction in ("more", "less"):
                    for step in (0.05, 0.1, 0.25, 1.0):
                        cases.append((w, value, copies, direction, step))
    for _ in range(3000):                               # random present values inside and outside the ranges
        w = rng.choice(wires)
        v = rng.choice([rng.randint(-50, 2000), round(rng.uniform(0, 50), rng.randint(0, 4)),
                        f"{rng.randint(1, 500)}{rng.choice(['', 'Gi', 'Mi', 'm'])}", NOT_SET])
        cases.append((w, v, rng.choice([1, 10, 100]), rng.choice(["more", "less"]), rng.choice([0.05, 0.1, 0.33, 1.0])))
    lines = "".join(f"{w['muscle_id']}\t{json.dumps(v)}\t{c}\t{d}\t{s!r}\n" for w, v, c, d, s in cases)
    r = subprocess.run([binary, "--wires", str(ROOT / "v28" / "wires_v28.csv")], input=lines, capture_output=True,
                       text=True, check=True)
    got = r.stdout.splitlines()
    want = [python_line(*c) for c in cases]
    diff = [i for i, (x, y) in enumerate(zip(want, got)) if x != y] + list(range(len(got), len(want)))
    moves = sum(1 for x in want if x.startswith('[{"value"'))
    doc = {"what": "the C++ wire planner against the Python, byte for byte", "cases": len(cases),
           "identical": len(cases) - len(diff), "moves_planned": moves, "refused": len(cases) - moves,
           "first_differences": [{"case": [cases[i][0]["muscle_id"], cases[i][1], cases[i][2], cases[i][3], cases[i][4]],
                                  "python": want[i], "cpp": got[i] if i < len(got) else None} for i in diff[:5]],
           "sha256_of_python_lines": hashlib.sha256("\n".join(want).encode()).hexdigest()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wire parity: {doc['identical']} of {doc['cases']} cases identical ({moves} moves, {doc['refused']} refused)")
    if diff:
        for d in doc["first_differences"][:3]:
            print(json.dumps(d)[:600])
    sys.exit(1 if diff else 0)


if __name__ == "__main__":
    main()
