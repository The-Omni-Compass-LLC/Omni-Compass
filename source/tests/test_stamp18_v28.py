# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The eighteenth stamp (omni-v28, the founder's order of 2 January 2027, "fix. Fix."): the four findings of the outside
audit of the seventeenth stamp and the three holes named beside them.

  1. the same reading counted twice (energy that is machines times a fixed power) counts once;
  2. a cost read in one phase and missing from another gives no verdict, never a silent drop;
  3. failures never rise, by any amount, the body's or any part's;
  4. the whole body's change must be better with its own 95% confidence, not by its point estimate alone;
  5. the rule's own numbers are locked in the engine: a run that sets one otherwise is refused;
  6. a second, independent work meter: a gap past a tenth between the two refuses the reading;
  7. the programs that turn live knobs (the hands) are inside the engine's seal.
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from omni_v28 import guard as G  # noqa: E402
from omni_v28.brain import LOCKED, PARAMS, Brain, locked_params, log_series, same_reading  # noqa: E402
from test_holm_v28 import batches  # noqa: E402

ONE = [{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": 3}]


def judge(ref, got):
    return Brain(ONE, {}).judge([(ref, got), (ref, got)])


class Locked(unittest.TestCase):
    def test_every_rule_number_is_refused_if_set_otherwise(self):
        self.assertEqual(set(LOCKED), {"center", "cushion", "release", "fail_line", "tol", "allow", "part_cushion"})
        for k in LOCKED:
            with self.assertRaises(ValueError, msg=k):
                Brain(ONE, {k: PARAMS[k] + 0.01})
            Brain(ONE, {k: PARAMS[k]})                       # the engine's own value, written out: allowed
        self.assertEqual(locked_params({"tol": 0.005})["tol"], 0.005)

    def test_the_clock_and_the_line_stay_the_runs_own(self):
        p = locked_params({"slo_ms": 100, "settle_s": 0, "batch_ticks": 1, "batches": 2, "recheck_s": 1e9, "limit": 1})
        self.assertEqual((p["slo_ms"], p["settle_s"], p["batches"]), (100, 0, 2))


class SameReading(unittest.TestCase):
    def test_a_copy_counts_once(self):
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.004), "p95": (100.0, 0.006), "failed": (0.01, 0.002)}
        ref = batches(6, **base)
        # 3% fewer machines, energy its exact copy (a fixed power per machine), the tail 2.5% longer
        got = batches(6, **dict(base, machines=(9.7, 0.004), energy=(4.85, 0.004), p95=(102.5, 0.006)))
        ok, body, harm = judge(ref, got)
        once = (math.log(0.97) + 0.0 + math.log(1.025)) / 3          # energy (= machines), failed, the tail
        twice = (2 * math.log(0.97) + math.log(1.025)) / 4
        self.assertAlmostEqual(body["~whole"][1], once, places=12)
        self.assertLess(twice, -math.log(1.005))                     # the seventeenth stamp would have kept it
        self.assertGreater(body["~whole"][1], -math.log(1.005))
        self.assertFalse(ok)
        self.assertEqual(body["machines"][0], "GAIN")                # both are still read and shown

    def test_a_cost_that_moves_its_own_way_is_counted(self):
        base = {"machines": (10.0, 0.004), "energy": (5.0, 0.005), "p95": (100.0, 0.006), "failed": (0.01, 0.002)}
        ref = batches(6, **base)
        got = batches(6, **dict(base, machines=(9.7, 0.004), energy=(4.85, 0.005), p95=(102.5, 0.006)))
        ok, body, harm = judge(ref, got)
        self.assertAlmostEqual(body["~whole"][1], (2 * math.log(0.97) + math.log(1.025)) / 4, places=12)

    def test_the_proportion_test(self):
        s = [math.log(x) for x in (1.0, 2.0, 3.0)]
        self.assertTrue(same_reading(s, [x + 0.7 for x in s]))
        self.assertFalse(same_reading(s, [s[0], s[1] + 1e-6, s[2]]))
        self.assertFalse(same_reading([1.0, None], [1.0, 2.0]))      # read in different batches: two readings
        self.assertFalse(same_reading([None, None], [None, None]))   # nothing read: nothing to merge
        pairs = [([{"a": 1.0}, {"a": 2.0}], [{"a": 4.0}]), ([{"a": 1.0}, {"a": 2.0}], [{}])]
        self.assertEqual(log_series(pairs, "a"), [0.0, math.log(2.0), math.log(4.0), 0.0, math.log(2.0), None])


