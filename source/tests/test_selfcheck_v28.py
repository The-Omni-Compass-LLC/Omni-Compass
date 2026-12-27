# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The brain's self-check (omni-v28, fourteenth stamp): push without pull. A body calm for alarm_s that still holds a kept
step toward more capacity, with no step giving capacity back tried in that time, raises the alarm once a window and has
every kept spend re-tested at once (one step back, kept only if it still pays). A give-back tried in the window, or a body
that is not calm, raises nothing."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain  # noqa: E402

P = {"settle_s": 0, "batch_ticks": 1, "batches": 2, "recheck_s": 1e9, "alarm_s": 60.0}


def calm_senses(t, p95=100.0):
    return {"t": t, "p95": p95, "fail": 0.0, "pending": 0, "pods": 100, "work": 100.0, "nodes": 10.0, "power_w": 1000.0}


def one(max_less=0):
    return [{"id": "w1", "part": "body", "silo": "A", "max_more": 3, "max_less": max_less}]


class SelfCheck(unittest.TestCase):
    def test_calm_with_a_kept_spend_and_nothing_given_back_raises_the_alarm_and_rechecks(self):
        b = Brain(one(max_less=0), P)
        b.depth = [1]                    # a kept step toward more capacity
        b.judged = [0.0]                 # judged at the start: its recheck not due for a long time
        seen = []
        t = 0.0
        for _ in range(60):
            out = b.tick(calm_senses(t))
            seen += out["events"]
            t += 5.0
        alarms = [e for e in seen if e["kind"] == "alarm"]
        self.assertTrue(alarms, "the alarm was raised")
        self.assertEqual(alarms[0]["what"], "push without pull")
        self.assertEqual(alarms[0]["muscles"], ["w1"])
        # the recheck (the kept spend stepped back) is the next trial
        first_after = [e for e in seen[seen.index(alarms[0]):] if e["kind"] == "trial"][0]
        self.assertEqual(first_after["side"], "recheck")
        self.assertEqual((first_after["from"], first_after["to"]), (1, 0))
        # once a window: the alarm is not raised again inside alarm_s of the last one
        times = [i for i, e in enumerate(seen) if e["kind"] == "alarm"]
        self.assertLessEqual(len(times), 1 + (60 * 5.0) // P["alarm_s"])

    def test_no_alarm_when_the_body_is_not_calm(self):
        b = Brain(one(), P)
        b.depth = [1]
        b.judged = [0.0]
        seen = []
        for k in range(60):
            seen += b.tick(calm_senses(5.0 * k, p95=420.0))["events"]   # busy: past the balance point
        self.assertFalse([e for e in seen if e["kind"] == "alarm"])

    def test_no_alarm_without_a_kept_spend(self):
        b = Brain(one(), P)
        seen = []
        for k in range(60):
            seen += b.tick(calm_senses(5.0 * k))["events"]
        self.assertFalse([e for e in seen if e["kind"] == "alarm"])


if __name__ == "__main__":
    unittest.main()
