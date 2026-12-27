# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The standard organism's scorecard (docs/STANDARD_ORGANISM_PREREGISTRATION.md). Class S: the cluster and every manager
are the real programs; the machines are KWOK nodes and the work is modelled (standard/plant.py).

Per arm, over the measured day (bins 0..23, the warm-up excluded):
  useful work      requests served without failing, summed over the day (each application's modelled demand x
                   (1 - its failed share)), in demand-millicore-seconds;
  bill             dollars: every ready machine's price an hour from the machine menu (standard/prices.py; on-demand
                   0.048 dollars a core-hour, spot 30% of it), over the day; node-hours beside it (a run before the menu
                   bills by node-hours, its 8-core machines at 0.384 dollars an hour, the same reading);
  work per dollar  useful work / dollars; the headline G = (1 + d_work) / (1 + d_bill) - 1;
  energy           modelled kWh (100 W idle, 300 W busy for every 8 cores of a machine);
  response time    the organism's p95 (traffic-weighted), mean over the day and the share of time over the 500 ms line;
  failed requests  share of the day's demand that failed;
  scaling scorecard (SPEC Research Group's elasticity metrics, Herbst et al.): on the web services' CPU, demand d(t) is
                   what the scalers' own target asks for (modelled use / 0.5) and supply s(t) the ready pods' requests;
                   under- and over-provisioning accuracy (mean (d-s)+/d and (s-d)+/d) and time share, and the number of
                   supply changes per hour (jitter);
  waiting pods     pod-minutes spent Pending.
Pairs: omni against native in the same repetition (A, B, C); each gauge's change in %; read with the house key
(GAIN / STEADY / LOSS / power given, 0.5% floor) and across A, B and C: the same sign in all three with every 95%
interval clear of zero, no difference beyond the noise, or the runs disagree.
Usage: python3 standard/score.py RUN_DIR [RUN_DIR ...] --out SCORE.json   (each RUN_DIR holds native/ and omni/)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

STEP_S_DEFAULT = 108.0
FLOOR = 0.005
HIGHER_BETTER = {"useful_work": True, "work_per_node_hour": True, "G": True, "node_hours": False, "dollars": False,
                 "work_per_dollar": True, "energy_kwh": False,
                 "p95_mean_ms": False, "slo_time_share": False, "failed_share": False, "under_accuracy": False,
                 "over_accuracy": False, "under_time_share": False, "over_time_share": False, "jitter_per_h": False,
                 "pending_pod_min": False,
                 # the stack's own cost (eleventh stamp, preregistration 6p): every process of the arm over the measured
                 # day (the managers, Omni-Compass's own and the plant's, so Omni's own cost counts against it) and the
                 # API server's requests, from the arm's static.json (run_arm.py Static)
                 "stack_processor_s": False, "api_requests": False}


def warmup_outages(d: Path, lead_s: float) -> list:
    """An app with no finite service ratio throughout pre-governor warm-up cannot start a paired trial."""
    seen, available = set(), set()
    with (d / "apps.csv").open() as f:
        for row in csv.DictReader(f):
            if float(row["t"]) >= -lead_s or float(row["demand_m"]) <= 0:
                continue
            seen.add(row["app"])
            if math.isfinite(float(row["worst_rho"])):
                available.add(row["app"])
    if not seen:
        raise ValueError("no pre-intervention workload samples")
    return sorted(seen - available)


def arm_score(d: Path) -> dict:
    if any(not (d / name).is_file() for name in ("RUN.json", "ticks.csv", "apps.csv")):
        return {"error": f"incomplete arm: {d.name}"}
    run = json.loads((d / "RUN.json").read_text()) if (d / "RUN.json").exists() else {}
    with (d / "ticks.csv").open() as stream:
        ticks = list(csv.DictReader(stream))
    with (d / "apps.csv").open() as stream:
        apps = list(csv.DictReader(stream))
    day_end = 24 * float(run.get("step_s", STEP_S_DEFAULT))
    tk = [r for r in ticks if 0.0 <= float(r["t"]) < day_end]
    if len(tk) < 2:
        return {"error": "no measured ticks"}
    node_s = energy_j = p95_sum = slo_t = pend_s = span = dollar_s = 0.0
    priced = "price_h" in (tk[0] or {})
    for a, b in zip(tk, tk[1:]):
        dt = float(b["t"]) - float(a["t"])
        span += dt
        node_s += int(a["nodes"]) * dt
        dollar_s += (float(a["price_h"]) if priced else int(a["nodes"]) * 0.384) * dt
        energy_j += float(a["power_w"]) * dt
        p95_sum += float(a["p95_ms"]) * dt
        slo_t += dt if float(a["p95_ms"]) > 500.0 else 0.0
        pend_s += int(a["pending"]) * dt
    by_t = defaultdict(list)
    for r in apps:
        t = float(r["t"])
        if 0.0 <= t < day_end:
            by_t[t].append(r)
    ts = sorted(by_t)
    if span <= 0 or len(ts) < 2:
        return {"error": "insufficient measurement coverage"}
    work = demand_tot = failed = 0.0
    under = over = under_t = over_t = 0.0
    changes, last_supply = 0, None
    for t0, t1 in zip(ts, ts[1:]):
        dt = t1 - t0
        rows = by_t[t0]
        dem = sum(float(r["demand_m"]) for r in rows)
        fail = sum(float(r["demand_m"]) * float(r["fail"]) for r in rows)
        work += (dem - fail) * dt; demand_tot += dem * dt; failed += fail * dt
        d_cpu = sum(float(r["demand_m"]) / 0.5 for r in rows)       # what the scalers' 50% target asks for
        s_cpu = sum(float(r["req_m"]) for r in rows)
        if d_cpu > 0:
            under += max(0.0, d_cpu - s_cpu) / d_cpu * dt; over += max(0.0, s_cpu - d_cpu) / d_cpu * dt
            under_t += dt if s_cpu < d_cpu else 0.0; over_t += dt if s_cpu > d_cpu else 0.0
        if last_supply is not None and abs(s_cpu - last_supply) > 1e-6:
            changes += 1
        last_supply = s_cpu
    if demand_tot <= 0:
        return {"error": "no measured demand"}
    aspan = ts[-1] - ts[0]
    # each stacked benchmark's own numbers (shown beside the body's, not judged on their own: preregistration 6p): the
    # work it got done, its failed share and its mean 95th-percentile response time over the day
    per = {}
    for t0, t1 in zip(ts, ts[1:]):
        dt = t1 - t0
        for r in by_t[t0]:
            q = per.setdefault(r["app"], {"work": 0.0, "demand": 0.0, "failed": 0.0, "p95_s": 0.0, "span": 0.0})
            dem, fl = float(r["demand_m"]), float(r["demand_m"]) * float(r["fail"])
            q["work"] += (dem - fl) * dt; q["demand"] += dem * dt; q["failed"] += fl * dt
            p95 = float(r["p95_ms"])
            if math.isfinite(p95):
                q["p95_s"] += p95 * dt; q["span"] += dt
    apps_out = {k: {"work": q["work"] / aspan * day_end, "failed_share": q["failed"] / q["demand"] if q["demand"] else 0.0,
                    "p95_mean_ms": q["p95_s"] / q["span"] if q["span"] else None} for k, q in sorted(per.items())}
    # every total is put on the same day length (both arms' ticks land a little differently)
    nh = node_s / span * day_end / 3600.0
    dollars = dollar_s / span * day_end / 3600.0
    work = work / aspan * day_end
    demand_tot = demand_tot / aspan * day_end
    failed = failed / aspan * day_end
    return {"useful_work": work, "demand": demand_tot, "failed_share": failed / demand_tot if demand_tot else 0.0,
            "node_hours": nh, "work_per_node_hour": work / nh if nh else 0.0,
            "dollars": dollars, "work_per_dollar": work / dollars if dollars else 0.0, "priced_by_menu": priced, "energy_kwh": energy_j / span * day_end / 3.6e6,
            "p95_mean_ms": p95_sum / span, "slo_time_share": slo_t / span, "pending_pod_min": pend_s / span * day_end / 60.0,
            "under_accuracy": under / aspan, "over_accuracy": over / aspan, "under_time_share": under_t / aspan,
            "over_time_share": over_t / aspan, "jitter_per_h": changes / (aspan / 3600.0), "measured_s": span,
            "copies": run.get("copies"), "managers_ran": run.get("managers_ran", {}), "apps": apps_out, **_static(d)}


def _static(d: Path) -> dict:
    """The arm's own processes over the day (static.json), where the run wrote it; nothing where it did not."""
    f = d / "static.json"
    if not f.exists():
        return {}
    s = json.loads(f.read_text())
    out = {}
    if s.get("processor_s_total") is not None:
        out["stack_processor_s"] = float(s["processor_s_total"])
    if s.get("api_requests") is not None:
        out["api_requests"] = float(s["api_requests"])
    return out


def pct(o, n):
    if n == 0:
        return 0.0 if o == 0 else math.copysign(math.inf, o)
    return (o - n) / abs(n)


def reading(key, deltas):
    hb = HIGHER_BETTER.get(key, True)
    good = [(d if hb else -d) for d in deltas]
    mean = sum(good) / len(good)
    if len(good) >= 2:
        sd = math.sqrt(sum((g - mean) ** 2 for g in good) / (len(good) - 1))
        t = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776}.get(len(good), 2.0)
        half = t * sd / math.sqrt(len(good))
    else:
        half = math.inf
    if abs(mean) < FLOOR:
        word = "STEADY"
    else:
        word = "GAIN" if mean > 0 else ("power given" if key in ("node_hours", "dollars", "energy_kwh") else "LOSS")
    signs = {1 if g > FLOOR else (-1 if g < -FLOOR else 0) for g in good}
    if len(good) >= 2 and mean - half > 0 and min(good) > 0:
        conf = "better in every run, interval clear of zero"
    elif len(good) >= 2 and mean + half < 0 and max(good) < 0:
        conf = "worse in every run, interval clear of zero"
    elif len(signs - {0}) > 1:
        conf = "the runs disagree"
    else:
        conf = "no difference beyond the noise"
    return {"mean_change_good_direction": mean, "ci95_half": half, "word": word, "across_runs": conf}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    pairs = []
    for r in a.runs:
        r = Path(r)
        plans = [r / arm / "methods_plan.json" for arm in ("native", "omni")]
        if any(p.exists() for p in plans):
            if not all(p.exists() for p in plans) or json.loads(plans[0].read_text()) != json.loads(plans[1].read_text()):
                pairs.append({"run": r.name, "error": "unmatched method assignments"})
                continue
        nat, omni = arm_score(r / "native"), arm_score(r / "omni")
        if "error" in nat or "error" in omni:
            pairs.append({"run": r.name, "error": nat.get("error") or omni.get("error")})
            continue
        if nat["copies"] != omni["copies"] or nat["apps"].keys() != omni["apps"].keys():
            pairs.append({"run": r.name, "error": "unmatched copies or applications"})
            continue
        if nat["failed_share"] >= 1 or nat["dollars"] <= 0 or omni["dollars"] <= 0:
            pairs.append({"run": r.name, "error": "undefined work per dollar comparison"})
            continue
        ch = {k: pct(omni[k], nat[k]) for k in HIGHER_BETTER if k in nat and k in omni}
        # both arms serve the same recorded demand; useful work moves only with the share that failed (the ticks of
        # the two arms land a little differently, which must not read as work)
        ch["useful_work"] = (1 - omni["failed_share"]) / (1 - nat["failed_share"]) - 1
        bill = "dollars" if "dollars" in ch else "node_hours"
        g = (1 + ch["useful_work"]) / (1 + ch[bill]) - 1 if ch[bill] > -1 else math.inf
        ch["G"] = g
        ch["work_per_dollar"] = g
        ch["work_per_node_hour"] = ((1 + ch["useful_work"]) / (1 + ch["node_hours"]) - 1) if ch["node_hours"] > -1 else math.inf
        pairs.append({"run": r.name, "native": nat, "omni": omni, "change": ch})
    good = [p for p in pairs if "change" in p]
    if len(good) != len(pairs):
        good = []  # preserve individual records, never publish a surviving subset as the requested series
    summary = {k: reading(k, [p["change"][k] for p in good]) for k in HIGHER_BETTER
               if good and all(k in p["change"] for p in good)}
    out = {"class": "S (real control plane and managers, KWOK nodes, modelled load)", "pairs": pairs, "summary": summary}
    Path(a.out).write_text(json.dumps(out, indent=1))
    for k, v in summary.items():
        print(f"{k:20s} {v['mean_change_good_direction'] * 100:+8.2f}%  ±{v['ci95_half'] * 100:6.2f}  {v['word']:12s} {v['across_runs']}")
    # each stacked benchmark's own numbers, native and Omni on top, averaged over the runs (shown, not judged)
    names = sorted({k for p in good for k in p["native"].get("apps", {})} & {k for p in good for k in p["omni"].get("apps", {})})
    if names:
        print("each benchmark (mean over runs)   work native -> omni      failed share native -> omni    p95 ms native -> omni")
        for k in names:
            ps = [p for p in good if k in p["native"].get("apps", {}) and k in p["omni"].get("apps", {})]
            def avg(arm, key):
                xs = [p[arm]["apps"][k][key] for p in ps if p[arm]["apps"][k][key] is not None]
                return sum(xs) / len(xs) if xs else float("nan")
            wn, wo = avg("native", "work"), avg("omni", "work")
            print(f"  {k:14s} {wn:14.0f} -> {wo:<14.0f} ({pct(wo, wn) * 100:+6.2f}%)   {avg('native', 'failed_share'):.4f} -> "
                  f"{avg('omni', 'failed_share'):.4f}            {avg('native', 'p95_mean_ms'):7.1f} -> {avg('omni', 'p95_mean_ms'):7.1f}")
    for pair in pairs:
        if "error" in pair:
            print(f"{pair['run']}: {pair['error']}", file=sys.stderr)
    return int(len(good) != len(pairs))


if __name__ == "__main__":
    sys.exit(main())
