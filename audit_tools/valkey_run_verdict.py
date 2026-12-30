#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; commercial use requires a signed license.
# See source/LICENSE, source/NOTICE and source/DISCLOSURES.md.
"""Independent fail-closed Valkey execution verdict.

This evaluates an already-produced paired qualification receipt, not a new
performance result or an alternative governor. Every adverse observation
remains in the receipt. Neither CPU savings nor mean latency may cancel an
adverse tail latency, incomplete measurement, missing governing or bad handback.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

LATENCY = ("mean_us", "p50_us", "p90_us", "p95_us",
           "p99_us", "p999_us", "p9999_us", "max_us")


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def assess(receipt):
    adverse = []
    changes = {}
    native = receipt.get("native")
    omni = receipt.get("omni")
    if not isinstance(native, dict) or not isinstance(omni, dict):
        return {"qualification": "FAIL", "adverse": ["missing_matched_pair"],
                "latency_change_pct": {}, "evidence_type": "paired_live_software_only"}

    left = (native.get("latency") or {}).get("all") or {}
    right = (omni.get("latency") or {}).get("all") or {}
    last_n = last_o = 0.0
    for key in LATENCY:
        if key == "p50_us":
            # The arithmetic mean need not be below the median.
            last_n = last_o = 0.0
        n, o = left.get(key), right.get(key)
        if not number(n) or not number(o) or n <= 0 or o <= 0:
            adverse.append("missing_or_invalid_" + key)
            continue
        if n < last_n or o < last_o:
            adverse.append("invalid_percentile_order_" + key)
        last_n, last_o = n, o
        pct = (o / n - 1.0) * 100.0
        changes[key] = round(pct, 8)
        if o > n:
            adverse.append("latency_loss_" + key)

    if receipt.get("qualification_only") is not True:
        adverse.append("qualification_scope_missing")
    if receipt.get("matched_demand") is not True:
        adverse.append("unmatched_demand")
    if receipt.get("governing_exercised") is not True or not number(receipt.get("non_native_successful_writes")) or receipt["non_native_successful_writes"] <= 0:
        adverse.append("active_governing_not_proven")
    audit = receipt.get("audit_chain")
    if not isinstance(audit, (list, tuple)) or not audit or audit[0] is not True:
        adverse.append("audit_chain_unverified")
    if not number(receipt.get("decisions")) or receipt["decisions"] <= 0:
        adverse.append("no_governing_decisions")
    handback = receipt.get("handback")
    if not isinstance(handback, dict) or handback.get("failed_writes") or handback.get("not_back"):
        adverse.append("native_handback_unverified")
    if not number(receipt.get("failed_writes")) or receipt["failed_writes"] != 0:
        adverse.append("failed_writes")
    if receipt.get("service_screen_passed") is not True:
        adverse.append("primary_service_screen_failed")
    if receipt.get("server_cpu_per_operation_gain") is not True:
        adverse.append("server_cpu_per_operation_not_improved")
    for arm, row in (("native", native), ("omni", omni)):
        for key in ("ops", "final_backlog", "measured_s"):
            if not number(row.get(key)):
                adverse.append(arm + "_missing_" + key)
        if row.get("error") or any(row.get(k) for k in ("errors", "misses", "verify_fail")):
            adverse.append(arm + "_correctness_or_service_error")
        if row.get("target_rate_met") is not True:
            adverse.append(arm + "_offered_rate_not_met")
        check = row.get("check") or {}
        if check.get("fail") != 0 or check.get("warmup_fail") != 0:
            adverse.append(arm + "_integrity_check_failed")
    if number(native.get("ops")) and number(omni.get("ops")) and omni["ops"] < native["ops"]:
        adverse.append("completed_work_loss")
    if number(native.get("final_backlog")) and number(omni.get("final_backlog")) and omni["final_backlog"] > native["final_backlog"]:
        adverse.append("backlog_increased")
    if number(native.get("measured_s")) and number(omni.get("measured_s")) and native["measured_s"] != omni["measured_s"]:
        adverse.append("unmatched_observation_duration")

    return {"qualification": "FAIL" if adverse else "PASS",
            "adverse": sorted(set(adverse)), "latency_change_pct": changes,
            "evidence_type": "paired_live_software_only",
            "claims_excluded": ["physical_energy", "cloud_billing", "replicated_confidence_interval"],
            "metric_policy": "Any tail, correctness, workload, wiring or handback loss fails; do not average away."}


def regression():
    """Historical counterexamples in the owner's 29-30 December transcript.
    These are synthetic test fixtures reflecting the reported signs, NOT reruns.
    """
    base = dict(zip(LATENCY, (10., 12., 15., 20., 25., 30., 35., 40.)))
    ok = {"qualification_only": True, "matched_demand": True, "governing_exercised": True,
          "non_native_successful_writes": 2, "audit_chain": [True],
          "decisions": 10, "handback": {"failed_writes": [], "not_back": []},
          "failed_writes": 0, "service_screen_passed": True,
          "server_cpu_per_operation_gain": True}
    arm = {"latency": {"all": base}, "ops": 10000, "final_backlog": 0,
           "measured_s": 1100, "target_rate_met": True,
           "error": False, "errors": 0, "misses": 0, "verify_fail": 0,
           "check": {"fail": 0, "warmup_fail": 0}}
    q = dict(ok, native=arm,
             omni=dict(arm, latency={"all": {k: v * 0.9 for k, v in base.items()}}))
    assert assess(q)["qualification"] == "PASS"
    # Run 1: P99.99 +5.41% despite improvement elsewhere.
    x = json.loads(json.dumps(q))
    x["omni"]["latency"]["all"]["p9999_us"] = base["p9999_us"] * 1.0541
    assert "latency_loss_p9999_us" in assess(x)["adverse"]
    # Run 2: returned native settings, so cannot claim governing caused the gain.
    x = json.loads(json.dumps(q)); x["governing_exercised"] = False
    assert "active_governing_not_proven" in assess(x)["adverse"]
    # Run 3: incomplete paired execution.
    assert "missing_matched_pair" in assess({"native": arm})["adverse"]
    # Run 4: +38.64% maximum response, never hide it behind CPU savings.
    x = json.loads(json.dumps(q))
    x["omni"]["latency"]["all"]["max_us"] = base["max_us"] * 1.3864
    assert "latency_loss_max_us" in assess(x)["adverse"]
    # Run 5: mean response +9.89% despite server CPU/op -26.92%.
    x = json.loads(json.dumps(q))
    x["omni"]["latency"]["all"]["mean_us"] = base["mean_us"] * 1.0989
    assert "latency_loss_mean_us" in assess(x)["adverse"]
    # Missing extreme tail is not steady or a gain.
    x = json.loads(json.dumps(q)); x["omni"]["latency"]["all"].pop("p9999_us")
    assert "missing_or_invalid_p9999_us" in assess(x)["adverse"]
    # A failed return to native is a hard failure.
    x = json.loads(json.dumps(q)); x["handback"] = {"failed_writes": [1], "not_back": [1]}
    assert "native_handback_unverified" in assess(x)["adverse"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--qualification", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.self_test:
        regression()
        print("Valkey historical adverse-case gate: PASS (synthetic regression fixtures only)")
        return
    if not a.qualification or not a.out:
        p.error("--qualification and --out are required")
    try:
        result = assess(json.loads(a.qualification.read_text()))
    except (OSError, ValueError, TypeError) as exc:
        result = {"qualification": "FAIL", "adverse": ["invalid_qualification_receipt:" + type(exc).__name__]}
    a.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))
    if result["qualification"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