class NothingSilent(unittest.TestCase):
    def test_a_cost_missing_from_one_phase_gives_no_verdict(self):
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004)}
        ref = batches(6, **dict(base, resource_cpu_seconds=(4.0, 0.004)))
        got = batches(6, **dict(base, machines=(8.0, 0.004)))        # a clear 20% gain, the processor meter gone
        ok, body, harm = judge(ref, got)
        self.assertFalse(ok)
        self.assertIn("missing resource_cpu_seconds", harm)

    def test_a_part_missing_from_one_phase_gives_no_verdict(self):
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004)}
        ref = batches(6, **dict(base, **{"speed:web": (90.0, 0.004)}))
        got = batches(6, **dict(base, machines=(8.0, 0.004)))
        ok, body, harm = judge(ref, got)
        self.assertFalse(ok)
        self.assertIn("missing speed:web", harm)


class Failures(unittest.TestCase):
    def test_any_rise_refuses_the_step(self):
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004)}
        ref = batches(6, **base)
        # a tenth of a percent more failures, inside the noise, for 20% fewer machines
        got = batches(6, **dict(base, machines=(8.0, 0.004), failed=(0.01001, 0.004)))
        ok, body, harm = judge(ref, got)
        self.assertEqual(body["failed"][0], "STEADY")                 # the seventeenth stamp read this as no loss
        self.assertFalse(ok)
        self.assertIn("failed rose", harm)
        # the same gain with failures where they were is kept
        ok, body, harm = judge(ref, batches(6, **dict(base, machines=(8.0, 0.004))))
        self.assertTrue(ok)
        self.assertEqual(harm, [])

    def test_a_parts_failures_never_rise_either(self):
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004), "failed:pay": (0.01, 0.004)}
        ref = batches(6, **base)
        got = batches(6, **dict(base, machines=(8.0, 0.004), **{"failed:pay": (0.01001, 0.004)}))
        ok, body, harm = judge(ref, got)
        self.assertFalse(ok)
        self.assertIn("failed:pay", harm)


class WholeConfidence(unittest.TestCase):
    def test_a_noisy_whole_is_not_kept_on_its_point_estimate(self):
        # a clear 3% machine gain that Holm keeps, beside a tail too noisy to read: the whole's mean is past the floor,
        # its own 95% upper bound is not below zero
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.08), "failed": (0.01, 0.004)}
        ref = batches(6, **base)
        ok, body, harm = judge(ref, batches(6, **dict(base, machines=(9.7, 0.004))))
        w = body["~whole"]
        self.assertEqual(body["machines"][0], "GAIN")
        self.assertLess(w[1], -math.log(1.005))                       # the seventeenth stamp would have kept it
        self.assertGreater(w[3], 0.0)                                 # the upper bound, against the first reference
        self.assertEqual(w[0], "STEADY")
        self.assertFalse(ok)

    def test_a_quiet_whole_is_kept(self):
        base = {"machines": (10.0, 0.004), "p95": (100.0, 0.004), "failed": (0.01, 0.004)}
        ok, body, harm = judge(batches(6, **base), batches(6, **dict(base, machines=(9.7, 0.004))))
        self.assertEqual(body["~whole"][0], "GAIN")
        self.assertLess(body["~whole"][3], 0.0)
        self.assertTrue(ok)


class TwoMeters(unittest.TestCase):
    def test_the_feed_refuses_two_meters_apart(self):
        good = {"t": 1, "p95_ms": 120.0, "fail": 0.0, "nodes": 4, "work": 1000.0}
        self.assertEqual(G.sane_tick({**good, "work_check": 1050.0}), "")
        self.assertEqual(G.sane_tick({**good, "work_check": 1250.0}), "two meters of work disagree")


class Sealed(unittest.TestCase):
    def test_the_hands_are_inside_the_seal(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import omni_version as V  # noqa: PLC0415
        for f in ("tools/selfwire_v28.py", "tools/lever_audit_v28.py", "tools/govern_valkey_v28.py"):
            self.assertTrue(V.is_v28(f), f)
            self.assertIn(f, V.SCOPE)


if __name__ == "__main__":
    unittest.main()
