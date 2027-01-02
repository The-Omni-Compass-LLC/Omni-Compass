# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The nineteenth stamp (omni-v28, 2 January 2027), from the outside audit's branch audit/v28-realization-correction:

  1. the load check reads the work offered where the feed measures it, so a step that gets more work done is judged
     rather than set aside as a load that moved;
  2. a cost per unit of work is the batch's total over the batch's total work, not the mean of each tick's ratio.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.brain import Brain, batch_mean, per_work  # noqa: E402

ONE = [{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}]


def phase(work, offered=None, n=3):
    rows = []
    for _ in range(n):
        b = {"~work": work, "machines": 10.0 / work}
        if offered is not None:
            b["~offered"] = offered
        rows.append(b)
    return rows


class OfferedWork(unittest.TestCase):
    def test_more_work_done_at_the_same_load_is_judged(self):
        b = Brain(ONE, {})
        # the step finishes 8% more of the same offered load: the work done alone reads a moved load
        tr = {"A1": phase(1000.0, 1100.0), "B": phase(1080.0, 1100.0), "A2": phase(1000.0, 1100.0)}
        self.assertTrue(b.balanced(tr))
        tr_done_only = {k: [{kk: vv for kk, vv in r.items() if kk != "~offered"} for r in v] for k, v in tr.items()}
        self.assertFalse(b.balanced(tr_done_only))          # the eighteenth stamp's reading: set aside

    def test_a_load_that_moved_is_still_set_aside(self):
        b = Brain(ONE, {})
        tr = {"A1": phase(1000.0, 1000.0), "B": phase(1200.0, 1200.0), "A2": phase(1000.0, 1000.0)}
        self.assertFalse(b.balanced(tr))

    def test_offered_missing_from_one_batch_falls_back_to_work_done(self):
        b = Brain(ONE, {})
        tr = {"A1": phase(1000.0, 1100.0), "B": phase(1080.0, 1100.0), "A2": phase(1000.0, 1100.0)}
        del tr["B"][1]["~offered"]
        self.assertFalse(b.balanced(tr))


class TotalOverTotal(unittest.TestCase):
    def test_a_batch_cost_is_its_total_over_its_work(self):
        ticks = [{"~work": 100.0, "machines": 10.0 / 100.0, "speed": 120.0},
                 {"~work": 300.0, "machines": 10.0 / 300.0, "speed": 180.0}]
        m = batch_mean(ticks)
        self.assertAlmostEqual(m["machines"], 20.0 / 400.0, places=15)   # 0.05, not the mean of ratios 0.0667
        self.assertAlmostEqual(m["speed"], 150.0, places=12)              # other costs: their mean
        self.assertAlmostEqual(m["~work"], 200.0, places=12)
        self.assertTrue(per_work("resource_cpu_seconds") and per_work("energy") and not per_work("speed"))


if __name__ == "__main__":
    unittest.main()
