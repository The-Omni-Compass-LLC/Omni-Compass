# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Whole-organism reference governing mechanism, not an external-system adapter.

The topology and physical state maps are trust inputs. Do not infer physics from
metric names. All plant observations must come from an independently authorized
observer. The included fixture is synthetic and exercises mechanism semantics.
"""
from dataclasses import dataclass, asdict, field
from itertools import combinations, product
from collections import defaultdict
import hashlib, hmac, math, time, copy
from omnicompass.core import State, Params, control_command, U_AUTHORITY, PARAMETER_RANGES
from omni_v28.group_realization import digest, canonical, sha, predict, infer_action, Reading, discover, Control
from omni_v28.group_transport import Refused, valid_value

@dataclass(frozen=True)
class Node:
    id: str
    organism: str
    layer: str
    state_map: str
    cost_meter: str
    cost_unit: str="declared_cost_unit"

@dataclass(frozen=True)
class Edge:
    id: str
    source: str
    destination: str
    protocol: str="declared"
    work_unit: str="declared"

@dataclass(frozen=True)
class Knob:
    control: Control
    node: str
    resource: str

@dataclass(frozen=True)
class Meter:
    id: str
    node: str
    source: str
    unit: str
    family: str
    direction: str   # decrease, increase, equal, diagnostic
    required: bool

@dataclass(frozen=True)
class MeterReading:
    status: str      # measured, unmeasured, not_applicable
    value: float | None
    source: str
    unit: str

@dataclass(frozen=True)
class ResourceBudget:
    id: str
    weights: tuple  # tuples (setting identity, positive capacity coefficient)
    lower: float
    upper: float

@dataclass(frozen=True)
class Topology:
    nodes: tuple
    edges: tuple
    knobs: tuple
    entitlement: str
    meters: tuple=()
    budgets: tuple=()

    def validate(self):
        n={x.id:x for x in self.nodes}
        if not n or len(n)!=len(self.nodes) or not sha(self.entitlement):
            raise Refused("invalid topology or entitlement")
        if any(not x.id or not x.organism or not x.layer or not sha(x.state_map) or not x.cost_meter for x in self.nodes):
            raise Refused("missing node identity, map or meter")
        if len({x.cost_unit for x in self.nodes})!=1 or not all(x.cost_unit for x in self.nodes):raise Refused("incompatible aggregate cost units")
        if len({x.cost_meter for x in self.nodes})!=len(n):
            raise Refused("duplicate cost attribution; disjoint meter ownership required")
        if len({e.id for e in self.edges})!=len(self.edges) or any(not e.id or e.source not in n or e.destination not in n or e.source==e.destination for e in self.edges):
            raise Refused("invalid dependency edge")
        if any(not e.protocol or not e.work_unit for e in self.edges) or len({e.work_unit for e in self.edges})>1:raise Refused("heterogeneous work units need explicit transformation accounting")
        if len({k.control.id for k in self.knobs})!=len(self.knobs) or any(k.node not in n or not k.resource for k in self.knobs):
            raise Refused("invalid control ownership")
        if len({m.id for m in self.meters})!=len(self.meters) or len({m.source for m in self.meters})!=len(self.meters):
            raise Refused("duplicate declared meter or physical signal")
        if any(not m.id or m.node not in n or not m.source or not m.unit or m.family not in {"productivity","speed","reliability","economics","preservation","security","autonomy"} or m.direction not in {"increase","decrease","equal","diagnostic"} or type(m.required)!=bool for m in self.meters):
            raise Refused("invalid metric schema")
        ids={k.control.id for k in self.knobs}
        if len({b.id for b in self.budgets})!=len(self.budgets):raise Refused("duplicate resource budget")
        for b in self.budgets:
            if not b.id or not b.weights or len({k for k,w in b.weights})!=len(b.weights) or any(k not in ids or not valid_value(w) or w<=0 for k,w in b.weights) or not all(valid_value(x) for x in (b.lower,b.upper)) or b.lower>b.upper:
                raise Refused("invalid resource budget")
        return n

    def fingerprint(self):
        self.validate()
        return digest(asdict(self))

@dataclass(frozen=True)
class Port:
    channel: str
    direction: str
    protocol: str
    work_unit: str

@dataclass(frozen=True)
class Advertisement:
    node: Node
    ports: tuple
    knobs: tuple
    meters: tuple

def assemble_inventory(advertisements,expected_nodes,entitlement,budgets=()):
    """Automatically assemble the declared organism from unordered, typed
    endpoint advertisements. Trusted discovery agent must authenticate origin
    and establish the expected inventory; absent/unadvertised equipment is
    not inferable. No guessing by names, no implicit fanout.
    """
    if not expected_nodes or len(set(expected_nodes))!=len(expected_nodes):
        raise Refused("authoritative expected inventory required")
    reports=list(advertisements)
    seen={a.node.id for a in reports}
    if seen!=set(expected_nodes) or len(seen)!=len(reports):
        raise Refused("missing, duplicate or unexpected organism component")
    channels=defaultdict(list);knobs=[];meters=[]
    for a in reports:
        if any(k.node!=a.node.id for k in a.knobs) or any(m.node!=a.node.id for m in a.meters):
            raise Refused("cross-owner capability claim")
        knobs.extend(a.knobs);meters.extend(a.meters)
        for p in a.ports:
            if not p.channel or p.direction not in {"in","out"} or not p.protocol or not p.work_unit:
                raise Refused("invalid typed port")
            channels[p.channel].append((a.node.id,p))
    edges=[]
    for channel,ports in sorted(channels.items()):
        if len(ports)!=2 or {p.direction for _,p in ports}!={"in","out"}:
            raise Refused("unresolved or multiply claimed channel")
        (src,out),(dst,inp)=sorted(ports,key=lambda a:a[1].direction,reverse=True)
        if (out.protocol,out.work_unit)!=(inp.protocol,inp.work_unit):
            raise Refused("incompatible link protocol or work unit")
        edges.append(Edge(channel,src,dst,out.protocol,out.work_unit))
    t=Topology(tuple(sorted((a.node for a in reports),key=lambda n:n.id)),tuple(edges),
               tuple(sorted(knobs,key=lambda k:k.control.id)),entitlement,tuple(sorted(meters,key=lambda m:m.id)),tuple(sorted(budgets,key=lambda b:b.id)))
    t.validate();return t

def check_budgets(topology,settings):
    for b in topology.budgets:
        try:v=math.fsum(settings[k]*w for k,w in b.weights if valid_value(settings[k]))
        except (KeyError,OverflowError,ValueError):raise Refused("invalid resource budget reading")
        if any(k not in settings or not valid_value(settings[k]) for k,w in b.weights) or not math.isfinite(v) or not b.lower<=v<=b.upper:
            raise Refused("joint resource budget violated: "+b.id)

def within_budgets(topology,settings):
    try:check_budgets(topology,settings);return True
    except Refused:return False

def candidates(topology,native,approved,*,budget,max_order):
    """Discover bounded connected groups, including cross-organism groups.

    Budget truncation is explicit. Full coverage is never inferred from the
    tested subset. Physical resource aliases cannot be written twice.
    """
    nodes=topology.validate();check_budgets(topology,native)
    if type(budget)!=int or not 1<=budget<=10000 or type(max_order)!=int or not 1<=max_order<=12:
        raise Refused("invalid search budget/order")
    by_id={k.control.id:k for k in topology.knobs}
    vals={};inventory=[]
    for k in topology.knobs:
        c=k.control;v=native.get(c.id);status="not_authorized"
        if c.id not in native:status="declared_not_observed"
        elif digest(asdict(k)) in approved and all(valid_value(x) for x in (v,c.low,c.high,c.step)) and c.low<=v<=c.high and 0<c.step<=c.high-c.low and c.unit and c.source:
            vals[c.id]=[x for x in (v-c.step,v+c.step) if c.low<=x<=c.high and x!=v]
            status="probe_eligible" if vals[c.id] else "no_legal_step"
            if not vals[c.id]:del vals[c.id]
        inventory.append({"id":c.id,"status":status})
    inventory.extend({"id":k,"status":"observed_no_schema"} for k in sorted(set(native)-set(by_id)))
    # Node dependencies treated undirected for candidate connectivity only;
    # actual directed flow remains separately enforced.
    adjacency={n:set() for n in nodes}
    for e in topology.edges:
        adjacency[e.source].add(e.destination);adjacency[e.destination].add(e.source)
    # Connected control groups based on paths through any declared node, even a
    # node without an actuator. Compute bounded-size combinations lazily.
    comp={}
    for n in sorted(nodes):
        if n in comp:continue
        stack=[n]
        while stack:
            x=stack.pop()
            if x in comp:continue
            comp[x]=n;stack.extend(adjacency[x]-comp.keys())
    keys=sorted(vals)
    groups=[];seen_groups=set();examined=0;truncated=False;alias_rejections=0;budget_rejections=0
    # Enumerate combinations per connected component, rather than all global
    # combinations. Bound examined combinations independently of emitted groups.
    components=defaultdict(list)
    for k in keys:components[comp[by_id[k].node]].append(k)
    # Structural whole-component, whole-organism and whole-layer probes are
    # allowed beyond combinatorial order, without exponential enumeration.
    # At most two coherent directions per structural set; not exhaustive.
    by_organism=defaultdict(list);by_layer=defaultdict(list)
    for k in keys:
        n=nodes[by_id[k].node]
        by_organism[(comp[n.id],n.organism)].append(k)
        by_layer[(comp[n.id],n.layer)].append(k)
    for ks in list(components.values())+list(by_organism.values())+list(by_layer.values()):
        if len(ks)<2:continue
        if len({by_id[k].resource for k in ks})!=len(ks):
            alias_rejections+=1;continue
        for choose in (min,max):
            g={k:choose(vals[k]) for k in ks};sig=canonical(g)
            if sig in seen_groups:continue
            if not within_budgets(topology,native|g):budget_rejections+=1;continue
            if len(groups)>=budget:truncated=True;break
            groups.append(g);seen_groups.add(sig)
        if truncated:break
    for size in range(1,min(max_order,len(keys))+1):
        if truncated:break
        for component in components.values():
            for ks in combinations(component,size):
                examined+=1
                if examined>max(1000,10*budget):truncated=True;break
                if len({by_id[k].resource for k in ks})!=size:
                    alias_rejections+=1;continue
                for vs in product(*(vals[k] for k in ks)):
                    examined+=1
                    if examined>max(1000,10*budget):truncated=True;break
                    g=dict(zip(ks,vs));sig=canonical(g)
                    if sig in seen_groups:continue
                    if not within_budgets(topology,native|g):budget_rejections+=1;continue
                    if len(groups)>=budget:truncated=True;break
                    groups.append(g);seen_groups.add(sig)
                if truncated:break
            if truncated:break
        if truncated:break
    return {"inventory":inventory,"groups":groups,"examined_combinations":examined,
            "alias_rejections":alias_rejections,"resource_budget_rejections":budget_rejections,"budget_truncated":truncated,
            "order_limited":max_order<len(keys),"max_order":max_order,"budget":budget,"structural_group_modes":"whole component, organism, layer; coherent directions only",
            "coverage":"declared topology only; unobserved controls/components unknown"}

@dataclass(frozen=True)
class NodeSample:
    state: tuple
    state_map: str
    admitted: int
    succeeded: int
    failed: int
    queued_before: int
    queued_after: int
    cost: float
    cost_meter: str
    tail_ms: float

@dataclass(frozen=True)
class Frame:
    topology: str
    entitlement: str
    replay: str
    initial: str
    settings: str
    start: float
    end: float
    nodes: dict
    flows: dict
    meters: dict=field(default_factory=dict)
    work_proof: object=None
    # Edge counters represent transfers committed at both endpoints over this
    # exact epoch, not estimated RPC counts. In-flight edge backlog must be
    # represented by its own queue node rather than silently dropped.

@dataclass(frozen=True)
class FlowCount:
    admitted: int
    succeeded: int
    failed: int
    queued_before: int
    queued_after: int

def validate_flow(t, flows, counts):
    """Flow-only invariant; does not claim valid state or meter observations."""
    nodes=t.validate()
    if set(counts)!=set(nodes) or set(flows)!={e.id for e in t.edges}:
        raise Refused("missing or extra node/edge measurements")
    incoming=defaultdict(int);outgoing=defaultdict(int)
    for e in t.edges:
        x=flows[e.id]
        if not isinstance(x,(tuple,list)) or len(x)!=2 or any(type(v)!=int or v<0 for v in x) or x[0]!=x[1]:
            raise Refused("edge endpoint reconciliation failed")
        outgoing[e.source]+=x[0];incoming[e.destination]+=x[1]
    for k,s in counts.items():
        if any(type(v)!=int or v<0 for v in (s.admitted,s.succeeded,s.failed,s.queued_before,s.queued_after)):
            raise Refused("invalid work counters")
        if s.queued_before+s.admitted+incoming[k]!=s.queued_after+s.succeeded+s.failed+outgoing[k]:
            raise Refused("node flow conservation failed")
    if sum(s.admitted+s.queued_before for s in counts.values())<=0:
        raise Refused("no accountable work")

def validate_frame(t, f, settings, dt):
    nodes=t.validate()
    if (f.topology,f.entitlement,f.settings)!=(t.fingerprint(),t.entitlement,digest(settings)) or not sha(f.replay) or not sha(f.initial):
        raise Refused("topology, replay, initial or settings identity mismatch")
    if not all(valid_value(x) for x in (f.start,f.end,dt)) or not 0<dt<=.1 or not math.isclose(f.end-f.start,dt,rel_tol=1e-9,abs_tol=1e-9):
        raise Refused("invalid epoch")
    validate_flow(t,f.flows,f.nodes)
    for k,s in f.nodes.items():
        if s.state_map!=nodes[k].state_map or s.cost_meter!=nodes[k].cost_meter:
            raise Refused("invalid measurement provenance")
        if len(s.state)!=6 or not all(valid_value(v) for v in s.state) or not valid_value(s.cost) or s.cost<0 or not valid_value(s.tail_ms) or s.tail_ms<0:
            raise Refused("invalid or incomplete measurement")
    if set(f.meters)!={m.id for m in t.meters}:raise Refused("metric inventory changed")
    for m in t.meters:
        v=f.meters[m.id]
        if (v.source,v.unit)!=(m.source,m.unit) or v.status not in {"measured","unmeasured","not_applicable"}:
            raise Refused("metric provenance or status mismatch")
        if v.status=="measured":
            if not valid_value(v.value):raise Refused("nonfinite measured metric")
        elif v.value is not None or m.required:
            raise Refused("required metric missing or unavailable misrepresented")
    return f

def state_distance(s,target=1):
    return abs(target-s[1])

def matched(t,a,b,native,desired,dt):
    validate_frame(t,a,native,dt);validate_frame(t,b,desired,dt)
    if (a.replay,a.initial,a.start,a.end)!=(b.replay,b.initial,b.start,b.end):
        raise Refused("mismatched replay or starting snapshot")
    if any((a.nodes[k].admitted,a.nodes[k].queued_before)!=(b.nodes[k].admitted,b.nodes[k].queued_before) for k in a.nodes):
        raise Refused("unequal external offered work or starting queues")

def safety(a,b,topology=None,*,strict_gain=True):
    """No local loss of completed work, no local increase in failures, queue,
    or tail latency, cost per globally accountable completed work strictly lower.
    This deliberately conservative policy is not a statistical performance claim.
    """
    for k,x in a.nodes.items():
        y=b.nodes[k]
        if y.succeeded<x.succeeded or y.failed>x.failed or y.queued_after>x.queued_after or y.tail_ms>x.tail_ms:
            return False
    if topology is not None:
        for m in topology.meters:
            x,y=a.meters[m.id],b.meters[m.id]
            if x.status!=y.status:return False
            if x.status!="measured":continue
            if m.direction=="increase" and y.value<x.value:return False
            if m.direction=="decrease" and y.value>x.value:return False
            if m.direction=="equal" and y.value!=x.value:return False
    work_a=sum(x.succeeded for x in a.nodes.values());work_b=sum(x.succeeded for x in b.nodes.values())
    if work_a<=0 or work_b<=0:return False
    try:ca=math.fsum(x.cost for x in a.nodes.values());cb=math.fsum(x.cost for x in b.nodes.values())
    except OverflowError:return False
    return math.isfinite(ca) and math.isfinite(cb) and ca>0 and cb>0 and (cb/work_b<ca/work_a if strict_gain else cb/work_b<=ca/work_a)

def validate_model(p,dt,scales,tol,spread):
    if not valid_value(dt) or not 0<dt<=.1 or len(scales)!=6 or not all(valid_value(v) and v>0 for v in scales) or not valid_value(tol) or not 0<tol<=.1 or not valid_value(spread) or not 0<spread<=U_AUTHORITY:
        raise Refused("invalid model tolerance/time contract")
    if any(not valid_value(v) or not PARAMETER_RANGES[k][0]<=v<=PARAMETER_RANGES[k][1] for k,v in asdict(p).items()):
        raise Refused("core parameters outside approved envelope")

def initial_states(t, initial, identity):
    if set(initial)!={n.id for n in t.nodes} or any(len(s)!=6 or not all(valid_value(v) for v in s) for s in initial.values()) or digest(initial)!=identity:
        raise Refused("unbound initial state observation")

def fit_vector(t, group, rows, *, p, dt, scales, tol, spread,native):
    """Fit a vector of original-core authority inputs for one exact joint action.

    Three training and two distinct held-out epochs minimum. Never compose
    individual knob effects additively. Every node's six coordinates checked.
    """
    validate_model(p,dt,scales,tol,spread)
    if len(rows)<5:raise Refused("insufficient independent replay identities")
    seen=set();us=defaultdict(list)
    for initial,a,b in rows:
        matched(t,a,b,native,native|group,dt)
        initial_states(t,initial,a.initial)
        if a.replay in seen:raise Refused("duplicate commissioning replay")
        seen.add(a.replay)
        for k in initial:
            x=Reading(tuple(initial[k]),a.start,a.topology,a.replay,a.entitlement,1,1,0,1,1)
            y=Reading(tuple(b.nodes[k].state),b.end,b.topology,b.replay,b.entitlement,1,1,0,1,1)
            u,_=infer_action(x,y,p,dt,scales,tol)
            us[k].append(u)
    action={k:sum(v[:3])/3 for k,v in us.items()}
    if any(max(abs(v-action[k]) for v in vs)>spread for k,vs in us.items()):
        raise Refused("joint response not repeatable")
    for initial,a,b in rows[3:]:
        for k,x in initial.items():
            pred=predict(State(*x),p,a.start,dt,action[k]).as_tuple()
            if max(abs(x-y)/s for x,y,s in zip(pred,b.nodes[k].state,scales))>tol:
                raise Refused("held-out full-state response outside bound")
    return {"changes":group,"action":action,"evidence":digest([[i,asdict(a),asdict(b)] for i,a,b in rows]),"train":3,"holdout":len(rows)-3}

def restore_owned(transport,token,native):
    try:transport.restore(token)
    except Refused:
        state=transport.snapshot()
        if state["leased"] or state["values"]!=native:raise
    if transport.snapshot()["values"]!=native or transport.snapshot()["leased"]:
        raise Refused("native restoration unverified")

def commission(t,transport,approved,replays,observer,*,p,dt,scales,tol,spread,budget,max_order,ttl=5):
    """Observer(replay, settings) returns (initial vector, frame).
    Called on the actual leased reference state, never an inferred knob value.
    """
    validate_model(p,dt,scales,tol,spread)
    if len(replays)<5 or len(set(replays))!=len(replays) or not all(sha(r) for r in replays):
        raise Refused("distinct replay identities required")
    s=transport.snapshot();native=s["values"]
    if s["stopped"] or s["leased"]:raise Refused("not at exclusive native")
    selection=candidates(t,native,approved,budget=budget,max_order=max_order)
    mappings=[];rejected=[]
    for g in selection["groups"]:
        rows=[]
        for replay in replays:
            snap=transport.snapshot()
            if snap["values"]!=native or snap["stopped"] or snap["leased"]:raise Refused("native changed")
            initial,a=copy.deepcopy(observer(replay,dict(native)))
            validate_frame(t,a,native,dt)
            if a.replay!=replay or transport.snapshot()!=snap:raise Refused("native observation race")
            tok,rev=transport.begin(snap,native|g,ttl=ttl)
            try:
                initial_b,b=copy.deepcopy(observer(replay,native|g))
                if initial_b!=initial or b.replay!=replay:raise Refused("nonidentical initial state/replay")
                matched(t,a,b,native,native|g,dt)
                if not safety(a,b,t,strict_gain=False):
                    rejected.append({"changes":g,"reason":"commissioning safety regression"});break
                transport.confirm(tok,rev)
                rows.append((initial,a,b))
            finally:restore_owned(transport,tok,native)
        if len(rows)!=len(replays):continue
        try:mappings.append(fit_vector(t,g,rows,p=p,dt=dt,scales=scales,tol=tol,spread=spread,native=native))
        except Refused as e:rejected.append({"changes":g,"reason":str(e)})
    return {"topology":t.fingerprint(),"native":native,"params":digest(asdict(p)),"dt":dt,"scales":list(scales),"tol":tol,
            "approved":sorted(approved),"commissioning_replays":list(replays),"mappings":mappings,"rejected":rejected,"discovery":selection}

def seal(report,key,*,engine,issued,expires):
    if not isinstance(key,bytes) or len(key)<32 or not sha(engine) or not all(valid_value(v) for v in (issued,expires)) or not issued<expires<=issued+3600:
        raise Refused("invalid signer contract")
    # External trusted evaluator must vet report and genuine state-map evidence.
    # This primitive is not a substitute for such independent qualification.
    plan={"report":report,"engine":engine,"issued":issued,"expires":expires}
    return {"plan":plan,"mac":hmac.new(key,("omni-collective:v1:"+canonical(plan)).encode(),hashlib.sha256).hexdigest()}

class Supervisor:
    """Receding bounded epochs. Never holds uncertified or expired settings.
    Reference observer supplies exact replay opportunities, not a production SLA.
    """
    def __init__(self,t,transport,p,key,engine,clock=time.time):
        if not isinstance(key,bytes) or len(key)<32 or not sha(engine):raise Refused("invalid trust root")
        self.t,self.transport,self.p,self.key,self.engine,self.clock=t,transport,p,key,engine,clock

    def check(self,envelope):
        if set(envelope)!={"plan","mac"}:raise Refused("invalid envelope")
        plan=copy.deepcopy(envelope["plan"])
        if not hmac.compare_digest(str(envelope["mac"]),hmac.new(self.key,("omni-collective:v1:"+canonical(plan)).encode(),hashlib.sha256).hexdigest()):
            raise Refused("plan signature invalid")
        r=plan["report"]
        now=self.clock()
        if not all(valid_value(v) for v in (now,plan["issued"],plan["expires"])) or not plan["issued"]<plan["expires"]<=plan["issued"]+3600 or plan["engine"]!=self.engine or not plan["issued"]<=now<plan["expires"] or r["topology"]!=self.t.fingerprint() or r["params"]!=digest(asdict(self.p)):
            raise Refused("expired or wrong plan scope")
        validate_model(self.p,r["dt"],r["scales"],r["tol"],1)
        return plan,r
    def epoch(self,envelope,replay,observer,*,ttl=5):
        plan,r=self.check(envelope)
        if not sha(replay) or replay in r["commissioning_replays"]:raise Refused("invalid or commissioning runtime replay")
        self.transport.claim_replay(digest({"topology":self.t.fingerprint(),"entitlement":self.t.entitlement}),replay)
        native=r["native"];snap=self.transport.snapshot()
        if snap["stopped"] or snap["leased"] or snap["values"]!=native:raise Refused("native unavailable")
        initial,a=copy.deepcopy(observer(replay,dict(native)))
        validate_frame(self.t,a,native,r["dt"]);initial_states(self.t,initial,a.initial)
        if a.replay!=replay or self.transport.snapshot()!=snap:raise Refused("native observation race")
        commands={k:control_command(State(*x),self.p,a.start,1)[0] for k,x in initial.items()}
        # Reconstruct valid candidate set; an authenticated but out-of-policy
        # mapping never grants authority.
        allowed={canonical(g) for g in candidates(self.t,native,set(r["approved"]),budget=r["discovery"]["budget"],max_order=r["discovery"]["max_order"])["groups"]}
        ranked=[]
        for g in r["mappings"]:
            ch=g["changes"];u=g["action"]
            if canonical(ch) not in allowed or not sha(g["evidence"]) or g["train"]<3 or g["holdout"]<2 or set(u)!=set(initial) or any(not valid_value(v) or abs(v)>U_AUTHORITY for v in u.values()):continue
            pr={k:predict(State(*x),self.p,a.start,r["dt"],u[k]).as_tuple() for k,x in initial.items()}
            before={k:state_distance(v.state) for k,v in a.nodes.items()}
            after={k:state_distance(v) for k,v in pr.items()}
            pad=r["tol"]*r["scales"][1]
            if any(after[k]>before[k]+pad for k in before) or sum(after.values())+len(before)*pad>=sum(before.values()):continue
            rank=sum((u[k]-commands[k])**2 for k in u)
            ranked.append((rank,canonical(ch),g,pr))
        if not ranked:return {"status":"native_abstain","commands":commands}
        _,_,g,pr=min(ranked,key=lambda x:x[:2])
        self.check(envelope)
        lifetime=min(ttl,plan["expires"]-self.clock())
        if lifetime<=0:raise Refused("expired before lease")
        token,rev=self.transport.begin(snap,native|g["changes"],ttl=lifetime)
        try:
            start,b=copy.deepcopy(observer(replay,native|g["changes"]))
            if start!=initial:raise Refused("runtime initial state changed")
            matched(self.t,a,b,native,native|g["changes"],r["dt"])
            residual=max(abs(v-w)/s for k in pr for v,w,s in zip(pr[k],b.nodes[k].state,r["scales"]))
            no_local_regression=all(state_distance(b.nodes[k].state)<=state_distance(a.nodes[k].state) for k in initial)
            better=sum(state_distance(b.nodes[k].state) for k in initial)<sum(state_distance(a.nodes[k].state) for k in initial)
            if residual<=r["tol"] and no_local_regression and better and safety(a,b,self.t):
                self.check(envelope);self.transport.confirm(token,rev)
                return {"status":"qualified_epoch","changes":g["changes"],"commands":commands,"realized":g["action"],"residual":residual,"measurement_scope":{"measured":[m.id for m in self.t.meters if b.meters[m.id].status=="measured"],"unavailable":[m.id for m in self.t.meters if b.meters[m.id].status!="measured"]}}
            return {"status":"native_restored_rejected","residual":residual,"changes":g["changes"]}
        finally:restore_owned(self.transport,token,native)
    def supervise(self,envelope,replays,observer,*,ttl=5):
        results=[]
        for replay in replays:
            try:results.append(self.epoch(envelope,replay,observer,ttl=ttl))
            except Refused as e:
                results.append({"status":"abstained_or_stopped","reason":str(e)})
                break
        return results
