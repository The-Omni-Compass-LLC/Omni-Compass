#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The engine attaches itself to the organisms (modelled, class S): no hand table says which setting a muscle is.

The founder's order of 1 January 2027: run omni-v28's engine on the seven organisms that live in v21, v23 and v26 (the four
realms, the tower, the stack, and the v28 organism) and see whether it attaches itself to all of them.

For every muscle, Omni is given the plant (the system it meets: its kind and its own readings) and not the catalog's
`knob` column. It commissions each kind of setting a plant of that kind can take (capacity, admission, setpoint, power: the
settings the plant models read) with the engine's own compass law (realms/compass_arm.py, the organism engine's arm)
against native on a development seed, and keeps the one that improves the plant's own reading the most without a
service violation and hands back cleanly; a setting the plant does not take writes nothing and is passed over; where none
improves, the muscle stays native. The wiring it finds is then compared muscle for muscle with the hand table, and every
organism is run both ways (the hand table's wiring, and the wiring the engine found by itself) on development seeds.

  python3 tools/organism_selfattach_v28.py --catalog realms/catalog.csv --out DIR          # attach, then the organisms
  python3 tools/organism_selfattach_v28.py --catalog v28/catalog_v28.csv --organisms v28 --out DIR

Development seeds only (never the preregistered ones); every number here is modelled (class S) and is not a result.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from realms.presets import PRESETS  # noqa: E402
from realms.harness import catalog, run_muscle_arm, paired, run_organism_arm, paired_organism, organism_sizes, interval  # noqa: E402

KINDS = ("capacity", "admission", "setpoint", "power")       # every kind of setting a plant model reads (realms/plants.py)
PROBE_SEED = 11
REALMS = ("compute_ai_cloud", "physics_robotics_autonomous", "energy_facility_industrial", "distribution_specialized")


def attach(row):
    """One muscle: commission every kind of setting against native; keep the best, or stay native."""
    base = {k: v for k, v in row.items() if k != "knob"}     # the table's answer is not given
    nat = run_muscle_arm(dict(base, knob=KINDS[0]), PROBE_SEED, "native")
    tried = {}
    for kind in KINDS:
        try:
            om = run_muscle_arm(dict(base, knob=kind), PROBE_SEED, "compass")
        except Exception as e:                                  # a plant that cannot take this kind at all
            tried[kind] = {"taken": False, "why": repr(e)[:120]}
            continue
        if not om.get("writes"):
            tried[kind] = {"taken": False, "why": "wrote nothing: the plant does not take it, or nothing to do"}
            continue
        p = paired(om, nat)
        tried[kind] = {"taken": True, "primary": p.get("primary"), "work": p.get("work"), "energy": p.get("energy"),
                       "viol_pp": p.get("viol_pp"), "restore_ok": bool(om.get("restore_ok"))}
    ok = {k: t for k, t in tried.items() if t.get("taken") and t["restore_ok"] and (t.get("viol_pp") or 0.0) <= 0.0
          and (t.get("primary") or 0.0) > 0.0}
    chosen = max(ok, key=lambda k: ok[k]["primary"]) if ok else None
    return {"muscle_id": row["muscle_id"], "template": row["template"], "table": row["knob"], "found": chosen, "tried": tried}


def rows_for(rows, organism):
    if organism in REALMS:
        return [r for r in rows if organism in r["realms"].split(";")]
    if organism == "stack":
        out = []
        for realm in REALMS:
            out += [r for r in rows if realm in r["realms"].split(";")]
        return out
    return list(rows)                                           # the tower (every muscle once), or the v28 organism


def organism_pair(args):
    organism, rows, found, seed = args
    table = rows_for(rows, organism)
    selfw = [dict(r, knob=found[r["muscle_id"]]) for r in table]
    native_only = {r["muscle_id"] for r in table if not found[r["muscle_id"]]}
    t0 = time.time()
    # A rejected candidate is an explicit no-write, never a fallback to the hand table.
    native = run_organism_arm(table, seed, "native")
    hand = run_organism_arm(table, seed, "compass")
    auto = run_organism_arm(selfw, seed, "compass")
    auto_native = run_organism_arm(selfw, seed, "native")
    if auto_native["plants"] != native["plants"]:
        raise RuntimeError("native plant outputs differ after changing wiring metadata")
    return {"organism": organism, "seed": seed, "muscles": len(table), "self_native": len(native_only),
            "table": paired_organism(hand, native), "self": paired_organism(auto, native),
            "writes": {"hand": hand["writes"], "self": auto["writes"]},
            "restore_ok": [hand["restore_ok"], auto["restore_ok"]], "elapsed_s": round(time.time() - t0, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--catalog", default=str(ROOT / "realms" / "catalog.csv"))
    ap.add_argument("--organisms", default="realms", help="realms: the four realms, the tower and the stack; v28: the v28 organism")
    ap.add_argument("--seeds", type=int, nargs="+", default=[11, 12, 13])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--attach-only", action="store_true")
    ap.add_argument("--out", default="organism-selfattach")
    a = ap.parse_args()
    if any(3000 <= s < 3010 for s in a.seeds):
        raise SystemExit("the preregistered seeds are not for a look")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = catalog(a.catalog)
    # a row whose plant model does not exist cannot be run in the modelled harness: it is put aside and counted, never
    # given another plant by hand (v28/catalog_v28.csv names 52 data-software manager rows "data", a model not written)
    no_model = [r for r in rows if r["preset"] not in PRESETS]
    rows = [r for r in rows if r["preset"] in PRESETS]
    uniq = {r["muscle_id"]: r for r in rows}
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        att = list(ex.map(attach, uniq.values(), chunksize=8))
    found = {x["muscle_id"]: x["found"] for x in att}
    same = sum(1 for x in att if x["found"] == x["table"]); native = sum(1 for x in att if x["found"] is None)
    diff = [x for x in att if x["found"] is not None and x["found"] != x["table"]]
    summary = {"catalog": a.catalog, "no_plant_model": len(no_model),
               "no_plant_model_families": sorted({r["family"] for r in no_model}), "muscles": len(att), "attached": len(att) - native, "stays_native": native,
               "same_as_table": same, "different_from_table": len(diff), "attach_s": round(time.time() - t0, 1)}
    (out / "ATTACH.json").write_text(json.dumps({"summary": summary, "muscles": att}, indent=1))
    print("ATTACH " + json.dumps(summary), flush=True)
    if a.attach_only:
        return 0
    names = list(REALMS) + ["tower", "stack"] if a.organisms == "realms" else ["v28"]
    jobs = [(n, rows, found, s) for n in names for s in a.seeds]
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(organism_pair, jobs))
    (out / "ORGANISMS.json").write_text(json.dumps(res, indent=1))
    for n in names:
        rr = [x for x in res if x["organism"] == n]
        line = {"organism": n, "muscles": rr[0]["muscles"], "stays_native": rr[0]["self_native"]}
        for side in ("table", "self"):
            line[side] = {k: [round(v, 4) for v in interval([x[side][k] for x in rr])] for k in ("primary", "work", "energy", "viol_pp")}
        line["restore_ok"] = all(all(x["restore_ok"]) for x in rr)
        print("ORGANISM " + json.dumps(line), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
