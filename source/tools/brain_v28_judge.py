#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""How well the omni-v28 brain judges (class S: a modelled body, not a cluster): of the steps it keeps, how many truly
harm, and of the truly good steps it tries, how many it keeps.

  python3 tools/brain_v28_judge.py [--cases 600] [--seed 11] [--out results/organism_v28/BRAIN_JUDGE.json]

The modelled body is the parity proof's (tools/brain_v28_parity.py): each wire moves machines and response time its own
known way per step, under a load that wanders as a random walk (harder than the plant's day, whose load holds within each
bin), with noise, bursts past the line and missing ticks. The brain runs at its own settings (omni_v28/brain.py PARAMS:
settle 120 s, six batches of six ticks a phase, recheck 1,800 s). A step is "harm" if it truly adds machines or response
time, "good" if it truly removes one and adds neither, "neutral" if it changes neither. This measures the judge; it is
not a benchmark and is never read as one.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import brain_v28_parity as bp  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cases", type=int, default=600)
    ap.add_argument("--ticks", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "BRAIN_JUDGE.json"))
    a = ap.parse_args()
    rng = random.Random(a.seed)
    tally = {f"{k}_{c}": 0 for k in ("keep", "refuse") for c in ("good", "harm", "neutral")}
    other = {}
    for _ in range(a.cases):
        parts, muscles, _params, eff = bp.make_case(rng)
        _lines, py = bp.senses(rng, parts, muscles, {}, eff, a.ticks)
        idx = {m["id"]: k for k, m in enumerate(muscles)}
        for line in py:
            for e in json.loads(line)["events"]:
                if e["kind"] not in ("keep", "refuse"):
                    other[e["kind"]] = other.get(e["kind"], 0) + 1
                    continue
                ef = eff[idx[e["muscle"]]]
                step = e["to"] - e["from"]
                dn, ds = ef["nodes"] * step, ef["speed"] * step
                harm = dn > 0 or ds > 0
                good = (dn < 0 or ds < 0) and not harm
                tally[e["kind"] + "_" + ("harm" if harm else "good" if good else "neutral")] += 1
    kept = tally["keep_good"] + tally["keep_harm"] + tally["keep_neutral"]
    goods = tally["keep_good"] + tally["refuse_good"]
    harms = tally["keep_harm"] + tally["refuse_harm"]
    rec = {"what": "the omni-v28 brain's judgement on a modelled body (class S), at its own settings", "cases": a.cases,
           "ticks_each": a.ticks, "seed": a.seed, "judged": tally, "other_events": dict(sorted(other.items())),
           "harmful_share_of_kept_steps": round(tally["keep_harm"] / kept, 4) if kept else None,
           "harmful_steps_kept_of_harmful_tried": round(tally["keep_harm"] / harms, 4) if harms else None,
           "good_steps_kept_of_good_tried": round(tally["keep_good"] / goods, 4) if goods else None}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
