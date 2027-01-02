# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Candidate model-realization and collective execution. No universal plant map assumed.
A trusted evaluator supplies state measurements in original model coordinates;
the local map is fitted on actual observed transitions and checked on held-out
transitions. It is not valid outside the declared model/measurement context.
"""
from dataclasses import dataclass,asdict
from itertools import combinations,product
import hashlib,hmac,json,math,time
from omnicompass.core import State,Params,rk4_step,control_command,U_AUTHORITY,PARAMETER_RANGES
from omni_v28.group_transport import Refused,valid_value

def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(obj):return hashlib.sha256(canonical(obj).encode()).hexdigest()
def sha(v):return isinstance(v,str) and len(v)==64 and all(c in "0123456789abcdef" for c in v)

@dataclass(frozen=True)
class Control:
    id:str
    low:float
    high:float
    step:float
    unit:str
    source:str

def discover(native,controls,approved,*,pair_budget):
    """Autonomously enumerate legal neighboring singles and collective pairs.
    Permission is exact-schema scoped, not inferred from name or a good outcome.
    Unknown settings remain untouched. No resource expansion is inferred safe.
    """
    if type(pair_budget)!=int or pair_budget<0:raise ValueError("invalid pair budget")
    if len({c.id for c in controls})!=len(controls):raise ValueError("duplicate controls")
    choices={};inventory=[]
    for c in controls:
        v=native.get(c.id)
        status="not_authorized"
        if c.id not in native:status="declared_not_observed"
        elif digest(asdict(c)) in approved and all(valid_value(a) for a in (v,c.low,c.high,c.step)) and c.low<=v<=c.high and 0<c.step<=c.high-c.low and c.unit and c.source:
            choices[c.id]=[x for x in (v-c.step,v+c.step) if c.low<=x<=c.high and x!=v]
            status="probe_eligible" if choices[c.id] else "no_legal_step"
        inventory.append({"id":c.id,"status":status})
    inventory.extend({"id":k,"status":"observed_no_schema"} for k in sorted(set(native)-{c.id for c in controls}))
    singles=[{k:v} for k in sorted(choices) for v in choices[k]]
    # include all eligible directions even if single behavior is silent
    pairs=[{a:x,b:y} for a,b in combinations(sorted(choices),2) for x,y in product(choices[a],choices[b])]
    return {"inventory":inventory,"groups":singles+pairs[:pair_budget],"untested_pair_directions":len(pairs)-min(pair_budget,len(pairs))}

@dataclass(frozen=True)
class Reading:
    state:tuple
    model_time:float
    context:str
    replay:str
    entitlement:str
    offered:int
    correct:int
    errors:int
    cost:float
    latency:float

def state_of(r):
    if len(r.state)!=6 or not all(valid_value(v) for v in r.state) or not valid_value(r.model_time):raise Refused("invalid six-state observations")
    return State(*r.state)

def compatible(a,b,*,context,entitlement,dt):
    state_of(a);state_of(b)
    if not all(sha(x) for x in (a.context,a.replay,a.entitlement,b.context,b.replay,b.entitlement)) or a.context!=context or b.context!=context or a.entitlement!=entitlement or b.entitlement!=entitlement or a.replay!=b.replay or not math.isclose(b.model_time-a.model_time,dt,abs_tol=1e-9,rel_tol=1e-9):
        raise Refused("unmatched time, context, replay or entitlement")
    for r in (a,b):
        if any(type(x)!=int for x in (r.offered,r.correct,r.errors)) or r.offered<=0 or r.correct!=r.offered or r.errors!=0 or not all(valid_value(x) and x>0 for x in (r.cost,r.latency)):
            raise Refused("unqualified work/correctness/cost/latency")
    if a.offered!=b.offered:raise Refused("offered work mismatch")

def predict(x,p,t,dt,u):
    # Keep integrator step bounded; same original RK4 and equations.
    n=max(1,math.ceil(dt/.01));h=dt/n
    for i in range(n):x=rk4_step(x,p,t+i*h,h,u)
    if not all(valid_value(v) for v in x.as_tuple()):raise Refused("nonfinite prediction")
    return x

def infer_action(before,after,p,dt,scales,tol):
    """Invert model U response on a sampled monotone bracket, then check all six states.
    Numerical, local identifiability screen only (not a rigorous global inverse proof).
    """
    x=state_of(before);y=state_of(after)
    if not valid_value(dt) or not 0<dt<=.1 or len(scales)!=6 or not all(valid_value(v) and v>0 for v in scales) or not valid_value(tol) or tol<=0:raise ValueError("invalid model contract")
    grid=[-U_AUTHORITY+i*2*U_AUTHORITY/20 for i in range(21)]
    us=[predict(x,p,before.model_time,dt,u).U for u in grid]
    if any(b<=a for a,b in zip(us,us[1:])) or not us[0]<=y.U<=us[-1]:raise Refused("unidentified authority channel")
    lo,hi=grid[0],grid[-1]
    for _ in range(48):
        m=(lo+hi)/2
        if predict(x,p,before.model_time,dt,m).U<y.U:lo=m
        else:hi=m
    u=(lo+hi)/2
    pr=predict(x,p,before.model_time,dt,u)
    residual=max(abs(a-b)/s for a,b,s in zip(pr.as_tuple(),y.as_tuple(),scales))
    if residual>tol:raise Refused("six-state hold residual outside qualification")
    return u,residual

def fit_group(changes,train,holdout,*,p,dt,scales,tol,action_spread,context,entitlement):
    if not changes or len(train)<3 or len(holdout)<2 or not valid_value(action_spread) or action_spread<=0:raise ValueError("3 train, 2 holdout and explicit tolerance required")
    seen=set();vals=[];held=[]
    for block,arr in ((train,vals),(holdout,held)):
        for a,b in block:
            compatible(a,b,context=context,entitlement=entitlement,dt=dt)
            if a.replay in seen:raise Refused("training and holdout must be distinct")
            seen.add(a.replay)
            u,res=infer_action(a,b,p,dt,scales,tol)
            arr.append(u)
    u=sum(vals)/len(vals)
    if max(abs(v-u) for v in vals+held)>action_spread:raise Refused("action realization not repeatable")
    # Held-out full-vector prediction using training action, not fitted heldout action.
    for a,b in holdout:
        pr=predict(state_of(a),p,a.model_time,dt,u)
        if max(abs(v-w)/s for v,w,s in zip(pr.as_tuple(),b.state,scales))>tol:raise Refused("held-out prediction failed")
    return {"changes":dict(changes),"action":u,"observed_action_min":min(vals+held),"observed_action_max":max(vals+held),
            "train":len(vals),"holdout":len(held),"samples_sha256":digest([[asdict(a),asdict(b)] for a,b in train+holdout]),
            "context":context,"entitlement":entitlement,"dt":dt,"scales":list(scales),"tol":tol,"params_sha256":digest(asdict(p))}

def verify_plan(envelope,key,now,context,entitlement,engine):
    if set(envelope)!={"plan","mac"}:raise Refused("unsigned plan")
    p=envelope["plan"]
    signature=hmac.new(key,("omni-group:v1:"+canonical(p)).encode(),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature,str(envelope["mac"])):raise Refused("invalid plan signature")
    if p.get("context")!=context or p.get("entitlement")!=entitlement or p.get("engine")!=engine or not all(sha(v) for v in (context,entitlement,engine,p.get("evidence_sha256"))):raise Refused("plan scope mismatch")
    if not all(valid_value(p.get(k)) for k in ("issued","expires")) or not p["issued"]<=now<p["expires"]<=p["issued"]+3600:raise Refused("expired plan")
    if not isinstance(p.get("native"),dict) or not isinstance(p.get("controls"),list) or not isinstance(p.get("groups"),list):raise Refused("incomplete plan")
    return p

class Controller:
    """Select calibrated collective actions by original core command and feedback.
    Each invocation obtains a short lease; a verified intervention can be held,
    otherwise restore. A caller/independent watchdog must drive expiry polling.
    """
    def __init__(self,transport,key,engine,p,clock=time.time):
        if not isinstance(key,bytes) or len(key)<32 or not sha(engine):raise ValueError("trusted key and engine digest required")
        self.transport,self.key,self.engine,self.p,self.clock=transport,key,engine,p,clock
    def decide(self,envelope,before,native_after,measure,*,ttl=5):
        plan=verify_plan(envelope,self.key,self.clock(),before.context,before.entitlement,self.engine)
        dt=plan["dt"];scales=plan["scales"];tol=plan["tol"]
        if not valid_value(dt) or not 0<dt<=.1 or len(scales)!=6 or not all(valid_value(v) and v>0 for v in scales) or not valid_value(tol) or tol<=0:raise Refused("invalid model contract")
        if any(not valid_value(v) or not PARAMETER_RANGES[k][0]<=v<=PARAMETER_RANGES[k][1] for k,v in asdict(self.p).items()):raise Refused("core parameters outside declared range")
        compatible(before,native_after,context=plan["context"],entitlement=plan["entitlement"],dt=dt)
        snap=self.transport.snapshot()
        if snap["stopped"] or snap["leased"] or snap["values"]!=plan["native"]:raise Refused("not at qualified native snapshot")
        x=state_of(before);u_star,raw=control_command(x,self.p,before.model_time,1)
        bounds={c["id"]:c for c in plan["controls"]}
        if len(bounds)!=len(plan["controls"]):raise Refused("duplicate control")
        # Same initial state and measured native successor, not an assumed native optimum.
        native_distance=abs(1-native_after.state[1])
        ranked=[]
        for group in plan["groups"]:
            if (group.get("context"),group.get("entitlement"),group.get("dt"),group.get("scales"),group.get("tol"),group.get("params_sha256"))!=(plan["context"],plan["entitlement"],dt,scales,tol,digest(asdict(self.p))):continue
            if group.get("train",0)<3 or group.get("holdout",0)<2 or not sha(group.get("samples_sha256")):continue
            ch=group["changes"];u=group["action"]
            if not ch or not valid_value(u) or abs(u)>U_AUTHORITY or any(k not in bounds or k not in snap["values"] or not valid_value(v) or not bounds[k]["low"]<=v<=bounds[k]["high"] for k,v in ch.items()):continue
            pr=predict(x,self.p,before.model_time,dt,u);distance=abs(1-pr.U)
            if distance+tol*scales[1]<native_distance:
                ranked.append((abs(u_star-u),distance,canonical(ch),group,pr))
        if not ranked:return {"status":"native_abstain","reason":"no qualified improving model action","core_command":u_star}
        _,_,_,g,pr=min(ranked,key=lambda a:a[:3])
        # Lease cap is also bounded by the remaining signed authority.
        ttl=min(ttl,plan["expires"]-self.clock())
        token,revision=self.transport.begin(snap,snap["values"]|g["changes"],ttl=ttl)
        keep=False
        try:
            after=measure()
            compatible(before,after,context=plan["context"],entitlement=plan["entitlement"],dt=dt)
            residual=max(abs(a-b)/s for a,b,s in zip(pr.as_tuple(),after.state,scales))
            # separate physical/model fidelity from useful-work and cost outcome.
            # No cost gains may purchase worse tail latency; fixed offered/correct work.
            # This is a single engineering decision, not statistical performance evidence.
            keep=(residual<=tol and abs(1-after.state[1])+tol*scales[1]<native_distance and
                  after.cost/after.correct<native_after.cost/native_after.correct and after.latency<=native_after.latency)
            if keep:
                self.transport.confirm(token,revision)
                return {"status":"verified_lease","token":token,"revision":revision,"changes":g["changes"],
                        "core_command":u_star,"realized_action":g["action"],"residual":residual}
            return {"status":"native_restored","changes":g["changes"],"core_command":u_star,"residual":residual}
        except BaseException:
            keep=False
            raise
        finally:
            if not keep:
                # If timed out/stopped, the transactional store already restored; never overwrite foreign state.
                try:self.transport.restore(token)
                except Refused:
                    final=self.transport.snapshot()
                    if final["leased"] or final["values"]!=snap["values"]:raise

def commission_groups(transport,controls,approved,replay_ids,observe_transition,*,p,dt,scales,tol,action_spread,context,entitlement,pair_budget,ttl=5):
    """Reference transactional commissioning. The evaluator independently provides
    observed transitions while the exact group is held. Separate train/holdout IDs.
    Maintains no persistent changes; results are unsigned candidate mappings.
    """
    if len(replay_ids)<5 or len(set(replay_ids))!=len(replay_ids) or not all(sha(x) for x in replay_ids):raise ValueError("distinct replay IDs required")
    baseline=transport.snapshot()
    if baseline["leased"] or baseline["stopped"]:raise Refused("commissioning unavailable")
    selection=discover(baseline["values"],controls,approved,pair_budget=pair_budget)
    rows=[]
    for group in selection["groups"]:
        samples=[]
        for replay in replay_ids:
            snap=transport.snapshot()
            if snap["values"]!=baseline["values"] or snap["leased"] or snap["stopped"]:raise Refused("native state changed")
            token,rev=transport.begin(snap,snap["values"]|group,ttl=ttl)
            try:
                a,b=observe_transition(replay)
                if a.replay!=replay or b.replay!=replay:raise Refused("wrong replay")
                compatible(a,b,context=context,entitlement=entitlement,dt=dt)
                transport.confirm(token,rev)
                samples.append((a,b))
            finally:
                try:transport.restore(token)
                except Refused:
                    final=transport.snapshot()
                    if final["leased"] or final["values"]!=baseline["values"]:raise
        try:
            g=fit_group(group,samples[:3],samples[3:],p=p,dt=dt,scales=scales,tol=tol,action_spread=action_spread,context=context,entitlement=entitlement)
            rows.append({"status":"mapping_observed","mapping":g})
        except Refused as e:rows.append({"status":"mapping_unqualified","changes":group,"reason":str(e)})
    final=transport.snapshot()
    if final["values"]!=baseline["values"] or final["leased"]:raise Refused("native restoration not verified")
    return {"scope":"transactional commissioning; evaluator attestation required","native":baseline["values"],"inventory":selection["inventory"],"untested_pair_directions":selection["untested_pair_directions"],"results":rows}
