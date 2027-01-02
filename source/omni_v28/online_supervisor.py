# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Continuous reference supervision with bounded, feedback-renewed authority.

The reference comparator is an independent observed native twin or equivalent
qualified causal evaluation. A fabricated/predicted comparator is not evidence.
No actual external device adapter is supplied by this module.
"""
import copy, math, secrets
from omni_v28.work_identity import validate_work, match_work, queues, history_epoch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from omni_v28.observation_auth import verify
from omni_v28.collective_organism import (Supervisor, Refused, digest, canonical, sha,
    initial_states, validate_frame, matched, candidates, safety, state_distance,
    restore_owned, predict, State, control_command, U_AUTHORITY, valid_value)

def online_authority(reference_public,controlled_public,max_observation_age):
    """Scope to be included by the independent plan signer before sealing."""
    if not isinstance(reference_public,Ed25519PublicKey) or not isinstance(controlled_public,Ed25519PublicKey) or reference_public.public_bytes_raw()==controlled_public.public_bytes_raw():
        raise Refused("distinct independent observation public keys required")
    if not valid_value(max_observation_age) or not 0<max_observation_age<=60:raise Refused("invalid observation age")
    return {"reference_key":digest(reference_public.public_bytes_raw().hex()),
            "controlled_key":digest(controlled_public.public_bytes_raw().hex()),
            "max_observation_age":max_observation_age,"mode":"continuous_reference_challenge_v2"}

class OnlineSupervisor(Supervisor):
    """Keep an exact collective action active across contiguous verified epochs.

    A distinct watchdog must poll the reference store; if this process hangs or
    dies, the short lease expires independently. Only a successful complete
    feedback epoch can renew authority. No background renewal thread.
    """
    def __init__(self,*args,watchdog_alive,reference_public,controlled_public,max_observation_age=5,**kwargs):
        super().__init__(*args,**kwargs)
        if not callable(watchdog_alive):raise Refused("independent watchdog health required")
        if not isinstance(reference_public,Ed25519PublicKey) or not isinstance(controlled_public,Ed25519PublicKey) or reference_public.public_bytes_raw()==controlled_public.public_bytes_raw():
            raise Refused("distinct independent observation public keys required")
        if not valid_value(max_observation_age) or not 0<max_observation_age<=60:raise Refused("invalid observation age")
        self.reference_public,self.controlled_public,self.max_observation_age=reference_public,controlled_public,max_observation_age
        self.authority_scope=online_authority(reference_public,controlled_public,max_observation_age)
        self.watchdog_alive=watchdog_alive
        self.active=None
        self.previous=None
        self.plan_identity=None
        self.last_wall=None

    def now(self):
        current=self.clock()
        if not valid_value(current) or (self.last_wall is not None and current<self.last_wall):
            raise Refused("invalid or regressed authority clock")
        self.last_wall=current
        return current

    def check(self,envelope):
        self.now()
        plan,r=super().check(envelope)
        if r.get("online_authority")!=self.authority_scope:
            raise Refused("signed plan does not authorize continuous mode and observer identities")
        return plan,r

    def close(self):
        if self.active is not None:
            token,revision,native,group=self.active
            restore_owned(self.transport,token,native)
            self.active=None;self.previous=None;self.plan_identity=None

    def require_plan(self,envelope,identity):
        plan,r=self.check(envelope)
        if digest(plan)!=identity:raise Refused("signed plan changed during epoch")
        return plan,r

    def _rank(self,r,initial,a):
        commands={k:control_command(State(*x),self.p,a.start,1)[0] for k,x in initial.items()}
        allowed={canonical(g) for g in candidates(self.t,r["native"],set(r["approved"]),budget=r["discovery"]["budget"],max_order=r["discovery"]["max_order"])["groups"]}
        scores=[]
        for g in r["mappings"]:
            ch,u=g["changes"],g["action"]
            if canonical(ch) not in allowed or not sha(g["evidence"]) or type(g["train"])!=int or type(g["holdout"])!=int or g["train"]<3 or g["holdout"]<2 or set(u)!=set(initial) or any(not valid_value(v) or abs(v)>U_AUTHORITY for v in u.values()):continue
            pr={k:predict(State(*x),self.p,a.start,r["dt"],u[k]).as_tuple() for k,x in initial.items()}
            before={k:state_distance(v.state) for k,v in a.nodes.items()}
            after={k:state_distance(v) for k,v in pr.items()}
            pad=r["tol"]*r["scales"][1]
            if any(after[k]>before[k]+pad for k in before) or sum(after.values())+len(before)*pad>=sum(before.values()):continue
            scores.append((sum((u[k]-commands[k])**2 for k in u),canonical(ch),g,pr))
        return min(scores,key=lambda q:q[:2]) if scores else None

    def step(self,envelope,replay,reference,observe,*,ttl=5):
        """reference(replay, native, challenge) -> signed native Frame.
        observe(replay, actual_settings, challenge) -> signed controlled Frame.
        Calls must supply matching starting vector, replay and clock; on a retained
        lease they must also continue the previous actual state/time exactly.
        Caller is responsible for independently qualified comparator provenance.
        """
        try:
            if not self.watchdog_alive():raise Refused("watchdog unavailable")
            if not valid_value(ttl) or not 0<ttl<=60:raise Refused("invalid lease lifetime")
            plan,r=self.check(envelope)
            identity=digest(plan)
            if self.active is not None and identity!=self.plan_identity:raise Refused("plan changed while lease held")
            if not sha(replay) or replay in r["commissioning_replays"]:raise Refused("invalid or commissioning epoch")
            native=r["native"]
            scope=digest({"topology":self.t.fingerprint(),"entitlement":self.t.entitlement})
            snap=self.transport.snapshot()
            if self.active is None:
                if snap["stopped"] or snap["leased"] or snap["values"]!=native:raise Refused("native unavailable")
                self.transport.claim_replay(scope,replay)
            else:
                token,rev,base,group=self.active
                if snap["stopped"] or not snap["leased"] or snap["rev"]!=rev or snap["values"]!=native|group:raise Refused("active authority no longer valid")
                self.transport.claim_owned_replay(token,rev,scope,replay)
            ref_challenge=digest({"nonce":secrets.token_hex(32),"role":"native_reference","plan":identity,"revision":snap["rev"],"replay":replay})
            ref_observation=copy.deepcopy(reference(replay,dict(native),ref_challenge))
            initial,a=verify(self.reference_public,ref_observation,"native_reference",self.now(),self.max_observation_age,ref_challenge)
            validate_frame(self.t,a,native,r["dt"]);initial_states(self.t,initial,a.initial)
            validate_work(self.t,a,a.work_proof)
            h=history_epoch(scope,a.work_proof)
            self.transport.check_work_history(scope,h["admitted"],h["queued_before"])
            if a.replay!=replay or self.transport.snapshot()!=snap:raise Refused("native reference identity or authority race")
            if self.previous is not None:
                prior_end,prior_state,prior_queues=self.previous
                if not math.isclose(a.start,prior_end,abs_tol=1e-9,rel_tol=0) or initial!=prior_state or queues(a.work_proof,False)!=prior_queues:
                    raise Refused("noncontiguous actual state/time")
            ranked=self._rank(r,initial,a)
            if ranked is None:
                self.close();return {"status":"native_abstain"}
            _,_,g,pr=ranked
            if self.active is not None and g["changes"]!=self.active[3]:
                # Do not move between untested actuator states. Return directly
                # to native, next independent epoch may acquire a different group.
                self.close();return {"status":"native_restored_replan"}
            self.require_plan(envelope,identity)
            # Recheck reference freshness after potentially expensive ranking.
            verify(self.reference_public,ref_observation,"native_reference",self.now(),self.max_observation_age,ref_challenge)
            if not self.watchdog_alive():raise Refused("watchdog lost before authority")
            lifetime=min(ttl,plan["expires"]-self.now())
            if lifetime<=0:raise Refused("plan expired")
            if self.active is None:
                token,rev=self.transport.begin(snap,native|g["changes"],ttl=lifetime)
                self.active=(token,rev,native,dict(g["changes"]));self.plan_identity=identity
            else:token,rev,_,_=self.active
            challenge=digest({"nonce":secrets.token_hex(32),"role":"controlled","plan":identity,"revision":rev,"replay":replay,"reference":ref_challenge})
            self.transport.arm_feedback(token,rev,challenge)
            ctrl_observation=copy.deepcopy(observe(replay,native|g["changes"],challenge))
            start,b=verify(self.controlled_public,ctrl_observation,"controlled",self.now(),self.max_observation_age,challenge)
            if start!=initial:raise Refused("controlled observation started from another state")
            matched(self.t,a,b,native,native|g["changes"],r["dt"])
            validate_work(self.t,b,b.work_proof);match_work(a.work_proof,b.work_proof)
            residual=max(abs(v-w)/s for k in pr for v,w,s in zip(pr[k],b.nodes[k].state,r["scales"]))
            local=all(state_distance(b.nodes[k].state)<=state_distance(a.nodes[k].state) for k in initial)
            better=sum(state_distance(b.nodes[k].state) for k in initial)<sum(state_distance(a.nodes[k].state) for k in initial)
            if not (residual<=r["tol"] and local and better and safety(a,b,self.t)):
                self.close();return {"status":"native_restored_rejected","residual":residual}
            self.require_plan(envelope,identity)
            verify(self.reference_public,ref_observation,"native_reference",self.now(),self.max_observation_age,ref_challenge)
            verify(self.controlled_public,ctrl_observation,"controlled",self.now(),self.max_observation_age,challenge)
            if not self.watchdog_alive():raise Refused("watchdog lost before renewal")
            lifetime=min(ttl,plan["expires"]-self.now())
            if lifetime<=0:raise Refused("plan expired before renewal")
            self.transport.confirm(token,rev)
            rev=self.transport.renew(token,rev,ttl=lifetime,challenge=challenge,evidence=digest({"reference":ref_observation.signature,"controlled":ctrl_observation.signature,"plan":identity,"replay":replay}),work_epoch=history_epoch(scope,b.work_proof))
            self.active=(token,rev,native,dict(g["changes"]))
            self.previous=(b.end,{k:tuple(v.state) for k,v in b.nodes.items()},queues(b.work_proof,True))
            return {"status":"verified_continuous_epoch","changes":dict(g["changes"]),"residual":residual,"revision":rev}
        except BaseException:
            self.close()
            raise

    def run(self,envelope,epochs,reference,observe,*,ttl=5):
        """Run a caller's stream of epoch IDs, restore on exit/error."""
        try:
            for replay in epochs:
                result=self.step(envelope,replay,reference,observe,ttl=ttl)
                yield result
                if result["status"]!="verified_continuous_epoch":break
        finally:self.close()
