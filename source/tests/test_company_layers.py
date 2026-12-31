# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The company layer's limit range gives default requests only (preregistration 6x). With a default limit of 1 core and
1 GiB, a store that asks for more than that and sets no limit of its own was refused by the API server (a request above its
limit is invalid), in both arms of the stamp-15 runs; its application then never had a ready copy."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "standard"))

import render  # noqa: E402


def milli_mem(q: str) -> int:
    units = {"Ki": 1 << 10, "Mi": 1 << 20, "Gi": 1 << 30}
    for u, f in units.items():
        if q.endswith(u):
            return int(float(q[:-2]) * f)
    return int(q)


def admit(container: dict, limit_range: dict) -> bool:
    """What the API server does with a container under a LimitRange: fill the missing requests and limits from the
    defaults, then refuse a request above its limit."""
    lim = limit_range["spec"]["limits"][0]
    res = container.setdefault("resources", {})
    req, cap = dict(res.get("requests", {})), dict(res.get("limits", {}))
    for k, v in lim.get("default", {}).items():
        cap.setdefault(k, v)
    for k, v in lim.get("defaultRequest", {}).items():
        req.setdefault(k, cap.get(k, v))
    if "cpu" in req and "cpu" in cap and render.milli(req["cpu"]) > render.milli(cap["cpu"]):
        return False
    if "memory" in req and "memory" in cap and milli_mem(req["memory"]) > milli_mem(cap["memory"]):
        return False
    return True


class CompanyLimitRange(unittest.TestCase):
    def setUp(self):
        objs = render.company_namespace_objects("team-a", [])
        self.lr = [o for o in objs if o["kind"] == "LimitRange"][0]

    def test_default_requests_only(self):
        lim = self.lr["spec"]["limits"][0]
        self.assertEqual(lim["defaultRequest"], {"cpu": "100m", "memory": "128Mi"})
        self.assertNotIn("default", lim)
        self.assertNotIn("max", lim)

    def test_a_large_store_with_no_limit_of_its_own_is_admitted(self):
        store = {"name": "db", "resources": {"requests": {"cpu": "2", "memory": "4Gi"}}}
        self.assertTrue(admit(store, self.lr))
        old = {"spec": {"limits": [{"type": "Container", "defaultRequest": {"cpu": "100m", "memory": "128Mi"},
                                    "default": {"cpu": "1", "memory": "1Gi"}}]}}
        self.assertFalse(admit({"name": "db", "resources": {"requests": {"cpu": "2", "memory": "4Gi"}}}, old))

    def test_a_container_with_no_sizes_gets_the_default_request(self):
        c = {"name": "x"}
        self.assertTrue(admit(c, self.lr))


if __name__ == "__main__":
    unittest.main()
