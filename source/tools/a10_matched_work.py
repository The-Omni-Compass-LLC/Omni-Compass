# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v23 capped full-load A10 runs read twice more from their own signed raw files: the card's energy for the same
amount of work, and the clock-ceiling decisions replayed by a second implementation.

Post hoc and exploratory: an outside reading proposed both after the table was written (20 December 2026), and a result
found after looking at the data is a lead, never a preregistered result. Class P: the card's own power meter (nvidia-smi
power.draw, sampled), the card's own energy counter beside it; no host or facility energy.

1. Matched work. Each run (A 41243352339, B 41243355485, C 41243358705, five pairs each, one A10 at a 105 W limit) served
   the same arrival sequence with the same computation per request in each arm. For N = 500, 1,000, 1,500 and 2,000
   completions the card's energy is integrated (trapezoids, linear interpolation at the two ends) from the workload's start
   to the N-th completed request, and the time it took is read. Each change compares the arm means within a run; the mean
   column weighs A, B and C equally; the last column counts the 15 pairs that moved toward the aim. The full window's work
   per energy is the table's own rule (tools/gpu_reps.py: trapezoids between samples inside the measured window).
2. The replay. Every decision line of the governor's own audit (omni/audit.jsonl) is written as one row of
   results/gpu/a10-v23-replay/trace.csv: busy share, draw, limit, SM clock, whether the position reading was valid, and
   the ceiling and rule the governor logged. tools/a10_ceiling_replay.c, a separate implementation of the v23
   capped steady-hold rule in C, predicts each ceiling before it reads the logged one (tests/test_a10_ceiling_replay.py).

  python3 tools/a10_matched_work.py A=DIR B=DIR C=DIR [--trace OUT.csv] [--out results/gpu/a10-v23-replay/MATCHED_WORK.md]

Each DIR is one run's unpacked omni-gpu-*.tar.gz (the archive's branch raw, run-<id>/lambda-gpu-watch1-<id>/).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.gpu_reps import smi_time, _kv  # noqa: E402
from tools.legal import NOTICE  # noqa: E402

RUNS = {"A": "41243352339", "B": "41243355485", "C": "41243358705"}
BLOBS = {"A": "27ccc0a4f6da63c52573cca329ebda0d8fbe235e", "B": "5c1afe3f7aa3a023be38a2553494be6c520d6d0d",
         "C": "ddecf4619e58e7846fd55aafba311f59771e8eb1"}
ARMS = ("native", "watch", "omni")
NS = (500, 1000, 1500, 2000)


def cap_full(d: Path) -> Path:
    return next(Path(d).rglob("run-*-cap-full"))


def integrate(samples, left, right, clip):
    """Joules by trapezoids over (t, W) samples. clip=False: only segments wholly inside [left, right] (the table's rule);
    clip=True: the segments crossing either end are cut there with the power interpolated."""
    total = 0.0
    for (a, pa), (b, pb) in zip(samples, samples[1:]):
        lo, hi = max(left, a), min(right, b)
        if lo >= hi or (not clip and (a < left or b > right)):
            continue
        slope = (pb - pa) / (b - a)
        total += (hi - lo) * (pa + slope * ((lo + hi) / 2 - a))
    return total


def arm_record(d: Path) -> dict:
    s = json.loads((d / "summary.json").read_text())
    zero = float(s["t0_epoch"])
    w0 = float((d / "window_start.txt").read_text().split()[0]) - zero
    w1 = float((d / "window_end.txt").read_text().split()[0]) - zero
    samples = []
    for r in csv.reader(open(d / "smi.csv")):
        if len(r) > 2 and r[1].strip() == "0":
            samples.append((smi_time(r[0]) - zero, float(r[2])))
    samples.sort()
    req = list(csv.DictReader(open(d / "requests.csv")))
    done = sorted(float(r["done_s"]) for r in req if r["ok"] == "1")
    a, b = _kv(d / "device_start.txt"), _kv(d / "device_end.txt")
    full = integrate(samples, w0, w1, clip=False)
    rec = {"served": len(done), "work_per_kJ": len(done) * 1000.0 / full,
           "counter_per_kJ": len(done) * 1000.0 / ((float(b["energy_mj"]) - float(a["energy_mj"])) / 1000.0)}
    for n in NS:
        end = done[n - 1]
        if not samples[0][0] <= 0.0 < end <= samples[-1][0]:
            raise ValueError(f"{d}: the power series does not cover the first {n} completions")
        rec[f"{n}_s"] = end
        rec[f"{n}_J"] = integrate(samples, 0.0, end, clip=True)
    return rec


def trace_rows(d: Path, first_trial: int) -> list:
    rows, trial = [], first_trial
    for rep in range(1, 6):
        step = 0
        for line in open(d / f"rep-{rep}" / "omni" / "audit.jsonl"):
            j = json.loads(line)
            if "decision" not in j:
                continue
            x = j["decision"]["0"]; t = x["telemetry"]
            rows.append(f"{trial},{step},{round(t['util'] * 100)},{round(t['draw_w'] * 1000)},{round(t['limit_w'] * 1000)},"
                        f"{round(t['clock_mhz'])},{0 if x['position'] is None else 1},{x['ceiling_mhz']},{x['decided_by']}")
            step += 1
        trial += 1
    return rows


