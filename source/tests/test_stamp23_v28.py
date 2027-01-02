# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twenty-third stamp: a flag written as two words ("--name", "value") is read and written where it stands, by the
wire layer (both twins: omni_v28/wires.py, cpp/v28/jsonv28.hpp) and so by commissioning; the word after a flag is its
value only when it is not itself a flag (a negative number is a value). Against a modelled API server (class S)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from omni_v28 import commission as C  # noqa: E402
from omni_v28.wires import ARGS, NOT_SET, list_set, list_value  # noqa: E402
from test_stamp22_v28 import ARG, Api, plug  # noqa: E402


class TwoWords(unittest.TestCase):
    def test_the_word_after_a_flag_is_its_value(self):
        self.assertEqual(list_value(ARGS, ["--workers", "8"], "--workers"), "8")
        self.assertEqual(list_value(ARGS, ["--offset", "-1"], "--offset"), "-1")          # a negative number
        self.assertEqual(list_value(ARGS, ["--verbose", "--workers=4"], "--verbose"), NOT_SET)   # a flag is no value
        self.assertEqual(list_value(ARGS, ["--workers"], "--workers"), NOT_SET)            # nothing after it
        self.assertEqual(list_value(ARGS, ["--x", "-q"], "--x"), NOT_SET)

    def test_a_two_word_flag_keeps_its_two_words(self):
        items = ["./manager", "--scale-down-delay", "10m", "--v", "2"]
        self.assertEqual(list_set(ARGS, items, "--scale-down-delay", "20m"),
                         ["./manager", "--scale-down-delay", "20m", "--v", "2"])
        self.assertEqual(items[2], "10m")                                              # the list read is never changed

    def test_both_twins_read_two_words(self):
        cpp = (ROOT / "cpp" / "v28" / "jsonv28.hpp").read_text()
        self.assertIn("inline bool word_value(const JArr& a, size_t i)", cpp)
        self.assertIn("word_value(*items->a, i)", cpp)
        self.assertIn("word_value(*out.a, i)", cpp)
        parity = (ROOT / "tools" / "wire_v28_parity.py").read_text()
        self.assertIn('[name, "-1"], [name, "-1.5"], [name, "-x"]', parity)

    def test_commissioning_tries_a_two_word_flag_and_hands_it_back(self):
        api = Api()
        api.app()["args"] = ["--workers", "4", "--port=8080"]
        p, _ = plug(api, [ARG])
        self.assertEqual(p.read("L-workers"), "4")
        out = C.screen_lever(p.read, p.write, lambda: {"work": 100.0, "cost": 1.0}, "L-workers", "4", "5", 2)
        self.assertFalse(out["refused"])
        self.assertEqual(api.app()["args"], ["--workers", "4", "--port=8080"])       # back, two words as they were


class TimeBudget(unittest.TestCase):
    """The fourth live run tried settings files (each write waits for the file to reach the pods) under a live test
    that gave commissioning a fixed time and would have cut it off outright; commissioning now takes a budget: no new try
    begins after it, every try begun runs to its end and hands back, and the tries not begun are named."""

    def test_the_try_begun_finishes_and_the_rest_are_named(self):
        vals = {"a": "4", "b": "4"}
        levers = [{"lever": k, "kind": "threads", "value": "4", "live": True} for k in ("a", "b")]
        t = {"now": 0.0}

        def write(lever, value, expect):
            vals[lever] = value
            t["now"] += 100.0                          # each write takes time; the budget runs out during lever a
            return True
        res = C.screen(levers, lambda lv: vals[lv], write, lambda: {"work": 100.0, "cost": 1.0}, 2, 2,
                       kinds=("threads",), deadline=150.0, clock=lambda: t["now"])
        self.assertEqual([r["lever"] for r in res["screened"]], ["a"])            # a's first notch, run to its end
        self.assertEqual(vals, {"a": "4", "b": "4"})                             # everything handed back
        self.assertEqual({u.get("lever") for u in res["untried"] if "lever" in u}, {"a", "b"})
        self.assertEqual(res["pairs"], [])

    def test_no_budget_is_no_limit(self):
        vals = {"a": "4"}
        res = C.screen([{"lever": "a", "kind": "threads", "value": "4", "live": True}], lambda lv: vals[lv],
                       lambda lv, v, e: vals.__setitem__(lv, v) or True, lambda: {"work": 100.0, "cost": 1.0}, 2, 0,
                       kinds=("threads",))
        self.assertEqual((len(res["screened"]), res["untried"]), (2, []))


if __name__ == "__main__":
    unittest.main()
