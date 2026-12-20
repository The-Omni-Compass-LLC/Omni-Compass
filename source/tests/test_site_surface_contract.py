# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Check the website contract against exact source rows and proposed pricing."""
import json
from pathlib import Path
import unittest

from tools.site_surface_contract import ROOT, OUT, PUBLISHER, REQUIRED_IDS, SURFACES, build_contract


class WebsiteSurfaceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = build_contract()
        cls.published = json.loads(OUT.read_text(encoding="utf-8"))

    def test_published_contract_is_current(self):
        self.assertEqual(self.published, self.contract)
        self.assertEqual(self.published["publisher"], PUBLISHER)
        self.assertEqual(len(self.published["claims"]), len(REQUIRED_IDS))

    def test_every_page_and_spoken_reading_uses_receipt_only(self):
        ids = {row["id"] for row in self.published["claims"]}
        self.assertEqual(set(self.published["surfaces"]), set(SURFACES))
        for surface, keys in self.published["surfaces"].items():
            with self.subTest(surface=surface):
                self.assertTrue(set(keys) <= ids)
        self.assertIn("named paired-run receipt",
                      self.published["virtual_guide_scripts"]["where_numbers_come_from"])
        self.assertIn("not a whole-system bill reduction",
                      self.published["virtual_guide_scripts"]["where_numbers_come_from"])
        self.assertIn("adverse results", self.published["evidence_rule"])
        self.assertIn("could not be read", self.published["unavailable_message"])
        for row in self.published["claims"]:
            with self.subTest(claim=row["id"]):
                self.assertTrue(row["sentence"])
                self.assertIn(row["evidence_class"], ("L", "P"))
                self.assertTrue((ROOT / row["receipt"].split(" (")[0]).exists())

    def test_cloud_efficiency_and_spending_share_a_meter_and_stay_together(self):
        cloud = {"cloud_work_per_dollar": "work per dollar", "cloud_bill": "compute bill"}
        for surface, ids in self.published["surfaces"].items():
            if set(ids) & cloud.keys() or surface in {"homepage.hero", "homepage.ticker", "virtual_tour", "virtual_guide"}:
                self.assertTrue(cloud.keys() <= set(ids), surface)
        claims = {row["id"]: row for row in self.published["claims"]}
        meter = json.loads((ROOT / "results/live/V26_AKS_WORK_METER.json").read_text())
        for key, prefix in cloud.items():
            claim = claims[key]
            self.assertEqual(claim["receipt"], "results/live/V26_AKS_WORK_METER.md")
            self.assertEqual({r["engine"].split()[0] for r in meter["runs"]}, {claim["engine"]})
            row, = [v for k, v in meter["rows"].items() if k.startswith(prefix)]
            avg = sum(r["omni"] / r["native"] - 1 for r in row["runs"]) * 100 / 3
            self.assertEqual(claim["value_pct"], round(avg, 1))
            self.assertIn(f"{avg:.1f}%", claim["sentence"])

    def test_pricing_is_a_proposal_not_measurement(self):
        proposal = self.published["commercial_proposal"]
        self.assertEqual(proposal["status"], "proposed_not_executed")
        self.assertEqual(proposal["savings_participation_rate"], .25)
        self.assertEqual(proposal["hardware_embedding_royalty_rate"], .05)
        self.assertIn("defined by signed agreement", proposal["royalty_base"])
        for phrase in ("hardware", "bill", "cost"):
            self.assertNotIn("20% reduction in " + phrase,
                             self.published["product_definition"])


if __name__ == "__main__":
    unittest.main()

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
