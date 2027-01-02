# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Experimental V28 realization and evidence guard. Does not alter the original equations.

The original core is evaluated against independently supplied state observations.
An empirical map is not certified merely because an observer integrates the same equations.
The strict brain uses the existing V28 decision/rollback machinery with a declared primary
resource denominator and mandatory telemetry. No vendor-specific actuator names.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math
import re
from omnicompass.core import State, Params, rk4_step, control_command, U_AUTHORITY
from omni_v28.brain import Brain, interval, lower_p, _mean

STATE_NAMES = ("E", "U", "I_U", "S", "B", "B_dot")


def number(x, *, minimum=None, positive=False):
    return (isinstance(x, (float, int)) and not isinstance(x, bool)
            and math.isfinite(x) and (minimum is None or x >= minimum)
            and (not positive or x > 0))


@dataclass(frozen=True)
class StateObservation:
    """State estimates have to be supplied by an independently defined measurement map.
    source_id identifies that map; it does not establish the map's physical validity.
    """
    t: float
    state: State
    source_id: str
    uncertainty: tuple[float, ...]


def realization_step(before: StateObservation, after: StateObservation, params: Params,
                     u: float, *, scales: tuple[float, ...], max_step: float = .01):
    """One-step consistency test using the unmodified original core, with held input.

    Scales, uncertainty and time are explicitly in the specified model coordinates.
    The residual is normalized; no universal performance or stability claim follows.
    """
    if before.source_id != after.source_id or not before.source_id.strip():
        raise ValueError("measurement map changed or missing")
    dt = after.t - before.t
    if not number(dt, positive=True) or not number(max_step, positive=True) or dt/max_step > 10000:
        raise ValueError("invalid or excessive integration interval")
    if not number(u) or abs(u) > U_AUTHORITY:
        raise ValueError("control outside original authority")
    if len(scales) != 6 or not all(number(v, positive=True) for v in scales):
        raise ValueError("six positive normalization scales required")
    if any(len(o.uncertainty) != 6 or not all(number(v, minimum=0) for v in o.uncertainty)
           for o in (before, after)):
        raise ValueError("six nonnegative observation uncertainty bounds required")
    if not all(number(v) for o in (before,after) for v in o.state.as_tuple()):
        raise ValueError("nonfinite state")
    if not all(number(v) for v in asdict(params).values()) or params.E_max <= 0 or params.Q_B <= 0:
        raise ValueError("invalid model parameters")

    def advance(n):
        x = before.state
        h = dt/n
        for i in range(n):
            x = rk4_step(x, params, before.t + i*h, h, u)
        return x.as_tuple()

    n = max(1, math.ceil(dt/max_step))
    coarse, fine = advance(n), advance(2*n)
    if not all(number(v) for v in coarse + fine):
        raise ValueError("integration failed")
    actual = after.state.as_tuple()
    residual = tuple((a-p)/s for a,p,s in zip(actual,fine,scales))
    resolution = tuple(abs(a-b)/s for a,b,s in zip(fine,coarse,scales))
    return {"source_id": before.source_id, "states": STATE_NAMES, "prediction": fine,
            "observed": actual, "normalized_residual": residual,
            "numerical_refinement_difference": resolution,
            "initial_observation_uncertainty": before.uncertainty,
            "final_observation_uncertainty": after.uncertainty,
            "core_command_at_start": control_command(before.state, params, before.t, 1)[0],
            "status": "consistency_diagnostic_only"}
    # No claim of enclosure: the RK4 refinement is not a rigorous error bound and
    # propagating initial uncertainty needs a separate certified plant/model bound.


