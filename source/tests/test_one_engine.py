# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The one button (.github/workflows/one-engine.yml) and the place workflows it calls: the plan refuses a commit that is
not the engine named and a run above its ceiling; the receipt reads a place's own files to the digit (omni-v26's Azure run A,
work per dollar +28.3%); the carried workflows are what source/tools/carry_workflows.py makes from their source."""
from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from tools import carry_workflows, one_engine  # noqa: E402

AZURE_A = HERE.parent / "evidence" / "azure" / "run-43005182097" / "live-reps-aks" / "LIVE_REPS.json"


def run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = one_engine.main(argv)
    return rc, buf.getvalue()


class Plan(unittest.TestCase):
    def setUp(self):
        self.engine = one_engine.engine_of_commit().split(" ")[0]
        self.assertTrue(self.engine.startswith("omni-v"), self.engine)

    def test_refuses_another_engine(self):
        rc, out = run(["plan", "--engine", "omni-v1", "--go", "run"])
        self.assertEqual(rc, 1)
        self.assertIn("Refused: this commit is not omni-v1", out)

    def test_ceiling(self):
        rc, out = run(["plan", "--engine", self.engine, "--go", "run", "--chip", "1card:cap 8card:pooled", "--max-usd", "150"])
        self.assertEqual(rc, 1)
        self.assertIn("above the ceiling", out)
        rc, out = run(["plan", "--engine", self.engine, "--go", "run"])
        self.assertEqual(rc, 0)
        self.assertIn("The most this run can cost: $141.60", out)

    def test_check_never_refused_for_cost(self):
        rc, _ = run(["plan", "--engine", self.engine, "--go", "check", "--chip", "1card:cap 8card:pooled", "--max-usd", "1"])
        self.assertEqual(rc, 0)

    def test_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "out"
            run(["plan", "--engine", self.engine, "--places", "azure chip", "--github-output", str(f)])
            got = dict(line.split("=", 1) for line in f.read_text().splitlines())
        self.assertEqual((got["azure"], got["google"], got["amazon"]), ("true", "false", "false"))
        self.assertEqual((got["chip_1card"], got["chip_1card_mode"], got["chip_1card_max"]), ("true", "cap", "10"))
        self.assertEqual(got["chip_8card"], "false")

    def test_bad_chip(self):
        with self.assertRaises(SystemExit):
            run(["plan", "--engine", self.engine, "--chip", "1card:cap 1card:fast"])


@unittest.skipUnless(AZURE_A.is_file(), "omni-v26's Azure run A receipt is not in this checkout")
class Receipt(unittest.TestCase):
    def test_reads_a_place_to_the_digit(self):
        with tempfile.TemporaryDirectory() as d:
            one = Path(d) / "one" / "azure" / "live-reps"
            one.mkdir(parents=True)
            shutil.copy(AZURE_A, one / "LIVE_REPS.json")
            (Path(d) / "one" / "google").mkdir()
            rc, out = run(["receipt", str(Path(d) / "one"), "--engine", "omni-v26", "--letter", "A", "--out", str(Path(d) / "r")])
            self.assertEqual(rc, 0)
            rec = json.loads((Path(d) / "r" / "ONE_ENGINE.json").read_text())
        az = rec["places"]["azure"]
        self.assertTrue(az["read"])
        self.assertAlmostEqual(az["G_pct"], 28.3, delta=0.05)
        self.assertEqual(az["word"], "GAIN, clear of the noise")
        self.assertFalse(rec["places"]["google"]["read"])
        self.assertIn("never added", out)


class Carried(unittest.TestCase):
    def test_carried_workflows_match_their_source(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(carry_workflows.main(["--check"]), 0, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
