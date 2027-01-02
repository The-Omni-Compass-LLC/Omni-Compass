# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring (tools/selfwire_v28.py): a knob sensed on the body becomes a wire, and a sensed wire is written only where
the operator signed it, with the arming key, for this cluster, in date, on the sensed tables exactly as signed."""
import csv
import json
import os
import stat
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import selfwire_v28 as S  # noqa: E402
from omni_v28 import guard  # noqa: E402


def sensed_dir(tmp):
    d = Path(tmp) / "sensed"
    d.mkdir()
    c = {"where": "Thing (things.example.io, v1) spec.workers", "object": "things.example.io", "field": "spec.workers",
         "type": "integer", "moves": "pace", "more_capacity_guess": "+", "native_value": 4,
         "range": {"low": 2, "high": 8}, "acts_now": True}
    w, o = S.to_wire(c)
    for name, cols, row in ((S.WIRES, S.WIRE_COLS, w), (S.OBJECTS, S.OBJECT_COLS, o)):
        with (d / name).open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=cols)
            wr.writeheader()
            wr.writerow(row)
    (d / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(d),
                                         "muscles": [{"muscle_id": w["muscle_id"], "result": "passed"}]}))
    # commissioned on the live body (nineteenth stamp: nothing is signed without it): an armed run's signed report, its
    # signed write log, and the measurement that shows the wire moving the body (a fixture: class S)
    key = guard.read_key(str(key_file(tmp)))
    chain = guard.Chain(d / S.CHAIN, key)
    chain.append({"muscle": w["muscle_id"], "to": "8", "expected": "4", "taken": True})
    chain.append({"muscle": w["muscle_id"], "to": "4", "expected": "8", "taken": True})
    row = {"lever": w["muscle_id"], "notch": "8", "refused": False, "repeats": 3, "missing": 0,
           "work": [0.1, 0.08, 0.12], "cost": [-0.05, -0.07, -0.03], "moved": True, "better": True}
    from omni_v28.commission import engine_sealed
    rep = {"tables_sha256": S.tables_sha(d), "engine": engine_sealed()[0], "cluster": "c1", "at": time.time(),
           "chain_sha": chain.prev,
           "moved": [w["muscle_id"]], "together": [], "moved_nothing": [], "not_screened": [],
           "result": {"screened": [row], "pairs": [], "moved": [w["muscle_id"]]}}
    rep["mac"] = guard.mac(key, S.canonical(rep))
    (d / S.COMMISSIONED).write_text(json.dumps(rep))
    return d, w["muscle_id"]


def key_file(tmp, name="arm.key"):
    p = Path(tmp) / name
    if p.exists():
        return p
    p.write_bytes(os.urandom(48).hex().encode())
    p.chmod(stat.S_IRUSR)
    return p


class Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class SelfWire(unittest.TestCase):
    def test_a_found_knob_becomes_a_wire_in_the_tables_own_columns(self):
        c = {"where": "ConfigMap ns/cfg key spec.a.b", "object": "ConfigMap ns/cfg", "field": "max.threads", "type": "number",
             "moves": "capacity", "more_capacity_guess": "+", "native_value": "16", "range": {"low": "8", "high": "32"},
             "acts_now": True, "resource": "configmaps", "namespace": "ns", "name": "cfg", "embed": ""}
        w, o = S.to_wire(c)
        self.assertEqual(w["field"], "{max.threads}")                      # a dotted key is one key
        self.assertEqual((w["native_default"], w["low"], w["high"], w["write_as"]), ("16", "stack x 0.5", "stack x 2", "string"))
        z, _ = S.to_wire({**c, "native_value": "0", "range": {"low": "0", "high": "1"}})
        self.assertEqual((z["low"], z["high"]), ("0", "1"))                 # at zero: the reader's range
        self.assertEqual((o["resource"], o["namespace"], o["name"], o["prefix"]), ("configmaps", "ns", "cfg", "data."))
        self.assertTrue(w["muscle_id"].startswith("B28-"))
        self.assertIsNone(S.to_wire({**c, "range": None}))                 # no range to move in: not wired

    def test_written_only_where_signed_for_this_cluster_in_date_on_the_same_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, mid = sensed_dir(tmp)
            k = key_file(tmp)
            self.assertEqual(S.signed_muscles(d, guard.read_key(str(k)), "c1")[0], set())     # no signature: watched
            S.sign(Args(out=str(d), key=str(k), cluster="c1", hours=1))
            ok, why = S.signed_muscles(d, guard.read_key(str(k)), "c1")
            self.assertEqual((ok, why), ({mid}, ""))
            self.assertEqual(S.signed_muscles(d, guard.read_key(str(k)), "c2")[0], set())     # another cluster
            other = key_file(tmp, "other.key")
            self.assertEqual(S.signed_muscles(d, guard.read_key(str(other)), "c1")[0], set())  # another key
            self.assertEqual(S.signed_muscles(d, guard.read_key(str(k)), "c1", now=time.time() + 2 * 3600)[0], set())
            with (d / S.WIRES).open("a") as f:                                                  # a table changed
                f.write("\n")
            ok, why = S.signed_muscles(d, guard.read_key(str(k)), "c1")
            self.assertEqual(ok, set())
            self.assertIn("differ", why)

    def test_a_signature_never_outlives_a_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, _ = sensed_dir(tmp)
            k = key_file(tmp)
            S.sign(Args(out=str(d), key=str(k), cluster="c1", hours=500))
            s = json.loads((d / S.SIGNED).read_text())
            self.assertLessEqual(s["not_after"], time.time() + 24 * 3600 + 5)

    def test_tables_changed_after_the_trial_cannot_be_signed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, _ = sensed_dir(tmp)
            k = key_file(tmp)
            with (d / S.OBJECTS).open("a") as f:
                f.write("\n")
            with self.assertRaises(SystemExit):
                S.sign(Args(out=str(d), key=str(k), cluster="c1", hours=1))

    def test_the_wire_layer_writes_a_found_wire_only_through_the_signature(self):
        src = (ROOT / "tools" / "wire_v28.py").read_text()
        self.assertIn("selfwire_v28.signed_muscles(SENSED", src)
        self.assertIn("SENSED_SIGNED is None or w[\"muscle_id\"] in SENSED_SIGNED", src)
        self.assertIn('"sensed" in managers', src)


if __name__ == "__main__":
    unittest.main()
