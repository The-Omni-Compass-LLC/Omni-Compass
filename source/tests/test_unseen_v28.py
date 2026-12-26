# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring step 3 (tools/unseen_v28.py): on a stack it has never seen, it finds the knobs from what the cluster
publishes, sets the rest aside with a reason, proposes ranges inside the maker's limits, and only advises."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import unseen_v28 as U  # noqa: E402


def schema(props):
    return {"type": "object", "properties": {"spec": {"type": "object", "properties": props}}}


FACTS = {
    "crds": [{"name": "widgets.example.io", "kind": "Widget", "versions": [{"name": "v1", "served": True, "storage": True,
              "schema": schema({
                  "replicas": {"type": "integer", "minimum": 0, "description": "Desired number of pods."},
                  "maxUnavailable": {"x-kubernetes-int-or-string": True, "description": "Pods down during an update."},
                  "syncPeriod": {"type": "string", "format": "duration", "description": "How often it reconciles."},
                  "mode": {"type": "string", "enum": ["Fast", "Safe"], "description": "The batch scheduling mode."},
                  "enabled": {"type": "boolean", "description": "Turn the scaler on."},
                  "image": {"type": "string", "description": "The container image."},
                  "port": {"type": "integer", "description": "The port to serve on."},
                  "probe": {"type": "object", "properties": {"periodSeconds": {"type": "integer"}}},
                  "ttlSecondsAfterFinished": {"type": "integer"},
                  "weight": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Score weight."}})}]},
             {"name": "gadgets.example.io", "kind": "Gadget", "versions": [{"name": "v1", "served": True, "storage": True,
              "schema": schema({"parallelism": {"type": "integer"}})}]}],
    "objects": {"widgets.example.io": [{"namespace": "a", "name": "w1", "spec": {"replicas": 4, "maxUnavailable": "25%",
                                                                                "weight": 10}},
                                       {"namespace": "a", "name": "w2", "spec": {"replicas": 6, "maxUnavailable": "25%"}}],
                "gadgets.example.io": []},
    "controllers": [{"kind": "deployment", "namespace": "widget-system", "name": "widget-controller", "containers": [
        {"name": "manager", "image": "example/widget:1", "command": [], "env": [{"name": "WORKER_QPS", "value": "20"}],
         "args": ["--concurrent-syncs=5", "--metrics-port", "8080", "--leader-elect", "--resync-period=30s", "-v=2",
                  "--request-timeout=10s"]}]}],
    "configmaps": [{"namespace": "widget-system", "name": "widget-config",
                    "data": {"batchSize": "50", "logLevel": "3", "policy.yaml": "a: 1\nb: 2"}}],
}


class Unseen(unittest.TestCase):
    def setUp(self):
        self.rep = U.report(FACTS)
        self.by = {(c["object"], c["field"]): c for c in self.rep["candidates"]}

    def test_it_only_reads_and_advises(self):
        self.assertTrue(self.rep["read_only"] and self.rep["advice_only"])
        self.assertTrue(all(c["status"] == U.ADVICE for c in self.rep["candidates"]))

    def test_the_knobs_found_with_their_kind(self):
        w = "widgets.example.io"
        self.assertEqual(self.by[(w, "spec.replicas")]["moves"], "capacity")
        self.assertEqual(self.by[(w, "spec.maxUnavailable")]["moves"], "capacity")
        self.assertEqual(self.by[(w, "spec.syncPeriod")]["moves"], "pace")
        self.assertEqual(self.by[(w, "spec.weight")]["moves"], "placement")
        self.assertEqual(self.by[(w, "spec.mode")]["range"], {"choices": ["Fast", "Safe"]})

    def test_every_live_value_shown_and_the_range_from_them(self):
        r = self.by[("widgets.example.io", "spec.replicas")]
        self.assertIn("4 (a/w1)", r["native"])
        self.assertIn("6 (a/w2)", r["native"])
        self.assertEqual(r["range"], {"low": 3, "high": 12})           # half to twice the middle value (6)
        self.assertTrue(r["acts_now"])

    def test_a_share_stays_a_share(self):
        self.assertEqual(self.by[("widgets.example.io", "spec.maxUnavailable")]["range"], {"low": "12%", "high": "50%"})

    def test_the_makers_limits_hold(self):
        self.assertEqual(self.by[("widgets.example.io", "spec.weight")]["range"], {"low": 5, "high": 20})

    def test_set_aside_with_reasons(self):
        why = {a["where"].split(" spec.")[-1]: a["why"] for a in self.rep["set_aside"] if " spec." in a["where"]}
        self.assertTrue(why["enabled"].startswith("c:"))
        self.assertTrue(why["probe.periodSeconds"].startswith("a:"))
        self.assertTrue(why["port"].startswith("an identity"))
        self.assertTrue(why["ttlSecondsAfterFinished"].startswith("housekeeping"))
        self.assertNotIn(("widgets.example.io", "spec.image"), self.by)

    def test_a_type_with_no_object_waits(self):
        g = self.by[("gadgets.example.io", "spec.parallelism")]
        self.assertFalse(g["acts_now"])
        self.assertIsNone(g["range"])
        self.assertEqual(self.rep["waiting_for_an_object"], 1)

    def test_flags_variables_and_configmap_keys(self):
        ctl = "deployment widget-system/widget-controller"
        self.assertEqual(self.by[(ctl, "--concurrent-syncs")]["range"], {"low": "2", "high": "10"})
        self.assertEqual(self.by[(ctl, "--resync-period")]["range"], {"low": "15s", "high": "60s"})
        self.assertEqual(self.by[(ctl, "WORKER_QPS")]["moves"], "pace")
        self.assertNotIn((ctl, "--metrics-port"), self.by)
        self.assertNotIn((ctl, "--request-timeout"), self.by)        # failure handling
        self.assertNotIn((ctl, "--v"), self.by)
        cm = "ConfigMap widget-system/widget-config"
        self.assertIn((cm, "batchSize"), self.by)
        self.assertNotIn((cm, "logLevel"), self.by)
        self.assertNotIn((cm, "policy.yaml"), self.by)

    def test_what_the_tables_know_is_left_to_discovery(self):
        known_crds, _ = U.known()
        some = sorted(known_crds)[0]
        facts = dict(FACTS, crds=FACTS["crds"] + [{"name": some, "kind": "K", "versions": []}])
        rep = U.report(facts)
        self.assertEqual(rep["object_types"]["known_to_the_tables"], 1)


if __name__ == "__main__":
    unittest.main()
