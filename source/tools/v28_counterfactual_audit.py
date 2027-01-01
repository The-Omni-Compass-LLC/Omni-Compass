#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercial use requires a signed, paid
# Omni-Compass Enterprise License or pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Diagnostic counterfactuals and bounded actuator screening. No universal V28 performance claim.

The original cache governor is deliberately retained as the intervention being audited.
All fixed native alternatives are reported; no retrospective winner is selected.
Only isolated disposable servers may be probed. Unrecognized capabilities stay unqualified.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Explicit safety envelopes, not a product-specific mapping or a claim of discovery.
# Names outside these envelopes are inventoried without a write.
SAFE = (
    (r"(?:active[-_]expire[-_]effort)", 1, 10, "expiry"),
    (r"(?:hz)", 1, 100, "maintenance"),
    (r"(?:maxmemory[-_]samples)", 1, 10, "eviction"),
    (r"(?:dynamic[-_]hz)", None, None, "maintenance"),
    (r"(?:io[-_]threads[-_]do[-_]reads)", None, None, "io"),
)
CATEGORIES = (
    ("concurrency", r"thread|parallel|concurren|worker"),
    ("scheduling", r"batch|schedul|queue|priority|prefill|decode"),
    ("memory", r"memory|cache|evict|block|heap"),
    ("maintenance", r"expire|defrag|hz|compact|gc"),
    ("transport", r"connection|network|socket|pipeline|buffer"),
    ("distribution", r"replica|partition|shard|placement|routing"),
)

def inventory(live, startup=()):
    """Names only: avoid leaking configuration values or credentials."""
    rows = []
    for k in sorted(set(live) | set(startup)):
        cats = [c for c, pat in CATEGORIES if re.search(pat, k, re.I)]
        rule = next((x for x in SAFE if re.fullmatch(x[0], k, re.I)), None)
        alt = None
        if k in live and rule:
            v = str(live[k]).strip().lower()
            lo, hi = rule[1:3]
            if lo is None and v in ("yes", "no"):
                alt = "no" if v == "yes" else "yes"
            elif lo is not None and re.fullmatch(r"[0-9]+", v):
                n = int(v)
                if lo <= n <= hi:
                    alt = str(n + 1 if n < hi else n - 1)
        rows.append({"name": k, "categories": cats or ["unclassified"],
                     "interfaces": [x for x, ok in (("live", k in live), ("startup", k in startup)) if ok],
                     "candidate": alt, "status": "eligible_for_isolated_probe" if alt is not None else "unqualified_not_tested"})
    return rows

class RestorationError(RuntimeError):
    pass

def aba(get, set_, measure, alternate):
    """A/B/A with verified readback and restoration, never equate write acceptance with productivity."""
    original = get()
    receipt = {"before": None, "intervention": None, "after": None,
               "write_verified": False, "restored": False, "status": "unqualified"}
    try:
        receipt["before"] = measure()
        set_(alternate)
        if str(get()).lower() != str(alternate).lower():
            receipt["status"] = "write_not_verified"
            return receipt
        receipt["write_verified"] = True
        receipt["intervention"] = measure()
    except Exception as exc:
        receipt["error_type"] = type(exc).__name__
        return receipt
    finally:
        try:
            if str(get()).lower() != str(original).lower():
                set_(original)
            receipt["restored"] = str(get()).lower() == str(original).lower()
        except Exception:
            receipt["restored"] = False
        if not receipt["restored"]:
            raise RestorationError("isolated probe restoration failed; stop the suite")
    try:
        receipt["after"] = measure()
    except Exception as exc:
        receipt["error_type"] = type(exc).__name__
        return receipt
    if all(receipt[k].get("errors") == 0 for k in ("before", "intervention", "after")):
        receipt["status"] = "reversible_write_verified_effect_unqualified"
    else:
        receipt["status"] = "correctness_failure"
    return receipt

