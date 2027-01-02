# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twenty-fourth stamp: the six-state organ in the self-wiring. An autoscaler whose floor or ceiling of copies
commissioning proved moves the live body is signed to the engine's Kubernetes governor (the Governor of
omnicompass/adapter.py over the six-state core omnicompass/core.py); the arming key signs the list, so an autoscaler
added to or taken from it breaks the signature; the organ runs on exactly those autoscalers with every muscle but the
copies left native, under the brain's switch; the signed floor and ceiling it takes over leave the ladder brain; both
governors read the grant the same way; and the organ's record lets the core be replayed against the live body."""
from __future__ import annotations

import csv
import io
import json
import os
import random
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))

import selfwire_v28 as S  # noqa: E402
import six_state_live_v28 as L  # noqa: E402
import wire_v28 as W  # noqa: E402
from omni_v28 import guard  # noqa: E402
from omni_v28 import organs as O  # noqa: E402


def key_file(tmp, name="arm.key"):
    p = Path(tmp) / name
    if not p.exists():
        p.write_bytes(os.urandom(48).hex().encode())
        p.chmod(stat.S_IRUSR)
    return p


def hpa_dir(tmp, moved=True):
    """The autoscaler type's floor and ceiling of copies sensed (a wire over the whole type) and commissioned on the
    live autoscaler shop/web: the floor moved the body (when moved), the ceiling did not. A fixture (class S)."""
    d = Path(tmp) / "sensed"
    d.mkdir()
    rows = [S.to_wire({"where": f"HorizontalPodAutoscaler (horizontalpodautoscalers.autoscaling, v2) {f}",
                       "object": "horizontalpodautoscalers.autoscaling", "field": f, "type": "integer", "moves": "capacity",
                       "more_capacity_guess": "+", "native_value": n, "range": {"low": 1, "high": 20}, "acts_now": True})
            for f, n in (("spec.minReplicas", 2), ("spec.maxReplicas", 10))]
    for name, cols, k in ((S.WIRES, S.WIRE_COLS, 0), (S.OBJECTS, S.OBJECT_COLS, 1)):
        with (d / name).open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=cols)
            wr.writeheader()
            seen = set()
            for r in rows:
                if json.dumps(r[k], sort_keys=True) not in seen:
                    seen.add(json.dumps(r[k], sort_keys=True))
                    wr.writerow(r[k])
    mn, mx = rows[0][0]["muscle_id"], rows[1][0]["muscle_id"]
    (d / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(d),
                                         "muscles": [{"muscle_id": m, "result": "passed"} for m in (mn, mx)]}))
    key = guard.read_key(str(key_file(tmp)))
    chain = guard.Chain(d / S.CHAIN, key)
    chain.append({"commissioning": "start"})
    good = {"refused": False, "repeats": 3, "missing": 0, "work": [0.1, 0.05, 0.15], "cost": None, "moved": moved}
    flat = {"refused": False, "repeats": 3, "missing": 0, "work": [0.0, -0.01, 0.01], "cost": [0.0, -0.01, 0.01],
            "moved": False}
    screened = [dict(good, lever=f"{mn}@shop/web", notch="3"), dict(flat, lever=f"{mx}@shop/web", notch="20")]
    from omni_v28.commission import engine_sealed
    rep = {"tables_sha256": S.tables_sha(d), "engine": engine_sealed()[0], "cluster": "c1", "at": time.time(),
           "chain_sha": chain.prev, "moved": [mn] if moved else [], "together": [], "moved_nothing": [mx] if moved else [mn, mx],
           "not_screened": [], "result": {"screened": screened, "pairs": [], "moved": [f"{mn}@shop/web"] if moved else []}}
    rep["mac"] = guard.mac(key, S.canonical(rep))
    (d / S.COMMISSIONED).write_text(json.dumps(rep))
    return d, mn, mx


def sign(d, tmp, **kw):
    with redirect_stdout(io.StringIO()):
        S.sign(SimpleNamespace(out=str(d), key=str(key_file(tmp)), cluster="c1", hours=1, **kw))
    return json.loads((d / S.SIGNED).read_text())


