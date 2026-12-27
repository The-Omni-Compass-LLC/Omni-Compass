# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The organs' switch (omni-v28, sixteenth stamp). The engine's proven governors run inside the v28 governor (omni_v28/
organs.py); on 27 December the first GitHub runs on the fourteenth stamp showed the Kubernetes organ asking for more
machines than it saw in 77 of its 83 decisions, outside the brain's verdict, and Omni-Compass paid 10.5% more machine-hours
for the same work. Now the organs write only while the brain keeps one muscle, the organs' switch, a step toward more:
it starts native (the organs watch), is tried A/B/A and judged on the body's cost like any wire, kept only where it pays,
re-tested, and the self-check questions it like any kept spend."""
from __future__ import annotations

import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import govern_v28 as G  # noqa: E402
from omni_v28.brain import Brain  # noqa: E402

P = {"settle_s": 0, "batch_ticks": 1, "batches": 3, "recheck_s": 1e9, "alarm_s": 1e9, "settle_floor_s": 0}
SWITCH = [{"id": G.ORGANS, "part": "body", "silo": G.ORGANS, "max_more": 1, "max_less": 0}]


def senses(t, organs_on, extra_machines, p95_gain, pressure=True):
    """A body near its line (so the brain tries a spend); the organs, when on, add machines and change the response time."""
    nodes = 20.0 * (1.0 + (extra_machines if organs_on else 0.0))
    p95 = 470.0 * (1.0 - (p95_gain if organs_on else 0.0)) if pressure else 100.0
    jitter = 1.0 + 0.001 * ((int(t) // 5) % 3 - 1)          # a little noise so every interval has a width
    return {"t": t, "p95": p95 * jitter, "fail": 0.0, "pending": 0, "pods": 200, "work": 1000.0 * jitter,
            "nodes": nodes, "power_w": 100.0 * nodes}


def run(extra_machines, p95_gain, ticks=400):
    b = Brain(SWITCH, P)
    on, events = False, []
    t = 0.0
    for _ in range(ticks):
        out = b.tick(senses(t, on, extra_machines, p95_gain))
        for m, d in out["writes"]:
            if m == G.ORGANS:
                on = d > 0
        events += out["events"]
        t += 5.0
    return b, on, events


class OrgansSwitch(unittest.TestCase):
    def test_organs_that_only_add_machines_are_refused_and_stay_native(self):
        b, on, events = run(extra_machines=0.10, p95_gain=0.0)
        kinds = [e["kind"] for e in events]
        self.assertIn("trial", kinds)                       # the brain tried them
        self.assertNotIn("keep", kinds)                     # and never kept them
        self.assertIn("refuse", kinds)
        self.assertFalse(on)                                # they end native: watching, every setting handed back
        self.assertEqual(b.depth[0], 0)

    def test_organs_that_pay_are_kept(self):
        b, on, events = run(extra_machines=0.0, p95_gain=0.30)       # no machine more, the response time 30% better
        self.assertIn("keep", [e["kind"] for e in events])
        self.assertTrue(on)
        self.assertEqual(b.depth[0], 1)

    def test_the_switch_writes_nothing_to_the_cluster(self):
        g = G.Governor.__new__(G.Governor)
        g.organ_gate, g.depth_now = False, {}
        from collections import Counter
        g.counts = Counter()
        log = io.StringIO()
        g.apply(12.0, G.ORGANS, 1, log)
        self.assertTrue(g.organ_gate)
        rec = json.loads(log.getvalue())
        self.assertEqual((rec["muscle_id"], rec["object"], rec["from"], rec["to"], rec["ok"]), (G.ORGANS, "the organs", False, True, True))
        g.apply(99.0, G.ORGANS, 0, log)
        self.assertFalse(g.organ_gate)
        self.assertEqual((g.counts["organs on"], g.counts["organs off"]), (1, 1))

    def test_both_twins_carry_the_switch(self):
        py = (ROOT / "tools" / "govern_v28.py").read_text()
        cpp = (ROOT / "cpp" / "v28" / "omni_wire.cpp").read_text()
        self.assertIn('ORGANS = "organs"', py)
        self.assertIn('const std::string ORGANS = "organs";', cpp)
        # the organs write only while the switch is on, in both loops
        self.assertIn('"write" if writing and g.organ_gate else "watch"', py)
        self.assertIn('organs_to(w && organ_gate ? "write" : "watch"', cpp)
        # one step toward more, none toward less, in both
        self.assertIn('{"id": ORGANS, "part": BODY, "silo": ORGANS, "max_more": 1, "max_less": 0}', py)
        self.assertIn("m.id = ORGANS; m.part = brain::BODY; m.silo = ORGANS; m.max_more = 1; m.max_less = 0;", cpp)


if __name__ == "__main__":
    unittest.main()
