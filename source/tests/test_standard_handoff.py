# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Regression tests for matched commissioning, controls and observations in the standard benchmark."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / sub) for sub in ("standard", "tests", "tools")]
from test_methods_local import FakeApi
import gov_summary_v28
import methods_local
import owners
import plant
import render
import run_arm
import score


class Cluster(FakeApi):
    def get(self, path):
        if path.startswith("/apis/apps/v1/deployments?"):
            return {"items": [d for d in self.deps.values()
                              if d["metadata"].get("labels", {}).get("omni.io/organism") == "standard"]}
        return super().get(path)

    def post(self, path, body):
        if path.endswith("/horizontalpodautoscalers"):
            key = body["metadata"]["namespace"], body["metadata"]["name"]
            self.hpas[key] = body
        else:
            super().post(path, body)


class Handoff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.api = Cluster([("shop", "web", 2, 0.19), ("shop", "cart", 2, 0.19)])
        self.m = methods_local.Manager(self.api, {"controllers": ["pi"], "share": 1}, self.out, None)
        self.addCleanup(self.m.events.close)
        for d in self.api.deps.values():
            d["kind"] = "Deployment"
            d["metadata"]["labels"] = {"existing": "kept"}
            render.Renderer.__new__(render.Renderer).place(d, "boutique", 1, "web")

    def test_selector_and_restore(self):
        self.m.take_over()
        self.assertEqual(len(self.m.svcs), 2)
        self.assertFalse(self.api.hpas)
        self.m.tick(5, 15)
        self.assertTrue(self.api.writes)
        self.m.restore()
        self.assertEqual(len(self.api.hpas), 2)
        self.assertFalse(self.m.svcs)
        self.assertEqual(self.api.deps["shop", "web"]["metadata"]["labels"]["existing"], "kept")

    def test_unlabelled_deployment_retains_all_hpas(self):
        self.api.deps["shop", "cart"]["metadata"].pop("labels")
        with self.assertRaises(RuntimeError):
            self.m.take_over()
        self.assertEqual(len(self.api.hpas), 2)

    def test_missing_cpu_is_not_zero(self):
        get = self.api.get
        self.api.get = lambda path: {"items": []} if "metrics.k8s.io" in path else get(path)
        with self.assertRaises(RuntimeError):
            self.m.take_over()
        self.assertEqual(len(self.api.hpas), 2)

    def test_partial_delete_restores(self):
        delete = self.api.delete
        def fail_second(path):
            if len(self.api.hpas) == 1:
                raise RuntimeError("denied")
            delete(path)
        self.api.delete = fail_second
        with self.assertRaisesRegex(RuntimeError, "denied"):
            self.m.take_over()
        self.assertEqual(len(self.api.hpas), 2)
        self.assertFalse(self.m.svcs)

    def test_reappearing_owner_blocks_writes(self):
        orig = dict(self.api.hpas)
        self.m.take_over()
        self.api.hpas.update(orig)
        with self.assertRaisesRegex(RuntimeError, "reclaimed"):
            self.m.tick(15, 15)
        self.assertFalse(self.api.writes)

    def test_owner_kinds_and_cpu_coupling(self):
        hpa = self.api.hpas["shop", "web"]
        vpa = {"metadata": {"namespace": "shop"}, "spec": {"targetRef": {"name": "cart"}}}
        items = {"hpa": [hpa, hpa], "verticalpodautoscalers.autoscaling.k8s.io": [vpa]}
        with patch.object(owners, "_items", side_effect=lambda k, e, kind: items.get(kind, [])), \
                patch.object(owners.subprocess, "run", return_value=Mock(returncode=0, stdout="")):
            c = owners.read("kubectl", methods={"shop/web": "pi", "shop/cart": "pid"})["copies"]
        self.assertEqual(len(c["two_setters"]), 2)
        self.assertEqual(len(c["cpu_coupling"]), 1)

    def test_cost_clock_starts_with_workload(self):
        self.m.take_over()
        self.m.tick(350, 15, plant_time=-10)
        self.assertIsNone(self.m.round_t0)
        self.m.tick(365, 15, plant_time=5)
        self.assertEqual(self.m.round_t0, 5)

    def test_keda_and_its_hpa_count_as_one(self):
        hpa = self.api.hpas["shop", "web"]
        hpa["metadata"]["ownerReferences"] = [{"kind": "ScaledObject"}]
        items = {"hpa": [hpa], "scaledobjects.keda.sh": [hpa]}
        with patch.object(owners, "_items", side_effect=lambda k, e, kind: items.get(kind, [])), \
                patch.object(owners.subprocess, "run", return_value=Mock(returncode=0, stdout="")):
            c = owners.read("kubectl", require_keda=True)["copies"]
        self.assertEqual(c["two_setters"], [])
        self.assertEqual(c["by_owner"], {"KEDA": 1})

    def test_split_governor_stops(self):
        self.assertEqual(run_arm.Group([Mock(poll=lambda: None), Mock(poll=lambda: 2)]).poll(), 2)

    def test_persistent_preexisting_failure(self):
        (self.out / "apps.csv").write_text("t,app,demand_m,worst_rho\n-200,x,2,inf\n-180,y,2,1\n-60,x,2,1\n")
        self.assertEqual(score.warmup_outages(self.out, 120), ["x"])

    def test_reject_different_method_owners(self):
        for arm in ("native", "omni"):
            (self.out / arm).mkdir()
            (self.out / arm / "methods_plan.json").write_text(json.dumps({"services": {arm: "pi"}}))
        report = self.out / "score.json"
        self.assertEqual(score.main([str(self.out), "--out", str(report)]), 1)
        self.assertFalse(json.loads(report.read_text())["summary"])

    def test_missing_latency(self):
        (self.out / "audit.jsonl").write_text(json.dumps({"decision": {"latency_p95_ms": None, "slo_clean": False}}))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            gov_summary_v28.organ_digest(self.out, None)
        self.assertIn("unavailable", buf.getvalue())
        self.assertNotIn("0-0 ms", buf.getvalue())

    def test_same_snapshot_keeps_real_outage(self):
        p = plant.Plant.__new__(plant.Plant)
        p.lock, p.nodes, p.svc_ready, p.t0, p.mult = threading.Lock(), {}, {}, 1, [[1.0]]
        pod = dict(svc="shop/web", role="web", app="shop", req=100, u100=10, trace=0, job=False,
                   phase="Running", node=None, ready=True)
        p.pods = {"one": pod}
        self.assertFalse(p.gauges(1)["unavailable"])
        pod["ready"] = False
        p.svc_ready = {"shop/web": 1}
        r = p.gauges(1)
        self.assertEqual(r["unavailable"][0]["service"], "shop/web")
        self.assertEqual(r["apps"]["shop"]["fail"], 1)


if __name__ == "__main__":
    unittest.main()
