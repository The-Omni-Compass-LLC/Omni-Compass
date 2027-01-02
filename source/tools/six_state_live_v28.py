# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The six states against the live body (the twenty-fourth stamp; a diagnostic, it decides nothing).

The Kubernetes organ's Governor (omnicompass/adapter.py) reads the body's meters each decision, maps them onto the six
states of the core (omnicompass/core.py: E, U, I_U, S, B, B_dot; the map is adapter.assimilate), blends them into its
state and advances the state one step with the core's equations. The organ writes, in every decision record of its audit
(omni_controller/controller.py, "six_states"), the state before, the state after and every meter it read. This reads that
record and answers two questions, each from the record alone:

  replay     the core, run again here on the meters the organ read, gives the states the organ wrote: the six-state
             evolution is what decided, not something beside it (the largest difference in any state, any decision)
  forecast   the state the core's equations carried forward to the next decision, against what the body's meters then
             showed (the map applied to the next decision's meters), beside the same gap for standing still (the state
             before the equations advanced it): whether the equations carry anything of the live body forward

  python3 tools/six_state_live_v28.py AUDIT.jsonl [--out SIX_STATE_LIVE.json]

A small forecast gap beside standing still is evidence that the map and the equations follow this body; it never
certifies either. Too few decisions (fewer than three) give no reading.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omnicompass.adapter import ASSIMILATION, REF_PERIOD_S, STACK_PARAMS, assimilate, observe_vector  # noqa: E402
from omnicompass.core import MACRO_DT, Params, State, macro_step  # noqa: E402

SIX = ("E", "U", "I_U", "S", "B", "B_dot")
FIVE = ("E", "U", "I_U", "S", "B")          # the states the meters show directly (B_dot is B's own rate)


def records(path):
    out = []
    for line in Path(path).read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        d = r.get("decision")
        if isinstance(d, dict) and isinstance(d.get("six_states"), dict):
            out.append(d["six_states"])
    return out


def measured(x_before, obs):
    """The six states the meters alone show (the map with the observation's full weight)."""
    p = Params(**asdict(STACK_PARAMS))
    return assimilate(x_before, observe_vector(obs, 0), p, 1.0)


def step(x_before, obs, t_before, period_s, p):
    """One decision of the Governor's state, as adapter.Governor.step computes it: (assimilated, advanced)."""
    k = period_s / REF_PERIOD_S
    a = ASSIMILATION if k == 1.0 else 1.0 - (1.0 - ASSIMILATION) ** k
    xa = assimilate(x_before, observe_vector(obs, 0), p, a)
    xn, _ = macro_step(xa, p, t_before, target=None, macro_dt=MACRO_DT * k)
    return xa, xn


def check(recs):
    if len(recs) < 3:
        return {"decisions": len(recs), "reading": "too few decisions for a reading (fewer than three)"}
    p = Params(**asdict(STACK_PARAMS))
    replay_gap, core, hold, closer = 0.0, [], [], 0
    per = {k: {"core": [], "hold": []} for k in FIVE}
    prev = None
    for r in recs:
        xb = State(**{k: float(r["before"][k]) for k in SIX})
        xa, xn = step(xb, r["observed"], float(r["t_before"]), float(r.get("period_s", REF_PERIOD_S)), p)
        replay_gap = max(replay_gap, max(abs(getattr(xn, k) - float(r["after"][k])) for k in SIX))
        if prev is not None:
            m = measured(xb, r["observed"])
            gc = [abs(getattr(prev[1], k) - getattr(m, k)) for k in FIVE]
            gh = [abs(getattr(prev[0], k) - getattr(m, k)) for k in FIVE]
            for k, a, b in zip(FIVE, gc, gh):
                per[k]["core"].append(a)
                per[k]["hold"].append(b)
            core.append(sum(gc) / len(FIVE))
            hold.append(sum(gh) / len(FIVE))
            closer += 1 if core[-1] < hold[-1] else 0
        prev = (xa, xn)
    mean = lambda v: sum(v) / len(v) if v else math.nan      # noqa: E731
    return {"decisions": len(recs), "replay_largest_difference": replay_gap,
            "replay_reproduces": replay_gap < 1e-9,
            "forecast_steps": len(core), "forecast_gap_mean": mean(core), "standing_still_gap_mean": mean(hold),
            "forecast_closer_share": closer / len(core) if core else math.nan,
            "per_state": {k: {"forecast": mean(v["core"]), "standing_still": mean(v["hold"])} for k, v in per.items()},
            "reading": "a diagnostic: it decides nothing and certifies neither the map nor the equations"}


def main(argv=None):
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted(argv):
        print(N.NOTICE)
        return 0
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("audit")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    res = check(records(a.audit))
    text = json.dumps(res, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
