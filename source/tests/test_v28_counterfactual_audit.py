# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only. See LICENSE, NOTICE and DISCLOSURES.md.
import unittest
from tools.v28_counterfactual_audit import aba, arms, inventory

class TestCounterfactual(unittest.TestCase):
    def test_native_upper_is_present(self):
        self.assertIn(("native_upper",8192,"native"),arms(1024,8192))
        self.assertEqual(len(arms(1024,8192)),5)
    def test_inventory_does_not_write_unknown_or_expose_values(self):
        rows=inventory({"hz":"10","password":"secret","io-threads":"4","maxmemory":"1024"})
        by={r["name"]:r for r in rows}
        self.assertEqual(by["hz"]["candidate"],"11")
        self.assertIsNone(by["io-threads"]["candidate"])
        self.assertNotIn("secret",str(rows))
    def test_aba_requires_readback_and_restores(self):
        box=["10"]
        def put(v): box[0]=v
        r=aba(lambda:box[0],put,lambda:{"errors":0},"11")
        self.assertEqual(box[0],"10")
        self.assertTrue(r["restored"])
        self.assertEqual(r["status"],"reversible_write_verified_effect_unqualified")
    def test_no_effect_is_not_qualified(self):
        r=aba(lambda:"10",lambda v:None,lambda:{"errors":0},"11")
        self.assertFalse(r["write_verified"])
        self.assertEqual(r["status"],"write_not_verified")
    def test_read_only_refusal_is_not_restoration_failure(self):
        def reject(v): raise PermissionError()
        r=aba(lambda:"10",reject,lambda:{"errors":0},"11")
        self.assertTrue(r["restored"])
        self.assertFalse(r["write_verified"])
    def test_restoration_failure_is_fatal(self):
        box=["10"]
        def put(v):
            if v=="11": box[0]=v
        with self.assertRaises(RuntimeError):
            aba(lambda:box[0],put,lambda:{"errors":0},"11")

if __name__=="__main__":
    unittest.main()
