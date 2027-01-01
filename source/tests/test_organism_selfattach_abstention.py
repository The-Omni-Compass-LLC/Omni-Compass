# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Regression: a rejected self-attachment cannot use the historical hand wire."""
import unittest
from tools.organism_selfattach_v28 import organism_pair


class TestOrganismAbstention(unittest.TestCase):
    def test_rejected_wire_is_native_even_when_hand_wire_can_move(self):
        row = dict(muscle_id="161", family_id="11", family="AI Inference Serving",
                   muscle="model_replicas", realm="compute_ai_cloud",
                   realms="compute_ai_cloud", template="compute_pool", preset="gpu", knob="power")
        result = organism_pair(("tower", [row], {"161": None}, 47))
        self.assertEqual(result["self_native"], 1)
        self.assertGreater(result["writes"]["hand"], 0)
        self.assertEqual(result["writes"]["self"], 0)
        for key in ("primary", "work", "energy", "viol_pp"):
            self.assertEqual(result["self"][key], 0.0)
        self.assertTrue(all(result["restore_ok"]))


if __name__ == "__main__":
    unittest.main()
