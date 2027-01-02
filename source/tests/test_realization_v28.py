# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The six equations against a measured body (tools/realization_v28.py), the outside audit's tests as it wrote them on
branch audit/v28-realization-correction-20270102: a reading the equations predict leaves no gap, a reading they do
not leaves a large one, and a changed map or a repeated time is refused."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import realization_v28 as R  # noqa: E402
from omnicompass.core import Params, State, rk4_step  # noqa: E402


class Realization(unittest.TestCase):
    def test_a_predicted_reading_leaves_no_gap_and_a_wrong_one_does(self):
        x = State(.12, .82, 0., .1, .1, 0.)
        p = Params()
        y = rk4_step(x, p, 0., .01, 1.)
        a = R.StateObservation(0., x, "fixture", (0.,) * 6)
        b = R.StateObservation(.01, y, "fixture", (0.,) * 6)
        r = R.realization_step(a, b, p, 1., scales=(1.,) * 6)
        self.assertEqual(r["status"], "consistency_diagnostic_only")
        self.assertLess(max(abs(i) for i in r["normalized_residual"]), 1e-7)
        bad = R.StateObservation(.01, State(10., .82, 0., .1, .1, 0.), "fixture", (0.,) * 6)
        self.assertGreater(abs(R.realization_step(a, bad, p, 1., scales=(1.,) * 6)["normalized_residual"][0]), 1.)

    def test_a_changed_map_or_a_repeated_time_is_refused(self):
        x = State(.12, .82, 0., .1, .1, 0.)
        p = Params()
        a = R.StateObservation(0., x, "fixture", (0.,) * 6)
        for b in (R.StateObservation(.01, x, "other", (0.,) * 6), a):
            with self.assertRaises(ValueError):
                R.realization_step(a, b, p, 1., scales=(1.,) * 6)


if __name__ == "__main__":
    unittest.main()
