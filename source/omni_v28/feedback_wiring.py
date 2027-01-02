# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Product-independent reversible feedback qualification in an isolated rig.

Adapters must expose authoritative metadata and atomic compare-and-set. A name
alone never grants write authority. An observed response is not an accepted gain.
"""
from dataclasses import dataclass
import math
from typing import Protocol
from omni_v28.realization import number

@dataclass(frozen=True)
class Capability:
    identity: str
    unit: str
    lower: float
    upper: float
    step: float
    reversible: bool
    metadata_source: str
    owner: str

@dataclass(frozen=True)
class Frame:
    replay_sha256: str
    offered: int
    correct: int
    failed: int
    resources: dict[str,float]
    metrics: dict[str,float]

class Interface(Protocol):
    def capabilities(self) -> list[Capability]: ...
    def read(self, identity: str) -> float: ...
    def compare_and_set(self, identity: str, expected: float, value: float) -> bool: ...

class RestorationFailure(RuntimeError): pass


def inventory(interface, capabilities=None):
    """Discovery over exported capabilities; unknown metadata is not permission."""
    rows=[]
    caps=interface.capabilities() if capabilities is None else capabilities
    seen=set()
    for c in caps:
        if c.identity in seen:
            raise ValueError("duplicate actuator identity")
        seen.add(c.identity)
        valid=(all(isinstance(x,str) and x.strip() for x in
                   (c.identity,c.unit,c.metadata_source,c.owner)) and c.reversible is True
               and number(c.lower) and number(c.upper) and number(c.step,positive=True)
               and c.lower<c.upper)
        rows.append({"identity":c.identity,"status":"metadata_eligible" if valid else "unqualified",
                     "source":c.metadata_source})
    return rows


def directions(c, current):
    """Only test a legal neighboring value, never a guessed bound."""
    if not all(number(v) for v in (current,c.lower,c.upper,c.step)) or c.step<=0 or not c.lower<=current<=c.upper:
        return []
    return [v for v in (current-c.step,current+c.step) if c.lower<=v<=c.upper and v!=current]


def _valid(frames):
    import re
    a,b,c=frames
    if not all(isinstance(f.replay_sha256,str) and re.fullmatch(r"[0-9a-f]{64}",f.replay_sha256)
               and f.offered>0 and all(isinstance(v,int) and not isinstance(v,bool) and v>=0
                   for v in (f.offered,f.correct,f.failed))
               and f.correct+f.failed<=f.offered for f in frames):
        return False
    if len({f.replay_sha256 for f in frames}) != 1 or len({f.offered for f in frames})!=1:
        return False
    if any(f.failed or f.correct != f.offered for f in frames):
        return False
    for key in ("resources","metrics"):
        ds=[getattr(f,key) for f in frames]
        if not ds[0] or any(set(d)!=set(ds[0]) for d in ds):
            return False
        if any(not number(v,minimum=0) for d in ds for v in d.values()):
            return False
    return True


def qualify(interface, measure, *, isolated: bool, allowed_owners: set[str], drift_bound: float):
    """A/B/A both feasible directions for each declared actuator, one writer at a time.
    measure() replays a fixed workload and reports independently measured outputs.
    Drift is measured, not inferred from a product name. Caller owns sandbox lifecycle.
    CAS refusal leaves foreign state untouched and stops the entire campaign.
    """
    if isolated is not True or not number(drift_bound,minimum=0):
        raise ValueError("isolated rig and explicit drift bound required")
    snapshot=interface.capabilities()
    rows=inventory(interface,snapshot)
    caps={c.identity:c for c in snapshot}
    for row in rows:
        c=caps[row["identity"]]
        if row["status"]!="metadata_eligible" or c.owner not in allowed_owners:
            row["status"]="native_unqualified"
            continue
        original=interface.read(c.identity)
        row["probes"]=[]
        for alt in directions(c,original):
            a=measure()
            if not interface.compare_and_set(c.identity,original,alt):
                raise RestorationFailure("ownership lost before intervention; do not overwrite")
            try:
                if interface.read(c.identity)!=alt:
                    raise RestorationFailure("intervention readback mismatch")
                b=measure()
            finally:
                # A foreign writer must not be overwritten, even during rollback.
                if not interface.compare_and_set(c.identity,alt,original) or interface.read(c.identity)!=original:
                    raise RestorationFailure("restoration failed or ownership lost; stop rig")
            z=measure()
            receipt={"original":original,"alternate":alt,"restored":True,"status":"unqualified",
                     "before":a.__dict__,"intervention":b.__dict__,"after":z.__dict__}
            if _valid((a,b,z)):
                effects={}
                stable=True
                for group in ("resources","metrics"):
                    x,y,w=(getattr(f,group) for f in (a,b,z))
                    for k in x:
                        drift=abs(w[k]-x[k])
                        if drift>drift_bound*max(abs(x[k]),abs(w[k]),1e-12):
                            stable=False
                        effects[group+":"+k]={"slope":(y[k]-.5*(x[k]+w[k]))/(alt-original),
                            "reference_drift":drift}
                receipt["effects"]=effects
                receipt["status"]="response_observed_not_qualified_gain" if stable else "reference_drift"
            row["probes"].append(receipt)
        row["status"]="screened" if row["probes"] else "native_unqualified"
    return rows
