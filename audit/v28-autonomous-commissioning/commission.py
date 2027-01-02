# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Experimental commissioning, not the sealed V28 engine or a gain benchmark.

Discovery and authorization are separate. A transport supplies a monotonic
revision and atomic conditional update; no remote write is authorized here.
All probe arms are restored. Evidence is conditional on the tested context.
"""
from dataclasses import dataclass, asdict
from itertools import combinations
import hashlib, json, math, random, statistics, re

def finite(x):
    return type(x) in (int,float) and math.isfinite(x)

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

@dataclass(frozen=True)
class Control:
    identity: str
    target: str
    unit: str
    low: float
    high: float
    step: float
    evidence: str
    owner: str

def inventory(live, declared, approved):
    """Union of announced and enumerated IDs; no fabricated unknown-active rows."""
    if len({c.identity for c in declared}) != len(declared):
        raise ValueError("duplicate identity")
    by = {c.identity:c for c in declared}
    targets = {}
    for c in declared:
        targets.setdefault(c.target,[]).append(c.identity)
    out = []
    for k in sorted(set(live)|set(by)):
        c=by.get(k)
        if k not in live: status="declared_not_observed"
        elif not c: status="observed_no_authoritative_schema"
        elif len(targets[c.target])>1: status="alias_conflict"
        elif not all(isinstance(v,str) and v.strip() for v in (c.identity,c.target,c.unit,c.evidence,c.owner)): status="invalid_schema"
        elif not all(map(finite,(c.low,c.high,c.step,live[k]))) or not c.low<=live[k]<=c.high or not 0<c.step<=c.high-c.low: status="invalid_domain"
        elif digest(asdict(c)) not in approved: status="observed_not_authorized"
        else: status="eligible_for_isolated_probe"
        out.append({"id":k,"status":status})
    return out

def values(c,x):
    return [y for y in (x-c.step,x+c.step) if c.low<=y<=c.high and y!=x]

class Halt(RuntimeError): pass

@dataclass(frozen=True)
class Frame:
    replay: str
    entitlement: str
    offered: int
    correct: int
    errors: int
    outputs: dict
    context: str

def validate(f,ref,bounds):
    if not all(re.fullmatch(r"[0-9a-f]{64}",v or "") for v in (f.replay,f.entitlement,f.context)): raise Halt("missing evidence digest")
    if (f.replay,f.entitlement,f.offered,f.context)!=(ref.replay,ref.entitlement,ref.offered,ref.context): raise Halt("mismatched replay, capacity, or context")
    if type(f.offered)!=int or type(f.correct)!=int or type(f.errors)!=int or f.offered<=0 or f.correct!=f.offered or f.errors!=0: raise Halt("work or correctness violation")
    if set(f.outputs)!=set(bounds): raise Halt("mandatory output missing or changed")
    if any(not finite(v) or not bounds[k][0]<=v<=bounds[k][1] for k,v in f.outputs.items()): raise Halt("measurement outside approved envelope")

def commission(transport, measure, declared, approved, *, isolated, bounds, noise_floor, repeats=3, seed=0, max_pairs=10):
    """A/B/A singles then randomized 2^2 blocks. Requires whole-state CAS.

    Transport.snapshot() -> (monotonic revision, full mapping).
    Transport.cas(revision, expected mapping, desired mapping) -> new revision or None.
    The measurement must independently bind workload, entitlement and context.
    No selected intervention is retained. Pair selection is deterministic and
    bounded; untested pair count is reported. Outputs remain in original units.
    """
    if isolated is not True or type(repeats)!=int or repeats<3 or type(max_pairs)!=int or max_pairs<0: raise ValueError("isolated rig, >=3 blocks and explicit pair budget")
    if not bounds or set(noise_floor)!=set(bounds) or any(len(v)!=2 or not all(map(finite,v)) or v[0]>v[1] for v in bounds.values()) or any(not finite(v) or v<0 for v in noise_floor.values()): raise ValueError("invalid predeclared measurement contract")
    rev, original = transport.snapshot()
    original=dict(original)
    rows=inventory(original,declared,approved)
    controls={c.identity:c for c in declared}
    baseline=measure();validate(baseline,baseline,bounds)
    def observe(changes):
        nonlocal rev
        expect=dict(original); desired=original|changes
        cur, actual=transport.snapshot()
        if cur!=rev or actual!=expect: raise Halt("foreign writer before trial")
        if not changes:
            f=measure();validate(f,baseline,bounds)
            if transport.snapshot()!=(rev,expect): raise Halt("foreign writer during native")
            return f
        next_rev=transport.cas(rev,expect,desired)
        if next_rev is None: raise Halt("write rejected or ambiguous; stop and resolve")
        rev=next_rev
        try:
            if transport.snapshot()!=(rev,desired): raise Halt("write readback mismatch")
            f=measure();validate(f,baseline,bounds)
            if transport.snapshot()!=(rev,desired): raise Halt("foreign writer during intervention")
        finally:
            r=transport.cas(rev,desired,expect)
            if r is None or transport.snapshot()!=(r,expect): raise Halt("restoration unverified; stop, no overwrite")
            rev=r
        return f
    def summarize(samples, noise):
        out={}
        for k in bounds:
            xs=[s[k] for s in samples]; threshold=max(noise_floor[k],max(noise[k],default=0))
            stable=all(v>threshold for v in xs) or all(v<-threshold for v in xs)
            out[k]={"samples":xs,"median":statistics.median(xs),"observed_noise_threshold":threshold,"repeatable_screen":stable}
        return out
    eligible=[r["id"] for r in rows if r["status"]=="eligible_for_isolated_probe"]
    rng=random.Random(seed); singles=[]; active={}
    for k in eligible:
        for alt in values(controls[k],original[k]):
            sample=[]; noise={m:[] for m in bounds}
            for _ in range(repeats):
                a,b,z=observe({}),observe({k:alt}),observe({})
                sample.append({m:b.outputs[m]-(a.outputs[m]+z.outputs[m])/2 for m in bounds})
                for m in bounds: noise[m].append(abs(a.outputs[m]-z.outputs[m]))
            effects=summarize(sample,noise)
            # Include all safe eligible directions in factorial exploration, even
            # if singles are silent: interactions may exist only collectively.
            singles.append({"id":k,"alternate":alt,"effects":effects})
            active.setdefault(k,[]).append(alt)
    candidates=[(a,b,x,y) for a,b in combinations(sorted(active),2) for x in active[a] for y in active[b]]
    rng.shuffle(candidates); pair_receipts=[]
    for a,b,x,y in candidates[:max_pairs]:
        sample=[];noise={m:[] for m in bounds};orders=[]
        for _ in range(repeats):
            before=observe({});order=[0,1,2,3];rng.shuffle(order);orders.append(order)
            arms=[{}, {a:x}, {b:y}, {a:x,b:y}]
            f={i:observe(arms[i]) for i in order};after=observe({})
            sample.append({m:f[3].outputs[m]-f[1].outputs[m]-f[2].outputs[m]+f[0].outputs[m] for m in bounds})
            for m in bounds:noise[m].append(4*abs(after.outputs[m]-before.outputs[m]))
        pair_receipts.append({"ids":[a,b],"alternate":[x,y],"orders":orders,"interaction":summarize(sample,noise)})
    if transport.snapshot()!=(rev,original):raise Halt("final native state unverified")
    return {"scope":"commissioning_screen_not_gain","inventory":rows,"single_probes":singles,"pair_probes":pair_receipts,"pair_candidates":len(candidates),"untested_pairs":len(candidates)-len(pair_receipts),"native_restored":True,"repeats":repeats,"seed":seed,"evidence_contract":{"replay":baseline.replay,"entitlement":baseline.entitlement,"context":baseline.context,"bounds":bounds,"noise_floor":noise_floor}}
