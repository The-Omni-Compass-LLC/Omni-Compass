# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every receipt on its own engine (tools/receipts_index.py): the page is what the records give, every benchmark the one
benchmark names is on it once, on the engine its record names, every LOSS is counted,."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import receipts_index  # noqa: E402


class ReceiptsIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = receipts_index.gather()
        cls.bench = json.loads((ROOT / "results" / "THE_BENCHMARK.json").read_text(encoding="utf-8"))

    def test_the_stored_page_is_what_the_records_give(self):
        self.assertEqual(receipts_index.main(["--check"]), 0)

    def test_every_benchmark_is_on_the_page_once_on_its_own_engine(self):
        want = Counter((r["benchmark"], r["engine"]) for rows in self.bench["places"].values() for r in rows)
        got = Counter((r["benchmark"], r["engine"]) for g in self.rec["groups"] for r in g["rows"])
        self.assertEqual(got, want)

    def test_every_loss_is_counted(self):
        want = sum(int((r.get("judged") or {}).get("LOSS", 0)) for rows in self.bench["places"].values() for r in rows)
        got = sum(r["judged"].get("LOSS", 0) for g in self.rec["groups"] for r in g["rows"])
        self.assertEqual(got, want)

    def test_the_counts_by_engine_add_up(self):
        self.assertEqual(sum(self.rec["receipts_by_engine"].values()), sum(len(g["rows"]) for g in self.rec["groups"]))

    def test_each_run_links_to_the_repository_that_made_it(self):
        from tools import repo
        here = sorted(repo._working_runs())
        self.assertTrue(here, "the KEDA head-to-head receipts made here are kept under evidence/keda/")
        for run in here:
            self.assertTrue(repo.run_url(run).startswith(repo.WORKING_URL + "/actions/runs/"), run)
        self.assertTrue(repo.run_url("43177138720").startswith(repo.URL + "/actions/runs/"), "an archive run (Azure) stays the archive's")
        page = receipts_index.OUT_MD.read_text(encoding="utf-8")
        for run in here:
            self.assertNotIn(f"{repo.URL}/actions/runs/{run})", page, "a run made here is never linked to the archive")

    def test_the_page_carries_the_notice_top_and_end(self):
        text = receipts_index.OUT_MD.read_text(encoding="utf-8").strip().splitlines()
        self.assertIn("All rights reserved", "\n".join(text[:5]))
        self.assertIn("www.omni-compass.com", text[-1])


if __name__ == "__main__":
    unittest.main()
