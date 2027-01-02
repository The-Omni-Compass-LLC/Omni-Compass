# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twenty-first stamp: joint wires. A pair commissioning proves helps only together (both, less each alone, plus
neither, clear of the noise) is signed with the way each of its wires moved in that trial, and both governors move it as
one muscle: one step moves every setting of both wires at once, each its own way; each wire is still checked by the guard
as its own, and nothing of the move is sent unless every one passes. Adding, removing or turning a joint wire in a signed
file breaks its signature. Both twins build the same joint muscle, the same ladders and the same signed text."""
from __future__ import annotations

import csv
import io
import json
import os
import random
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import govern_v28 as G  # noqa: E402
import selfwire_v28 as S  # noqa: E402
import wire_v28 as W  # noqa: E402
from omni_v28 import commission as C  # noqa: E402
from omni_v28 import guard  # noqa: E402


def key_file(tmp, name="arm.key"):
    p = Path(tmp) / name
    if not p.exists():
        p.write_bytes(os.urandom(48).hex().encode())
        p.chmod(stat.S_IRUSR)
    return p


def pair_row(a, b, na, nb, oa="8", ob="8", interaction=(0.1, 0.05, 0.15)):
    return {"pair": [a, b], "notches": [na, nb], "from": [oa, ob], "refused": False, "missing": 0,
            "together": "help each other", "work": {"A": None, "B": None, "I": list(interaction)},
            "cost": {"A": None, "B": None, "I": None}}


def two_wire_dir(tmp):
    """Two sensed wires on one object, commissioned: neither moves the body alone, the pair helps only together (the
    first raised, the second lowered). A fixture (class S)."""
    d = Path(tmp) / "sensed"
    d.mkdir()
    rows = []
    for field in ("spec.workers", "spec.batch"):
        c = {"where": f"Thing (things.example.io, v1) {field}", "object": "things.example.io", "field": field,
             "type": "integer", "moves": "pace", "more_capacity_guess": "+", "native_value": 8,
             "range": {"low": 2, "high": 32}, "acts_now": True}
        rows.append(S.to_wire(c))
    for name, cols, k in ((S.WIRES, S.WIRE_COLS, 0), (S.OBJECTS, S.OBJECT_COLS, 1)):
        with (d / name).open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=cols)
            wr.writeheader()
            seen = set()
            for r in rows:
                line = json.dumps(r[k], sort_keys=True)
                if line not in seen:
                    seen.add(line)
                    wr.writerow(r[k])
    a, b = sorted(r[0]["muscle_id"] for r in rows)
    (d / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(d),
                                         "muscles": [{"muscle_id": m, "result": "passed"} for m in (a, b)]}))
    key = guard.read_key(str(key_file(tmp)))
    chain = guard.Chain(d / S.CHAIN, key)
    chain.append({"commissioning": "start"})
    screened = [{"lever": m, "notch": "16", "refused": False, "repeats": 3, "missing": 0, "work": [0.0, -0.01, 0.01],
                 "cost": [0.0, -0.01, 0.01], "moved": False} for m in (a, b)]
    from omni_v28.commission import engine_sealed
    rep = {"tables_sha256": S.tables_sha(d), "engine": engine_sealed()[0], "cluster": "c1", "at": time.time(),
           "chain_sha": chain.prev, "moved": [], "together": [[a, b]], "moved_nothing": [a, b], "not_screened": [],
           "result": {"screened": screened, "pairs": [pair_row(a, b, "16", "4")], "moved": []}}
    rep["mac"] = guard.mac(key, S.canonical(rep))
    (d / S.COMMISSIONED).write_text(json.dumps(rep))
    return d, a, b


class Commissioning(unittest.TestCase):
    def test_the_pair_trial_names_where_each_lever_started(self):
        vals = {"a": "8", "b": "8"}

        def write(lever, value, expect):
            vals[lever] = value
            return True
        out = C.pair_test(lambda lv: vals[lv], write, lambda: {"work": 100.0, "cost": 10.0}, ("a", "8", "16"),
                          ("b", "8", "4"), 2)
        self.assertEqual((out["notches"], out["from"]), (["16", "4"], ["8", "8"]))
        self.assertEqual(vals, {"a": "8", "b": "8"})                          # both handed back


class Signing(unittest.TestCase):
    def test_each_wire_of_a_joint_carries_the_way_it_moved(self):
        self.assertEqual((S.toward("16", "8"), S.toward("4", "8"), S.toward("yes", "no"), S.toward("no", "yes")),
                         (1, -1, 1, -1))
        self.assertIsNone(S.toward("30s", "8"))                              # no order read: no direction
        self.assertIsNone(S.toward("8", "8"))
        com = {"result": {"pairs": [pair_row("A@n/x", "B@n/x", "16", "4"), pair_row("C", "C", "16", "4"),
                                    pair_row("D@n/x", "E@n/x", "16", "4"), pair_row("D@n/y", "E@n/y", "16", "16"),
                                    pair_row("A", "F", "16", "16")]}}
        # A with B (A raised, B lowered); C with itself is no pair; D and E read both ways: left out; A is in one already
        self.assertEqual(S.joint_of(com), [[["A", 1], ["B", -1]]])
        bad = {"result": {"pairs": [pair_row("A", "B", "16", "4", interaction=(0.1, -0.05, 0.25))]}}
        self.assertEqual(S.joint_of(bad), [])                                # the interaction inside the noise
        worse = {"result": {"pairs": [pair_row("A", "B", "16", "4") | {"together": "get in each other's way"}]}}
        self.assertEqual(S.joint_of(worse), [])
        alone = {"lever": "A", "refused": False, "moved": True, "missing": 0, "repeats": 3, "work": [0.1, 0.05, 0.15],
                 "cost": None}
        both = {"result": {"screened": [alone, alone | {"lever": "B"}], "pairs": [pair_row("A", "B", "16", "4")]}}
        self.assertEqual(S.joint_of(both), [])                               # each moves the body alone: both stay single
        one = {"result": {"screened": [alone], "pairs": [pair_row("A", "B", "16", "4")]}}
        self.assertEqual(S.joint_of(one), [[["A", 1], ["B", -1]]])           # B helps only with A: moved together

    def test_a_joint_of_two_wires_can_move_under_the_guard(self):
        """The guard lets half the muscles off native; a body of one joint of two wires is one muscle, and it moves."""
        lim = guard.Limits(1)
        self.assertEqual(lim.max_off, 1)
        self.assertEqual(lim.check(0.0, "J28-x", 1, 10, 1, 64, True, set()), "")
        self.assertEqual(lim.check(0.0, "J28-x", 1, 6, 1, 64, True, set()), "")

    def test_a_joint_is_signed_and_no_one_can_add_take_or_turn_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, a, b = two_wire_dir(tmp)
            k = guard.read_key(str(key_file(tmp)))
            S.sign(SimpleNamespace(out=str(d), key=str(key_file(tmp)), cluster="c1", hours=1))
            s = json.loads((d / S.SIGNED).read_text())
            self.assertEqual((s["muscles"], s["joint"]), (sorted([a, b]), [[[a, 1], [b, -1]]]))
            self.assertEqual(S.signed(d, k, "c1"), ({a, b}, [[[a, 1], [b, -1]]], ""))
            for change in ({"joint": []}, {"joint": [[[a, 1], [b, 1]]]}, {"joint": [[[a, -1], [b, -1]]]}):
                (d / S.SIGNED).write_text(json.dumps(s | change))
                ok, joint, why = S.signed(d, k, "c1")
                self.assertEqual((ok, joint), (set(), []))
                self.assertIn("does not verify", why)
            for change, said in (({"joint": [[[a, 1]]]}, "malformed"), ({"joint": [[[a, 1], [a, -1]]]}, "twice"),
                                 ({"joint": [[[a, 1], ["B28-elsewhere", 1]]]}, "not signed"),
                                 ({"joint": [[[a, True], [b, -1]]]}, "malformed"), ({"joint": {}}, "not a list")):
                (d / S.SIGNED).write_text(json.dumps(s | change))
                self.assertIn(said, S.signed(d, k, "c1")[2])
            # a file signed with no joint cannot be given one
            text = S.sign_text("c1", s["not_after"], s["tables_sha256"], s["muscles"])
            (d / S.SIGNED).write_text(json.dumps(s | {"joint": [], "mac": guard.mac(k, text)}))
            self.assertEqual(S.signed(d, k, "c1"), ({a, b}, [], ""))
            (d / S.SIGNED).write_text(json.dumps(s | {"mac": guard.mac(k, text)}))
            self.assertEqual(S.signed(d, k, "c1")[:2], (set(), []))


def governor(entries, ladders, joint, wmap=None, commissioned=None):
    """A governor with its snapshot and ladders given, the wire layer's joint wires set (no cluster)."""
    g = G.Governor.__new__(G.Governor)
    g.snap = {"entries": entries, "copies": 1}
    g.wmap = wmap or {e["muscle_id"]: {"muscle_id": e["muscle_id"], "group": "sensed setting", "software": "thing",
                                        "low": "1", "high": "64"} for e in entries}
    g.entries_of, order = {}, []
    for k, e in enumerate(entries):
        if e["muscle_id"] not in g.entries_of:
            g.entries_of[e["muscle_id"]] = []
            order.append(e["muscle_id"])
        g.entries_of[e["muscle_id"]].append(k)
    g.ladders = {k: {"more": list(m), "less": list(ls)} for k, (m, ls) in enumerate(ladders)}
    saved = W.SENSED_JOINT
    W.SENSED_JOINT = joint
    try:
        order = g.join(order)
    finally:
        W.SENSED_JOINT = saved
    g.muscles = [g.muscle_row(m) for m in order]
    g.current = {k: e["original"] for k, e in enumerate(entries)}
    g.commissioned = set(g.wmap) if commissioned is None else commissioned
    g.barred, g.depth_now, g.counts, g.guard = {}, {}, Counter(), None
    return g, order


