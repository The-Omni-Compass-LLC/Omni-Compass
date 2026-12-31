#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Measurement and evidence checks. No actuator access or performance acceptance gate."""
import json
import math
import os
from pathlib import Path
import re
import sys


def reference(demand):
    pilot, = demand["pilots"]
    ref = pilot["whole_p95_ms"]
    if not (pilot["eligible"] and pilot["rate"] == 8000 and pilot["intervals"] == 9
            and type(ref) in (float, int) and math.isfinite(ref) and 0 < ref <= 50):
        raise ValueError("Invalid independent preflight reference")
    return {"latency_reference_ms": ref}


def measure(q, root):
    n, o = q["native"], q["omni"]
    if not (q["workload_valid"] and q["fresh_process_same_image"]
            and q["identical_request_streams"] and q["matched_demand"]):
        raise ValueError("Invalid comparison")
    def config(x):
        return {k:v for k,v in x["config"].items() if k != "label"}
    if config(n) != config(o):
        raise ValueError("Unmatched benchmark configuration")
    streams = [(root / (arm+".stream.sha256")).read_text().splitlines()
               for arm in ("native","omni")]
    if streams[0] != streams[1] or len(streams[0]) != 2 or not all(
            re.fullmatch(r"[a-f0-9]{64}  " + str(i) + r"\.bin", line)
            for i,line in enumerate(streams[0])):
        raise ValueError("Bad request fingerprints")
    fields = ("p50_us","p90_us","p95_us","p99_us","p999_us","p9999_us","max_us")
    for x in (n,o):
        lat = x["latency"]["all"]
        if not (x["ops"] == lat["count"] == 8800000 and x["measured_s"] == 1100
                and x["config"]["target_rate"] == 8000 and x["config"]["stream_seed"] == 127
                and x["config"]["pipeline"] == 1 and x["check"]["gets_checked"] > 0
                and x["final_backlog"] == 0 and 0 <= x["drain_ns"] <= 2000000000):
            raise ValueError("Invalid completed work or backlog")
        vals = [lat[k] for k in fields]
        if vals != sorted(vals) or lat["mean_us"] > vals[-1]:
            raise ValueError("Invalid latency histogram")
    metrics = {}
    def compare(k, a, b, higher=False):
        if not all(type(v) in (float,int) and math.isfinite(v) and v > 0 for v in (a,b)):
            raise ValueError("Invalid " + k)
        verdict = "EVEN" if b == a else "GAIN" if (b > a) == higher else "LOSS"
        metrics[k] = dict(native=a, omni=b, change_pct=(b-a)*100/a, verdict=verdict)
    for k in ("ops","ops_s","elapsed_ops_s"):
        compare(k,n[k],o[k],True)
    for k in ("mean_us", *fields):
        compare(k,n["latency"]["all"][k],o["latency"]["all"][k])
    for k in ("server_info_cpu_us_per_op","client_cpu_us_per_op"):
        compare(k,n["cpu"][k],o["cpu"][k])
    return metrics


def finalize(root):
    def read(name):
        return json.loads((root / name).read_text())
    q = read("qualification.json")
    replay = read("measured-feedback-replay.json")
    wiring = read("comprehensive-wiring-verdict.json")
    if (replay["status"] != "PASS" or replay["ticks"] != 220 or wiring["qualification"] != "PASS"
            or not all(wiring[arm]["complete_count"] == wiring[arm]["tail_complete_count"] == 220
                       for arm in ("native","omni"))):
        raise ValueError("Incomplete decision parity or feedback")
    if read("pressure-reference.json") != reference(q["offered_demand"]):
        raise ValueError("Preflight reference mismatch")
    metrics = measure(q, root)
    decisions = [json.loads(l) for l in (root/"auto/decisions.jsonl").read_text().splitlines()]
    pressure = [r["p"] for r in decisions]
    if len(pressure) != 220 or not all(math.isfinite(p) for p in pressure):
        raise ValueError("Invalid pressure trace")
    result = dict(execution="COMPLETE", metrics=metrics, publication_eligible=False,
                  scope=q["scope"], order=q["order"], candidate=q["engine_candidate"],
                  actively_governed_muscles=q["actively_governed_muscles"],
                  non_native_writes_by_muscle=q["non_native_writes_by_muscle"],
                  all_five_moved=q["all_five_moved"],
                  pressure_reference_ms=reference(q["offered_demand"])["latency_reference_ms"],
                  pressure_range=[min(pressure),max(pressure)], pressure_levels=len(set(pressure)),
                  performance_qualification_passed=q["performance_qualification_passed"],
                  performance="QUALIFIED" if q["performance_qualification_passed"] else "NOT QUALIFIED",
                  equivalence_tolerance=None, even_means="exact observed equality only")
    (root/"measurement-receipt.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    symbols = {"GAIN":"🟢", "EVEN":"🟡", "LOSS":"🔴"}
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        print("###",q["order"],"· execution COMPLETE · performance",result["performance"],file=f)
        print("Five commissioned Valkey muscles eligible · active: "+", ".join(result["actively_governed_muscles"])+" · experimental · exact observed changes only",file=f)
        print("\n|Metric|Native|Omni|Change|Verdict|\n|---|---:|---:|---:|---|", file=f)
        for k,v in metrics.items():
            label = v["verdict"]
            print(f"|{k}|{v['native']:.10g}|{v['omni']:.10g}|{v['change_pct']:+.8g}%|{symbols[label]} {label}|",file=f)


if __name__ == "__main__":
    root = Path("valkey-evidence")
    if sys.argv[1:] == ["preflight"]:
        params = reference(json.loads((root/"offered-demand.json").read_text()))
        (root/"pressure-reference.json").write_text(json.dumps(params)+"\n")
    else:
        finalize(root)
