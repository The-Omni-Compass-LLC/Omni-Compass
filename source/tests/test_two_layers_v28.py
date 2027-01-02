# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 brain's two layers (eleventh stamp): every silo names its own loudest wire, the top layer moves them all
at once and judges the body's total; a whole the body refuses is halved and each half tried again; one part at its own
line ends only a trial with a wire of that part."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain  # noqa: E402

FAST = {"settle_s": 0, "batch_ticks": 1, "batches": 2, "recheck_s": 1e9}


def muscles(room=3):
    """Five wires in four silos, and (the twenty-second stamp) room: wires that cannot move, which only raise the count
    the guard's limit is taken from (at most half the wires away from native at once), so the four silos fit in one
    whole as the eleventh stamp moves them; with no room the limit binds (test_the_guards_limit_bounds_the_whole)."""
    return [{"id": "a1", "part": "body", "silo": "A", "max_more": 3, "max_less": 0},
            {"id": "a2", "part": "body", "silo": "A", "max_more": 3, "max_less": 0},
            {"id": "b1", "part": "body", "silo": "B", "max_more": 3, "max_less": 0},
            {"id": "w1", "part": "web", "silo": "C", "max_more": 3, "max_less": 0},
            {"id": "lone", "part": "body", "max_more": 3, "max_less": 0}] + [
           {"id": f"still{k}", "part": "body", "silo": "R", "max_more": 0, "max_less": 0} for k in range(room)]


def senses(t, depth, web_p95=400.0, body_p95=400.0, cost_per_step=1.0):
    """A body whose machines move with every step toward more capacity standing now (depth: what is written)."""
    nodes = 10.0 + cost_per_step * sum(d for d in depth if d > 0)
    return {"t": t, "p95": body_p95, "fail": 0.0, "pending": 0, "pods": 100, "work": 100.0, "nodes": nodes,
            "power_w": 1000.0, "parts": {"web": {"p95": web_p95, "fail": 0.0}}}


def run(b, ticks, **kw):
    """Drive the brain on the modelled body, which answers what is written now; returns every event."""
    ids = [m["id"] for m in b.ms]
    cur, seen, t = [0] * len(ids), [], 0.0
    for _ in range(ticks):
        out = b.tick(senses(t, cur, **kw))
        for mid, d in out["writes"]:
            cur[ids.index(mid)] = d
        seen += out["events"]
        t += 5.0
    return seen


class TwoLayers(unittest.TestCase):
    def test_every_silo_moves_at_once(self):
        b = Brain(muscles(), FAST)
        out = b.tick(senses(0.0, b.depth))
        trials = [e for e in out["events"] if e["kind"] == "trial"]
        self.assertEqual(len(trials), 1)
        # one wire per silo (A's first in the table's order on a tie), the silo-less wire its own silo
        self.assertEqual(trials[0]["muscles"], ["a1", "b1", "w1", "lone"])
        self.assertEqual(trials[0]["side"], "spend")

    def test_the_guards_limit_bounds_the_whole(self):
        """Five wires that can move, no room: the guard lets two be away from native at once, so the whole is the two
        loudest silos' wires (the third live run: the brain asked for more, the guard refused and tripped)."""
        b = Brain(muscles(room=0), FAST)
        seen = run(b, 400)
        for e in [e for e in seen if e["kind"] == "trial"]:
            self.assertLessEqual(len(e["muscles"]), 2)
        self.assertLessEqual(sum(1 for d in b.depth if d != 0), 2)

    def test_a_refused_whole_is_halved(self):
        b = Brain(muscles(), FAST)
        seen = run(b, 60)
        kinds = [e["kind"] for e in seen]
        self.assertIn("split", kinds)
        trials = [tuple(e["muscles"]) for e in seen if e["kind"] == "trial"]
        # the whole, then each half in turn, each halved again, down to one wire, before anything new
        self.assertEqual(trials[:7], [("a1", "b1", "w1", "lone"), ("a1", "b1"), ("a1",), ("b1",), ("w1", "lone"),
                                      ("w1",), ("lone",)])
        # every step cost machines: none is kept, each is refused on its own
        self.assertNotIn("keep", kinds)
        refused = {tuple(e["muscles"]) for e in seen if e["kind"] == "refuse"}
        self.assertTrue({("a1",), ("b1",), ("w1",), ("lone",)} <= refused)
        # then silo A names its next wire of its own
        self.assertIn(("a2",), refused)
        self.assertEqual(b.depth[:5], [0, 0, 0, 0, 0])

    def test_one_part_at_its_line_ends_only_its_own_trial(self):
        b = Brain([m for m in muscles() if m["part"] == "body"], FAST)
        b.tick(senses(0.0, b.depth))
        self.assertIsNotNone(b.trial)
        out = b.tick(senses(5.0, b.depth, web_p95=490.0))         # web at its line; no wire of the trial answers to web
        self.assertFalse([e for e in out["events"] if e["kind"] == "wall"])
        self.assertIsNotNone(b.trial)
        c = Brain(muscles(), FAST)
        c.tick(senses(0.0, c.depth))
        out = c.tick(senses(5.0, c.depth, web_p95=490.0))         # w1 answers to web: this trial ends
        self.assertEqual([e["muscles"] for e in out["events"] if e["kind"] == "wall"], [["a1", "b1", "w1", "lone"]])
        self.assertIsNone(c.trial)

    def test_the_body_at_its_line_ends_every_trial(self):
        b = Brain([m for m in muscles() if m["part"] == "body"], FAST)
        b.tick(senses(0.0, b.depth))
        out = b.tick(senses(5.0, b.depth, body_p95=499.0))
        self.assertTrue(out["wall"])
        self.assertEqual(len([e for e in out["events"] if e["kind"] == "wall"]), 1)
        self.assertIsNone(b.trial)

    def test_a_whole_that_pays_is_kept_together(self):
        b = Brain(muscles(), FAST)
        seen = run(b, 8, cost_per_step=-1.0)                     # every step gives machines back: the whole pays
        self.assertEqual([e["muscles"] for e in seen if e["kind"] == "keep"], [["a1", "b1", "w1", "lone"]])
        self.assertEqual(b.depth[:5], [1, 0, 1, 1, 1])


if __name__ == "__main__":
    unittest.main()
