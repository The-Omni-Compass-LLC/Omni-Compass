#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Measured native and Omni Valkey bridge. Both arms use identical instrumentation.

A zero-energy column denotes NO physical meter, not zero electricity. Process
disk I/O is attributable to Valkey; runner-wide iowait is *not*. Missing
counters produce blank values and a failing wire-completeness receipt.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import time
from valkey_feedback_runtime import Sampler, REQUIRED, HEADER, reconcile, SCOPE


def cluster():
    def get(*args):
        return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=8))
    nodes = get("get", "nodes")["items"]
    pods = get("-n", "data", "get", "pods", "-l", "app=valkey")["items"]
    return len(nodes), len(pods), sum(p["status"]["phase"] == "Pending" for p in pods)


def gauge(row, key, scale=1.0):
    val = row.get(key)
    if type(val) not in (int, float) or not math.isfinite(val) or val < 0:
        return None
    return float(val) / scale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--arm", choices=("native", "omni"), required=True)
    ap.add_argument("--interval", type=float, default=5.0)
    ap.add_argument("--client-pid-file", type=Path, required=True)
    ap.add_argument("--governor-pid-file", type=Path)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sampler = Sampler(args.client_pid_file, args.governor_pid_file)
    offset = 0
    seen = set()
    with (args.out / "ticks.csv").open("w", newline="") as ft, \
         (args.out / "apps.csv").open("w", newline="") as fa, \
         (args.out / "wiring-completeness.jsonl").open("w") as fc:
        tw, aw = csv.writer(ft), csv.writer(fa)
        tw.writerow(HEADER.split(","))
        aw.writerow(("t", "app", "served_m", "p95_ms", "fail"))
        ft.flush()
        fa.flush()
        while True:
            if not args.raw.exists():
                time.sleep(.20)
                continue
            with args.raw.open("rb") as src:
                src.seek(offset)
                while True:
                    line = src.readline()
                    if not line.endswith(b"\n"):
                        break
                    offset = src.tell()
                    row = json.loads(line)
                    if row.get("type") == "summary":
                        return
                    if row.get("type") == "interval" and row.get("phase") == "warmup":
                        # The last warmup boundary supplies the baseline for scored tick one.
                        sampler.prev = sampler.snapshot()
                        continue
                    if row.get("type") != "interval" or row.get("phase") != "measure":
                        continue
                    t = float(row["t"]) * args.interval
                    if t in seen:
                        raise ValueError("duplicate measured interval")
                    seen.add(t)
                    work = float(row["ops_s"])
                    p95 = gauge(row, "p95_us", 1000.0)
                    errors = int(row["errors"])
                    misses = int(row["misses"])
                    verify_fail = int(row["verify_fail"])
                    if p95 is None or not math.isfinite(work) or work <= 0 or verify_fail:
                        raise ValueError("invalid service or correctness reading")
                    fail = (errors + misses) / max(1.0, work * args.interval + errors + misses)
                    derived = sampler.observe(args.interval, row)
                    n, pods, pending = cluster()
                    status = reconcile(derived)
                    required = {k: derived.get(k) for k in REQUIRED}
                    tail = [gauge(row, k, 1000.0) for k in
                            ("p99_us", "p999_us", "p9999_us", "max_us")]
                    tail_valid = all(v is not None and v > 0 for v in [p95, *tail]) and all(
                        x <= y for x, y in zip([p95, *tail], tail))
                    detail = {"t": t, "arm": args.arm, "coverage": status["coverage"],
                              "verified": status["verified"], "required": status["required"],
                              "fields": status["fields"], "semantics": status["semantics"],
                              "measured": required, "physical_energy": "unavailable",
                              "tail": dict(zip(("p95_ms", "p99_ms", "p999_ms", "p9999_ms", "max_ms"), [p95, *tail])),
                              "tail_valid": tail_valid}
                    fc.write(json.dumps(detail, sort_keys=True) + "\n")
                    fc.flush()
                    aw.writerow((t, "valkey", work * 60.0, p95, fail))
                    fa.flush()
                    tw.writerow([t, p95, fail, n, 0, pending, pods, 1, *tail,
                                 1, *(derived.get(k) for k in REQUIRED),
                                 derived.get("valkey_rss_bytes"),
                                 derived.get("governor_cpu_us_per_op")])
                    ft.flush()
                    print(json.dumps({"t": t, "arm": args.arm, "ops_s": work,
                                      "wiring_coverage": status["coverage"], "p95_ms": p95,
                                      "host_iowait_scope": "whole_runner",
                                      "valkey_disk_scope": "valkey_process",
                                      "physical_power": None}), flush=True)
            time.sleep(.20)


if __name__ == "__main__":
    main()

