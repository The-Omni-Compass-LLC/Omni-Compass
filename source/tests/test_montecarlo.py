# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The benchmark's Monte Carlo (standard/montecarlo.py): a day drawn by the live engine's own jump generator, the same day
for both arms, held within its bounds, its draw recorded."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "standard"))

import montecarlo as MC  # noqa: E402
from tools.engine_runs import jump  # noqa: E402


def recorded():
    """A recorded day of the four recordings' shape: levels 1..8 of 8, 24 bins."""
    rows = {"wikipedia2026": [1, 1, 2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 5, 6, 7, 8, 8, 7, 6, 4, 3, 2, 1],
            "azurellm2024": [2] * 12 + [4] * 12,
            "azurepods2026": [8, 7, 6, 5, 4, 3, 2, 1] * 3,
            "azurelmm2024": [2, 3, 3, 3, 3, 4, 4, 3, 2, 2, 2, 2, 2, 3, 2, 3, 4, 4, 3, 4, 5, 6, 5, 4]}
    return {"rule": "levels 1..8; multiplier = step/8", "bins": 24,
            "traces": {n: {"layer": n, "multiplier": [v / 8 for v in r]} for n, r in rows.items()}}


class MonteCarlo(unittest.TestCase):
    def test_a_run_is_the_same_day_every_time(self):
        a, b = MC.draw_day(recorded(), 20261225, 7), MC.draw_day(recorded(), 20261225, 7)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))

    def test_the_seed_is_the_live_engines_jump_generator(self):
        for k in (0, 1, 2, 499):
            self.assertEqual(MC.draw_day(recorded(), 20261020, k)["montecarlo"]["seed"], jump(20261020, k))

    def test_runs_differ(self):
        digests = {MC.draw_day(recorded(), 20261225, k)["montecarlo"]["digest"] for k in range(20)}
        self.assertEqual(len(digests), 20)

    def test_every_multiplier_within_its_bounds_and_precision(self):
        for k in range(200):
            day = MC.draw_day(recorded(), 20261225, k)
            for t in day["traces"].values():
                self.assertEqual(len(t["multiplier"]), 24)
                for v in t["multiplier"]:
                    self.assertGreaterEqual(v, MC.MODEL["floor"])
                    self.assertLessEqual(v, MC.MODEL["ceiling"])
                    self.assertEqual(v, round(v, 4))

    def test_the_recorded_day_is_kept_and_the_draw_recorded(self):
        doc = recorded()
        day = MC.draw_day(doc, 20261225, 3)
        for n, t in day["traces"].items():
            self.assertEqual(t["recorded_multiplier"], doc["traces"][n]["multiplier"])
        r = day["montecarlo"]
        self.assertEqual((r["base"], r["run"]), (20261225, 3))
        self.assertEqual(set(r["scale"]), set(MC.TRACE_NAMES))
        self.assertEqual(r["digest"], MC.digest(day["traces"]))
        self.assertEqual(doc, recorded(), "the recorded day itself is never changed")

    def test_bursts_happen_and_reach_past_the_recorded_peak(self):
        peaks = [max(max(t["multiplier"]) for t in MC.draw_day(recorded(), 20261225, k)["traces"].values()) for k in range(200)]
        self.assertGreater(max(peaks), 1.0, "some drawn days carry a burst past the recorded peak")
        bursts = sum(len(MC.draw_day(recorded(), 20261225, k)["montecarlo"]["bursts"]) for k in range(200))
        self.assertGreater(bursts, 0)

    def test_the_usage_formula_reads_the_drawn_day(self):
        import usage
        day = MC.draw_day(recorded(), 20261225, 5)
        expr = usage.usage(day["traces"], 0.0)["spec"]["usages"][0]["usage"]["cpu"]["expression"]
        self.assertIn(",".join(f"{v:.4f}" for v in day["traces"]["wikipedia2026"]["multiplier"]), expr)


if __name__ == "__main__":
    unittest.main()
