# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import tempfile,unittest,math,copy
from pathlib import Path
from dataclasses import replace,asdict
from omni_v28.collective_organism import *
from omni_v28.group_transport import AtomicSettings
from omni_v28.online_supervisor import OnlineSupervisor,online_authority
from test_collective_organism import WholePlant
from omni_v28.observation_auth import attest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from omni_v28.reference_watchdog import ReferenceWatchdog
from omni_v28.work_identity import WorkProof,WorkIdentity

class Hardening(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.f=WholePlant(Path(self.tmp.name)/"settings.db")
        self.f.ref_key=Ed25519PrivateKey.generate();self.f.control_key=Ed25519PrivateKey.generate()
    def online_plan(self,f):
        r,e,s=f.setup_supervisor()
        r["online_authority"]=online_authority(f.ref_key.public_key(),f.control_key.public_key(),5)
        return r,seal(r,f.key,engine=f.engine,issued=0,expires=100),s
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def test_no_phantom_confirmation(self):
        s=self.f.store
        with self.assertRaises(Refused):s.confirm(None,s.snapshot()["rev"])
    def test_expired_claim_recovers_transactionally(self):
        db=Path(self.tmp.name)/"expiry.db";clock=[0.]
        s=AtomicSettings(db,{"x":1},clock=lambda:clock[0])
        try:
            token,rev=s.begin(s.snapshot(),{"x":2},ttl=1)
            clock[0]=2
            s.claim_replay(digest("scope"),digest("replay"))
            self.assertEqual(s.snapshot()["values"],{"x":1})
            with self.assertRaises(Refused):s.renew(token,rev,ttl=1)
        finally:s.close()
    def test_renewal_preserves_native_and_fences_old_revision(self):
        s=self.f.store;n=self.f.native
        token,rev=s.begin(s.snapshot(),n|{"o0/control":2},ttl=5)
        challenge=digest("challenge");s.arm_feedback(token,rev,challenge)
        rev2=s.renew(token,rev,ttl=5,challenge=challenge,evidence=digest("evidence"))
        self.assertGreater(rev2,rev)
        with self.assertRaises(Refused):s.renew(token,rev,ttl=5)
        s.restore(token);self.assertEqual(s.snapshot()["values"],n)
    def test_shared_resource_ceiling(self):
        f=self.f;b=ResourceBudget("shared-capacity",tuple((k.control.id,1) for k in f.knobs),0,4)
        t=replace(f.top,budgets=(b,))
        r=candidates(t,f.native,f.approved,budget=30,max_order=3)
        self.assertEqual(len(r["groups"]),3)
        self.assertGreater(r["resource_budget_rejections"],0)
        self.assertTrue(all(len(g)==1 for g in r["groups"]))
    def test_protocol_binds_fingerprint(self):
        f=self.f;ads=[replace(a,ports=tuple(replace(p,protocol="new") for p in a.ports)) for a in f.ads]
        t=assemble_inventory(ads,[n.id for n in f.nodes],f.top.entitlement)
        self.assertNotEqual(t.fingerprint(),f.top.fingerprint())
    def test_mixed_cost_units_refuse(self):
        f=self.f;n=list(f.top.nodes);n[0]=replace(n[0],cost_unit="J")
        with self.assertRaises(Refused):replace(f.top,nodes=tuple(n)).validate()
    def test_meter_alias_even_if_different_unit(self):
        f=self.f;m=list(f.top.meters);m[1]=replace(m[1],source=m[0].source)
        with self.assertRaises(Refused):replace(f.top,meters=tuple(m)).validate()
    def test_commission_rejects_harmful_group(self):
        f=self.f;f.bad="tail";r=f.commission()
        self.assertEqual(len(r["mappings"]),6)
        self.assertTrue(any(x["reason"]=="commissioning safety regression" for x in r["rejected"]))
        self.assertEqual(f.store.snapshot()["values"],f.native)
    def test_continuous_lease_and_lost_watchdog_restore(self):
        f=self.f;r,e,_=self.online_plan(f);healthy=[True]
        o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:healthy[0],reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        try:
            first=o.step(e,digest("live1"),plant.reference,plant.observe)
            self.assertEqual(first["status"],"verified_continuous_epoch")
            self.assertTrue(f.store.snapshot()["leased"])
            plant.advance()
            second=o.step(e,digest("live2"),plant.reference,plant.observe)
            self.assertEqual(second["status"],"verified_continuous_epoch")
            self.assertGreater(second["revision"],first["revision"])
            self.assertEqual(sum(x[0]=="group_applied" for x in f.store.events()),36)
            healthy[0]=False
            with self.assertRaises(Refused):o.step(e,digest("live3"),plant.reference,plant.observe)
            self.assertEqual(f.store.snapshot()["values"],f.native)
        finally:o.close()
    def test_noncontiguous_state_restores(self):
        f=self.f;r,e,_=self.online_plan(f)
        o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        try:
            self.assertEqual(o.step(e,digest("live1"),plant.reference,plant.observe)["status"],"verified_continuous_epoch")
            with self.assertRaises(Refused):o.step(e,digest("live2"),plant.reference,plant.observe)
            self.assertFalse(f.store.snapshot()["leased"])
        finally:o.close()
    def test_replay_plan_cannot_authorize_continuous(self):
        f=self.f;r,e,_=f.setup_supervisor();o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        with self.assertRaises(Refused):o.step(e,digest("live1"),plant.reference,plant.observe)
        self.assertFalse(f.store.snapshot()["leased"])
    def test_forged_reference_refused_before_lease(self):
        f=self.f;r,e,_=self.online_plan(f);o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        def forged(replay,settings,challenge):
            return attest(f.control_key,"native_reference",20,*plant.frame(replay,settings,False),challenge=challenge)
        with self.assertRaises(Refused):o.step(e,digest("live1"),forged,plant.observe)
        self.assertFalse(f.store.snapshot()["leased"])
    def test_tampered_controlled_frame_restores(self):
        f=self.f;r,e,_=self.online_plan(f);o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        def tampered(replay,settings,challenge):
            x=plant.observe(replay,settings,challenge)
            x.frame.meters["energy"]=replace(x.frame.meters["energy"],value=1)
            return x
        with self.assertRaises(Refused):o.step(e,digest("live1"),plant.reference,tampered)
        self.assertFalse(f.store.snapshot()["leased"])
    def test_stale_observation_refused(self):
        f=self.f;r,e,_=self.online_plan(f);o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        with self.assertRaises(Refused):o.step(e,digest("live1"),lambda replay,settings,challenge:attest(f.ref_key,"native_reference",10,*plant.frame(replay,settings,False),challenge=challenge),plant.observe)
        self.assertFalse(f.store.snapshot()["leased"])
    def test_actual_watchdog_integrated_with_continuous_supervisor(self):
        f=self.f;r,e,_=self.online_plan(f);plant=ContinuousFixture(f)
        w=ReferenceWatchdog(Path(self.tmp.name)/"settings.db")
        o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=w.alive,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        try:
            self.assertEqual(o.step(e,digest("epoch1"),plant.reference,plant.observe)["status"],"verified_continuous_epoch")
            plant.advance()
            self.assertEqual(o.step(e,digest("epoch2"),plant.reference,plant.observe)["status"],"verified_continuous_epoch")
            self.assertTrue(f.store.snapshot()["leased"])
        finally:w.close();o.close()
        self.assertEqual(f.store.row()[1],f.native)
        self.assertTrue(f.store.row()[2]);self.assertIsNone(f.store.row()[3])
    def test_continuous_bad_meter_restores(self):
        f=self.f;r,e,_=self.online_plan(f);o=OnlineSupervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20,watchdog_alive=lambda:True,reference_public=f.ref_key.public_key(),controlled_public=f.control_key.public_key())
        plant=ContinuousFixture(f)
        try:
            self.assertEqual(o.step(e,digest("live1"),plant.reference,plant.observe)["status"],"verified_continuous_epoch")
            plant.advance();plant.bad=True
            a=o.step(e,digest("live2"),plant.reference,plant.observe)
            self.assertEqual(a["status"],"native_restored_rejected")
            self.assertEqual(f.store.snapshot()["values"],f.native)
        finally:o.close()

