# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The outside audit's second pass on the nineteenth stamp (commit a608425, 2 January 2027): six further findings, each
reproduced here as reported, on modelled systems (class S). Every one of these failed on a608425."""
from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
import selfwire_v28 as S  # noqa: E402
from omni_v28 import commission as C  # noqa: E402
from omni_v28.commission_host import ChipPlug, LinuxPlug  # noqa: E402
from omni_v28.commission_kube import KubePlug  # noqa: E402
from test_commission_kube_v28 import Api  # noqa: E402
from test_selfwire_commission_v28 import setup as sensed_setup  # noqa: E402


def keyfile(d):
    p = Path(d) / "arm.key"
    if not p.exists():
        p.write_bytes(b"k" * 48)
        p.chmod(stat.S_IRUSR)
    return p


class Store:
    def __init__(self, **cfg):
        self.cfg = {k: str(v) for k, v in cfg.items()}
        self.writes = []

    def read(self, k):
        return self.cfg[k]

    def write(self, k, v, expect=None):
        self.writes.append((k, str(v)))
        self.cfg[k] = str(v)
        return True


class Findings2(unittest.TestCase):
    def test_1_a_plug_without_an_atomic_test_does_not_act_unless_granted_exclusive_control(self):
        self.assertTrue(KubePlug.atomic)
        self.assertFalse(LinuxPlug.atomic)
        self.assertFalse(ChipPlug.atomic)
        s = Store(x=1)
        lv = [{"lever": "x", "kind": "threads", "value": "1", "live": True}]
        out = C.screen(lv, s.read, s.write, lambda: {"work": 1.0, "cost": 1.0}, reps=2, pairs_k=0, atomic=False)
        self.assertIn("refused", out)
        self.assertEqual(s.writes, [])                                  # abstained: nothing written
        out = C.screen(lv, s.read, s.write, lambda: {"work": 1.0, "cost": 1.0}, reps=2, pairs_k=0, atomic=False,
                       exclusive=True)                                 # the operator grants sole control
        self.assertTrue(s.writes)

    def test_2_the_switch_is_read_at_the_moment_of_the_move(self):
        s = Store(x=1)
        off = {"v": False}

        def measure():
            off["v"] = True                                             # thrown while the native is being measured
            return {"work": 1.0, "cost": 1.0}

        lv = [{"lever": "x", "kind": "threads", "value": "1", "live": True}]
        with self.assertRaises(C.Stopped):
            C.screen(lv, s.read, s.write, measure, reps=2, pairs_k=0, stop=lambda: off["v"])
        self.assertEqual(s.writes, [])                                   # no move after the switch went OFF

    def test_3_one_lever_held_by_someone_else_does_not_leave_another_moved(self):
        s = Store(a=1, b=1)
        n = {"k": 0}

        def measure():
            n["k"] += 1
            if s.cfg["a"] == "2" and s.cfg["b"] == "2":
                s.cfg["a"] = "9"                                         # a foreign controller takes lever a
            return {"work": 100.0, "cost": 1.0}

        with self.assertRaises(C.Foreign):
            C.pair_test(s.read, s.write, measure, ("a", "1", "2"), ("b", "1", "2"), reps=1)
        self.assertEqual(s.cfg, {"a": "9", "b": "1"})                    # theirs stands; ours is back

    def test_4_a_declared_envelope_binds_every_write(self):
        s = Store(maxmemory=1024)
        lv = [{"lever": "maxmemory", "kind": "memory", "value": "1024", "live": True, "envelope": 1024,
               "notches": ["8192"]}]
        out = C.screen(lv, s.read, s.write, lambda: {"work": 1.0, "cost": 1.0}, reps=2, pairs_k=0)
        self.assertNotIn(("maxmemory", "8192"), s.writes)
        self.assertTrue(all(r.get("refused") for r in out["screened"]))
        lv2 = [{"lever": "t", "kind": "threads", "value": "4", "live": True, "envelope": 4, "notches": ["8"]}]
        s2 = Store(t=4)
        C.screen(lv2, s2.read, s2.write, lambda: {"work": 1.0, "cost": 1.0}, reps=2, pairs_k=0)
        self.assertEqual(s2.writes, [])

    def test_5_a_pair_proven_to_help_together_is_signed(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            sensed_setup(out)
            api = Api()
            n = {"k": 0}

            def measure():
                n["k"] += 1
                spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
                both = spec["minReplicas"] == 3 and spec["behavior"]["scaleDown"]["stabilizationWindowSeconds"] == 600
                w = (120.0 if both else 100.0) * (1 + 0.001 * (1 if n["k"] % 2 else -1))
                return {"work": w, "cost": 1.0 / w}

            k = keyfile(d)
            a = SimpleNamespace(out=str(out), kubectl="kubectl", feed="", window=0, reps=3, pairs=4, cost="nodes",
                                run=api, measure=measure, key=str(k), cluster="c1", stop=lambda: False)
            S.commission(a)
            S.sign(SimpleNamespace(out=str(out), key=str(k), cluster="c1", hours=1))
            signed = json.loads((out / S.SIGNED).read_text())["muscles"]
            self.assertEqual(sorted(signed), ["B28-down", "B28-min"])

    def test_6_commissioning_evidence_must_be_the_armed_runs_own_complete_and_in_date(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            sensed_setup(out)
            k = keyfile(d)
            (out / S.COMMISSIONED).write_text(json.dumps({"tables_sha256": S.tables_sha(out), "moved": ["B28-min"]}))
            with self.assertRaises(SystemExit):                          # a bare claim, no measurement, no signature
                S.sign(SimpleNamespace(out=str(out), key=str(k), cluster="c1", hours=1))
            self.assertFalse((out / S.SIGNED).exists())

    def test_6b_a_genuine_report_altered_by_one_claim_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            sensed_setup(out)
            api = Api()
            n = {"k": 0}

            def measure():
                n["k"] += 1
                spec = api.objs[("shop", "horizontalpodautoscaler", "web")]["spec"]
                w = 1000.0 * (1 + 0.001 * (1 if n["k"] % 2 else -1))
                return {"work": w, "cost": (4.0 + spec["minReplicas"]) / w}

            k = keyfile(d)
            S.commission(SimpleNamespace(out=str(out), kubectl="kubectl", feed="", window=0, reps=3, pairs=2,
                                         cost="nodes", run=api, measure=measure, key=str(k), cluster="c1",
                                         stop=lambda: False))
            rep = json.loads((out / S.COMMISSIONED).read_text())
            self.assertEqual(rep["moved"], ["B28-min"])
            rep["moved"] = ["B28-min", "B28-down"]                          # one claim added by hand
            (out / S.COMMISSIONED).write_text(json.dumps(rep))
            with self.assertRaises(SystemExit):
                S.sign(SimpleNamespace(out=str(out), key=str(k), cluster="c1", hours=1))
            with self.assertRaises(SystemExit):                              # and signing for another cluster
                rep["moved"] = ["B28-min"]
                (out / S.COMMISSIONED).write_text(json.dumps(rep))
                S.sign(SimpleNamespace(out=str(out), key=str(k), cluster="c2", hours=1))


class FromTheAuditsOwnBranch(unittest.TestCase):
    """Points the outside audit's own candidate (branch audit/v28-stamp19-hardening-20270101) caught beyond its report."""

    def test_no_infinite_or_undefined_value_is_stepped_written_or_read(self):
        self.assertEqual(C.notches("inf", "threads"), [])
        self.assertFalse(C.within({"kind": "threads", "value": "1"}, "inf"))
        self.assertFalse(C.good({"work": float("inf"), "cost": 1.0}))
        self.assertFalse(C.good({"work": 1.0, "cost": float("nan")}))

    def test_a_refused_write_is_never_repaired_over_someone_elses_value(self):
        class Racy(Store):
            def write(self, k, v, expect=None):
                self.writes.append((k, str(v)))
                self.cfg[k] = "9"                                        # refused; someone else set 9 meanwhile
                return False
        s = Racy(x=1)
        with self.assertRaises(C.Foreign):
            C.screen_lever(s.read, s.write, lambda: {"work": 1.0, "cost": 1.0}, "x", "1", "2", 2)
        self.assertEqual(s.cfg["x"], "9")
        self.assertEqual(s.writes, [("x", "2")])                         # no second write over the 9

    def test_a_kubernetes_write_names_what_it_expects_and_one_field_is_one_lever(self):
        p = KubePlug([{"lever": "a", "kind": "capacity", "resource": "hpa", "namespace": "n", "name": "w",
                       "pointer": "/spec/minReplicas"}], run=Api())
        with self.assertRaises(ValueError):
            p.write("a", "3")
        with self.assertRaises(ValueError):
            KubePlug([{"lever": "a", "kind": "capacity", "resource": "hpa", "namespace": "n", "name": "w",
                       "pointer": "/spec/minReplicas"},
                      {"lever": "b", "kind": "capacity", "resource": "hpa", "namespace": "n", "name": "w",
                       "pointer": "/spec/minReplicas"}], run=Api())

    def test_the_redis_audit_writes_nothing_without_sole_control(self):
        import lever_audit_v28 as R
        live, why = R.live_test(None, "hz", "10")                          # no server touched at all
        self.assertIsNone(live)
        self.assertIn("sole control", why)

    def test_commissioning_refuses_an_engine_whose_code_is_not_the_sealed_one(self):
        digest, bad = C.engine_sealed()
        self.assertEqual(bad, [])                                         # this checkout: sealed
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for f in C.ENGINE_FILES:
                (root / f).parent.mkdir(parents=True, exist_ok=True)
                (root / f).write_text("changed")
            (root / "OMNI_V28.json").write_text((ROOT / "OMNI_V28.json").read_text())
            self.assertEqual(sorted(C.engine_sealed(root)[1]), sorted(C.ENGINE_FILES))


if __name__ == "__main__":
    unittest.main()
