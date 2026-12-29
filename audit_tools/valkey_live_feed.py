#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, NOTICE, DISCLOSURES.md.
"""Bridge measured kvbench intervals to the unmodified v28 feed; no physical power claim."""
import argparse, csv, json, math, pathlib, subprocess, time

def cluster():
    def get(*args):
        return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=8))
    nodes = get("get", "nodes")["items"]
    pods = get("-n", "data", "get", "pods", "-l", "app=valkey")["items"]
    return len(nodes), len(pods), sum(p["status"]["phase"] == "Pending" for p in pods)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw", type=pathlib.Path, required=True)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--interval", type=float, default=5.0)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    offset = 0
    seen = set()
    with (a.out / "ticks.csv").open("w", newline="") as ft, (a.out / "apps.csv").open("w", newline="") as fa:
        tw = csv.writer(ft); aw = csv.writer(fa)
        tw.writerow(["t","p95_ms","fail","nodes","power_w","pending","pods"])
        aw.writerow(["t","app","served_m","p95_ms","fail"])
        ft.flush(); fa.flush()
        while True:
            if not a.raw.exists():
                time.sleep(.25); continue
            with a.raw.open("rb") as source:
                source.seek(offset)
                while True:
                    raw = source.readline()
                    if not raw.endswith(b"\n"):
                        break
                    offset = source.tell()
                    r = json.loads(raw)
                    if r.get("type") == "summary":
                        return
                    if r.get("type") != "interval" or r.get("phase") != "measure":
                        continue
                    t = float(r["t"]) * a.interval
                    if t in seen:
                        raise ValueError("duplicate workload tick")
                    seen.add(t)
                    work = float(r["ops_s"])
                    p95 = float(r["p95_us"]) / 1000
                    errs = int(r["errors"])
                    misses = int(r["misses"])
                    vf = int(r["verify_fail"])
                    if vf:
                        raise ValueError("workload correctness failed")
                    if not all(math.isfinite(x) and x >= 0 for x in (t,work,p95,errs,misses)):
                        raise ValueError("invalid workload gauge")
                    fail = (errs+misses) / max(1.0,work*a.interval+errs+misses)
                    n, pods, pending = cluster()
                    # The existing brain excludes nonpositive energy samples from its log-cost intervals.
                    # 0 is a missing-meter sentinel, never a measured zero watts or an energy result.
                    aw.writerow([t,"valkey",work*60,p95,fail]); fa.flush()
                    tw.writerow([t,p95,fail,n,0,pending,pods]); ft.flush()
                    print(json.dumps({"t":t,"ops_s":work,"p95_ms":p95,"failed_share":fail,"nodes":n,
                                      "pods":pods,"pending":pending,"physical_power":None}),flush=True)
            time.sleep(.25)

if __name__ == "__main__":
    main()
