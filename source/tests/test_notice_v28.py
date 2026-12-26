# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The owners' notice is built into the engine (26 December 2026, the founder: "all disclosures are built in the engine
also regarding who owns it"): both twins carry tools/legal.py's words exactly, every program prints them on --notice, and
a governor writes them to its state directory."""

import io
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import legal  # noqa: E402
from omni_v28 import notice as N  # noqa: E402


class Notice(unittest.TestCase):
    def test_the_python_twin_carries_the_legal_words(self):
        self.assertEqual(N.NOTICE, legal.PLAIN)
        self.assertEqual(N.OWNER, "Dubra Software Inc. / The Omni-Compass LLC")
        self.assertTrue(N.NOTICE.endswith("www.omni-compass.com"))

    def test_the_cpp_twin_carries_the_same_words(self):
        text = (ROOT / "cpp" / "v28" / "notice.hpp").read_text(encoding="utf-8")
        got = re.search(r'NOTICE = "((?:[^"\\]|\\.)*)";', text).group(1).replace('\\"', '"').replace("\\\\", "\\")
        self.assertEqual(got, legal.PLAIN)
        self.assertIn(f'OWNER = "{N.OWNER}"', text)

    def test_every_program_prints_it(self):
        for prog in ("tools/govern_v28.py", "tools/wire_v28.py", "tools/discover_v28.py", "tools/feed_prom_v28.py",
                     "tools/selfwire_v28.py"):
            out = subprocess.run([sys.executable, str(ROOT / prog), "--notice"], capture_output=True, text=True,
                                 timeout=60, cwd=tempfile.gettempdir())
            self.assertEqual(out.stdout.strip(), legal.PLAIN, prog)
        out = subprocess.run([sys.executable, "-m", "omni_v28.brain", "--notice"], capture_output=True, text=True,
                             timeout=60, cwd=ROOT)
        self.assertEqual(out.stdout.strip(), legal.PLAIN)

    def test_a_governor_writes_it_beside_its_state(self):
        d = Path(tempfile.mkdtemp())
        err = io.StringIO()
        with redirect_stderr(err):
            N.announce("test", d / "state")
        self.assertIn(legal.PLAIN, err.getvalue())
        text = (d / "state" / "NOTICE.txt").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(legal.PLAIN) and text.rstrip().endswith("www.omni-compass.com"))
        self.assertIn(N.OWNER, text)


if __name__ == "__main__":
    unittest.main()
