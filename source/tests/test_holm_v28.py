# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The brain's gain readings under Holm's correction (omni-v28, fifteenth stamp; the referee audit of 27 December, finding
F2): with several body costs read at once, one cost's marginal gain cannot carry a step; a clear gain still does; a loss is
read at full sensitivity, uncorrected. The one-sided p-value meets the 95% interval's own edge."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.brain import HOLM_ALPHA, Brain, holm, interval, lower_p  # noqa: E402
from omnicompass.student_t import t95  # noqa: E402


def side(values):
    return [{k: v for k, v in row.items()} for row in values]


def batches(n, **costs):
    """n batch means; each cost given as (centre, spread): a fixed zig-zag around the centre, no randomness."""
    out = []
    for i in range(n):
        s = 1.0 if i % 2 == 0 else -1.0
        out.append({k: c * math.exp(s * w * (1 + (i % 3)) / 3.0) for k, (c, w) in costs.items()})
    return out


class Holm(unittest.TestCase):
    def test_step_down_by_hand(self):
        # m = 4: thresholds 0.025/4, 0.025/3, 0.025/2, 0.025/1
        self.assertEqual(holm({"a": 0.001, "b": 0.007, "c": 0.02, "d": 0.5}), {"a", "b"})
        self.assertEqual(holm({"a": 0.013, "b": 0.5}), set())          # 0.013 > 0.025 / 2
        self.assertEqual(holm({"a": 0.02}), {"a"})                      # one cost alone: the uncorrected edge
        self.assertEqual(holm({}), set())
        # it stops at the first that fails, even if a later one would pass its own threshold
        self.assertEqual(holm({"a": 0.02, "b": 0.021}), set())          # 0.02 > 0.025 / 2 ends the walk; b alone would pass
        self.assertEqual(holm({"a": 0.009, "b": 0.0125}), {"a", "b"})   # 0.009 <= 0.0125, then 0.0125 <= 0.025
        self.assertEqual(HOLM_ALPHA, 0.025)

    def test_lower_p_meets_the_interval_edge(self):
        ref = [1.00, 1.02, 0.98, 1.01, 0.99, 1.00]
        for shift in (0.97, 0.99, 1.0, 1.01):
            got = [x * shift for x in ref]
            d, lo, hi = interval(ref, got)
            p = lower_p(ref, got)
            self.assertTrue(0.0 <= p <= 1.0)
            # hi < 0 (the interval clear of zero below) exactly when p < 0.025, to the rounding of t95
            if hi < -1e-3 * abs(d) - 1e-12:
                self.assertLess(p, 0.026)
            if p < 0.024:
                self.assertLess(hi, 0.0)
        # symmetric: the cheaper side gets the small p
        a, b = [1.0, 1.1, 0.9, 1.05], [0.5, 0.55, 0.45, 0.52]
        self.assertAlmostEqual(lower_p(a, b) + lower_p(b, a), 1.0, places=12)
        self.assertEqual(lower_p([1.0], [0.5]), 1.0)                     # one sample: nothing can be read
        self.assertEqual(lower_p([1.0, 1.0], [0.5, 0.5]), 0.0)           # no spread: the sign alone
        self.assertEqual(t95(5), 2.571)

    def test_one_marginal_gain_among_four_costs_is_steady_and_a_clear_gain_stands(self):
        b = Brain([{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}], {})
        # four costs of their own (eighteenth stamp: costs that wiggle in exact proportion are one reading, so each has its
        # own spread here)
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.0041), "p95": (100.0, 0.0042), "fail": (0.01, 0.0043)}
        ref = batches(6, **base)
        # a gain of 0.5% in one cost, near the uncorrected edge: clear of zero alone, not after the correction
        marginal = dict(base, machines=(10.0 * 0.995, 0.004))
        ok, body, harm = b.judge([(ref, batches(6, **marginal)), (ref, batches(6, **marginal))])
        iv = interval([x["machines"] for x in ref], [x["machines"] for x in batches(6, **marginal)])
        p = lower_p([x["machines"] for x in ref], [x["machines"] for x in batches(6, **marginal)])
        self.assertLess(iv[2], 0.0)                                       # the old reading would have said GAIN
        self.assertGreater(p, HOLM_ALPHA / 4)                             # ... Holm's first threshold refuses it
        self.assertEqual(body["machines"][0], "STEADY")
        self.assertFalse(ok)
        # a gain of 3% stands under the correction
        clear = dict(base, machines=(10.0 * 0.97, 0.004))
        ok, body, harm = b.judge([(ref, batches(6, **clear)), (ref, batches(6, **clear))])
        self.assertEqual(body["machines"][0], "GAIN")
        self.assertTrue(ok)

    def test_a_loss_is_read_uncorrected(self):
        b = Brain([{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}], {})
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.004), "p95": (100.0, 0.004), "fail": (0.01, 0.004)}
        ref = batches(6, **base)
        worse = dict(base, machines=(10.0 * 0.97, 0.004), p95=(100.0 * 1.005, 0.004))
        got = batches(6, **worse)
        lo = interval([x["p95"] for x in ref], [x["p95"] for x in got])[1]
        ok, body, harm = b.judge([(ref, got), (ref, got)])
        self.assertGreater(lo, 0.0)
        self.assertEqual(body["p95"][0], "LOSS")
        # seventeenth stamp (the founder's order of 1 January 2027): the whole body is judged; 3% fewer machines for a
        # 0.5% longer tail leaves the whole body better, so the step is kept, with the LOSS still read and shown
        self.assertTrue(ok)
        self.assertEqual(body["~whole"][0], "GAIN")

    def test_a_loss_that_outweighs_the_gain_is_refused(self):
        b = Brain([{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}], {})
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.004), "p95": (100.0, 0.004), "fail": (0.01, 0.004)}
        ref = batches(6, **base)
        got = batches(6, **dict(base, machines=(10.0 * 0.97, 0.004), p95=(100.0 * 1.10, 0.004)))
        ok, body, harm = b.judge([(ref, got), (ref, got)])
        self.assertEqual(body["machines"][0], "GAIN")
        self.assertEqual(body["~whole"][0], "STEADY")
        self.assertFalse(ok)

    def test_failures_are_never_traded(self):
        b = Brain([{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}], {})
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004)}
        ref = batches(6, **base)
        got = batches(6, **dict(base, machines=(10.0 * 0.80, 0.004), failed=(0.0105, 0.004)))
        ok, body, harm = b.judge([(ref, got), (ref, got)])
        self.assertEqual(body["failed"][0], "LOSS")
        self.assertEqual(body["~whole"][0], "GAIN")
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
