# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The organs (omni_v28/organs.py): the knobs the wires table gives the engine's proven governors go to them and to no one
else, and each organ is started with the wiring its receipts ran on."""
"""omni-v28, tenth stamp: a response-time breach sends a service to more pods only where its own application is slow
(run 51947525400 C: one body-wide breach lowered all 990 autoscalers' targets from 50% to 30% at once)."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_controller.controller import Controller  # noqa: E402


def bare(**a):
    c = Controller.__new__(Controller)
    c.a = SimpleNamespace(**a)
    return c


class AppSlow(unittest.TestCase):
    def test_only_the_slow_application_fails_up(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "apps.csv"
            f.write_text("t,step,app,demand_m,served_m,ready_pods,req_m,worst_rho,p95_ms,fail\n"
                         "1.0,0,boutique-001,100,100,3,300,0.5,200.0,0\n"
                         "1.0,0,boutique-002,100,100,3,300,0.5,800.0,0\n"
                         "2.0,0,boutique-001,100,100,3,300,0.5,250.0,0\n"
                         "2.0,0,boutique-002,100,100,3,300,0.5,900.0,0\n")
            c = bare(app_latency_file=str(f), slo_ms=500.0)
            apps = c._app_slow_now()
            self.assertEqual(apps, {"boutique-001": 250.0, "boutique-002": 900.0})   # the newest reading of each
            self.assertFalse(c._slow_here("boutique-001", apps))   # under the line: keeps its operator's target
            self.assertTrue(c._slow_here("boutique-002", apps))    # over the line: more pods
            self.assertTrue(c._slow_here("data-001", apps))        # no reading of its own: the one response time speaks

    def test_without_the_file_every_sensed_service_answers_as_before(self):
        c = bare(app_latency_file="", slo_ms=500.0)
        self.assertEqual(c._app_slow_now(), {})
        self.assertTrue(c._slow_here("boutique-001", {}))
        c = bare(app_latency_file="/nonexistent/apps.csv", slo_ms=500.0)
        self.assertEqual(c._app_slow_now(), {})
        self.assertTrue(c._slow_here("boutique-001", c._app_slow_now()))

    def test_the_organ_passes_each_applications_times_and_waits_out_a_long_hand_back(self):
        src = (ROOT / "omni_v28" / "organs.py").read_text()
        self.assertIn('"--app-latency-file", str(self.feed / "apps.csv")', src)
        from omni_v28 import organs
        self.assertGreaterEqual(organs.STOP_WAIT_S, 600)


if __name__ == "__main__":
    unittest.main()
