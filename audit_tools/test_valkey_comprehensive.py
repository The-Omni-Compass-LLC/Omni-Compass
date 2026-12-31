#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Executed after candidate overlays. Real data and Python/C++ use the same CSV contract."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
from omni_v28.brain import Brain, dump
from tools.govern_v28 import Feed
from valkey_feedback_runtime import HEADER, REQUIRED, reconcile, SCOPE
from valkey_wiring_verdict import check

MUSCLE = {"id": "V28-0498", "silo": "Valkey 9.2.2", "part": "body",
          "max_less": 1, "max_more": 0}
BASE = {"t": 5., "p95": 10., "fail": 0., "pending": 0, "pods": 1,
        "work": 8000., "nodes": 1, "power_w": 0., "tail_required": 1,
        "tail_p99": 14., "tail_p999": 19., "tail_p9999": 23., "tail_max": 30.,
        "feedback_required": 1,
        "mean_response_ms": 4., "server_cpu_us_per_op": 40.,
        "client_cpu_us_per_op": 20., "combined_cpu_us_per_op": 60.,
        "disk_read_bytes_per_op": 0., "disk_write_bytes_per_op": 1.,
        "host_iowait_pct": 0.032, "backlog": 0.}


def candidate(**kwargs):
    return {**BASE, **kwargs}


def decide(samples, params=None, muscle=MUSCLE):
    if params is None:
        params = {"settle_s": 0., "batch_ticks": 2, "batches": 3}
    muscles = muscle if isinstance(muscle, list) else [muscle]
    brain = Brain(muscles, params)
    py = [json.loads(dump(brain.tick(s))) for s in samples]
    exe = os.environ.get("OMNI_BRAIN_TEST_BINARY")
    if exe:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "config.json"
            cfg.write_text(json.dumps({"params": params,
                                       "muscles": muscles}))
            p = subprocess.run([exe, "--config", str(cfg)],
                               input="\n".join(json.dumps(s) for s in samples) + "\n",
                               capture_output=True, text=True, check=True)
            cpp = [json.loads(line) for line in p.stdout.splitlines()]
            if py != cpp:
                raise AssertionError("Python/C++ decisions disagree on comprehensive feedback")
    return py


