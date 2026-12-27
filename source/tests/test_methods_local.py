# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The rival methods' manager (standard/methods_local.py) against an in-memory API: it takes over the chosen services from
the HPA, writes every method's defaults into its ConfigMap, reads its parameters back every tick (what Omni-Compass writes
there takes effect, inside each parameter's range), and scales a service up when its use per copy is past the target and
down when it is under, within the HPA's own bounds. The wires table carries every method parameter it reads."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "standard"))
import methods_local as ML  # noqa: E402


class FakeApi:
    def __init__(self, svcs):
        self.hpas = {}
        self.deps = {}
        self.use = {}
        self.cms = {}
        self.writes = []
        for ns, name, replicas, use_cores in svcs:
            self.hpas[(ns, name)] = {"metadata": {"namespace": ns, "name": name},
                                     "spec": {"scaleTargetRef": {"kind": "Deployment", "name": name}, "minReplicas": 1, "maxReplicas": 10}}
            self.deps[(ns, name)] = {"metadata": {"namespace": ns, "name": name},
                                     "spec": {"replicas": replicas, "template": {"spec": {"containers": [
                                         {"resources": {"requests": {"cpu": "100m"}}}]}}}}
            self.use[(ns, name)] = use_cores

    def get(self, path):
        if path.startswith("/apis/autoscaling/v2/horizontalpodautoscalers"):
            return {"items": list(self.hpas.values())}
        if path.startswith("/apis/apps/v1/deployments"):
            return {"items": list(self.deps.values())}
        if path.startswith("/apis/metrics.k8s.io"):
            items = []
            for (ns, name), d in self.deps.items():
                n = d["spec"]["replicas"]
                for i in range(n):
                    items.append({"metadata": {"namespace": ns, "name": f"{name}-abc12-{i:05d}"},
                                  "containers": [{"usage": {"cpu": f"{int(self.use[(ns, name)] / n * 1e9)}n"}}]})
            return {"items": items}
        if "/configmaps/" in path:
            ns, name = path.split("/namespaces/")[1].split("/configmaps/")
            return self.cms[(ns, name)]
        raise KeyError(path)

    def post(self, path, body):
        if path.endswith("/configmaps"):
            self.cms[(body["metadata"]["namespace"], body["metadata"]["name"])] = body

    def patch(self, path, body):
        if path.endswith("/scale"):
            ns, name = path.split("/namespaces/")[1].split("/deployments/")
            name = name.split("/")[0]
            self.deps[(ns, name)]["spec"]["replicas"] = body["spec"]["replicas"]
            self.writes.append((ns, name, body["spec"]["replicas"]))
        elif "/configmaps/" in path:
            ns, name = path.split("/namespaces/")[1].split("/configmaps/")
            self.cms[(ns, name)]["data"].update(body["data"])

    def delete(self, path):
        ns = path.split("/namespaces/")[1].split("/")[0]
        name = path.rsplit("/", 1)[1]
        self.hpas.pop((ns, name), None)


class MethodsManager(unittest.TestCase):
    def manager(self, plan, svcs):
        api = FakeApi(svcs)
        out = Path(tempfile.mkdtemp(prefix="methods-"))
        return api, ML.Manager(api, plan, out, None)

    def test_takes_over_writes_defaults_and_scales_both_ways(self):
        # hot: 3 copies carrying 0.27 cores at 100m each (use 0.9 a copy); cool: 6 copies carrying 0.12 (use 0.2)
        api, m = self.manager({"share": 1.0, "seed": 3, "controllers": ["pi"]},
                              [("shop-000", "hot", 3, 0.27), ("shop-000", "cool", 6, 0.12)])
        m.take_over()
        self.assertEqual(api.hpas, {}, "every chosen service's HPA is handed over")
        data = api.cms[(ML.NS, ML.CM)]["data"]
        self.assertEqual(json.loads(data["pi"])["kp"], 0.3)
        self.assertIn("targets", data)
        for k in range(8):
            m.tick(15.0 * k, 15.0)
        self.assertGreater(api.deps[("shop-000", "hot")]["spec"]["replicas"], 3)
        self.assertLess(api.deps[("shop-000", "cool")]["spec"]["replicas"], 6)
        self.assertTrue(all(1 <= r <= 10 for _, _, r in api.writes))

    def test_what_omni_writes_in_the_configmap_takes_effect_inside_the_range(self):
        api, m = self.manager({"share": 1.0, "seed": 1, "controllers": ["pid"]}, [("a-000", "web", 4, 0.2)])
        m.take_over()
        doc = json.loads(api.cms[(ML.NS, ML.CM)]["data"]["pid"])
        doc["kp"] = 0.7
        doc["ki"] = 99.0                               # past its range: held at the range's top
        api.cms[(ML.NS, ML.CM)]["data"]["pid"] = json.dumps(doc)
        m.tick(0.0, 15.0)
        ctl = m.svcs[("a-000", "web")]["ctl"]
        self.assertEqual(ctl.p["kp"], 0.7)
        self.assertEqual(ctl.p["ki"], ctl.PARAMS["ki"][2])

    def test_a_share_hands_over_only_part_and_the_draw_is_the_seeds(self):
        svcs = [(f"s-{i:03d}", "web", 2, 0.1) for i in range(40)]
        _, m1 = self.manager({"share": 0.5, "seed": 7, "controllers": "all"}, svcs)
        _, m2 = self.manager({"share": 0.5, "seed": 7, "controllers": "all"}, svcs)
        m1.take_over()
        m2.take_over()
        self.assertTrue(5 < len(m1.svcs) < 35)
        self.assertEqual({k: v["method"] for k, v in m1.svcs.items()}, {k: v["method"] for k, v in m2.svcs.items()})

    def test_every_parameter_it_reads_is_a_wire(self):
        rows = list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))
        wired = {r["field"] for r in rows if r["body"] == "methods"}
        for name in ML.CONTROLLERS + ["adam", "utility_max"]:
            key = ML.method_key(name)
            cls = ML.Predictive if key == "predictive" else ML.RM.REGISTRY[key][2]
            for k, (d, lo, hi) in cls.PARAMS.items():
                if lo != hi:
                    self.assertIn(f"{key}.{k}", wired)
        objs = list(csv.DictReader((ROOT / "v28" / "wire_objects_v28.csv").open()))
        self.assertTrue(any(o["object"] == "rival methods ConfigMap" and o["namespace"] == ML.NS and o["name"] == ML.CM
                            and o["embed"] == "json" for o in objs))
        disc = list(csv.DictReader((ROOT / "v28" / "discovery_v28.csv").open()))
        self.assertTrue(any(d["manager"] == "methods" and d["pattern"] == f"{ML.NS}/{ML.CM}" for d in disc))


if __name__ == "__main__":
    unittest.main()
