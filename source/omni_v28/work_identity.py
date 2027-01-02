# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Exact identity accounting for the one-to-one reference work contract.

No arbitrary fan-out, transformations, or retries inferred. Every identity
represents one externally accountable work item across this graph.
"""
from dataclasses import dataclass
from collections import defaultdict
from omni_v28.group_transport import Refused

@dataclass(frozen=True)
class WorkIdentity:
    admitted: tuple
    succeeded: tuple
    failed: tuple
    queued_before: tuple
    queued_after: tuple

@dataclass(frozen=True)
class WorkProof:
    nodes: dict
    flows: dict

def unique(xs):
    if not isinstance(xs,(list,tuple)) or any(not isinstance(x,str) or not x or len(x)>256 for x in xs) or len(set(xs))!=len(xs):
        raise Refused("malformed or duplicate work identity")
    return set(xs)

def disjoint_union(parts):
    result=set()
    for s in parts:
        if result&s:raise Refused("work identity duplicated across accounting paths")
        result|=s
    return result

def validate_work(t,f,proof):
    if not isinstance(proof,WorkProof) or set(proof.nodes)!=set(f.nodes) or set(proof.flows)!=set(f.flows):
        raise Refused("complete work identity proof required")
    incoming=defaultdict(list);outgoing=defaultdict(list);edge_items=set();routes=defaultdict(dict);starts={};ends={}
    for e in t.edges:
        a,b=proof.flows[e.id]
        sa,sb=unique(a),unique(b)
        if sa!=sb or (len(sa),len(sb))!=tuple(f.flows[e.id]):
            raise Refused("edge identity/count mismatch")
        outgoing[e.source].append(sa);incoming[e.destination].append(sb);edge_items|=sa
        for item in sa:
            if e.source in routes[item]:raise Refused("work identity fork")
            routes[item][e.source]=e.destination
    sources=[];sinks=[]
    for k,n in f.nodes.items():
        p=proof.nodes[k]
        if not isinstance(p,WorkIdentity):raise Refused("invalid work proof node")
        sets=[unique(getattr(p,name)) for name in ("admitted","succeeded","failed","queued_before","queued_after")]
        if [len(x) for x in sets]!=[n.admitted,n.succeeded,n.failed,n.queued_before,n.queued_after]:
            raise Refused("work identity/count mismatch")
        a,c,d,q0,q1=sets
        if disjoint_union([a,q0,*incoming[k]])!=disjoint_union([c,d,q1,*outgoing[k]]):
            raise Refused("work identity conservation failed")
        sources.extend((a,q0));sinks.extend((c,d,q1))
        for item in a|q0:starts[item]=k
        for item in c|d|q1:ends[item]=k
    source=disjoint_union(sources);sink=disjoint_union(sinks)
    if source!=sink or not edge_items<=source:raise Refused("unaccountable global work identities")
    for item in source:
        node=starts[item];path=routes[item];visited=set()
        while node in path:
            if node in visited:raise Refused("cyclic work identity route")
            visited.add(node);node=path[node]
        if node!=ends[item] or len(visited)!=len(path):
            raise Refused("disconnected or substituted work identity path")
    return True

def match_work(native,controlled):
    for k,a in native.nodes.items():
        b=controlled.nodes[k]
        if set(a.admitted)!=set(b.admitted) or set(a.queued_before)!=set(b.queued_before):
            raise Refused("offered or starting work identities differ")
        if not set(a.succeeded)<=set(b.succeeded) or not set(b.failed)<=set(a.failed):
            raise Refused("successful/failed work identity regression")

def queues(proof,ending):
    return {k:tuple(sorted(v.queued_after if ending else v.queued_before)) for k,v in proof.nodes.items()}


def history_epoch(scope,proof):
    """Scoped hashed identities: store accepted-epoch history, not raw customer IDs."""
    from omni_v28.group_realization import digest
    def collect(*names):
        return sorted(digest(x) for v in proof.nodes.values() for name in names for x in getattr(v,name))
    return {"scope":scope,"admitted":collect("admitted"),"queued_before":collect("queued_before"),
            "terminal":collect("succeeded","failed"),"queued_after":collect("queued_after")}