class Comprehensive(unittest.TestCase):
    def test_reference_bidirectional_restoration(self):
        muscle = dict(MUSCLE, max_more=1)
        for ref, depth in ((5.0, 1), (40.0, -1)):
            for disconnect in (False, True):
                samples = [candidate(t=t) for t in range(20,381,5)]
                if disconnect:
                    samples = samples[:61]
                    samples[-1].pop("tail_p9999")
                rows = decide(samples, {"latency_reference_ms":ref}, muscle)
                self.assertEqual([r["writes"][0][1] for r in rows if r["writes"]], [depth,0])
                self.assertEqual(rows[-1]["events"][0]["kind"],
                                 "tail telemetry incomplete" if disconnect else "latency_guard_no_response")

    def test_all_commissioned_muscles_have_bidirectional_probe_protection(self):
        for mid in ("V28-0498","V28-0499","V28-0500","V28-0501","V28-0502"):
            muscle = dict(MUSCLE, id=mid, max_more=1)
            for ref, depth in ((5.0, 1), (40.0, -1)):
                samples = [candidate(t=t) for t in range(20,381,5)]
                result = decide(samples, {"latency_reference_ms":ref}, muscle)
                writes = [w for row in result for w in row["writes"]]
                self.assertEqual(writes, [[mid,depth],[mid,0]])
                self.assertEqual(result[-1]["events"][0]["kind"], "latency_guard_no_response")

    def test_five_muscles_share_one_silo_and_trial_scheduler(self):
        ids = ["V28-0498","V28-0499","V28-0500","V28-0501","V28-0502"]
        muscles = [dict(MUSCLE, id=mid, max_more=1) for mid in ids]
        samples = [candidate(t=t) for t in range(20,2201,5)]
        result = decide(samples, {"latency_reference_ms":5.0}, muscles)
        writes = [(row["t"],mid,depth) for row in result for mid,depth in row["writes"]]
        self.assertEqual({mid for _,mid,depth in writes if depth!=0}, set(ids))
        active=set()
        for _,mid,depth in writes:
            if depth: active.add(mid)
            else: active.discard(mid)
            self.assertLessEqual(len(active),1)

    def test_pressure_reference(self):
        from valkey_receipt import reference
        pilot = {"eligible":True, "rate":8000, "intervals":9, "whole_p95_ms":10.0}
        params = reference({"pilots":[pilot]})
        rows = decide([candidate(t=i*5., p95=v) for i,v in enumerate((5.,10.,12.),1)],params)
        self.assertLess(rows[0]["p"], 0.5)
        self.assertEqual(rows[1]["p"], 0.5)
        self.assertGreater(rows[2]["p"], 0.5)
        self.assertEqual(Brain([MUSCLE],params).position(500.,0,0),1.)
        for bad in (0, -1, float("nan"), float("inf"), None):
            with self.assertRaises(ValueError):
                reference({"pilots":[dict(pilot,whole_p95_ms=bad)]})


    def test_valkey_live_probe_interlock(self):
        for changes, expected in [
            ({"tail_p99": 17., "combined_cpu_us_per_op": 45.}, "latency_guard_tail_p99"),
            ({"tail_p999": 22., "combined_cpu_us_per_op": 45.}, "latency_guard_tail_p999"),
            ({"tail_p9999": 28., "combined_cpu_us_per_op": 45.}, "latency_guard_tail_p9999"),
            ({"tail_max": 40., "combined_cpu_us_per_op": 45.}, "latency_guard_tail_max"),
            ({}, "latency_guard_no_response"),
            ({"p95": 8., "combined_cpu_us_per_op": 50.}, None),
        ]:
            seq = [candidate(t=t, **(changes if t > 315 else {})) for t in range(20, 406, 5)]
            result = decide(seq, {})
            writes = [(d["t"], d["writes"]) for d in result if d["writes"]]
            self.assertEqual(writes[0], (315, [["V28-0498", -1]]))
            if expected:
                self.assertEqual(writes[1:], [(380, [["V28-0498", 0]])])
                self.assertIn(expected, [e["kind"] for d in result for e in d["events"]])
            else:
                self.assertEqual(len(writes), 1)

    def test_required_contract(self):
        self.assertEqual(len(REQUIRED), 8)
        self.assertEqual(reconcile(candidate())["coverage"], 1)
        bad = candidate(host_iowait_pct=float("nan"))
        self.assertLess(reconcile(bad)["coverage"], 1)
        self.assertEqual(SCOPE["host_iowait_pct"][0], "whole_runner")
        self.assertEqual(SCOPE["disk_write_bytes_per_op"][0], "valkey_process")

    def test_lost_signal_hands_back_to_native_in_both_twins(self):
        for missing in REQUIRED:
            samples = [candidate(t=t) for t in range(5, 100, 5)]
            samples[-1] = candidate(t=95)
            samples[-1].pop(missing)
            self.assertTrue(any(e["kind"] == "tail telemetry incomplete" for e in
                                decide(samples)[-1]["events"]), missing)
        b = Brain([MUSCLE])
        b.depth[0] = -1
        q = candidate()
        q.pop("disk_write_bytes_per_op")
        self.assertEqual(b.tick(q)["writes"], [[MUSCLE["id"], 0]])

    def test_complete_path_and_cplusplus_parity(self):
        samples = [candidate(t=float(t), server_cpu_us_per_op=35. if t > 100 else 40.,
                             disk_write_bytes_per_op=0.3 if t > 100 else 1.)
                   for t in range(5, 600, 5)]
        result = decide(samples)
        self.assertFalse(any(e["kind"] == "tail telemetry incomplete" for x in result
                             for e in x["events"]))
        self.assertEqual(len(result), len(samples))

    def test_feed_reader_moves_every_field_to_brain(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            head = HEADER.split(",")
            with (p / "ticks.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(head)
                for t in (5, 10, 15):
                    a = dict(BASE)
                    row = {"t": t, "p95_ms": 10, "fail": 0, "nodes": 1, "power_w": 0,
                           "pending": 0, "pods": 1, **{k: 1 for k in REQUIRED}}
                    row.update({"tail_required": 1, "tail_p99": 14., "tail_p999": 19.,
                                "tail_p9999": 23., "tail_max": 30.,
                                "feedback_required": 1})
                    w.writerow([row.get(k) for k in head])
            (p / "apps.csv").write_text("t,app,served_m,p95_ms,fail\n"
                                         "5,valkey,8000,10,0\n10,valkey,8000,10,0\n"
                                         "15,valkey,8000,10,0\n")
            sensed = Feed(p, True).poll()
            self.assertEqual(len(sensed), 3)
            for k in REQUIRED:
                self.assertIn(k, sensed[0], k)
            self.assertIn("feedback_required", sensed[0])
            self.assertEqual(sensed[-1]["t"], 15)
            self.assertEqual(sensed[-1]["work"], 8000)
            # A lone committed tick must arrive without a following tick.
            with (p / "apps.csv").open("a") as f:
                f.write("20,valkey,8000,10,0\n")
            with (p / "ticks.csv").open("a", newline="") as f:
                row["t"] = 20
                csv.writer(f).writerow([row.get(k) for k in head])
            feed = Feed(p, True)
            self.assertEqual(len(feed.poll()), 4)
            # Missing application record is a failed required-feedback contract.
            with (p / "ticks.csv").open("a", newline="") as f:
                row["t"] = 25
                csv.writer(f).writerow([row.get(k) for k in head])
            broken = feed.poll()[0]
            self.assertEqual(broken["feedback_required"], 0)
            self.assertTrue(any(x["kind"] == "tail telemetry incomplete" for x in Brain([MUSCLE]).tick(broken)["events"]))
            # The extra fields reached the brain rather than a sidecar CSV alone.
            b = Brain([MUSCLE])
            result = b.tick(sensed[0])
            self.assertFalse(any(x["kind"] == "tail telemetry incomplete"
                                 for x in result["events"]))

    def test_independent_receipt_rejects_missing_extreme_tail(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "receipts.jsonl"
            def receipt(t):
                measured = {k: 1. for k in REQUIRED}
                status = reconcile(measured)
                return {"t": t, **status, "measured": measured, "tail_valid": True,
                        "tail": dict(zip(("p95_ms", "p99_ms", "p999_ms", "p9999_ms", "max_ms"), (1,2,3,4,5)))}
            rows = [receipt(t) for t in range(20,1116,5)]
            p.write_text("\n".join(map(json.dumps,rows))+"\n")
            self.assertEqual(check(p)["status"], "PASS")
            for key in ("p99_ms","p999_ms","p9999_ms","max_ms"):
                rows[0] = receipt(20)
                rows[0]["tail"].pop(key)
                p.write_text("\n".join(map(json.dumps,rows))+"\n")
                self.assertEqual(check(p)["tail_incomplete"], [20])
                self.assertEqual(check(p)["status"], "FAIL")

    def test_host_metric_unavailable_is_not_silently_zero(self):
        samples = [candidate(t=float(t)) for t in range(5, 35, 5)]
        samples[-1]["host_iowait_pct"] = None
        self.assertTrue(any(x["kind"] == "tail telemetry incomplete"
                            for x in decide(samples)[-1]["events"]))


if __name__ == "__main__":
    unittest.main()
