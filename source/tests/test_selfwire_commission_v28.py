# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring's commission step (nineteenth stamp): between the dry-run and the operator's signature, every sensed wire
that passed the dry-run is moved on the live body; only the wires that move it are signed, the rest stay native. A
modelled API server and body (class S): a minimum-copies field that costs machines, a window that changes nothing, a
list-item field the step cannot screen yet."""
from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
import selfwire_v28 as S  # noqa: E402
from test_commission_kube_v28 import Api  # noqa: E402

WIRES = [{"muscle_id": "B28-min", "object": "sensed hpa shop/web", "field": "spec.minReplicas"},
         {"muscle_id": "B28-down", "object": "sensed hpa shop/web", "field": "spec.behavior.scaleDown.stabilizationWindowSeconds"},
         {"muscle_id": "B28-list", "object": "sensed hpa shop/web", "field": "spec.metrics[cpu].target.averageUtilization"}]
OBJ = {"object": "sensed hpa shop/web", "body": "sensed", "resource": "horizontalpodautoscaler", "namespace": "shop",
       "name": "web", "prefix": "", "embed": "", "key": ""}


def setup(out):
    with (out / S.WIRES).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=S.WIRE_COLS)
        w.writeheader()
        for r in WIRES:
            w.writerow({**{c: "" for c in S.WIRE_COLS}, **r})
    with (out / S.OBJECTS).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=S.OBJECT_COLS)
        w.writeheader()
        w.writerow(OBJ)
    (out / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(out),
                                           "muscles": [{"muscle_id": r["muscle_id"], "result": "passed"} for r in WIRES]}))


class Commission(unittest.TestCase):
    def test_only_the_wires_that_move_the_body_are_signed(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            setup(out)
            api = Api()
            n = {"k": 0}

            def measure():
                n["k"] += 1
                spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
                work = 1000.0 * (1.0 + 0.001 * (1 if n["k"] % 2 else -1))
                return {"work": work, "cost": (4.0 + spec["minReplicas"]) / work}

            key = out / "key"
            key.write_bytes(b"k" * 40)
            os.chmod(key, 0o400)
            a = SimpleNamespace(out=str(out), kubectl="kubectl", feed="", window=0, reps=3, pairs=2, cost="nodes",
                                run=api, measure=measure, key=str(key), cluster="test", stop=lambda: False)
            self.assertEqual(S.commission(a), 0)
            com = json.loads((out / S.COMMISSIONED).read_text())
            self.assertEqual(com["moved"], ["B28-min"])
            self.assertEqual(com["moved_nothing"], ["B28-down"])
            self.assertEqual([x["muscle_id"] for x in com["not_screened"]], ["B28-list"])
            spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
            self.assertEqual((spec["minReplicas"], spec["behavior"]["scaleDown"]["stabilizationWindowSeconds"]), (2, 300))
            S.sign(SimpleNamespace(out=str(out), key=str(key), cluster="test", hours=1))
            self.assertEqual(json.loads((out / S.SIGNED).read_text())["muscles"], ["B28-min"])
            with self.assertRaises(SystemExit):                      # signed: commissioning again is refused
                S.commission(a)

    def test_field_pointer(self):
        self.assertEqual(S.field_pointer("", "spec.behavior.scaleDown.stabilizationWindowSeconds"),
                         "/spec/behavior/scaleDown/stabilizationWindowSeconds")
        self.assertEqual(S.field_pointer("data.", "{max.connections}"), "/data/max.connections")
        self.assertIsNone(S.field_pointer("", "spec.metrics[cpu].target.averageUtilization"))
        self.assertIsNone(S.field_pointer("", "status.replicas"))


if __name__ == "__main__":
    unittest.main()
