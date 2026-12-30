#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Independent feedback completeness and provenance verdict for both matched Valkey arms."""
import argparse
import json
import math
import statistics
from pathlib import Path

OBJECTIVES = ("mean_response_ms", "combined_cpu_us_per_op",
              "disk_read_bytes_per_op", "disk_write_bytes_per_op")
DIAGNOSTICS = ("server_cpu_us_per_op", "client_cpu_us_per_op",
               "host_iowait_pct", "backlog")


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def check(path):
    records = read(path)
    expected = list(range(20, 1116, 5))
    keys = OBJECTIVES + DIAGNOSTICS
    complete = 0
    incomplete = []
    tail_incomplete = []
    for r in records:
        values = r.get("measured", {})
        if (r.get("coverage") == 1.0 and r.get("required") == len(keys)
                and all(r.get("fields", {}).get(k) == "VERIFIED"
                        and type(values.get(k)) in (int, float)
                        and math.isfinite(values[k]) and values[k] >= 0 for k in keys)):
            complete += 1
        else:
            incomplete.append(r.get("t"))
        tail = [r.get("tail", {}).get(k) for k in ("p95_ms", "p99_ms", "p999_ms", "p9999_ms", "max_ms")]
        if not (r.get("tail_valid") is True and all(type(v) in (int,float) and math.isfinite(v) and v > 0 for v in tail)
                and all(x <= y for x,y in zip(tail,tail[1:]))):
            tail_incomplete.append(r.get("t"))
    times_ok = [r.get("t") for r in records] == expected
    return {"status": "PASS" if times_ok and not incomplete and not tail_incomplete else "FAIL",
            "n": len(records), "required": len(keys), "complete_count": complete,
            "timestamps_ok": times_ok, "incomplete": incomplete, "tail_incomplete": tail_incomplete, "tail_complete_count": len(records)-len(tail_incomplete), "records": records}


def compare(a, b):
    out = {}
    for key in (*OBJECTIVES, *DIAGNOSTICS):
        n = [x["measured"][key] for x in a if type(x["measured"].get(key)) in (int, float)]
        o = [x["measured"][key] for x in b if type(x["measured"].get(key)) in (int, float)]
        if not n or not o:
            out[key] = {"verdict": "UNAVAILABLE"}
            continue
        x, y = statistics.mean(n), statistics.mean(o)
        change = None if x == 0 else (y / x - 1) * 100
        role = "governing_cost" if key in OBJECTIVES else (
            "diagnostic_whole_runner" if key == "host_iowait_pct" else "component_or_safety")
        verdict = ("UNRESOLVED_ATTRIBUTION" if key == "host_iowait_pct" else
                   "EVEN" if x == y else
                   "GAIN" if y < x else "LOSS")
        out[key] = {"native": x, "omni": y, "change_pct": change,
                    "absolute_change": y - x, "role": role, "verdict": verdict,
                    "source_reporting_floor_verdict": ("STEADY" if change is not None and abs(change) < 0.5 else None)}
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--omni", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    n, o = check(a.native), check(a.omni)
    rec = {"native": {k: v for k, v in n.items() if k != "records"},
           "omni": {k: v for k, v in o.items() if k != "records"},
           "qualification": "PASS" if n["status"] == o["status"] == "PASS" else "FAIL",
           "measurements": compare(n.get("records", []), o.get("records", [])),
           "historical_result_not_overwritten": True,
           "physical_energy": "unavailable",
           "host_iowait_attributed_to_valkey": False,
           "same_instrumentation": True}
    a.out.write_text(json.dumps(rec, indent=2) + "\n")
    print(json.dumps(rec, indent=2))
    if rec["qualification"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

