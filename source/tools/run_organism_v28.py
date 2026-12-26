#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Run the omni-v28 organism (v28/catalog_v28.csv, every muscle the builder writes) in the realm harness as one body.

  python3 tools/run_organism_v28.py                    development seeds 11 12 13 (a look; never reported)
  python3 tools/run_organism_v28.py --seeds 11 --out DIR

Every muscle is a modelled body here (class S): the 1,107 tower muscles on their own plants, and the added muscles
(the standard stack's 103 scaled services and the managers' settings) on the compute plant their row names. Three arms
on each seed, as realms/harness.py runs them: native; Omni-Compass watching (writes nothing, must equal native); the
compass law on top (the kill switch pulled at 80% of the run, every setting walked back). It proves the organism runs as
one body and hands every setting back; it is not the campaign (docs/OMNI_V28_PLAN.md section 8) and its numbers are not
results. The preregistered seeds are not used here.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from realms.harness import catalog, run_organism, paired_organism, interval  # noqa: E402

DEV_SEEDS = [11, 12, 13]
CATALOG = ROOT / "v28" / "catalog_v28.csv"


def groups(rows):
    """Index lists of the three parts of the organism, in catalog order (the harness keeps plants in row order), each
    named with its own count."""
    g = {"tower": [], "scaled services": [], "manager settings": []}
    for i, r in enumerate(rows):
        if not r["muscle_id"].startswith("V28-"):
            g["tower"].append(i)
        elif r["family"].startswith("Standard stack"):
            g["scaled services"].append(i)
        else:
            g["manager settings"].append(i)
    return {f"{k} ({len(v):,})": v for k, v in g.items()}


def one_seed(seed):
    rows = catalog(str(CATALOG))
    t = time.time()
    r = run_organism(rows, seed)
    out = {"seed": seed, "elapsed_s": round(time.time() - t, 1), "watch_equal": r["watch_equal"],
           "watch_writes": r["watch"]["writes"], "compass_writes": r["compass"]["writes"],
           "after_kill_writes": r["compass"]["after_kill_writes"], "restore_ok": r["compass"]["restore_ok"],
           "whole": paired_organism(r["compass"], r["native"]), "parts": {}}
    for name, idx in groups(rows).items():
        sub = lambda arm: {"plants": [r[arm]["plants"][i] for i in idx]}  # noqa: E731
        out["parts"][name] = paired_organism(sub("compass"), sub("native"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", type=int, nargs="+", default=DEV_SEEDS)
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28"))
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if any(3000 <= s < 3010 for s in a.seeds):
        raise SystemExit("run_organism_v28: the preregistered seeds 3000-3009 are not for a look")
    rows = catalog(str(CATALOG))
    sys.path.insert(0, str(ROOT / "tools"))
    size = json.loads((ROOT / "results" / "organism_v28" / "ORGANISM_V28.json").read_text())["size"]   # the builder's count
    if len(rows) != size:
        raise SystemExit(f"run_organism_v28: the catalog has {len(rows)} muscles, not the organism's {size:,}")
    with ProcessPoolExecutor(a.workers) as ex:
        per = list(ex.map(one_seed, a.seeds))
    summary = {}
    for key in ["whole"] + list(per[0]["parts"]):
        rec = [p["whole"] if key == "whole" else p["parts"][key] for p in per]
        summary[key] = {k: [round(x, 5) for x in interval([c[k] for c in rec])] for k in ("primary", "work", "energy", "viol_pp")}
    try:
        commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"], text=True).strip())
    except Exception:
        commit, dirty = "unknown", True
    doc = {"what": f"the omni-v28 organism, {len(rows):,} muscles as one body in the realm harness (class S)",
           "status": "development seeds: a look that the organism runs and hands back; never reported as a result",
           "seeds": a.seeds, "commit": commit, "dirty": dirty, "muscles": len(rows),
           "every seed: watch equal to native": all(p["watch_equal"] for p in per),
           "every seed: watch wrote nothing": all(p["watch_writes"] == 0 for p in per),
           "every seed: nothing written after the kill switch": all(p["after_kill_writes"] == 0 for p in per),
           "every seed: every setting handed back": all(p["restore_ok"] for p in per),
           "summary (mean, low, high of the 95% interval over the seeds; compass against native)": summary,
           "per_seed": per}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "DEV_RUN.json").write_text(json.dumps(doc, indent=2) + "\n")
    for k in [k for k in doc if k.startswith("every seed")]:
        print(f"{k}: {doc[k]}")
    for k, v in summary.items():
        print(f"{k:26s} work {v['work'][0]*100:+.2f}%  energy {v['energy'][0]*100:+.2f}%  "
              f"work per energy {v['primary'][0]*100:+.2f}%  time over the line {v['viol_pp'][0]:+.3f} pp")


if __name__ == "__main__":
    main()
