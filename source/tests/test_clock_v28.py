# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Each wire's own clock (omni-v28, twelfth stamp): a wire whose reaction is over before its samples start waits half
as long on its next trial, down to the floor; a wire still reacting while its samples are read waits twice as long, up to
the cap; a trial of several wires waits as long as its slowest."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain  # noqa: E402

CLOCK = {"settle_s": 120.0, "settle_floor_s": 10.0, "settle_cap_s": 600.0, "batch_ticks": 1, "batches": 4,
         "recheck_s": 0.0}


def one(silo="A", mid="m1"):
    return {"id": mid, "part": "body", "silo": silo, "max_more": 3, "max_less": 0}


def drive(b, ticks, lag_s=0.0):
    """The modelled body: its machines follow what is written, at once (lag 0) or as a first-order lag of lag_s."""
    ids = [m["id"] for m in b.ms]
    cur, x, t, seen = [0] * len(ids), 10.0, 0.0, []
    for _ in range(ticks):
        target = 10.0 + 5.0 * sum(d for d in cur if d > 0)
        x = target if lag_s <= 0.0 else x + (target - x) * (5.0 / lag_s)
        out = b.tick({"t": t, "p95": 400.0, "fail": 0.0, "pending": 0, "pods": 100, "work": 100.0, "nodes": x,
                      "power_w": 1000.0})
        for mid, d in out["writes"]:
            cur[ids.index(mid)] = d
        seen += out["events"]
        t += 5.0
    return seen


class OwnClock(unittest.TestCase):
    def test_a_fast_wire_waits_less_each_trial_down_to_the_floor(self):
        b = Brain([one()], CLOCK)
        seen = drive(b, 400)
        waits = [e["settle"] for e in seen if e["kind"] == "trial"]
        self.assertEqual(waits[:5], [120.0, 60.0, 30.0, 15.0, 10.0])
        self.assertTrue(all(w == 10.0 for w in waits[4:]))
        # the step cost machines every time: refused, nothing kept, the clock never changed what was judged
        self.assertEqual(b.depth, [0])

    def test_a_slow_wire_waits_longer_up_to_the_cap(self):
        b = Brain([one()], CLOCK)
        seen = drive(b, 2000, lag_s=200.0)
        waits = [e["settle"] for e in seen if e["kind"] == "trial"]
        self.assertEqual(waits[:2], [120.0, 240.0])
        self.assertTrue(max(waits) <= 600.0)
        self.assertGreater(max(waits), 240.0)

    def test_a_trial_of_several_wires_waits_for_its_slowest(self):
        # two wires that cannot move give the guard's limit room for both (the twenty-second stamp: at most half the
        # wires away from native at once)
        still = [dict(one("R", f"still{k}"), max_more=0, max_less=0) for k in range(2)]
        b = Brain([one("A", "m1"), one("B", "m2")] + still, CLOCK)
        b.settle = [30.0, 200.0, 30.0, 30.0]
        out = b.tick({"t": 0.0, "p95": 400.0, "fail": 0.0, "pending": 0, "pods": 100, "work": 100.0, "nodes": 10.0,
                      "power_w": 1000.0})
        trial = [e for e in out["events"] if e["kind"] == "trial"][0]
        self.assertEqual(trial["muscles"], ["m1", "m2"])
        self.assertEqual(trial["settle"], 200.0)


if __name__ == "__main__":
    unittest.main()