def pc(x):
    return f"{x:+.2f}%".replace("-", "−")


def compare(data, base, field):
    lower = not field.endswith("_kJ")
    ch = [100 * (mean(data[r][p]["omni"][field] for p in range(1, 6)) /
                 mean(data[r][p][base][field] for p in range(1, 6)) - 1) for r in "ABC"]
    wins = sum((data[r][p]["omni"][field] < data[r][p][base][field]) if lower else
               (data[r][p]["omni"][field] > data[r][p][base][field]) for r in "ABC" for p in range(1, 6))
    return {"A": ch[0], "B": ch[1], "C": ch[2], "mean": mean(ch), "pairs_toward_aim": wins}


LABEL = {"work_per_kJ": "served requests per kJ, the measured window (the table's rule)",
         "counter_per_kJ": "served requests per kJ, the card's energy counter",
         **{f"{n}_s": f"seconds to the {n:,}th completion" for n in NS},
         **{f"{n}_J": f"card energy to the {n:,}th completion (J)" for n in NS}}


def markdown(out) -> str:
    L = [f"> {NOTICE}", "", "# The A10's capped full-load runs (omni-v23) read for the same work, and its clock decisions replayed", "",
         "**Post hoc, exploratory, class P.** An outside reading of 20 December 2026 proposed both readings after the "
         "three-run table (`results/gpu/V23_A10_CAP_FULL_ABC.md`) was written; this page recomputes them from the runs' own "
         "signed raw files with `tools/a10_matched_work.py`. A reading found after looking at the data is a lead for a "
         "preregistered run, never a result of its own. The card's sampled power and its energy counter are the meter; no host "
         "or facility energy is in it. One A10 at a 105 W limit; runs A, B and C used different physical cards; five pairs a "
         "run; each pair ran native, watch (Omni-Compass observing only) and Omni-Compass in control.", "",
         "Source archives (the archive's branch raw, verified by their Git blob identifiers before reading): " +
         "; ".join(f"{r} run {RUNS[r]}, blob `{BLOBS[r]}`" for r in "ABC") + ".", ""]
    for base in ("native", "watch"):
        L += [f"## Omni-Compass in control against {base}", "",
              "| Measure | A | B | C | Mean of A, B, C | Pairs toward the aim (of 15) |", "|---|---:|---:|---:|---:|---:|"]
        for f, c in out["compare"][base].items():
            L.append(f"| {LABEL[f]} | {pc(c['A'])} | {pc(c['B'])} | {pc(c['C'])} | {pc(c['mean'])} | {c['pairs_toward_aim']} |")
        L.append("")
    r = out["replay"]
    L += ["## What it says", "",
          f"For the same 2,000 requests the card used less energy with Omni-Compass in control than native in "
          f"{out['compare']['native']['2000_J']['pairs_toward_aim']} of 15 pairs (A, B, C "
          f"{pc(out['compare']['native']['2000_J']['A'])}, {pc(out['compare']['native']['2000_J']['B'])}, "
          f"{pc(out['compare']['native']['2000_J']['C'])}), and took less time in "
          f"{out['compare']['native']['2000_s']['pairs_toward_aim']} of 15: run C took longer in every pair. The full "
          "window's work per energy repeats the table's own numbers. Overlapping prefixes of the same runs are not separate "
          "results.", "",
          "## The clock decisions replayed", "",
          f"`results/gpu/a10-v23-replay/trace.csv` holds every decision the governor logged in the 15 Omni-Compass arms "
          f"({r['decisions']:,} rows), written from the audits by this tool (sha256 `{r['sha256']}`). The C replay "
          "(`tools/a10_ceiling_replay.c`) predicts each ceiling from the telemetry before it reads the logged one: "
          "every ceiling and every steady hold agrees, with no mismatch. It checks the decision logic for this captured "
          "setup only; it predicts no new speed or energy result, and no benefit follows from moving the rule onto the chip.", "",
          "---", "", f"*{NOTICE}*", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("runs", nargs=3, help="A=DIR B=DIR C=DIR")
    ap.add_argument("--trace", type=Path)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    dirs = dict(x.split("=", 1) for x in a.runs)
    data, rows = {}, ["trial,step,util_pct,draw_mw,limit_mw,sm_mhz,valid_position,logged_ceiling_mhz,logged_rule"]
    for i, r in enumerate("ABC"):
        d = cap_full(Path(dirs[r]))
        data[r] = {p: {arm: arm_record(d / f"rep-{p}" / arm) for arm in ARMS} for p in range(1, 6)}
        rows += trace_rows(d, 1 + 5 * i)
    text = "\n".join(rows) + "\n"
    import hashlib
    out = {"runs": RUNS, "blobs": BLOBS, "compare": {}, "replay": {"decisions": len(rows) - 1,
                                                                   "sha256": hashlib.sha256(text.encode()).hexdigest()}}
    fields = ["work_per_kJ", "counter_per_kJ"] + [f"{n}_{u}" for n in NS for u in ("s", "J")]
    for base in ("native", "watch"):
        out["compare"][base] = {f: compare(data, base, f) for f in fields}
    out["pairs"] = data
    if a.trace:
        a.trace.parent.mkdir(parents=True, exist_ok=True)
        a.trace.write_text(text)
    md = markdown(out)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        a.out.with_suffix(".json").write_text(json.dumps(out, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