class Governing(unittest.TestCase):
    ENTRIES = [{"muscle_id": "A", "namespace": "n", "name": "x", "original": 8},
               {"muscle_id": "B", "namespace": "n", "name": "x", "original": 8},
               {"muscle_id": "C", "namespace": "n", "name": "y", "original": 3}]
    LADDERS = [([10, 12, 16], [6, 4]), ([10, 12], [6, 4, 2]), ([4], [2])]

    def test_a_joint_is_one_muscle_moving_both_wires_each_its_own_way(self):
        g, order = governor(self.ENTRIES, self.LADDERS, [[["A", 1], ["B", -1]]])
        gid = G.joint_id([["A", 1], ["B", -1]])
        self.assertEqual(order, [gid, "C"])                                  # in the place of its two
        self.assertEqual(g.ladders[1], {"more": [6, 4, 2], "less": [10, 12]})   # B's ladders turned: its "more" lowers
        self.assertEqual(g.ladders[0], {"more": [10, 12, 16], "less": [6, 4]})
        row = g.muscles[0]
        self.assertEqual((row["id"], row["max_more"], row["max_less"], row["joint"]), (gid, 3, 2, [["A", 1], ["B", -1]]))
        self.assertEqual([g.target(k, 2) for k in (0, 1)], [12, 4])         # two steps: A up two, B down two

    def test_a_joint_that_cannot_be_read_stays_two_single_muscles(self):
        g, order = governor(self.ENTRIES, self.LADDERS, [[["A", 1], ["Z", -1]]])       # Z is not governed here
        self.assertEqual(order, ["A", "B", "C"])
        g, order = governor(self.ENTRIES[:2], [(["fast"], ["slow"]), ([10], [6])], [[["A", 1], ["B", -1]]])
        self.assertEqual(order, ["A", "B"])                                  # no order in A's values
        g, order = governor(self.ENTRIES, self.LADDERS, [[["A", 1], ["B", -1]], [["A", 1], ["C", 1]]])
        self.assertEqual(len(order), 2)                                      # A in one joint only

    def test_every_wire_of_a_joint_is_guarded_as_its_own(self):
        wmap = {m: {"muscle_id": m, "group": "sensed setting", "software": "thing", "low": "5", "high": "64"}
                for m in "ABC"}                                               # B's floor 5: two steps down (4) out of range
        g, order = governor(self.ENTRIES, self.LADDERS, [[["A", 1], ["B", -1]]], wmap=wmap)
        chain = []
        g.guard = SimpleNamespace(limits=guard.Limits(10), chain=SimpleNamespace(append=chain.append))
        sent = []
        g.record_restore = lambda k: True
        old_run, old_cmds, old_back = G.subprocess.run, G.W.write_cmds, G.W.handback_cmds
        G.subprocess.run = lambda cmd, **kw: (sent.append(cmd), SimpleNamespace(returncode=0, stderr=""))[1]
        G.W.write_cmds = lambda cluster, e, cur, new: [["write", e["muscle_id"], str(new)]]
        G.W.handback_cmds = lambda cluster, e: [["handback", e["muscle_id"]]]
        g.cluster = None
        try:
            log = io.StringIO()
            g.apply(1.0, order[0], 1, log)                                   # one step: A 10, B 6, both in range
            recs = [json.loads(x) for x in log.getvalue().splitlines()]
            self.assertEqual([(r["muscle_id"], r["to"], r["joint"]) for r in recs], [("A", 10, order[0]), ("B", 6, order[0])])
            self.assertEqual(g.guard.limits.off, {order[0]})                 # one muscle away from native
            self.assertEqual(len(g.guard.limits.times), 2)                   # two writes counted
            n = len(sent)
            times = list(g.guard.limits.times)
            g.apply(2.0, order[0], 2, io.StringIO())                          # two steps: B to 4, under its floor
            self.assertEqual(len(sent), n)                                   # nothing of the move sent, A neither
            self.assertEqual(g.guard.limits.times, times)                    # A's count undone
            self.assertEqual((chain[-1]["refused"], chain[-1]["wire"]), (order[0], "B"))
            g.apply(3.0, order[0], 0, io.StringIO())                          # back to native: both, and both off the list
            self.assertEqual(sent[-2:], [["handback", "A"], ["handback", "B"]])
            self.assertEqual(g.guard.limits.off, set())
        finally:
            G.subprocess.run, G.W.write_cmds, G.W.handback_cmds = old_run, old_cmds, old_back

    def test_a_wire_not_commissioned_stops_its_joint(self):
        g, order = governor(self.ENTRIES, self.LADDERS, [[["A", 1], ["B", -1]]], commissioned={"A", "C"})
        chain = []
        g.guard = SimpleNamespace(limits=guard.Limits(10), chain=SimpleNamespace(append=chain.append))
        g.apply(1.0, order[0], 1, io.StringIO())
        self.assertEqual((chain[-1]["wire"], chain[-1]["why"]), ("B", "the muscle was not commissioned"))
        self.assertEqual(g.guard.limits.off, set())