class StrictBrain(Brain):
    """Opt-in data contract and verdict for an existing V28 brain.

    A single predeclared resource (e.g. measured CPU-seconds or joules per window).
    Offered work qualifies the replay comparison; correct completed work is the output.
    Bad/absent data invalidates authority; no silent metric deletion or zero imputation.
    """
    def __init__(self, muscles, params=None, *, resource, resource_limits):
        if not isinstance(resource, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", resource):
            raise ValueError("explicit resource name required")
        if not isinstance(resource_limits, dict) or resource not in resource_limits or not all(
                isinstance(k,str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",k) and number(v,positive=True)
                for k,v in resource_limits.items()):
            raise ValueError("explicit positive resource envelope including primary required")
        self.resource_limits = dict(resource_limits)
        self.resource = resource
        self.evidence_latched = False
        self.last_evidence_t = None
        super().__init__(muscles, params)

    def evidence_error(self, s):
        for k in ("t","p95","valid_work","offered_work"):
            if not number(s.get(k), positive=(k!="t"), minimum=0):
                return "invalid_" + k
        for k in ("fail","nodes","power_w","pending","pods"):
            if not number(s.get(k), minimum=0):
                return "invalid_" + k
        if s["fail"] > 1 or s["valid_work"] > s["offered_work"]:
            return "inconsistent_work_or_failure"
        rc = s.get("resource_costs")
        if not isinstance(rc, dict) or not number(rc.get(self.resource), positive=True):
            return "missing_primary_resource"
        for k,limit in self.resource_limits.items():
            if not number(rc.get(k),minimum=0) or rc[k] > limit:
                return "missing_or_exceeded_resource:"+k
        parts = s.get("parts")
        if not isinstance(parts, dict):
            return "missing_parts"
        for m in self.ms:
            p = m["part"]
            if p == "body":
                continue
            q = parts.get(p)
            if not isinstance(q, dict) or not number(q.get("p95"), positive=True) or not number(q.get("fail"), minimum=0) or q["fail"] > 1:
                return "missing_or_invalid_part:" + p
        return None

    def tick(self, s):
        why = self.evidence_error(s)
        if why is None and self.last_evidence_t is not None and s["t"] <= self.last_evidence_t:
            why = "nonmonotonic_evidence_clock"
        if why or self.evidence_latched:
            self.evidence_latched = True
            ids = {self.ms[i]["id"] for i,d in enumerate(self.depth) if d != 0}
            if self.trial:
                ids.update(self.ms[m[0]]["id"] for m in self.trial["m"])
            self.depth = [0]*len(self.ms)
            self.trial = None
            self.queue = []
            return {"t": s.get("t"), "p": None, "F": None, "wall": True, "trial": None,
                    "writes": [[m["id"],0] for m in self.ms if m["id"] in ids],
                    "events": [{"kind":"evidence_hold", "reason":why or "latched"}]}
        self.last_evidence_t = s["t"]
        self._offered = s["offered_work"]
        self._total = s["resource_costs"][self.resource]
        return super().tick(dict(s,work=s["valid_work"]))

    def _run_trial(self, t, cost, write, events):
        cost["~offered"] = self._offered
        cost["~resource_total"] = self._total
        return super()._run_trial(t,cost,write,events)

    def balanced(self, tr):
        # Offered load is the independent input. Completed work is an outcome.
        means = []
        for ph in ("A1","B","A2"):
            xs = tr[ph]
            if not xs or any(not number(b.get("~offered"), positive=True) for b in xs):
                return False
            means.append(_mean([b["~offered"] for b in xs]))
        # Require BOTH native references to agree with the intervention, not a wide
        # bracket caused by drift. Same offered counts do not prove identical requests.
        return all(abs(means[1]/a-1) <= self.P["allow"] for a in (means[0],means[2]))

    def judge(self, pairs):
        primary = "resource_" + self.resource
        mandatory = {"~work","~offered","~resource_total","speed","failed"}
        for m in self.ms:
            if m["part"] != "body":
                mandatory |= {"speed:"+m["part"],"failed:"+m["part"]}
        for ref,got in pairs:
            for rows in (ref,got):
                if len(rows)<2 or any(any(not number(b.get(k),positive=True) for k in mandatory) for b in rows):
                    return False, {}, ["missing_mandatory_evidence"]
        # Each batch stores mean total resource and mean valid work: their ratio
        # = sum(resource)/sum(work), not the unweighted mean of per-tick ratios.
        def get(rows,k):
            if k==primary:
                return [b["~resource_total"]/b["~work"] for b in rows]
            if k=="~work_loss":
                return [1/b["~work"] for b in rows]
            return [b[k] for b in rows]
        body, harm = {}, []
        for k in [primary,"~work_loss"]+sorted(mandatory-{"~work","~offered","~resource_total"}):
            ivs = [interval(get(a,k),get(b,k)) for a,b in pairs]
            if any(iv is None or not all(number(v) for v in iv) for iv in ivs):
                return False, body, ["unqualified:"+k]
            # No trade of failure evidence, work or tail latency beyond the
            # predeclared tolerance. Failure uses original brain's offset metric;
            # exact failures/correctness must also be checked at receipt level.
            limit = 0.0 if k.startswith("failed") else math.log1p(self.P["allow"])
            if k==primary:
                limit = -math.log1p(self.P["tol"])
            if any(iv[2] > limit for iv in ivs):
                harm.append(k)
            word = "GAIN" if all(iv[2]<0 for iv in ivs) else ("LOSS" if any(iv[1]>0 for iv in ivs) else "UNQUALIFIED")
            body[k] = [word]+[v for iv in ivs for v in iv[1:]]
        # Primary is fixed before the trial; no retrospective multiple-metric winner.
        p = max(lower_p(get(a,primary),get(b,primary)) for a,b in pairs)
        if p > .025:
            harm.append("primary_not_significant")
        return not harm, body, harm
