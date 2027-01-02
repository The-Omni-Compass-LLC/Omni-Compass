# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Whole graph mechanism integration fixture. Invented plant, no benchmark."""
import tempfile,unittest,contextlib
from pathlib import Path
from dataclasses import replace,asdict
from omni_v28.collective_organism import *
from omni_v28.group_transport import AtomicSettings

class WholePlant:
    """Three interconnected organisms, four tiers each, one joint response.
    Actual transactional settings service, synthetic deterministic plant law.
    """
    def __init__(self,db):
        self.p=Params();self.dt=.04
        self.nodes=tuple(Node(f"o{i}/l{j}",f"o{i}",f"l{j}",digest(["map",i,j]),f"cpu:{i}:{j}") for i in range(3) for j in range(4))
        self.edges=tuple(Edge(f"edge{i}",a.id,b.id) for i,(a,b) in enumerate(zip(self.nodes,self.nodes[1:])))
        self.knobs=tuple(Knob(Control(f"o{i}/control",1,2,1,"fixture setting","declared fixture capability"),f"o{i}/l1",f"owner-{i}") for i in range(3))
        self.meters=(Meter("energy",self.nodes[0].id,"fixture.energy","J","economics","decrease",True),
                     Meter("security",self.nodes[4].id,"fixture.security","count","security","equal",True),
                     Meter("temperature",self.nodes[8].id,"fixture.temp","C","preservation","decrease",False))
        self.ads=[Advertisement(n,tuple(Port(e.id,"out" if e.source==n.id else "in","fixture transfer","operation") for e in self.edges if n.id in (e.source,e.destination)),
                   tuple(k for k in self.knobs if k.node==n.id),tuple(m for m in self.meters if m.node==n.id)) for n in self.nodes]
        self.top=assemble_inventory(reversed(self.ads),[n.id for n in self.nodes],digest("fixed entitlement"))
        self.native={k.control.id:1 for k in self.knobs}|{"unknown":7}
        self.store=AtomicSettings(db,self.native);self.approved={digest(asdict(k)) for k in self.knobs}
        self.replays=[digest(["train",i]) for i in range(5)]
        self.key=b"x"*32;self.engine=digest("fixture original core identity")
        self.bad=None
    def observe(self,replay,settings):
        if self.store.snapshot()["values"]!=settings:raise Refused("actual settings not what observer expected")
        # Repeatable but distinct initial states across replay identities.
        offset=int(replay[:2],16)/10000
        initial={n.id:(.2,.2+offset,.1,.1,.1,0) for n in self.nodes}
        joint=all(settings[k.control.id]==2 for k in self.knobs)
        u=10 if joint else 0
        samples={}
        for i,n in enumerate(self.nodes):
            pred=predict(State(*initial[n.id]),self.p,0,self.dt,u).as_tuple()
            samples[n.id]=NodeSample(pred,n.state_map,100 if i==0 else 0,100 if i==len(self.nodes)-1 else 0,0,0,0,8 if joint else 10,n.cost_meter,9 if joint else 10)
        edges={e.id:(100,100) for e in self.edges}
        if joint and self.bad=="tail":
            k=self.nodes[4].id;samples[k]=replace(samples[k],tail_ms=100)
        if joint and self.bad=="state":
            k=self.nodes[4].id;samples[k]=replace(samples[k],state=(99,*samples[k].state[1:]))
        if joint and self.bad=="flow":edges[self.edges[3].id]=(100,99)
        if joint and self.bad=="missing":del samples[self.nodes[7].id]
        if joint and self.bad=="stop":self.store.stop()
        if joint and self.bad=="exception":raise RuntimeError("observer interrupted")
        meters={"energy":MeterReading("measured",80 if joint else 100,"fixture.energy","J"),
                "security":MeterReading("measured",1,"fixture.security","count"),
                "temperature":MeterReading("unmeasured",None,"fixture.temp","C")}
        if joint and self.bad=="energy":meters["energy"]=replace(meters["energy"],value=120)
        if joint and self.bad=="meter_missing":meters["energy"]=replace(meters["energy"],status="unmeasured",value=None)
        return initial,Frame(self.top.fingerprint(),self.top.entitlement,replay,digest(initial),digest(settings),0,self.dt,samples,edges,meters)
    def commission(self):
        return commission(self.top,self.store,self.approved,self.replays,self.observe,p=self.p,dt=self.dt,scales=[1]*6,tol=1e-7,spread=1e-5,budget=30,max_order=3)
    def setup_supervisor(self):
        report=self.commission()
        envelope=seal(report,self.key,engine=self.engine,issued=0,expires=100)
        return report,envelope,Supervisor(self.top,self.store,self.p,self.key,self.engine,clock=lambda:20)
    def close(self):self.store.close()

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.f=WholePlant(Path(self.tmp.name)/"settings.db")
    def tearDown(self):self.f.close();self.tmp.cleanup()
    def native(self):
        self.assertEqual(self.f.store.snapshot()["values"],self.f.native)
        self.assertFalse(self.f.store.snapshot()["leased"])
    def test_collective_three_only_and_receding_epochs(self):
        f=self.f;r,e,s=f.setup_supervisor()
        self.assertEqual(len(r["mappings"]),7)
        self.assertEqual(len(r["rejected"]),0)
        self.assertTrue(all(abs(v)<1e-8 for g in r["mappings"] if len(g["changes"])<3 for v in g["action"].values()))
        self.assertTrue(all(abs(v-10)<1e-7 for g in r["mappings"] if len(g["changes"])==3 for v in g["action"].values()))
        out=s.supervise(e,[digest(["runtime",i]) for i in range(4)],f.observe)
        self.assertEqual([x["status"] for x in out],["qualified_epoch"]*4)
        self.assertTrue(all(len(x["changes"])==3 and len(x["commands"])==12 for x in out))
        self.native()
    def test_guarded_energy_regression_rejects_whole_group(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="energy"
        self.assertEqual(s.epoch(e,digest("runtime"),f.observe)["status"],"native_restored_rejected");self.native()
    def test_required_meter_missing_rejects_whole_group(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="meter_missing"
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),f.observe)
        self.native()
    def test_missing_node_rejected(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="missing"
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),f.observe)
        self.native()
    def test_cross_tier_harm_rejects_all(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="tail"
        self.assertEqual(s.epoch(e,digest("runtime"),f.observe)["status"],"native_restored_rejected");self.native()
    def test_state_residual_rejects_all(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="state"
        self.assertEqual(s.epoch(e,digest("runtime"),f.observe)["status"],"native_restored_rejected");self.native()
    def test_flow_mismatch_rejects_all(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="flow"
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),f.observe)
        self.native()
    def test_stop_during_observation(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="stop"
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),f.observe)
        self.native();self.assertTrue(f.store.snapshot()["stopped"])
    def test_exception_restores(self):
        f=self.f;r,e,s=f.setup_supervisor();f.bad="exception"
        with self.assertRaises(RuntimeError):s.epoch(e,digest("runtime"),f.observe)
        self.native()
    def test_wrong_replay_rejected(self):
        f=self.f;r,e,s=f.setup_supervisor()
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),lambda rep,settings:f.observe(digest("wrong"),settings))
        self.native()
    def test_replay_reuse_refused(self):
        f=self.f;r,e,s=f.setup_supervisor();rep=digest("runtime")
        s.epoch(e,rep,f.observe)
        with self.assertRaises(Refused):s.epoch(e,rep,f.observe)
        self.native()
    def test_replay_persists_across_supervisor_restart(self):
        f=self.f;r,e,s=f.setup_supervisor();rep=digest("runtime")
        s.epoch(e,rep,f.observe)
        s2=Supervisor(f.top,f.store,f.p,f.key,f.engine,clock=lambda:20)
        with self.assertRaises(Refused):s2.epoch(e,rep,f.observe)
        self.native()
    def test_commissioning_replay_not_runtime(self):
        f=self.f;r,e,s=f.setup_supervisor()
        with self.assertRaises(Refused):s.epoch(e,f.replays[0],f.observe)
        self.native()
    def test_signed_tampering(self):
        f=self.f;r,e,s=f.setup_supervisor();e["plan"]["report"]["native"]["unknown"]=11
        with self.assertRaises(Refused):s.epoch(e,digest("runtime"),f.observe)
        self.native()
    def test_inventory_order_independence_and_missing_components(self):
        f=self.f
        self.assertEqual(assemble_inventory(f.ads,[n.id for n in f.nodes],f.top.entitlement).fingerprint(),f.top.fingerprint())
        with self.assertRaises(Refused):assemble_inventory(f.ads[:-1],[n.id for n in f.nodes],f.top.entitlement)
    def test_typed_port_mismatch_refused(self):
        f=self.f;ads=list(f.ads);a=ads[0];ports=list(a.ports);ports[0]=replace(ports[0],work_unit="bytes")
        ads[0]=replace(a,ports=tuple(ports))
        with self.assertRaises(Refused):assemble_inventory(ads,[n.id for n in f.nodes],f.top.entitlement)
    def test_meter_alias_rejected(self):
        f=self.f;ns=list(f.nodes);ns[1]=replace(ns[1],cost_meter=ns[0].cost_meter)
        with self.assertRaises(Refused):replace(f.top,nodes=tuple(ns)).validate()
    def test_control_alias_not_jointly_written(self):
        f=self.f;ks=list(f.knobs);ks[1]=replace(ks[1],resource=ks[0].resource);t=replace(f.top,knobs=tuple(ks))
        r=candidates(t,f.native,{digest(asdict(k)) for k in ks},budget=30,max_order=3)
        self.assertTrue(all(not set(k.control.id for k in ks[:2])<=set(g) for g in r["groups"]))
        self.assertGreater(r["alias_rejections"],0)
    def test_wrong_state_map_refused(self):
        f=self.f;i,a=f.observe(digest("test"),f.native);n=f.nodes[0].id;a.nodes[n]=replace(a.nodes[n],state_map=digest("wrong"))
        with self.assertRaises(Refused):validate_frame(f.top,a,f.native,f.dt)
    def test_conservation_rejects_disappearing_work(self):
        f=self.f;i,a=f.observe(digest("test"),f.native);n=f.nodes[-1].id;a.nodes[n]=replace(a.nodes[n],succeeded=99)
        with self.assertRaises(Refused):validate_frame(f.top,a,f.native,f.dt)
    def test_whole_component_group_beyond_order_limit(self):
        ns=tuple(Node(str(i),"whole","tier",digest(i),str(i)) for i in range(100))
        es=tuple(Edge(str(i),str(i),str(i+1)) for i in range(99))
        ks=tuple(Knob(Control(str(i),1,2,1,"unit","owned"),str(i),str(i)) for i in range(100))
        t=Topology(ns,es,ks,digest("capacity"))
        r=candidates(t,{str(i):1 for i in range(100)},{digest(asdict(k)) for k in ks},budget=5,max_order=2)
        self.assertTrue(any(len(g)==100 for g in r["groups"]))
        self.assertTrue(r["budget_truncated"]);self.assertTrue(r["order_limited"])
    def test_unapproved_untouched(self):
        f=self.f;r=candidates(f.top,f.native,set(),budget=30,max_order=3)
        self.assertFalse(r["groups"])
        self.assertIn({"id":"unknown","status":"observed_no_schema"},r["inventory"])
if __name__=="__main__":unittest.main()
