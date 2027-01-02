# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The outside audit of the nineteenth stamp's first build (2 January 2027): its six findings, each reproduced here as
it was reported, against a modelled API server and body (class S). Every one of these failed on commit d1f4f15."""
from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
import selfwire_v28 as S  # noqa: E402
from omni_v28 import commission as C  # noqa: E402
from omni_v28.commission_kube import KubePlug  # noqa: E402
from test_commission_kube_v28 import KNOBS, Api  # noqa: E402


class Findings(unittest.TestCase):
    def test_1_another_controllers_change_is_never_overwritten(self):
        """Native 1, another controller sets 9 between Omni's check and its write, Omni tries 2: the 9 must stand."""
        api = Api()
        api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]["minReplicas"] = 1
        p = KubePlug(KNOBS, run=api)
        gets = {"n": 0}
        inner = api.__call__

        def run(args, **kw):
            if args[3] == "get":
                gets["n"] += 1
                if gets["n"] == 2:     # the change lands after the mechanism's check, before the plug's own read
                    api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]["minReplicas"] = 9
            return inner(args, **kw)

        p.run = run
        with self.assertRaises(C.Foreign):
            C.set_lever(p.read, p.write, "web.min", "1", "2")
        self.assertEqual(api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]["minReplicas"], 9)

    def test_2_the_kill_switch_stops_new_moves_and_still_hands_back(self):
        """Native 1, Omni moves to 2, the switch goes OFF: nothing new is tried, and the 1 is put back."""
        cfg = {"x": "1"}
        off = {"v": False}

        def write(k, v, expect=None):
            cfg[k] = v
            return True

        def measure():
            if cfg["x"] == "2":
                off["v"] = True                     # the operator throws the switch while the notch is in place
            return {"work": 100.0, "cost": 1.0}

        lv = [{"lever": "x", "kind": "threads", "value": "1", "live": True}]
        with self.assertRaises(C.Stopped):
            C.screen(lv, cfg.get, write, measure, reps=2, pairs_k=0, stop=lambda: off["v"])
        self.assertEqual(cfg["x"], "1")

    def test_3_a_memory_ceiling_is_not_raised_without_a_declared_envelope(self):
        self.assertEqual(C.notches("1024", "memory"), [])
        self.assertEqual(C.notches("1024", "memory", envelope=4096), ["2048"])
        self.assertEqual(C.notches("1024", "memory", envelope=1500), ["1500"])
        self.assertEqual(C.notches("1024", "memory", envelope=1024), [])

    def test_4_no_measurement_is_dropped(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "feed.csv"
            f.write_text("t,work,nodes\n")

            def rows(text):
                def sleep(_):
                    with f.open("a") as g:
                        g.write(text)
                return sleep
            # a window with a row that worked, a row that burned machines doing no work, and a row with no cost read
            self.assertIsNone(C.feed_window(f, 1, sleep=rows("1,100,5\n2,0,5\n3,100,\n")))
            # the same without the missing reading: the idle row's machines are counted, not dropped
            m = C.feed_window(f, 1, sleep=rows("4,100,5\n5,0,5\n"))
            self.assertAlmostEqual(m["cost"], 10.0 / 100.0)

    def test_5_two_levers_that_only_work_together_are_tested_together(self):
        cfg = {"a": "1", "b": "1"}

        def write(k, v, expect=None):
            cfg[k] = v
            return True

        n = {"k": 0}

        def measure():
            n["k"] += 1
            both = cfg["a"] == "2" and cfg["b"] == "2"
            w = (120.0 if both else 100.0) * (1 + 0.001 * (1 if n["k"] % 2 else -1))
            return {"work": w, "cost": 1.0 / w}

        lv = [{"lever": "a", "kind": "threads", "value": "1", "live": True},
              {"lever": "b", "kind": "threads", "value": "1", "live": True}]
        out = C.screen(lv, cfg.get, write, measure, reps=3, pairs_k=4)
        self.assertEqual(out["moved"], [])
        pair = [p for p in out["pairs"] if sorted(p["pair"]) == ["a", "b"] and p["notches"] == ["2", "2"]]
        self.assertEqual(len(pair), 1)
        self.assertEqual(pair[0]["together"], "help each other")
        self.assertEqual(cfg, {"a": "1", "b": "1"})

    def test_6_nothing_is_signed_without_commissioning(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            with (out / S.WIRES).open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=S.WIRE_COLS)
                w.writeheader()
                w.writerow({c: "" for c in S.WIRE_COLS} | {"muscle_id": "B28-x"})
            with (out / S.OBJECTS).open("w", newline="") as f:
                csv.DictWriter(f, fieldnames=S.OBJECT_COLS).writeheader()
            (out / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(out),
                                                   "muscles": [{"muscle_id": "B28-x", "result": "passed"}]}))
            key = out / "key"
            key.write_bytes(b"k" * 40)
            os.chmod(key, 0o400)
            with self.assertRaises(SystemExit):
                S.sign(SimpleNamespace(out=str(out), key=str(key), cluster="c", hours=1))
            self.assertFalse((out / S.SIGNED).exists())


if __name__ == "__main__":
    unittest.main()
