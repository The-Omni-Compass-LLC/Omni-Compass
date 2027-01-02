# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twenty-fifth stamp: commissioning has its C++ twin (cpp/v28/commission.hpp), and building the twin showed three
things the Python original did wrong, now put right in both. A write the system reports refused yet takes during the
pair test is Omni's own and is handed back (it was left in place). A hand-back the system refuses is named as Omni's
own value left behind (HandBack), never as someone else's lever, and the step that ran it exits with an error (it was
reported as "found at a value Omni did not write" and, on one path, ignored). A trial value the lever already holds is
recorded as nothing to try, never written. Both twins answer every seeded case the same, to the last bit."""
from __future__ import annotations

import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import commission_v28_parity as P  # noqa: E402
from omni_v28 import commission as C  # noqa: E402

_BIN = []


def binary():
    if not _BIN:
        _BIN.append(P.build())
    return _BIN[0]


def case(levers, reps=2, pairs_k=2, effects=(), inter=(), refuse=(), lie=(), foreign=(), stop_at=None, deadline=None):
    return {"levers": levers, "reps": reps, "pairs_k": pairs_k, "only": None, "kinds": list(C.SCREEN_KINDS),
            "atomic": True, "exclusive": False, "deadline": deadline, "stop_at": stop_at, "neumaier": P.NEUMAIER,
            "body": {"base": [1.0, -1.0], "effects": [list(e) for e in effects], "inter": [list(i) for i in inter],
                     "noise": [[0.001, -0.001], [-0.002, 0.001], [0.0015, 0.0005], [-0.0005, -0.0015]],
                     "missing": [], "zero": [], "refuse": [list(r) for r in refuse], "lie": [list(x) for x in lie],
                     "foreign": [list(f) for f in foreign]}}


TWO = [{"lever": "a", "value": "4", "kind": "threads", "live": True},
       {"lever": "b", "value": "2", "kind": "batching", "live": True}]
EFFECTS = [("a", "5", 0.2, -0.1), ("a", "3", -0.2, 0.1), ("b", "3", 0.15, -0.05), ("b", "1", -0.15, 0.05)]


class HandBacks(unittest.TestCase):
    def test_pair_write_reported_refused_yet_taken_is_handed_back(self):
        # both levers move the body alone, so they go to the pair test; from write 20 on, the system takes a's notch
        # but reports the write refused: the pair test stops, and a is handed back all the same
        cs = case(TWO, effects=EFFECTS, lie=[("a", "5", 20)])
        py = P.py_case(cs)
        self.assertIsNone(py["error"])
        pairs = py["result"]["pairs"]
        self.assertTrue(pairs and pairs[0]["refused"], pairs)
        self.assertEqual(py["state"], [["a", "4"], ["b", "2"]])

    def test_refused_hand_back_is_named_as_omnis_own(self):
        # from write 2 on the system refuses a's way back to 4: the lever is left at Omni's 5, and the mechanism says
        # so as HandBack (a Foreign, so every caller stops), naming the lever and the value it holds
        lever = [{"lever": "a", "value": "4", "kind": "threads", "live": True}]
        cs = case(lever, effects=EFFECTS[:2], refuse=[("a", "4", 2)])
        py = P.py_case(cs)
        self.assertEqual(py["error"], "HandBack")
        self.assertIn("a (held at 5)", py["arg"])
        self.assertTrue(issubclass(C.HandBack, C.Foreign))

    def test_hand_back_reported_refused_yet_taken_is_back(self):
        lever = [{"lever": "a", "value": "4", "kind": "threads", "live": True}]
        cs = case(lever, effects=EFFECTS[:2], lie=[("a", "4", 2)])
        py = P.py_case(cs)
        self.assertIsNone(py["error"])
        self.assertEqual(py["state"], [["a", "4"]])

    def test_trial_value_already_held_is_never_written(self):
        lever = [{"lever": "a", "value": "4", "kind": "threads", "live": True, "notches": ["4", "5"]}]
        py = P.py_case(case(lever, effects=EFFECTS[:1]))
        rows = py["result"]["screened"]
        self.assertEqual(rows[0], {"lever": "a", "notch": "4", "refused": True,
                                   "why": "the lever already holds it: nothing to try"})
        self.assertFalse(any(w[1] == "4" and w[2] == "4" for w in py["log"]))

    def test_callers_name_a_refused_hand_back_and_exit_with_an_error(self):
        for f in ("tools/selfwire_v28.py", "tools/commission_v28.py"):
            src = (ROOT / f).read_text()
            self.assertIn("except HandBack as e:", src)
            self.assertLess(src.index("except HandBack as e:"), src.index("except Foreign as e:"))
            self.assertIn("the system refused Omni's hand-back", src)
            self.assertIn('return 3 if ', src)


class Twins(unittest.TestCase):
    def test_directed_cases_the_same_in_both(self):
        exe = binary()
        if exe is None:
            self.skipTest("no C++ compiler")
        lever = [{"lever": "a", "value": "4", "kind": "threads", "live": True}]
        cases = [case(TWO, effects=EFFECTS, lie=[("a", "5", 20)]),
                 case(lever, effects=EFFECTS[:2], refuse=[("a", "4", 2)]),
                 case(lever, effects=EFFECTS[:2], lie=[("a", "4", 2)]),
                 case([dict(lever[0], notches=["4", "5"])], effects=EFFECTS[:1]),
                 case(TWO, effects=EFFECTS, inter=[("a", "5", "b", "3", 0.3, -0.2)], reps=3),
                 case(TWO, effects=EFFECTS, stop_at=7),
                 case(TWO, effects=EFFECTS, foreign=[(5, "b", "9")]),
                 case(TWO, effects=EFFECTS, deadline=20.0)]
        ok, diff, tally = P.compare(cases, exe)
        self.assertTrue(ok, json.dumps(diff)[:3000])
        self.assertEqual(tally["HandBack"], 1)
        self.assertGreaterEqual(tally["Stopped"], 1)

    def test_seeded_cases_the_same_in_both(self):
        exe = binary()
        if exe is None:
            self.skipTest("no C++ compiler")
        rng = random.Random(2025)
        cases = [P.make_case(rng) for _ in range(600)]
        ok, diff, tally = P.compare(cases, exe)
        self.assertTrue(ok, json.dumps(diff)[:3000])
        for k in ("pairs tested", "moved", "Foreign", "Stopped", "untried", "abstained"):
            self.assertGreater(tally[k], 0, k)

    def test_a_planted_difference_is_seen(self):
        # the comparison bites: the same cases with the twin told to sum the other way differ somewhere
        exe = binary()
        if exe is None:
            self.skipTest("no C++ compiler")
        rng = random.Random(7)
        cases = [P.make_case(rng) for _ in range(200)]
        flipped = [dict(c, neumaier=not c["neumaier"]) for c in cases]
        got = P.cpp_cases(exe, flipped)
        self.assertTrue(any(P.py_case(c) != g for c, g in zip(cases, got)))

    def test_python_reprs_and_integers_as_python_writes_them(self):
        # notches of awkward values (large integers, exponents, time values, fractions) through both twins
        vals = ["1e20", "-1e20", "12345678901234567", "2.5e16", "1e-5", "0.1", "3.3333", "1_000", " 7 ", "1.5m",
                "500ms", "nan", "inf", "YES", "0s"]
        exe = binary()
        if exe is None:
            self.skipTest("no C++ compiler")
        cases = [case([{"lever": "a", "value": v, "kind": k, "live": True}], pairs_k=0)
                 for v in vals for k in ("threads", "memory")]
        ok, diff, _ = P.compare(cases, exe)
        self.assertTrue(ok, json.dumps(diff)[:3000])


class OrganObjectByObject(unittest.TestCase):
    """The organ's grant, object by object: the signed floor and ceiling wires over the autoscaler type stay the ladder
    brain's on every autoscaler outside the grant, and are the organ's on those in it while the organs are on; both twins
    walk the same autoscalers the same way (tools/wire_v28.py organ_holds, cpp/v28/omni_wire.cpp ORGAN_HOLDS)."""

    @staticmethod
    def rows():
        import selfwire_v28 as S
        made = [S.to_wire({"where": f"HorizontalPodAutoscaler (horizontalpodautoscalers.autoscaling, v2) {f}",
                           "object": "horizontalpodautoscalers.autoscaling", "field": f, "type": "integer",
                           "moves": "capacity", "more_capacity_guess": "+", "native_value": n,
                           "range": {"low": 1, "high": 50}, "acts_now": True})
                for f, n in (("spec.minReplicas", 2), ("spec.maxReplicas", 10))]
        wires = [m[0] for m in made]
        objects = list({json.dumps(m[1], sort_keys=True): m[1] for m in made}.values())
        return wires, objects

    @staticmethod
    def hpa(ns, name, lo, hi):
        return {"metadata": {"namespace": ns, "name": name},
                "spec": {"minReplicas": lo, "maxReplicas": hi,
                         "scaleTargetRef": {"kind": "Deployment", "name": name}}}

    def py_walk(self, cs):
        import wire_v28 as W
        saved = (list(W._ROWS), list(W._CLAIMS), W.SENSED, W.TABLES, W.SENSED_ORGANS, W.ORGANS_ON)
        items = cs["items"]

        class Stub:
            def items(self, resource, namespace="", name="", fresh=False):
                return items.get(resource, [])
        try:
            W._ROWS[:] = cs["objects_rows"]
            W._CLAIMS[:] = []
            W.SENSED, W.TABLES = None, ()
            W.SENSED_ORGANS, W.ORGANS_ON = {"k8s": cs["grant"]}, cs["organs"] == "on"
            snap = W.snapshot(Stub(), cs["rows"])
        finally:
            W._ROWS[:], W._CLAIMS[:] = saved[0], saved[1]
            W.SENSED, W.TABLES, W.SENSED_ORGANS, W.ORGANS_ON = saved[2:]
        entries, refused = snap["entries"], snap["refused"]
        return {"entries": [[e["muscle_id"], e["namespace"], e["name"], e["field"]] for e in entries],
                "refused": [[r["muscle_id"], r["why"]] for r in refused]}

    def test_the_brain_keeps_the_wire_outside_the_grant(self):
        wires, objects = self.rows()
        hpas = [self.hpa("t25-a", "web", 2, 10), self.hpa("t25-a", "api", 1, 8), self.hpa("t25-b", "web", 3, 12)]
        cs = {"rows": wires, "objects_rows": objects, "items": {"horizontalpodautoscalers.autoscaling": hpas},
              "grant": ["t25-a/web"], "organs": "on"}
        got = self.py_walk(cs)
        names = {(e[1], e[2]) for e in got["entries"]}
        self.assertEqual(names, {("t25-a", "api"), ("t25-b", "web")})      # the granted one is the organ's
        got = self.py_walk(dict(cs, organs="off"))
        self.assertEqual({(e[1], e[2]) for e in got["entries"]},
                         {("t25-a", "web"), ("t25-a", "api"), ("t25-b", "web")})   # organs off: all the brain's

    def test_both_twins_walk_the_autoscalers_the_same(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from test_stamp21_v28 import cpp_binary
        exe = cpp_binary()
        if exe is None:
            self.skipTest("no C++ compiler")
        wires, objects = self.rows()
        rng = random.Random(25)
        cases = []
        for _ in range(200):
            hpas = [self.hpa(f"t25-{rng.choice('abc')}", f"s{k}", rng.randint(1, 3), rng.randint(4, 20))
                    for k in range(rng.randint(0, 6))]
            names = sorted({f'{h["metadata"]["namespace"]}/{h["metadata"]["name"]}' for h in hpas})
            grant = sorted(rng.sample(names, rng.randint(0, len(names)))) + \
                (["t25-z/absent"] if rng.random() < 0.2 else [])
            cases.append({"rows": wires, "objects_rows": objects, "grant": grant,
                          "organs": rng.choice(["on", "on", "off"]),
                          "items": {"horizontalpodautoscalers.autoscaling": hpas}})
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "cases.json"
            f.write_text(json.dumps(cases))
            import subprocess
            r = subprocess.run([str(exe), "--holds-test", str(f)], capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        got = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
        self.assertEqual(len(got), len(cases))
        held = kept = 0
        for cs, cc in zip(cases, got):
            py = self.py_walk(cs)
            self.assertEqual(py, cc, json.dumps({"case": cs["grant"], "python": py, "cpp": cc})[:2000])
            kept += len(py["entries"])
            held += sum(1 for h in cs["items"]["horizontalpodautoscalers.autoscaling"]
                        if cs["organs"] == "on" and f'{h["metadata"]["namespace"]}/{h["metadata"]["name"]}' in cs["grant"])
        self.assertGreater(held, 50)
        self.assertGreater(kept, 100)


if __name__ == "__main__":
    unittest.main()
