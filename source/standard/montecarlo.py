# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The benchmark engine's Monte Carlo: a day of load drawn by the founder's jump generator, the same day in both arms.

The standard organism's load is one multiplier a public recording a bin (standard/traces.py: 4 recordings x 24 bins), read
in two places, the plant's own arithmetic (standard/plant.py) and KWOK's CPU-usage formula (standard/usage.py). A Monte
Carlo run k replaces that table with a day drawn from run k's own stream, and both places read the drawn table, so native
and Omni-Compass on top meet the very same day, and run k is the same day on any machine, any time.

The stream is the engine's own (tools/engine_runs.py, the live engine's page draws the same): seed_k = base + k x 0x9E3779B9
(mod 2^32), the jump generator; the draws come from a mulberry32 stream on that seed, in one fixed order:

  for each recording, in the plant's order (wikipedia2026, azurellm2024, azurepods2026, azurelmm2024):
      scale     uniform(0.85, 1.15)                          the day busier or quieter than the recorded one
      shift     one of (-1, 0, 0, +1) bins                    the day's shape a bin early or late
      then for each bin b = 0..23:
          noise     exp(gauss(0, 0.08))                      the bin's own wobble (log-normal, median 1)
          a burst starts with probability 0.05               a jump in demand: height uniform(1.3, 2.0), lasting 1, 2 or 3
                                                             bins (choice), the highest one where two overlap
          m'(b) = recorded m(b - shift, clamped to the day) x scale x noise x burst, rounded to 4 decimals (the
                  usage formula's own precision) and held within [0.0625, 2.0]

The recorded day's multipliers run 0.125 to 1.0 (levels 1..8 of 8); a drawn day may go to 2.0, twice the recorded peak,
where a burst lands on a peak: overload the managers must meet. The draw, its seed and every burst are written into the
day's file; the file's digest is recorded with the run (RUN.json, "montecarlo"). Class S, as the recorded day is.

The product engine carries none of this: on a company's own cluster the governor reads the company's own gauges
(tools/feed_prom_v28.py); the Monte Carlo is the benchmark's load, never the engine's.

  python3 standard/montecarlo.py day --traces TRACES.json --base B --run K --out DAY.json
  python3 standard/montecarlo.py set --traces TRACES.json --base B --runs N --out DIR    N days and SET.json (their digests)
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from tools.engine_runs import Draw, jump  # noqa: E402  the live engine's own jump generator and stream

TRACE_NAMES = ["wikipedia2026", "azurellm2024", "azurepods2026", "azurelmm2024"]   # standard/plant.py's order
BINS = 24
MODEL = {"scale": [0.85, 1.15], "shift": [-1, 0, 0, 1], "noise_sigma": 0.08, "burst_p": 0.05,
         "burst_height": [1.3, 2.0], "burst_bins": [1, 2, 3], "floor": 0.0625, "ceiling": 2.0, "decimals": 4}


def digest(traces: dict) -> str:
    """SHA-256 of the day's multiplier table, in the plant's order, at the usage formula's precision."""
    rows = [traces[n]["multiplier"] for n in TRACE_NAMES if n in traces]
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def draw_day(doc: dict, base: int, k: int) -> dict:
    """The recorded day's file (TRACES.json) with run k's drawn day in place of every recording's multipliers."""
    seed = jump(base, k)
    d = Draw(seed)
    out = copy.deepcopy(doc)
    record = {"base": base, "run": k, "seed": seed, "model": MODEL, "scale": {}, "shift": {}, "bursts": []}
    for name in TRACE_NAMES:
        if name not in out["traces"]:
            continue
        tr = out["traces"][name]
        m = list(tr["multiplier"])
        scale = d.uniform(*MODEL["scale"])
        shift = d.choice(MODEL["shift"])
        record["scale"][name], record["shift"][name] = round(scale, 6), shift
        burst = [1.0] * BINS
        drawn = []
        for b in range(BINS):
            noise = math.exp(d.gauss(0.0, MODEL["noise_sigma"]))
            if d.r() < MODEL["burst_p"]:
                h, n = d.uniform(*MODEL["burst_height"]), d.choice(MODEL["burst_bins"])
                record["bursts"].append({"recording": name, "bin": b, "bins": n, "height": round(h, 6)})
                for j in range(b, min(BINS, b + n)):
                    burst[j] = max(burst[j], h)
            src = min(BINS - 1, max(0, b - shift))
            drawn.append((m[src], noise))
        tr["recorded_multiplier"] = m
        tr["multiplier"] = [min(MODEL["ceiling"], max(MODEL["floor"], round(mv * scale * nz * burst[b], MODEL["decimals"])))
                            for b, (mv, nz) in enumerate(drawn)]
    out["montecarlo"] = record
    out["rule"] = (doc.get("rule", "") + "; this day drawn by the jump generator (standard/montecarlo.py): run "
                   f"{k} of base {base}, seed {seed}")
    record["digest"] = digest(out["traces"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("day"); a1.add_argument("--traces", required=True); a1.add_argument("--base", type=int, required=True)
    a1.add_argument("--run", type=int, required=True); a1.add_argument("--out", required=True)
    a2 = sub.add_parser("set"); a2.add_argument("--traces", required=True); a2.add_argument("--base", type=int, required=True)
    a2.add_argument("--runs", type=int, required=True); a2.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    doc = json.loads(Path(a.traces).read_text())
    if a.cmd == "day":
        day = draw_day(doc, a.base, a.run)
        Path(a.out).write_text(json.dumps(day, indent=1) + "\n")
        r = day["montecarlo"]
        print(f"day {r['run']} of base {r['base']}: seed {r['seed']}, {len(r['bursts'])} bursts, digest {r['digest'][:16]}")
        return 0
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    days = []
    for k in range(a.runs):
        day = draw_day(doc, a.base, k)
        (out / f"DAY_{a.base}_{k:04d}.json").write_text(json.dumps(day, indent=1) + "\n")
        r = day["montecarlo"]
        peak = max(max(t["multiplier"]) for t in day["traces"].values() if "multiplier" in t)
        days.append({"run": k, "seed": r["seed"], "bursts": len(r["bursts"]), "peak": peak, "digest": r["digest"]})
    (out / "SET.json").write_text(json.dumps({"base": a.base, "runs": a.runs, "model": MODEL, "days": days}, indent=1) + "\n")
    print(f"{a.runs} days of base {a.base} written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
