# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The machine's plugs (nineteenth stamp): a Linux control group's files and a card's power limit, each driven by the
commissioning mechanism on a modelled body (class S); "no ceiling" is never touched and everything is handed back."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28 import commission as C  # noqa: E402
from omni_v28.commission_host import HOST_KINDS, ChipPlug, LinuxPlug  # noqa: E402


class Linux(unittest.TestCase):
    def test_a_control_group_is_screened_and_handed_back(self):
        with tempfile.TemporaryDirectory() as d:
            g = Path(d)
            (g / "cpu.weight").write_text("100\n")
            (g / "cpu.max").write_text("200000 100000\n")
            (g / "memory.high").write_text("max\n")
            p = LinuxPlug(g)
            self.assertEqual(p.read("cpu.max"), "200000")
            k = {"n": 0}

            def measure():                         # the processor ceiling bounds the work; the weight does nothing here
                k["n"] += 1
                quota = int((g / "cpu.max").read_text().split()[0])
                work = min(1000.0, 1000.0 * quota / 200000) * (1 + 0.001 * (1 if k["n"] % 2 else -1))
                return {"work": work, "cost": (quota / 100000) / work}

            out = C.screen(p.levers(), p.read, p.write, measure, reps=3, pairs_k=2, kinds=HOST_KINDS)
            self.assertIn("cpu.max", out["moved"])
            self.assertNotIn("memory.high", {x["lever"] for x in out["screened"]})   # "max": no ceiling, never touched
            self.assertEqual((g / "cpu.max").read_text().strip(), "200000 100000")
            self.assertEqual((g / "cpu.weight").read_text().strip(), "100")


class Chip(unittest.TestCase):
    def test_the_power_limit_steps_a_tenth_inside_the_cards_own_range(self):
        card = {"pl": 250.0}

        def run(args, **kw):
            if "-pl" in args:
                card["pl"] = float(args[args.index("-pl") + 1])
                return SimpleNamespace(returncode=0, stdout="", stderr="")
            return SimpleNamespace(returncode=0, stdout=f"{card['pl']:.2f}, 100.00, 260.00\n", stderr="")

        p = ChipPlug(0, run=run)
        lv = p.levers()
        self.assertEqual(lv[0]["notches"], ["225", "260"])          # up stops at the card's own highest (260, not 275)
        out = C.screen(lv, p.read, p.write, lambda: {"work": 1000.0, "cost": card["pl"] / 1000.0}, reps=2, pairs_k=0,
                       kinds=HOST_KINDS)
        self.assertEqual(out["moved"], ["power_limit"])
        self.assertEqual(card["pl"], 250.0)


if __name__ == "__main__":
    unittest.main()
