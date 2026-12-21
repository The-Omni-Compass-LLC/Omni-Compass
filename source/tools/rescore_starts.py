# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every kept run's pod start wait read both ways, from the same signed raw files (pod_watch.json in each arm's folder).

The fault, found on 21 December 2026 in the omni-v27 Azure tuning case 45500458659: pilot/bench_report.py pod_starts
counted a pod that was deleted before it was ever Ready as waiting until the end of the measured window. omni-v27 lowers
the cap when pods wait for machines, and the pods it no longer needs are deleted while they wait: the old rule counted
each of them waiting on, minutes after it no longer existed. The rule now ends a pod's wait at the first of Ready, its
deletion stamp (metadata.deletionTimestamp, the API server's own) and the end of the window.

This tool prints, for every run folder it is given, each arm's pods started, the total wait and the time no machine would
take a pod, under the rule before 21 December ("old") and the rule now ("now"), the mean over the repetitions, and the
paired difference of Omni-Compass against native with its 95% interval (Student t over the repetitions). Nothing is
pooled across runs or engines; a repetition whose own integrity check fails (tools/bench_integrity.py) is named and left
out of both readings alike.

  python3 tools/rescore_starts.py --out results/live/POD_START_RESCORE.md "LABEL::SOURCE::DIR" ...

LABEL names the run, SOURCE says where its signed raw files are kept (printed as given), and DIR holds its bench-<arm>-<n>/
folders at any depth (an unpacked raw.tar.xz, or a run folder of the raw archive). Two more fields may follow, ::ARM::BASE,
the arm read against the base arm (by default the first compass arm against native).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pilot.bench_report import pod_records, score_pod_starts  # noqa: E402
from omnicompass.student_t import T95  # noqa: E402
from tools.legal import NOTICE  # noqa: E402

GAUGES = (("pods started", "pods started"), ("pod start wait, total (s)", "pod start wait, total (s)"),
          ("time pods had no machine to take them, pod-minutes", "time no machine would take a pod (pod-minutes)"))
ARM = re.compile(r"bench-(native|compass\d*)-(\d+)$")


def arms(d: Path):
    """{(arm, repetition): folder} for every arm folder under d that holds a pod watch."""
    out = {}
    for f in sorted(d.rglob("pod_watch.json")):
        m = ARM.search(f.parent.name)
        if m:
            out[(m.group(1), int(m.group(2)))] = f.parent
    return out


def paired(nat: dict, omni: dict):
    """Mean of each arm and the paired difference (omni - native) with its 95% interval over the repetitions both hold."""
    reps = sorted(set(nat) & set(omni))
    if not reps:
        return None
    d = [omni[r] - nat[r] for r in reps]
    n, mean = len(d), sum(d) / len(d)
    half = T95[n - 1] * math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1)) / math.sqrt(n) if n > 1 else float("nan")
    return {"repetitions": n, "native": sum(nat[r] for r in reps) / n, "omni": sum(omni[r] for r in reps) / n,
            "diff": mean, "ci95": [mean - half, mean + half]}


def read(label: str, source: str, d: Path, omni_arm: str = "", base: str = "native") -> dict:
    got, refused = {}, []
    for (arm, rep), folder in arms(d).items():
        try:
            rec = pod_records(folder)          # one read of the signed stream, scored under both rules
            if rec is None:
                continue
            got[(arm, rep)] = {"old": score_pod_starts(*rec, legacy=True), "now": score_pod_starts(*rec)}
        except (ValueError, RuntimeError, OSError) as error:
            refused.append({"arm": arm, "repetition": rep, "why": str(error).split(";")[0]})
    omni_arm = omni_arm or next((a for a in sorted({a for a, _ in got}) if a.startswith("compass")), None)
    rec = {"label": label, "source": source, "omni_arm": omni_arm, "base_arm": base, "refused": refused, "gauges": {}}
    for key, _ in GAUGES:
        rec["gauges"][key] = {}
        for rule in ("old", "now"):
            nat = {r: v[rule][key] for (a, r), v in got.items() if a == base and key in v[rule]}
            om = {r: v[rule][key] for (a, r), v in got.items() if a == omni_arm and key in v[rule]}
            rec["gauges"][key][rule] = paired(nat, om)
    return rec


def _finite(x):
    if isinstance(x, dict):
        return {k: _finite(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_finite(v) for v in x]
    return None if isinstance(x, float) and not math.isfinite(x) else x


def _f(x):
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:,.1f}"


def _pct(p):
    if not p or not p["native"]:
        return "—"
    return f"{p['diff'] / p['native'] * 100:+.1f}%"


def markdown(recs: list) -> str:
    L = [f"> {NOTICE}", "", "# Pod start wait read both ways: the rule before 21 December 2026 and the rule now", "",
         "Each run's own signed raw files (each arm's `pod_watch.json`, the API server's watch stream), read twice by "
         "`pilot/bench_report.py` `pod_starts`: **old**, a pod deleted before it was ever Ready counted waiting until the end "
         "of the window; **now**, its wait ends at its deletion stamp (the API server's `metadata.deletionTimestamp`, which "
         "includes the grace period, so a deleted pod's wait is counted a little long, never short). A pod Ready before its "
         "deletion is read the same by both rules. Means over the repetitions both arms hold; the paired difference is "
         "the Omni-Compass arm less the base arm (native unless the section names another), with its 95% interval (Student t). No run is pooled with another, and no "
         "engine with another. Built by `python3 tools/rescore_starts.py`.", ""]
    for rec in recs:
        L += [f"## {rec['label']}", "", f"Signed raw files: {rec['source']}; the arm `{rec['omni_arm']}` against `{rec.get('base_arm', 'native')}`."
              + (" Left out of both readings by their own integrity check: " + "; ".join(
                  f"{x['arm']} {x['repetition']} ({x['why']})" for x in rec["refused"]) + "." if rec["refused"] else ""), "",
              "| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |",
              "|---|---|---:|---:|---:|---:|---|"]
        for key, name in GAUGES:
            for rule in ("old", "now"):
                p = rec["gauges"][key][rule]
                if not p:
                    continue
                L.append(f"| {name} | {rule} | {p['repetitions']} | {_f(p['native'])} | {_f(p['omni'])} | {_pct(p)} | "
                         f"{p['diff']:+,.1f} ({_f(p['ci95'][0])} to {_f(p['ci95'][1])}) |")
        L.append("")
    moved = [r["label"] for r in recs
             if any((r["gauges"][k]["old"] or {}).get("omni") != (r["gauges"][k]["now"] or {}).get("omni")
                    or (r["gauges"][k]["old"] or {}).get("native") != (r["gauges"][k]["now"] or {}).get("native") for k, _ in GAUGES)]
    L += [f"**Of the {len(recs)} runs read here, the two rules differ in {len(moved)}**" + (": " + "; ".join(moved) + "." if moved else "."),
          "", "Where the two rules agree, no pod was deleted while it waited. Where they differ, the old rule counted time "
          "after a pod no longer existed; the rule now is the one every table reads from 21 December 2026 on. The tables "
          "already written read each run's signed summary as it was handed in; this page is the reading beside them.", "",
          "---", "", f"*{NOTICE}*", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path)
    ap.add_argument("runs", nargs="+", help="LABEL::SOURCE::DIR")
    a = ap.parse_args(argv)
    recs = []
    for spec in a.runs:
        label, source, d, *arms = spec.split("::")
        recs.append(read(label, source, Path(d), *arms))
    md = markdown(recs)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        a.out.with_suffix(".json").write_text(json.dumps({"runs": _finite(recs)}, indent=1, allow_nan=False) + "\n",
                                              encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
