# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring steps 7 and 8 (nineteenth stamp): the screen keeps exactly the levers that move the body, the pair test
measures how two levers act together, and a lever someone else holds is never overwritten. A modelled server (class S)
with known effects: io-threads raises the work 10% a step, prefetch 5% a step, and the two together add 8% more; hz
does nothing; maxmemory is never lowered and never raised from "no limit"."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import lever_audit_v28 as L  # noqa: E402  (the Redis plug; the mechanism itself is omni_v28/commission.py)


class Server:
    def __init__(self):
        self.cfg = {"io-threads": "1", "prefetch-batch-max-size": "16", "hz": "10", "maxmemory": "0",
                    "appendonly": "no"}
        self.tick = 0
        self.intruder = None            # (lever, value, after so many measurements)

    def read(self, k):
        return self.cfg[k]

    def write(self, k, v, expect=None):
        if k == "io-threads" and int(v) < 1:
            return False                 # out of range: the server refuses
        self.cfg[k] = str(v)
        return True

    def measure(self):
        self.tick += 1
        if self.intruder and self.tick == self.intruder[2]:
            self.cfg[self.intruder[0]] = self.intruder[1]
        io = int(self.cfg["io-threads"]) - 1
        pf = 1 if int(self.cfg["prefetch-batch-max-size"]) > 16 else (-1 if int(self.cfg["prefetch-batch-max-size"]) < 16 else 0)
        work = 10000.0 * (1.10 ** io) * (1.05 ** pf) * (1.08 if io > 0 and pf > 0 else 1.0)
        work *= 1.0 + 0.002 * (1 if self.tick % 2 else -1)          # a little deterministic noise
        cores = 1.0 + 0.3 * io
        return {"work": work, "cost": cores / work}


LEVERS = [{"lever": "io-threads", "kind": "threads", "value": "1", "live": True},
          {"lever": "prefetch-batch-max-size", "kind": "batching", "value": "16", "live": True},
          {"lever": "hz", "kind": "pacing", "value": "10", "live": True},
          {"lever": "maxmemory", "kind": "memory", "value": "0", "live": True},
          {"lever": "appendonly", "kind": "durability", "value": "no", "live": True}]


class Screen(unittest.TestCase):
    def test_notches(self):
        self.assertEqual(L.notches("1", "threads"), ["2", "0"])
        self.assertEqual(L.notches("16", "batching"), ["32", "8"])
        self.assertEqual(L.notches("yes", "pacing"), ["no"])
        self.assertEqual(L.notches("0", "memory"), [])                 # 0 means no limit: never touched
        self.assertEqual(L.notches("1048576", "memory"), [])            # no declared envelope: memory is not raised
        self.assertEqual(L.notches("1048576", "memory", envelope=4194304), ["2097152"])   # inside it: only raised
        self.assertEqual(L.notches("abc", "threads"), [])

    def test_the_screen_keeps_the_levers_that_move_and_measures_the_pair(self):
        s = Server()
        out = L.screen(LEVERS, s.read, s.write, s.measure, reps=3, pairs_k=4)
        self.assertEqual(out["moved"], ["io-threads", "prefetch-batch-max-size"])
        touched = {x["lever"] for x in out["screened"]}
        self.assertNotIn("appendonly", touched)                          # a safety setting: never screened
        self.assertNotIn("maxmemory", touched)                           # "no limit": never touched
        refused = [x for x in out["screened"] if x["refused"]]
        self.assertEqual([(x["lever"], x["notch"]) for x in refused], [("io-threads", "0")])
        hz = [x for x in out["screened"] if x["lever"] == "hz"]
        self.assertTrue(all(not x["moved"] for x in hz))
        # the two that moved, then hz (moved nothing alone) fills the room left under the pair limit
        self.assertEqual(len(out["pairs"]), 3)
        p = next(x for x in out["pairs"] if x["pair"] == ["io-threads", "prefetch-batch-max-size"])
        self.assertAlmostEqual(p["work"]["I"][0], math.log(1.08), places=2)
        self.assertEqual(p["together"], "help each other")
        for x in out["pairs"]:
            if "hz" in x["pair"]:
                self.assertTrue(x["together"].startswith("act apart"))
        self.assertEqual(s.cfg, {"io-threads": "1", "prefetch-batch-max-size": "16", "hz": "10", "maxmemory": "0",
                                 "appendonly": "no"})                    # every lever handed back exactly

    def test_a_lever_someone_else_holds_is_never_overwritten(self):
        s = Server()
        s.intruder = ("hz", "50", 5)                                     # an operator sets hz mid-screen
        with self.assertRaises(L.Foreign):
            L.screen(LEVERS, s.read, s.write, s.measure, reps=3, pairs_k=0)
        self.assertEqual(s.cfg["hz"], "50")                              # their value stands


if __name__ == "__main__":
    unittest.main()