def cpp_binary():
    exe = shutil.which("g++")
    if not exe:
        return None
    out = Path(tempfile.mkdtemp()) / "omni_wire"
    src = ROOT / "cpp"
    r = subprocess.run([exe, "-std=c++20", "-O1", "-ffp-contract=off", f"-I{src / 'agent/include'}", f"-I{src / 'include'}",
                        str(src / "v28/omni_wire.cpp"), str(src / "agent/src/master.cpp"), str(src / "agent/src/json.cpp"),
                        str(src / "agent/src/util.cpp"), str(src / "src/student_t.cpp"), str(src / "src/verdict.cpp"),
                        "-o", str(out)], capture_output=True, text=True, timeout=900)
    return out if r.returncode == 0 else None


def py_case(cs):
    muscles = sorted(cs["muscles"])
    why = S.joint_problem(cs["joint"], muscles)
    joint = [sorted(map(list, g)) for g in cs["joint"]] if not why else []
    text = S.sign_text(cs["cluster"], cs["not_after"], cs["sha"], muscles, joint)
    entries = [{"muscle_id": e["muscle_id"], "namespace": "n", "name": "o", "original": e["original"]} for e in cs["entries"]]
    g, order = governor(entries, [(e["more"], e["less"]) for e in cs["entries"]], joint if not why else [])
    return {"problem": why, "organ_problem": "", "text": text, "order": order,
            "joint": {gid: g.joint[gid] for gid in sorted(g.joint)},
            "more": [[str(v) for v in g.ladders[k]["more"]] for k in range(len(entries))],
            "less": [[str(v) for v in g.ladders[k]["less"]] for k in range(len(entries))]}