class Grant(unittest.TestCase):
    def test_an_autoscaler_whose_copies_moved_the_body_is_signed_to_the_organ(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, mn, _ = hpa_dir(tmp)
            s = sign(d, tmp)
            self.assertEqual((s["muscles"], s["organs"]), ([mn], {"k8s": ["shop/web"]}))
            k = guard.read_key(str(key_file(tmp)))
            self.assertEqual(S.signed_full(d, k, "c1"), ({mn}, [], {"k8s": ["shop/web"]}, ""))

    def test_nothing_moved_no_grant_and_the_operator_may_decline(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, _, _ = hpa_dir(tmp, moved=False)
            self.assertEqual(sign(d, tmp)["organs"], {})
        with tempfile.TemporaryDirectory() as tmp:
            d, mn, _ = hpa_dir(tmp)
            s = sign(d, tmp, no_organs=True)
            self.assertEqual(s["organs"], {})
            self.assertEqual(S.signed_full(d, guard.read_key(str(key_file(tmp))), "c1")[:3], ({mn}, [], {}))

    def test_no_one_can_add_take_or_forge_an_autoscaler_in_the_grant(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, mn, _ = hpa_dir(tmp)
            s = sign(d, tmp)
            k = guard.read_key(str(key_file(tmp)))
            for organs, said in (({"k8s": ["shop/web", "prod/db"]}, "does not verify"), ({}, "does not verify"),
                                 ({"k8s": []}, "does not verify"), ({"k8s": ["Shop/Web"]}, "malformed"),
                                 ({"k8s": ["shop/web/x"]}, "malformed"), ({"k8s": ["shop/web", "shop/web"]}, "malformed"),
                                 ({"chip": ["0"]}, "malformed"), ({"k8s": "shop/web"}, "malformed")):
                (d / S.SIGNED).write_text(json.dumps(s | {"organs": organs}))
                ok, joint, og, why = S.signed_full(d, k, "c1")
                self.assertEqual((ok, og), (set(), {}), organs)
                self.assertIn(said, why, organs)
            (d / S.SIGNED).write_text(json.dumps(s | {"muscles": [], "organs": {"k8s": ["shop/web"]}}))
            self.assertIn("no signed floor or ceiling", S.signed_full(d, k, "c1")[3])


class TheOrgan(unittest.TestCase):
    def granted_wires(self, tmp):
        d, mn, mx = hpa_dir(tmp)
        sign(d, tmp)
        saved = (W.SENSED, W.SENSED_SIGNED, W.SENSED_JOINT, W.SENSED_ORGANS)
        W.SENSED = d
        try:
            with redirect_stdout(io.StringIO()):
                W.set_sensed_signed(str(key_file(tmp)), "c1")
            with (d / S.WIRES).open() as f:
                rows = list(csv.DictReader(f))
            wires = [w for w in rows if w["muscle_id"] in W.SENSED_SIGNED] + W.organ_rows(W.SENSED_ORGANS)
        finally:
            W.SENSED, W.SENSED_SIGNED, W.SENSED_JOINT, W.SENSED_ORGANS = saved
        return d, mn, mx, wires

    def test_the_signed_autoscaler_is_the_organs_and_leaves_the_brain(self):
        # the twenty-fifth stamp: the floor wire stays the brain's, and leaves it on the signed autoscaler only
        with tempfile.TemporaryDirectory() as tmp:
            _, mn, _, wires = self.granted_wires(tmp)
            brain, organs = O.split(wires)
            self.assertEqual([w["muscle_id"] for w in brain], [mn])
            self.assertEqual([w["organ_hpa"] for w in organs["k8s"]], ["shop/web"])
            floor = next(w for w in wires if w["muscle_id"] == mn)
            self.assertTrue(O.covered(floor))
            saved = (W.SENSED_ORGANS, W.ORGANS_ON)
            try:
                W.SENSED_ORGANS, W.ORGANS_ON = {"k8s": ["shop/web"]}, True
                self.assertTrue(W.organ_holds(floor, {"metadata": {"namespace": "shop", "name": "web"}}))
                self.assertFalse(W.organ_holds(floor, {"metadata": {"namespace": "shop", "name": "other"}}))
                W.ORGANS_ON = False
                self.assertFalse(W.organ_holds(floor, {"metadata": {"namespace": "shop", "name": "web"}}))
            finally:
                W.SENSED_ORGANS, W.ORGANS_ON = saved

    def test_the_organ_writes_only_the_copies_of_the_signed_autoscalers(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, _, wires = self.granted_wires(tmp)
            _, organs = O.split(wires)
            org = O.KubeOrgan(tmp, organs["k8s"], "kubectl", Path(tmp) / "feed")
            hpas = {"items": [
                {"metadata": {"namespace": "shop", "name": "web"}, "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "web-app"}}},
                {"metadata": {"namespace": "shop", "name": "other"}, "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "other"}}},
                {"metadata": {"namespace": "prod", "name": "web"}, "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "web"}}}]}
            org._get = lambda *args: json.dumps(hpas)
            self.assertEqual(org.sensed(), ["shop/web-app"])                      # exactly the signed one
            (run, restore), = org.commands(True)
            self.assertEqual(run[run.index("--mode") + 1], "target")
            self.assertEqual(run[run.index("--law") + 1], "governor")            # the six-state Governor's own law
            self.assertEqual(run[run.index("--native") + 1], O.NATIVE_BUT_COPIES)
            self.assertNotIn("--node-scale-cmd", run)                             # no machine lever
            self.assertNotIn("--cap-deployments", run)                            # no pod resized
            self.assertEqual(run[run.index("--sensed") + 1], "shop/web-app")
            self.assertEqual(restore[-3:], ["--mode", "target", "--restore-only"])
            (watch, _), = org.commands(False)
            self.assertEqual(watch[watch.index("--mode") + 1], "observe")

    def test_every_muscle_but_the_copies_is_native(self):
        from omni_controller.controller import MUSCLES, native_muscles
        self.assertEqual(native_muscles(O.NATIVE_BUT_COPIES), frozenset(MUSCLES) - {"replicas"})

    def test_the_organs_supervisor_verifies_the_grant_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, _, _ = hpa_dir(tmp)
            sign(d, tmp)
            saved = (W.SENSED, W.SENSED_SIGNED, W.SENSED_JOINT, W.SENSED_ORGANS)
            try:
                buf = io.StringIO()
                with redirect_stdout(buf):
                    O.run(["plan", "--state", tmp, "--feed", tmp, "--managers", "sensed", "--sensed", str(d),
                           "--arm-key", str(key_file(tmp)), "--cluster", "c1"])
                plan = json.loads(buf.getvalue().strip().splitlines()[-1])
                self.assertEqual(len(plan.get("k8s", [])), 1)
                buf = io.StringIO()
                with redirect_stdout(buf):                                          # another cluster: no grant
                    O.run(["plan", "--state", tmp, "--feed", tmp, "--managers", "sensed", "--sensed", str(d),
                           "--arm-key", str(key_file(tmp)), "--cluster", "elsewhere"])
                self.assertEqual(json.loads(buf.getvalue().strip().splitlines()[-1]), {})
            finally:
                W.SENSED, W.SENSED_SIGNED, W.SENSED_JOINT, W.SENSED_ORGANS = saved

    def test_the_governor_drops_the_organ_rows_when_the_organs_are_off(self):
        src = (ROOT / "tools" / "govern_v28.py").read_text()
        self.assertIn('[w for w in wires if w.get("group") != O.ORGAN_GROUP], {})', src)

    def test_the_constants_are_one(self):
        self.assertEqual((O.ORGAN_HPA_TYPE, O.ORGAN_FIELDS), (S.ORGAN_HPA_TYPE, S.ORGAN_FIELDS))
        self.assertEqual((W.ORGAN_HPA_TYPE, W.ORGAN_FIELDS), (S.ORGAN_HPA_TYPE, S.ORGAN_FIELDS))
        self.assertEqual(O.ORGAN_GROUP, W.ORGAN_GROUP)
        cpp = (ROOT / "cpp" / "v28" / "omni_wire.cpp").read_text()
        self.assertIn('const std::string ORGAN_HPA_TYPE = "sensed horizontalpodautoscalers.autoscaling";', cpp)
        self.assertIn('f == "spec.minReplicas" || f == "spec.maxReplicas"', cpp)


class SixStatesLive(unittest.TestCase):
    def test_the_replay_reproduces_the_organs_six_states(self):
        from omnicompass.adapter import Governor, mode_law, OBSERVE
        g = Governor(law=mode_law("fleet"), period_s=60.0)
        g.set_mode(OBSERVE)
        rng, lines = random.Random(24), []
        for _ in range(30):
            obs = {"queue_ratio": max(0.0, rng.gauss(0.2, 0.1)), "load_ratio": rng.uniform(0.3, 1.1), "power_stress": 0.0,
                   "thermal": 0.0, "network_stress": 0.0, "drift_ratio": rng.uniform(0, 0.2), "stale": 0.0,
                   "security_block": 0.0, "slo_clean": True}
            xb, tb = g.x, g.t
            g.step(obs, 0)
            lines.append(json.dumps({"decision": {"six_states": {"before": {k: getattr(xb, k) for k in L.SIX},
                                                                "after": {k: getattr(g.x, k) for k in L.SIX},
                                                                "t_before": tb, "period_s": 60.0, "observed": obs}}}))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "audit.jsonl"
            p.write_text("\n".join(lines + ['{"write": ["kubectl", "patch"]}', "not json"]) + "\n")
            res = L.check(L.records(p))
        self.assertTrue(res["replay_reproduces"])
        self.assertEqual((res["decisions"], res["forecast_steps"]), (30, 29))
        self.assertEqual(set(res["per_state"]), {"E", "U", "I_U", "S", "B"})
        self.assertIn("too few", L.check([])["reading"])

    def test_the_organ_records_all_six_states_and_its_meters(self):
        src = (ROOT / "omni_controller" / "controller.py").read_text()
        self.assertIn('SIX = ("E", "U", "I_U", "S", "B", "B_dot")', src)
        self.assertIn('"six_states": {"before": {k: getattr(x_before, k) for k in SIX},', src)


class Twins(unittest.TestCase):
    def test_both_governors_read_the_grant_the_same(self):
        from test_stamp21_v28 import cpp_binary
        exe = cpp_binary()
        if exe is None:
            self.skipTest("no C++ compiler here")
        rng = random.Random(2424)
        names = ["shop/web", "prod/db-1", "a.b/c-d", "Shop/web", "x/", "/y", "a/b/c", "-a/b", "a/b-", "ns/n.e"]
        valid = ["shop/web", "prod/db-1", "a.b/c-d", "ns/n.e", "default/php-apache", "k/v"]
        cases = []
        for n in range(300):
            og = rng.choice([None, {}, {"k8s": []}, {"k8s": rng.sample(names, rng.randint(1, 3))},
                             {"k8s": rng.sample(valid, rng.randint(1, 4))}, {"k8s": rng.sample(valid, rng.randint(1, 4))},
                             {"k8s": ["shop/web", "shop/web"]}, {"chip": ["0"]}, {"k8s": "shop/web"}, [], "x"])
            cases.append({"muscles": ["B28-a", "B28-b"], "joint": [], "cluster": "c1", "not_after": 1700000000 + n,
                          "sha": "cd" * 32, "entries": [], "covered": rng.random() < 0.8,
                          **({} if og is None else {"organs": og})})
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cases.json"
            p.write_text(json.dumps(cases))
            r = subprocess.run([str(exe), "--joint-test", str(p)], capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        out = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
        self.assertEqual(len(out), len(cases))
        granted = 0
        for cs, c in zip(cases, out):
            og = cs.get("organs", {})
            why = S.organs_problem(og, ["x"] if cs["covered"] else [])
            text = S.sign_text("c1", cs["not_after"], cs["sha"], cs["muscles"], [], {} if why else og)
            self.assertEqual((c["organ_problem"], c["text"]), (why, text), json.dumps(cs))
            granted += 1 if not why and og and og.get("k8s") else 0
        self.assertGreater(granted, 30)


if __name__ == "__main__":
    unittest.main()
