# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Work for the bill: the one number the receipts must prove (the founder's words of 2 November 2026: "how much work is being
done in the bill and native, and how much is being done with OmniCompass on it ... that is only the only thing we need to in
the end prove, is that we get more work for the bill ... formalize this equation to add up to explain its whole total benefit
and how it is and where it does and lives").

The equation, one line per place and one for the two together, every term read from a receipt the repository holds
(results/TWO_BILLS.json, written by tools/two_bills.py from each place's own table); nothing here is a new measurement:

    E(p, a)   = W(p, a) / B(p, a)                       the work done for each dollar of the bill, place p, arm a
    G(p)      = E(p, omni) / E(p, native) − 1           the benefit in place p: more work for the bill when G(p) > 0
              = (1 + w(p)) / (1 + b(p)) − 1             w = the change in the work done, b = the change in the bill
              ≈ w(p) − b(p)                             for small changes (exactly: ln(1 + G) = ln(1 + w) − ln(1 + b))
    G(total)  = Σₚ S(p)(1 + w(p)) / Σₚ S(p)(1 + b(p)) − 1
                                                        for an owner who runs work in both places, S(p) the owner's own native
                                                        spend in place p over one period (never the benchmark windows, whose
                                                        lengths are arbitrary); a system that runs in one place reads that
                                                        place's G alone

    W  the work done, as each place's own receipt counts it: on the chip the requests served within the arm's fixed window (the
       card's receipt counts no response line); through the cloud the requests answered inside the response line (the work meter)
    B  the bill: on bare metal the card's metered window at the launch price (seconds × $1.29 an hour, tools/two_bills.py, not a
       billing statement); through the cloud the cloud's own bill at list price (machine-hours × the price); B = Σₖ cₖ over the
       bill's components, b = Σₖ sₖ·bₖ with sₖ each component's share of native's bill

Each run is read on its own (G of run 1, 2 and 3, each with its own word) and the three together by the one key
(tools/readings.py: the mean of the runs' changes from 0.5% up reads GAIN or LOSS; runs that move 0.5% or more in opposite
directions read "the runs disagree"). A place whose receipt counts no work, or that is not yet run, has no G and says so;
G(total) is read only for an owner's stated spend and only when every place's G is read on the engine that stands. The bill is
read where it is paid (the chip's rental and meter, the cloud's own bill); what Omni-Compass wrote in each receipt's run is named
beside it (on the A10 the card's own power limit and clock ceiling under the operator's cap; in the cloud set read so far the
machines alone, at the tune-down).

    python3 tools/work_per_bill.py           write results/WORK_PER_BILL.json and docs/WORK_PER_BILL.md
    python3 tools/work_per_bill.py --check   exit 1 when they are not what the receipts give
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.legal import stamp  # noqa: E402
from tools.readings import HIGHER, OWN_RUNS, three_run_reading  # noqa: E402
from tools.company_attribution import normalize as canonical_name  # noqa: E402

SRC = ROOT / "results" / "TWO_BILLS.json"
OUT_JSON = ROOT / "results" / "WORK_PER_BILL.json"
OUT_MD = ROOT / "docs" / "WORK_PER_BILL.md"


def _pct(x: float) -> str:
    t = f"{x * 100:+.2f}%"
    return "±0.00%" if t in ("+0.00%", "-0.00%") else t.replace("-", "−")


def run_g(native: dict, omni: dict) -> dict:
    """One run: w, b and G = (1 + w)/(1 + b) − 1 (the ratio of the two arms' work per dollar, the same arithmetic, checked)."""
    w = omni["work"] / native["work"] - 1
    b = omni["bill"] / native["bill"] - 1
    g = (1 + w) / (1 + b) - 1
    g_receipt = (omni["work"] / omni["bill"]) / (native["work"] / native["bill"]) - 1
    if abs(g - g_receipt) > 1e-12:
        raise SystemExit(f"the identity G = (1 + w)/(1 + b) − 1 fails on a receipt: {g} against {g_receipt}")
    return {"w": w, "b": b, "G": g, "approx_w_minus_b": w - b, "log_check": math.log1p(g) - (math.log1p(w) - math.log1p(b)),
            "Y_native": native["work"] / native["bill"], "Y_omni": omni["work"] / omni["bill"],
            "W": [native["work"], omni["work"]], "B": [native["bill"], omni["bill"]]}


def places() -> dict:
    tb = json.loads(SRC.read_text(encoding="utf-8"))
    out = {}
    chip = tb.get("chip") or {}
    runs = []
    for i, pr in enumerate(chip.get("per_run") or [], 1):
        g = run_g(pr["native"], pr["omni"])
        runs.append({"run": i, "id": (chip.get("runs") or [None] * 9)[i - 1], **g})
    if runs:
        # no interval is carried for a run's work per dollar, so no run is counted beyond the noise (the key then reads by the mean)
        rd = three_run_reading([{"native": r["Y_native"], "omni": r["Y_omni"], "diff": r["Y_omni"] - r["Y_native"]} for r in runs], HIGHER)
        out["bare_metal"] = {"label": "Bare metal: the chip's own bill (the card's rental) and the work it served", "engine": chip.get("engine"),
                             "title": chip.get("title"), "source": "results/TWO_BILLS.json chip (results/gpu/V23_A10_CAP_FULL_ABC.json)",
                             "runs": runs, "mean_G": sum(r["G"] for r in runs) / len(runs), "reading": (rd if isinstance(rd, str) else rd[0] if isinstance(rd, (list, tuple)) else str(rd)).replace("**", ""),
                             "status": "read"}
    cl = tb.get("cloud") or {}
    if cl and cl.get("form") == "three runs":
        # W is a rate here. G compares mean rate divided by mean window cost.
        # table_G, from the direct work-meter row, is the primary count per dollar comparison.
        runs = []
        for i, r in enumerate(cl.get("per_run") or [], 1):
            (wn, wo), (bn, bo) = r["work"], r["bill"]
            w, b = wo / wn - 1, bo / bn - 1
            G = (1 + w) / (1 + b) - 1
            runs.append({"run": i, "id": ((cl.get("runs") or [{}] * 9)[i - 1] or {}).get("run"), "w": w, "b": b, "G": G,
                         "approx_w_minus_b": w - b, "log_check": math.log1p(G) - (math.log1p(w) - math.log1p(b)),
                         "Y_native": wn / bn, "Y_omni": wo / bo, "W": [wn, wo], "B": [bn, bo],
                         "table_G": (r["per_dollar"][1] / r["per_dollar"][0] - 1) if r.get("per_dollar") and r["per_dollar"][0] else None})
        pd = [v for k_, v in (cl.get("rows") or {}).items() if k_.startswith("work per dollar")]
        out["cloud"] = {"label": "Through the cloud: the cloud's own bill and the work answered inside the line", "engine": cl.get("engine"),
                        "conditions": "Omni-Compass at the max on top of Azure's own autoscaler, the work meter's stepped rate (the founder's "
                                      "order of 31 October: no hard rule)",
                        "title": cl.get("title"), "source": f"results/TWO_BILLS.json cloud ({cl.get('page')})", "runs": runs,
                        "repetitions": cl.get("repetitions"), "mean_G": sum(r["G"] for r in runs) / len(runs) if runs else None,
                        "b": sum(r["b"] for r in runs) / len(runs) if runs else None,
                        "w": sum(r["w"] for r in runs) / len(runs) if runs else None,
                        "G": sum(r["G"] for r in runs) / len(runs) if runs else None,
                        "reading": (pd[0]["reading"] if pd else "").replace("**", ""), "status": "read"}
    elif cl:
        bn, bo = (cl.get("bill") or {}).get("native"), (cl.get("bill") or {}).get("omni")
        has_work = bool(cl.get("work_key")) and bool(cl.get("work"))
        out["cloud"] = {"label": "Through the cloud: the cloud's own bill and the work answered inside the line", "engine": cl.get("engine"),
                        "conditions": cl.get("conditions") or ("Omni-Compass on top of native at the tune-down (dial save) on the machines alone "
                                                               "(OMNI_MACHINES_ONLY=1), the rule of 14 October struck on 31 October"),
                        "source": f"results/TWO_BILLS.json cloud ({cl.get('page')})",
                        "b": (bo / bn - 1) if bn and bo else None, "bill": [bn, bo], "repetitions": cl.get("repetitions"),
                        "w": None, "G": None,
                        "status": "read" if has_work else "work not counted",
                        "note": ("the set counted the bill and the machine-hours but not the work done (its load sent a fixed rate of "
                                 "requests, so its work could not grow); the work per dollar waits for the sets at the max with the work "
                                 "meter (scripts/azure_queue.txt), on the engine that stands")}
    for o in tb.get("organisms") or []:
        key = "organisms_" + ("chip" if o.get("where") == "chip" else "cloud") + "_" + (o.get("table") or o.get("label") or "x").split("/")[-1].split(".")[0]
        out[key] = {"label": o.get("label"), "status": o.get("status"), "runs": o.get("runs"), "table": o.get("table"), "G": None,
                    "reader": "tools/two_bills.py reads its card rows (requests served, energy) as the A10's" if o.get("where") == "chip"
                              else "no reader yet writes its W and B: tools/two_bills.py reads card rows only"}
    return out


LADDER = ROOT / "results" / "model_gate" / "V23_LADDER_CORRECTED.json"
LADDER_PAGE = "results/model_gate/V23_LADDER_CORRECTED.md"


def ladder_cloud() -> dict | None:
    """The machine-hours our own model reads against native at every beat in the cloud's setting at the max (class S, the work
    fixed by the model's own load), from the corrected ladder's record; None when the record is absent."""
    try:
        d = json.loads(LADDER.read_text())
        rel = {int(b): r["machine_hours"]["vs_native"]["relative"] for b, r in d["models"]["pace_cloud"]["rows"].items()}
    except (OSError, KeyError, ValueError, TypeError):
        return None
    main = int(d.get("main_s") or 60)
    return {"lo": min(rel.values()), "hi": max(rel.values()), "main": rel.get(main), "main_s": main}


def ladder_words() -> str:
    lc = ladder_cloud()
    if not lc:
        return "our own model of the cloud at the max is not read here (its record is absent)"
    at = f", {100 * lc['main']:.0f}% at the main engine's {lc['main_s']} s" if lc.get("main") is not None else ""
    return (f"our own model at the max reads the machine-hours up {100 * lc['lo']:.0f}% to {100 * lc['hi']:.0f}% across the beats"
            f"{at}, with the work fixed by the model's own load (`{LADDER_PAGE}`, class S)")


def aim(db: float = 0.01, dw: float = 0.12, spend: float = 100.0) -> dict:
    """The founder's aim of 31 October put through the equation on an example spend ($ M a year): the bill up db, the work up dw.
    Every dollar figure is at native's price per unit of work, p0 = native's bill / native's work."""
    g = (1 + dw) / (1 + db) - 1
    return {"G": g, "work_x": 1 + dw, "bill": spend * (1 + db), "work_value": spend * (1 + dw), "more_work": spend * dw, "more_bill": spend * db,
            "per_spend": spend * g, "native_work_cost": spend / (1 + g)}


def owner_bill(items: dict, moved: dict) -> dict:
    """An owner's own bill read through the equation: items {line: dollars a period, native}, moved {line: change in that line's
    quantity with Omni-Compass on native, as a fraction}. Returns B native, B with Omni-Compass, b and each line's share."""
    bn = sum(items.values())
    bo = sum(c * (1 + moved.get(k, 0.0)) for k, c in items.items())
    return {"B_native": bn, "B_omni": bo, "b": bo / bn - 1, "shares": {k: c / bn for k, c in items.items()}}


def total_for(spend: dict, wb: dict) -> float:
    """G(total) for an owner's own native spend S(p) in each place over one period: Σ S(p)(1 + w(p)) / Σ S(p)(1 + b(p)) − 1.
    It equals the change in total work per dollar with each place's work valued at native's own price per unit of work there,
    and it always lies between the places' own G (it is their mean weighted by Omni-Compass's spend)."""
    num = sum(spend[p] * (1 + wb[p][0]) for p in spend)
    den = sum(spend[p] * (1 + wb[p][1]) for p in spend)
    return num / den - 1


def total(pl: dict) -> dict:
    """G(total) is never read from the benchmark receipts (their windows' lengths are arbitrary): it is read for an owner's own
    spend in each place (total_for), once every place's G is read on the engine that stands."""
    cl = pl.get("cloud") or {}
    why = ("read only for an owner's stated native spend in each place, never from the benchmark windows; and only once every "
           "place's G is read on the engine that stands (the cloud's work is not yet counted)")
    return {"G": None, "status": why if cl.get("G") is None else "read only for an owner's stated native spend in each place"}


def build() -> dict:
    pl = places()
    return {"equation": {"E": "E(p, a) = W(p, a) / B(p, a)", "G": "G(p) = E(p, omni) / E(p, native) − 1 = (1 + w(p)) / (1 + b(p)) − 1 ≈ w(p) − b(p)",
                         "total": "G(total) = Σₚ S(p)(1 + w(p)) / Σₚ S(p)(1 + b(p)) − 1, S(p) the owner's native spend in place p",
                         "bill": "B = Σₖ cₖ, b = Σₖ sₖ·bₖ, sₖ = cₖ(native) / B(native)"},
            "places": pl, "total": total(pl), "source": "results/TWO_BILLS.json (tools/two_bills.py)"}


def markdown(d: dict) -> str:
    places = d["places"]
    cloud, chip = places.get("cloud") or {}, places.get("bare_metal") or {}
    rows = cloud.get("runs") or []
    lines = [
        "# Useful work per dollar: what the comparison measures", "",
        "A useful response is defined by the workload. Azure counts successful responses within its "
        "time limit. The A10 test counts served requests. Keep those units and cost boundaries separate.", "",
        "## The equation", "",
        "For a fixed workload and accounting boundary, let W be a useful count and B its attributable cost. "
        "Subscripts N and O denote native and Omni on native. With W_N, B_N and B_O positive:", "",
        "    E = W / B                         useful responses per dollar",
        "    w = W_O / W_N − 1                 fractional change in work",
        "    b = B_O / B_N − 1                 fractional change in cost",
        "    G = E_O / E_N − 1 = (w − b) / (1 + b)", "",
        "G is positive exactly when w exceeds b. Subtracting the cost change again double counts it. "
        "Use absolute differences for zero baselines. A performance comparison also needs service, "
        "safety and resource limits; the ratio alone does not enforce them.", "",
        "## What the receipts say today", "",
    ]
    if rows and all(r.get("table_G") is not None for r in rows):
        primary = sum(r["table_G"] for r in rows) / len(rows)
        lines += [
            f"**Azure AKS · {cloud['engine']} · {cloud['repetitions']} matched pairs.** "
            f"The primary [work-meter result](../{cloud['source'].split('(')[-1].rstrip(')')}) is "
            f"**{primary:+.2%} useful responses per list-price compute dollar**. The response rate within target "
            f"changed by {cloud['w']:+.1%} and compute cost by {cloud['b']:+.1%}. "
            "These are separate equal means of set-level changes. The meter records increased scheduling "
            "and total startup waiting. Read the paired intervals and all adverse rows alongside the ratio.", "",
            "For each repetition divide the number of qualifying responses by that repetition’s estimated "
            "compute cost. Average those ratios within each arm of a set. Compare the two arm means, then "
            "average the relative changes across sets. This is the primary column below.", "",
            "| Run | Responses/s within target, N → O | Window cost, N → O | Primary: responses/$ | Secondary: rate/window cost |",
            "|---|---:|---:|---:|---:|",
        ]
        for r in rows:
            lines.append(f"| {r['id']} | {r['W'][0]:.3f} → {r['W'][1]:.3f} | "
                         f"${r['B'][0]:.5f} → ${r['B'][1]:.5f} | {r['table_G']:+.2%} | {r['G']:+.2%} |")
        lines += [
            "", f"**Why the secondary result is {cloud['mean_G']:+.2%}.** The historical JSON fields "
            "`Y_native` and `Y_omni` divide the arm’s mean response rate (requests/s) by its mean window "
            "cost ($). Their units are requests/(s·$), not requests/$. The field `G` compares these two "
            "quantities. Window lengths vary. Even at fixed duration, the mean of ratios and the ratio of "
            "means need not agree. The field `table_G` uses the original count-per-dollar measure. "
            "Do not combine the two percentages or assign one measure the other’s confidence intervals.", "",
        ]
    elif cloud:
        lines += ["**Azure:** No complete three-set work-per-dollar comparison in this input. "
                  "A bill alone does not measure useful work.", ""]
    if chip.get("runs"):
        lines += [
            f"**{chip['title']}.** Cost is measured rental time priced at $1.29/hour. "
            "It is not an electricity bill. [Card results](../results/TWO_BILLS.md).", "",
            "| Run | Served, N → O | Rental cost, N → O | Served per dollar, N → O | Change |",
            "|---|---:|---:|---:|---:|",
        ]
        for r in chip["runs"]:
            lines.append(f"| {r['run']} | {r['W'][0]:,.1f} → {r['W'][1]:,.1f} | "
                         f"${r['B'][0]:.5f} → ${r['B'][1]:.5f} | "
                         f"{r['Y_native']:,.0f} → {r['Y_omni']:,.0f} | {r['G']:+.2%} |")
        lines += ["", f"Source verdict: **{chip['reading']}**. The third run served fewer requests "
                  "and had higher latency even though energy per served request fell. No paired interval "
                  "is supplied for the rental-dollar ratio.", ""]
    lines += [
        "## Where the benefit lives and where it is counted", "",
        "Only a common multiplier on the entire cost cancels in a relative comparison. Discounts, "
        "different machine mixes, startup time, data transfer and fixed fees can all change the result. "
        "A controller can request a change; it does not determine the provider’s delivery time or prices.", "",
        "## The bill, line by line", "",
        "For each non-overlapping cost item with positive native cost, weight its fractional change by "
        "its share of native cost. Add any new costs divided by total native cost. Count electricity "
        "only if priced separately. Include any license, operations, network and storage charges appropriate "
        "to the decision. [Alert minutes](../results/OVERSIGHT.md) are not staff hours or wages.", "",
        "## Reading your own bill: a worked example", "",
        "Example only: $3,240 compute + $40 transfer + $30 storage = $3,310. A 10% compute cut with "
        "everything else fixed saves $324, or 9.79% of this total. This is not an Azure receipt.", "",
        "## A $100 million budget, read by the equation", "",
        "Illustration only: a 12% increase in useful work for a 1% increase in cost gives "
        "1.12 / 1.01 − 1 = 10.89% more work per dollar. Spending $101 million would then deliver "
        "the equivalent of $112 million of native work. At a fixed $100 million, the equivalent would be "
        "$110.89 million **if** that efficiency held at the new load. Neither is an observed saving.", "",
        "## Is it proven?", "",
        "For a portfolio scenario only, let S_p be native spending and value each workload at its own "
        "native price per useful unit over one period. Then:", "",
        "    G_total = Σ S_p(1 + w_p) / Σ S_p(1 + b_p) − 1", "",
        "This is a weighted mean of the individual gains with weights proportional to S_p(1 + b_p), "
        "not S_p alone. It requires non-overlapping costs, a declared valuation and comparable service. "
        "No such combined deployment is measured here. A different machine, delay, demand pattern or "
        "capacity cap may change the outcome. A 5% control cushion is not a 5% thermal margin.", "",
        "[All four arms and other workloads](../results/TWO_BILLS.md) · "
        "[Calculation record](../results/WORK_PER_BILL.json) · "
        "[Earlier worked examples, retained for history](https://github.com/The-Omni-Compass-LLC/Omni-Compass/blob/4d826a6db43503704100059ad072b7511e35b8e9dc19323a885018fea89f03e4/source/docs/WORK_PER_BILL.md)", "",
        OWN_RUNS,
    ]
    return canonical_name("\n".join(stamp(lines)) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = build()
    js = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
    md = markdown(d)
    if a.check:
        bad = [p.relative_to(ROOT).as_posix() for p, s in ((OUT_JSON, js), (OUT_MD, md)) if not p.exists() or p.read_text(encoding="utf-8") != s]
        print("work for the bill: " + ("in line with the receipts" if not bad else ", ".join(bad) + " differ (python3 tools/work_per_bill.py)"))
        return 1 if bad else 0
    OUT_JSON.write_text(js, encoding="utf-8")
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"{OUT_MD.relative_to(ROOT)}, {OUT_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