class Twins(unittest.TestCase):
    def test_both_twins_build_the_same_joints_ladders_and_signed_text(self):
        exe = cpp_binary()
        if exe is None:
            self.skipTest("no C++ compiler here")
        rng = random.Random(21)
        cases = []
        for n in range(400):
            ids = [f"B28-{rng.randrange(16**10):010x}" for _ in range(rng.randint(2, 6))]
            entries = []
            for m in ids:
                for _ in range(rng.randint(1, 2)):
                    o = rng.choice([8, 3, 0, 2.5, "yes", "no", "30s", 100, 1])
                    if isinstance(o, str) and o in ("yes", "no"):
                        more, less = (["no"], []) if o == "yes" else (["yes"], [])
                        if rng.random() < 0.5:
                            more, less = less, more
                    elif isinstance(o, str):
                        more, less = ["60s"], ["15s"]
                    else:
                        up = [o * 2, o * 4] if o else [1, 2]
                        dn = [o / 2] if isinstance(o, float) else ([o // 2] if o > 1 else [])
                        more, less = (up, dn) if rng.random() < 0.7 else (dn, up)
                    entries.append({"muscle_id": m, "original": o, "more": more, "less": less})
            joint = []
            pool = ids[:]
            rng.shuffle(pool)
            while len(pool) >= 2 and rng.random() < 0.8:
                g = [[pool.pop(), rng.choice([1, -1])] for _ in range(2)]
                joint.append(g)
            if rng.random() < 0.15 and joint:                                    # malformed or overlapping now and then
                joint.append(rng.choice([[[ids[0], 1], [ids[0], -1]], [[ids[0], 2], [ids[1], 1]], [[ids[0], 1]],
                                         [[ids[0], 1], ["B28-nowhere", 1]]]))
            cases.append({"muscles": ids, "joint": joint, "cluster": "c1", "not_after": 1700000000 + n, "sha": "ab" * 32,
                          "entries": entries})
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cases.json"
            p.write_text(json.dumps(cases))
            r = subprocess.run([str(exe), "--joint-test", str(p)], capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr[-500:])
        cpp = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
        self.assertEqual(len(cpp), len(cases))
        joints = 0
        for cs, c in zip(cases, cpp):
            py = py_case(cs)
            self.assertEqual(py, c, json.dumps(cs)[:400])
            joints += len(py["joint"])
        self.assertGreater(joints, 100)                                       # the cases reach real joints

    def test_both_twins_carry_the_joint(self):
        py = (ROOT / "tools" / "govern_v28.py").read_text()
        cpp = (ROOT / "cpp" / "v28" / "omni_wire.cpp").read_text()
        self.assertIn('JOINT = "J28-"', py)
        self.assertIn('return "J28-" + sha256_hex(joint_text({g})).substr(0, 10);', cpp)
        self.assertIn("order = self.join(order)", py)
        self.assertIn("join_joints(order, entries_of, lad_more, lad_less, originals, sensed_joint, joint, swapped);", cpp)
        self.assertIn("lim.times, lim.off = before", py)
        self.assertIn("gd->limits.times = times0;", cpp)


if __name__ == "__main__":
    unittest.main()
