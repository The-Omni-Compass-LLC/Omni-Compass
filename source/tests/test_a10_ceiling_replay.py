# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v23 A10 clock-ceiling decisions replayed by a second implementation (tools/a10_ceiling_replay.c) against
the 2,433 decisions the governor logged in the capped full-load runs A, B and C (results/gpu/a10-v23-replay/trace.csv,
written from the runs' signed audits by tools/a10_matched_work.py). The replay must agree on every ceiling and every
steady hold; a negative control with one logged ceiling changed must be caught. No device is touched."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tools" / "a10_ceiling_replay.c"
TRACE = ROOT / "results" / "gpu" / "a10-v23-replay" / "trace.csv"
PAGE = ROOT / "results" / "gpu" / "a10-v23-replay" / "MATCHED_WORK.json"
CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipIf(CC is None, "no C compiler on this machine")
class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.exe = cls.tmp / "replay"
        subprocess.run([CC, "-O2", "-std=c11", "-Wall", "-Wextra", "-pedantic", str(SRC), "-lm", "-o", str(cls.exe)],
                       check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_on(self, text):
        return subprocess.run([str(self.exe)], input=text, capture_output=True, text=True)

    def test_every_logged_decision_agrees(self):
        r = self.run_on(TRACE.read_text())
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertIn("Trials 15, decisions 2433, steady holds 2181, ceiling writes 15, early releases 7", r.stdout)
        self.assertIn("errors 0", r.stdout)

    def test_the_trace_is_the_one_the_page_names(self):
        page = json.loads(PAGE.read_text())
        self.assertEqual(hashlib.sha256(TRACE.read_bytes()).hexdigest(), page["replay"]["sha256"])
        self.assertEqual(page["replay"]["decisions"], 2433)

    def test_a_changed_ceiling_is_caught(self):
        lines = TRACE.read_text().splitlines()
        i = next(k for k, ln in enumerate(lines) if ln.endswith(",steady_under_limit"))
        cells = lines[i].split(",")
        cells[7] = str(int(cells[7]) + 15)          # one logged ceiling moved by one 15 MHz step
        lines[i] = ",".join(cells)
        r = self.run_on("\n".join(lines) + "\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("mismatch", r.stderr)


if __name__ == "__main__":
    unittest.main()
