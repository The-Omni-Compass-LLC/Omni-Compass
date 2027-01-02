# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Descriptive matched response graph; never authorizes a live intervention."""
import math,statistics

def flatten(arm):
    windows=arm.get("windows",[arm.get("metrics")])
    out={}
    if not windows or any(w is None for w in windows):raise ValueError("missing windows")
    for family,metrics in windows[0].items():
        for key in metrics:
            readings=[w.get(family,{}).get(key,{}) for w in windows]
            if any(r.get("status")!="measured" or type(r.get("value")) not in (int,float) or not math.isfinite(r["value"]) for r in readings):
                out[family+"."+key]=None
            elif len({r.get("unit") for r in readings})!=1:
                out[family+"."+key]=None
            else:out[family+"."+key]=statistics.fmean(r["value"] for r in readings)
    return out

def response_graph(receipt):
    if not receipt.get("replay_sha256"):raise ValueError("no replay identity")
    result=[]
    for g in receipt["groups"]:
        blocked=[]
        for b in g["blocks"]:
            a,c,d=[flatten(b[k]) for k in ("native_before","intervention","native_after")]
            row={}
            for k in sorted(a.keys()|c.keys()|d.keys()):
                x,y,z=(v.get(k) for v in (a,c,d))
                if any(v is None for v in (x,y,z)):
                    row[k]={"status":"unavailable"}
                else:
                    row[k]={"status":"descriptive","intervention_minus_native_midpoint":y-(x+z)/2,"native_after_minus_before":z-x}
            blocked.append(row)
        result.append({"changes":g["changes"],"blocks":blocked})
    return {"groups":result,"interpretation":"Unadjusted A/B/A diagnostics only; no confidence bound, no state observability or gain claim.",
            "max_independent_group_directions":len(result),"runtime_authorized":False}
