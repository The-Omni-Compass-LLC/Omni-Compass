# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Kubernetes plug of the commissioning mechanism (nineteenth stamp), against a modelled API server (class S):
reads a field, writes it only through a JSON patch that tests the value first (a field changed underneath is refused by
the server), accepts only /spec and /data fields, and the whole screen runs through it and hands every field back."""
from __future__ import annotations

import copy
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28 import commission as C  # noqa: E402
from omni_v28.commission_kube import KubePlug, at, feed_window  # noqa: E402


class Api:
    """kubectl get/patch over in-memory objects; a JSON patch's test op is honoured as the API server does."""

    def __init__(self):
        self.objs = {("shop", "horizontalpodautoscaler", "web"): {"spec": {"minReplicas": 2, "maxReplicas": 20,
                     "behavior": {"scaleDown": {"stabilizationWindowSeconds": 300}}}, "status": {"currentReplicas": 3}}}
        self.before_patch = None

    def __call__(self, args, **kw):
        if args[1] == "get" and "-A" in args:              # kubectl get RESOURCE -A -o json
            items = [{"metadata": {"namespace": n, "name": m}, **o} for (n, r, m), o in self.objs.items() if r == args[2]]
            return SimpleNamespace(returncode=0, stdout=json.dumps({"items": items}), stderr="")
        ns, verb, res, name = args[2], args[3], args[4], args[5]
        o = self.objs[(ns, res, name)]
        if verb == "get":
            return SimpleNamespace(returncode=0, stdout=json.dumps(o), stderr="")
        if self.before_patch:
            self.before_patch(o)
        ops = json.loads(args[args.index("-p") + 1])
        new = copy.deepcopy(o)
        for op in ops:
            parts = op["path"].split("/")[1:]
            parent = at(new, "/" + "/".join(parts[:-1])) if len(parts) > 1 else new
            if op["op"] == "test" and parent[parts[-1]] != op["value"]:
                return SimpleNamespace(returncode=1, stdout="", stderr="test failed")
            if op["op"] == "replace":
                parent[parts[-1]] = op["value"]
        self.objs[(ns, res, name)] = new
        return SimpleNamespace(returncode=0, stdout="", stderr="")


KNOBS = [{"lever": "web.min", "kind": "capacity", "resource": "horizontalpodautoscaler", "namespace": "shop",
          "name": "web", "pointer": "/spec/minReplicas"},
         {"lever": "web.down", "kind": "pacing", "resource": "horizontalpodautoscaler", "namespace": "shop",
          "name": "web", "pointer": "/spec/behavior/scaleDown/stabilizationWindowSeconds"}]


class Plug(unittest.TestCase):
    def test_read_write_and_the_test_op(self):
        api = Api()
        p = KubePlug(KNOBS, run=api)
        self.assertEqual(p.read("web.min"), "2")
        self.assertTrue(p.write("web.min", "3", "2"))
        self.assertEqual(api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]["minReplicas"], 3)   # a number
        # another controller changes the field between our read and our patch: the server refuses the patch
        api.before_patch = lambda o: o["spec"].__setitem__("minReplicas", 7)
        self.assertFalse(p.write("web.min", "4", "3"))
        self.assertEqual(api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]["minReplicas"], 7)

    def test_only_spec_or_data_fields(self):
        with self.assertRaises(ValueError):
            KubePlug([dict(KNOBS[0], pointer="/status/currentReplicas")], run=Api())

    def test_the_screen_through_the_plug_hands_every_field_back(self):
        api = Api()
        p = KubePlug(KNOBS, run=api)
        state = {"n": 0}

        def measure():                      # the body: more minimum copies cost machines and do no more work
            state["n"] += 1
            spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
            work = 1000.0 * (1.0 + 0.001 * (1 if state["n"] % 2 else -1))
            return {"work": work, "cost": (4.0 + spec["minReplicas"]) / work}

        out = C.screen(p.levers(), p.read, p.write, measure, reps=3, pairs_k=2, kinds=("capacity", "pacing"))
        self.assertIn("web.min", out["moved"])
        self.assertNotIn("web.down", out["moved"])
        up = next(x for x in out["screened"] if x["lever"] == "web.min" and x["notch"] == "3")
        self.assertGreater(up["cost"][1], 0.0)                                   # one more copy: cost up, clear of noise
        spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
        self.assertEqual((spec["minReplicas"], spec["behavior"]["scaleDown"]["stabilizationWindowSeconds"]), (2, 300))


class Feed(unittest.TestCase):
    def test_a_window_reads_the_rows_added_during_it(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "feed.csv"
            f.write_text("t,work,nodes\n0,100,5\n")

            def sleep(_):
                with f.open("a") as g:
                    g.write("1,200,4\n2,300,6\n")
            m = feed_window(f, 60, sleep=sleep)
            self.assertAlmostEqual(m["work"], 250.0)
            self.assertAlmostEqual(m["cost"], 10.0 / 500.0)


if __name__ == "__main__":
    unittest.main()