def arms(low, high):
    if not 0 < low < high or (low + high) % 2:
        raise ValueError("invalid resource envelope")
    return [("native_original", low, "native"), ("native_mid", (low+high)//2, "native"),
            ("native_upper", high, "native"), ("legacy_omni", low, "omni"),
            ("omni_no_extra_ceiling", low, "omni")]

def run_matrix(R, run_arm, workload, out, reps, step_s):
    original_cover = R.COVER_MB
    low, high = R.NATIVE_MB, R.COVER_MB[1]
    params = R.WORKLOADS[workload]
    value_bytes, base_keys, steps, _ = params
    out.mkdir(parents=True, exist_ok=True)
    results = []
    try:
        for rep in range(1, reps+1):
            order = arms(low, high)
            random.Random(90000+rep).shuffle(order)
            for label, cap, mode in order:
                R.NATIVE_MB = cap
                arm_max = low if label == "omni_no_extra_ceiling" else high
                R.COVER_MB = (original_cover[0], arm_max)
                row = run_arm(mode, out / label, rep, value_bytes, base_keys, steps, step_s,
                              R.LINE_MS, seed=1000+rep, objective=R.DEFAULT_OBJECTIVE)
                observed = row.get("maxmemory_mb_mean")
                valid = (isinstance(observed, (int, float)) and math.isfinite(observed)
                         and observed <= arm_max*1.001 and row.get("handed_back") is True
                         and not row.get("foreign_writer"))
                if mode == "native":
                    valid = valid and abs(observed-cap) <= cap*.001
                results.append({"arm": label, "initial_ceiling": cap, "common_maximum": high, "arm_maximum": arm_max,
                                "rep": rep, "sampled_ceiling_check": bool(valid), "metrics": row})
                (out/"counterfactual.json").write_text(json.dumps(results, indent=2))
    finally:
        R.NATIVE_MB = low
        R.COVER_MB = original_cover
    return results

def trace(client, n=1024):
    """Identical fixed operation sequence; no fabricated backing-store sleep. Diagnostic, not production workload."""
    rng = random.Random(31337)
    values = {i: ("v%04d" % i).encode() for i in range(128)}
    for i, v in values.items():
        client.set("omni:screen:%d" % i, v)
    t = time.perf_counter()
    times=[]; errors=0
    for _ in range(n):
        i = rng.randrange(len(values)); start=time.perf_counter()
        try:
            if client.get("omni:screen:%d" % i) != values[i]:
                errors += 1
        except Exception:
            errors += 1
        times.append((time.perf_counter()-start)*1000)
    elapsed=time.perf_counter()-t
    return {"operations": n, "errors": errors, "seconds": elapsed,
            "p95_ms": sorted(times)[int(.95*(n-1))], "operations_per_s": n/max(elapsed, 1e-12)}

def guard_writes(module, upper):
    old = module.Plug.write
    def bounded(self, value):
        cap = min(upper, module.R.COVER_MB[1])
        if not 0 < value <= cap:
            raise ValueError("candidate exceeded the common resource envelope")
        back = old(self, value)
        if not isinstance(back, (int, float)) or not 0 < back <= cap*1.001:
            raise RuntimeError("actuator readback outside common resource envelope")
        return back
    module.Plug.write = bounded

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--server", required=True, choices=["dragonfly","valkey","redis","garnet","dynamo"])
    p.add_argument("--binary")
    p.add_argument("--out", required=True)
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--step-s", type=float, default=3)
    p.add_argument("--workload", default="tuning")
    p.add_argument("--isolated-test-rig", action="store_true", required=True)
    a=p.parse_args()
    if a.reps < 1 or a.step_s <= 0:
        p.error("positive reps and step duration required")
    out=Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.server == "dynamo":
        from tools import dynamo_selfwire_v28 as D
        try:
            D.WIRING = D.discover()
            D.write_wiring(out, D.WIRING)
            rows=inventory({}, D.manual())
            (out/"actuator_inventory.json").write_text(json.dumps(rows, indent=2))
            if not D.WIRING["wire_proven"]:
                return 2
            guard_writes(D, D.R.COVER_MB[1])
            records=run_matrix(D.R,D.run_arm,a.workload,out,a.reps,a.step_s)
        finally:
            D.stop_rig()
    else:
        if not a.binary:
            p.error("--binary required for a cache")
        from tools import cache_selfwire_v28 as C
        C.SERVER=a.server; C.BINARY=Path(a.binary)
        try:
            C.start_server()
            client=C.redis.Redis(host=C.R.HOST,port=C.PORT,socket_timeout=10)
            C.WIRING=C.discover(client)
            C.write_wiring(out,C.WIRING)
            C.start_server()
            client=C.redis.Redis(host=C.R.HOST,port=C.PORT,socket_timeout=10)
            rows=inventory(C.config_all(client), C.manual_names(C.BINARY))
            (out/"actuator_inventory.json").write_text(json.dumps(rows,indent=2))
            if not C.WIRING["wire_proven"]:
                return 2
            for row in rows:
                if row["candidate"] is None:
                    continue
                # Fresh isolated server for each candidate, same fixed memory ceiling and trace.
                C.start_server()
                client=C.redis.Redis(host=C.R.HOST,port=C.PORT,socket_timeout=10)
                if C.WIRING["wire_proven"]:
                    client.config_set("maxmemory",str(C.R.NATIVE_MB*C.MB))
                    if not C.same_size(C.knob_now(client,C.WIRING), C.R.NATIVE_MB*C.MB):
                        raise RuntimeError("candidate probe memory ceiling not verified")
                k=row["name"]
                try:
                    row["probe"]=aba(lambda:C.cget(client,k),lambda v:C.cset(client,k,v),
                                     lambda:trace(client),row["candidate"])
                    row["status"]=row["probe"]["status"]
                except RestorationError:
                    row["status"]="restoration_or_rig_failure"
                    (out/"actuator_inventory.json").write_text(json.dumps(rows,indent=2))
                    raise
                except Exception as exc:
                    row["status"]="not_readable"; row["error_type"]=type(exc).__name__
                (out/"actuator_inventory.json").write_text(json.dumps(rows,indent=2))
            (out/"actuator_inventory.json").write_text(json.dumps(rows,indent=2))
            if not C.WIRING["wire_proven"]:
                return 2
            # Preserve the same Garnet startup allocation envelope even in the capped Omni arm.
            original_start, startup_cover = C.start_server, C.R.COVER_MB
            def fixed_start():
                arm_cover = C.R.COVER_MB
                try:
                    C.R.COVER_MB = startup_cover
                    return original_start()
                finally:
                    C.R.COVER_MB = arm_cover
            C.start_server = fixed_start
            guard_writes(C,C.R.COVER_MB[1])
            records=run_matrix(C.R,C._run_arm,a.workload,out,a.reps,a.step_s)
        finally:
            C.stop_server()
    print(json.dumps({"server":a.server,"diagnostic_only":True,"governor":"legacy cache governor, not full V28",
          "inventory_count":len(rows),"reversible_probes":sum(x.get("probe",{}).get("write_verified",False) for x in rows),
          "arms":len(records),"sampled_ceiling_checks_passed":sum(r["sampled_ceiling_check"] for r in records)},indent=2))
    return 0 if all(r["sampled_ceiling_check"] for r in records) else 2

if __name__=="__main__":
    sys.exit(main())
