# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Commissioning's two twins decide the same (omni_v28/commission.py and cpp/v28/commission.hpp; the twenty-fifth stamp).

Seeded cases, each a handful of levers (numbers, fractions, switches, time values, memory settings with and without an
envelope, floors, trial values the plug names, kinds that may and may not be touched) on a modelled body (class S) both
twins model the same way: work and cost from each lever's value and each pair's, a noise sequence, readings missing or
at zero, writes the system refuses and writes it takes though it reports them refused (each from a given write on),
another writer changing a lever after a given write, the master switch turning OFF at a given read, a deadline on the
windows measured. Both twins screen
every case; every answer must be equal to the last bit: the screen's rows and intervals, the sham, the pairs and their
verdicts, the untried, the error raised (someone else's lever, the switch OFF), every write that reached the system in
order, and the levers' values at the end.

  python3 tools/commission_v28_parity.py [--cases 2000] [--seed 25] [--cpp BUILD/omni_commission] [--out FILE.json]
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28 import commission as C  # noqa: E402

NEUMAIER = sys.version_info >= (3, 12)      # Python's sum() of floats is compensated from 3.12 on; the C++ twin is told

VALUES = ["0", "1", "2", "3", "4", "7", "8", "12", "16", "64", "100", "-3", "0.5", "1.5", "0.001", "2.25", "1e-5",
          "3.3333", "yes", "no", "30s", "500ms", "1.5m", "1h", "0s", "1s", "abc", "", "nan", "inf", " 7 ", "1_000",
          "1e20", "-1e20", "12345678901234567", "0.1", "YES", "2.5e16"]
KINDS = ["threads", "batching", "pacing", "layout", "memory", "protection", "capacity", "size"]
BOUNDS = [None, None, "16", "30s", "2m", "0.25", "4", "1000", "1e3", "x"]


def make_case(rng):
    n = rng.randint(1, 5)
    levers = []
    wide = rng.random() < 0.5            # half the cases: levers the mechanism may touch, effects and pairs that show
    for i in range(n):
        kind = rng.choice(C.SCREEN_KINDS[:4] if wide else KINDS)
        value = rng.choice(["1024", "3000", "0", "1.5", "8", "yes"]) if kind == "memory" and rng.random() < 0.7 \
            else rng.choice(["2", "4", "16", "0.5", "30s", "yes"] if wide else VALUES)
        x = {"lever": f"l{i}{rng.choice('abc')}", "value": value, "kind": kind, "live": wide or rng.random() < 0.9}
        if kind == "memory":
            x["envelope"] = rng.choice([None, "4096", "2.5", "2048", "1000"])
        else:
            if rng.random() < 0.3:
                x["envelope"] = rng.choice(BOUNDS)
            if rng.random() < 0.2:
                x["floor"] = rng.choice(BOUNDS)
        if rng.random() < 0.15:
            x["notches"] = rng.sample(["3", "5", "yes", "60s", "0.75", "9"], rng.randint(0, 2))
        levers.append(x)
    names = [x["lever"] for x in levers]
    effects = []
    for x in levers:
        for v in C.notches(x["value"], x["kind"], x.get("envelope")) + (x.get("notches") or []):
            if rng.random() < (0.9 if wide else 0.6):
                effects.append([x["lever"], v, rng.choice([0.0, rng.gauss(0, 0.2)]), rng.choice([0.0, rng.gauss(0, 0.2)])])
    inter = []
    for _ in range(rng.randint(0, 4 if wide else 2)):
        if len(effects) >= 2:
            a, b = rng.sample(effects, 2)
            if a[0] != b[0]:
                inter.append([a[0], a[1], b[0], b[1], rng.gauss(0, 0.4), rng.gauss(0, 0.4)])
    noise_sd = rng.choice([0.002, 0.01] if wide else [0.0, 0.002, 0.01, 0.05])
    noise = [[rng.gauss(0, noise_sd), rng.gauss(0, noise_sd)] for _ in range(rng.randint(1, 40))]
    horizon = 400
    body = {"base": [rng.uniform(-1, 3), rng.uniform(-3, 1)], "effects": effects, "inter": inter, "noise": noise,
            "missing": sorted(rng.sample(range(horizon), rng.choice([0, 0, 0, 1, 3]))),
            "zero": sorted(rng.sample(range(horizon), rng.choice([0, 0, 0, 0, 1]))),
            # a write refused, or taken though reported refused, from a given write on (0: always; later: the pairs)
            "refuse": [e[:2] + [rng.choice([0, 0, rng.randint(10, 120)])] for e in effects if rng.random() < 0.08],
            "lie": [e[:2] + [rng.choice([0, 0, rng.randint(10, 120)])] for e in effects if rng.random() < 0.08],
            "foreign": [[rng.randint(1, 60), rng.choice(names), rng.choice(VALUES)] for _ in range(rng.choice([0, 0, 0, 1]))]}
    return {"levers": levers, "reps": rng.randint(2, 4), "pairs_k": rng.randint(2, 3) if wide else rng.randint(0, 3),
            "only": None if wide else rng.choice([None, None, None, "a", "^l[01]", "b|c"]),
            "kinds": list(C.SCREEN_KINDS) if wide else
            rng.choice([list(C.SCREEN_KINDS), list(C.SCREEN_KINDS), ["capacity", "pacing", "size"]]),
            "atomic": wide or rng.random() < 0.9, "exclusive": rng.random() < 0.5,
            "deadline": rng.choice([None, None, rng.uniform(3, 150), rng.uniform(60, 400)]),
            "stop_at": rng.choice([None, None, None, rng.randint(1, 30)]), "neumaier": NEUMAIER, "body": body}


def py_case(cs):
    """The Python twin on one case, with the body modelled exactly as omni_commission --case-test models it."""
    b = cs["body"]
    names = [x["lever"] for x in cs["levers"]]
    state = {x["lever"]: x["value"] for x in cs["levers"]}
    n = {"measures": 0, "writes": 0, "stops": 0}
    log = []
    missing, zero = set(b["missing"]), set(b["zero"])
    def hit(rows, lever, value, k):
        return any(r[0] == lever and r[1] == value and k >= r[2] for r in rows)

    def measure():
        j = n["measures"]
        n["measures"] += 1
        if j in missing:
            return None
        lw, lc = float(b["base"][0]), float(b["base"][1])
        for name in names:
            for e in b["effects"]:
                if e[0] == name and e[1] == state[name]:
                    lw += e[2]
                    lc += e[3]
        for i in b["inter"]:
            if state[i[0]] == i[1] and state[i[2]] == i[3]:
                lw += i[4]
                lc += i[5]
        nz = b["noise"][j % len(b["noise"])]
        lw += nz[0]
        lc += nz[1]
        r = {"work": math.exp(lw), "cost": math.exp(lc)}
        if j in zero:
            r["work"] = 0.0
        return r

    def read(lever):
        return state[lever]

    def write(lever, value, expect=None):
        n["writes"] += 1
        k = n["writes"]
        if expect is not None and state[lever] != expect:
            ret = False
        elif hit(b["refuse"], lever, value, k):
            ret = False
        elif hit(b["lie"], lever, value, k):
            state[lever] = value
            ret = False
        else:
            state[lever] = value
            ret = True
        log.append([lever, value, expect, ret])
        for wk, fl, fv in b["foreign"]:
            if wk == k:
                state[fl] = fv
        return ret

    def stop():
        n["stops"] += 1
        return n["stops"] >= cs["stop_at"]

    out = {"result": None, "error": None, "arg": None}
    try:
        out["result"] = C.screen(cs["levers"], read, write, measure, cs["reps"], cs["pairs_k"], only=cs["only"],
                                 kinds=tuple(cs["kinds"]), stop=stop if cs["stop_at"] is not None else None,
                                 atomic=cs["atomic"], exclusive=cs["exclusive"], deadline=cs["deadline"],
                                 clock=lambda: float(n["measures"]))
    except C.HandBack as e:
        out.update(error="HandBack", arg=str(e))
    except C.Foreign as e:
        out.update(error="Foreign", arg=str(e))
    except C.Stopped as e:
        out.update(error="Stopped", arg=str(e))
    out.update(state=[[k, state[k]] for k in names], log=log, measures=n["measures"], stops=n["stops"])
    return json.loads(json.dumps(out))


def build(out_dir=None):
    exe = shutil.which("g++")
    if not exe:
        return None
    out = Path(out_dir or tempfile.mkdtemp()) / "omni_commission"
    src = ROOT / "cpp"
    flags = [exe, "-std=c++20", "-O1", "-ffp-contract=off", f"-I{src / 'include'}"]
    # the twin itself with every warning an error; the engine's Student's t (and the rounding it uses) as they stand
    steps = [flags + ["-Wall", "-Wextra", "-Werror", "-c", str(src / "v28/commission_main.cpp"), "-o", f"{out}.o"],
             flags + [f"{out}.o", str(src / "src/student_t.cpp"), str(src / "src/verdict.cpp"), "-o", str(out)]]
    for step in steps:
        r = subprocess.run(step, capture_output=True, text=True, timeout=900)
        if r.returncode != 0:
            sys.stderr.write(r.stderr[-4000:])
            return None
    return out


def cpp_cases(binary, cases):
    text = "".join(json.dumps(c) + "\n" for c in cases)
    r = subprocess.run([str(binary), "--case-test"], input=text, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    return [json.loads(x) for x in r.stdout.splitlines() if x.strip()]


def compare(cases, binary):
    """(equal, first difference or None, tallies of what the cases reached)."""
    got = cpp_cases(binary, cases)
    tally = {"cases": len(cases), "screened rows": 0, "pairs tested": 0, "moved": 0, "help each other": 0,
             "Foreign": 0, "HandBack": 0, "Stopped": 0, "abstained": 0, "untried": 0, "writes": 0, "refused rows": 0,
             "handed back at the end": 0}
    if len(got) != len(cases):
        return False, {"case": len(got), "why": "the C++ twin answered fewer cases"}, tally
    for i, (cs, cc) in enumerate(zip(cases, got)):
        py = py_case(cs)
        if py != cc:
            return False, {"case": i, "python": py, "cpp": cc}, tally
        r = py["result"] or {}
        tally["screened rows"] += len(r.get("screened", []))
        tally["refused rows"] += sum(1 for x in r.get("screened", []) if x.get("refused"))
        tally["pairs tested"] += len(r.get("pairs", []))
        tally["moved"] += len(r.get("moved", []))
        tally["help each other"] += len(r.get("together", []))
        tally["untried"] += len(r.get("untried", []))
        tally["abstained"] += 1 if "refused" in r and isinstance(r["refused"], str) else 0
        tally["writes"] += len(py["log"])
        if py["error"]:
            tally[py["error"]] += 1
        elif all(v == x["value"] for (k, v), x in zip(py["state"], cs["levers"])):
            tally["handed back at the end"] += 1
    return True, None, tally


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=25)
    ap.add_argument("--cpp", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    binary = Path(a.cpp) if a.cpp else build()
    if binary is None:
        print("no C++ compiler or the twin did not build", file=sys.stderr)
        return 2
    rng = random.Random(a.seed)
    cases = [make_case(rng) for _ in range(a.cases)]
    ok, diff, tally = compare(cases, binary)
    rec = {"what": "commissioning, Python (omni_v28/commission.py) against C++ (cpp/v28/commission.hpp): every answer",
           "seed": a.seed, "equal": ok, "neumaier_sum": NEUMAIER, **tally}
    if diff:
        rec["first_difference"] = diff
    text = json.dumps(rec, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n")
    print(text if not ok else json.dumps({k: v for k, v in rec.items() if k != "first_difference"}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