class ContinuousFixture:
    """Synthetic continuous trajectory; no external comparator or gain claim."""
    def __init__(self,f):
        self.f=f;self.initial={n.id:(.2,.05,.1,.1,.1,0.) for n in f.nodes};self.t=0.;self.end=None;self.bad=False
    def frame(self,replay,settings,controlled):
        f=self.f;u=10 if controlled else 0;ss={}
        for i,n in enumerate(f.nodes):
            x=predict(State(*self.initial[n.id]),f.p,self.t,f.dt,u).as_tuple()
            ss[n.id]=NodeSample(x,n.state_map,100 if i==0 else 0,100 if i==len(f.nodes)-1 else 0,0,0,0,8 if controlled else 10,n.cost_meter,9 if controlled else 10)
        meters={"energy":MeterReading("measured",120 if controlled and self.bad else 80 if controlled else 100,"fixture.energy","J"),"security":MeterReading("measured",1,"fixture.security","count"),"temperature":MeterReading("unmeasured",None,"fixture.temp","C")}
        items=tuple(replay+":"+str(i) for i in range(100))
        proof=WorkProof({n.id:WorkIdentity(items if i==0 else (),items if i==len(f.nodes)-1 else (),(),(),()) for i,n in enumerate(f.nodes)},
                        {e.id:(items,items) for e in f.edges})
        fr=Frame(f.top.fingerprint(),f.top.entitlement,replay,digest(self.initial),digest(settings),self.t,self.t+f.dt,ss,{e.id:(100,100) for e in f.edges},meters,proof)
        if controlled:self.end={k:v.state for k,v in ss.items()}
        return copy.deepcopy(self.initial),fr
    def reference(self,replay,settings,challenge):return attest(self.f.ref_key,"native_reference",20,*self.frame(replay,settings,False),challenge=challenge)
    def observe(self,replay,settings,challenge):
        if self.f.store.snapshot()["values"]!=settings:raise Refused("not actual reference setting")
        return attest(self.f.control_key,"controlled",20,*self.frame(replay,settings,True),challenge=challenge)
    def advance(self):self.initial=self.end;self.t+=self.f.dt
if __name__=="__main__":unittest.main()
