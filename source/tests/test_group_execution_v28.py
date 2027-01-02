# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
import unittest,tempfile,hashlib,hmac
from dataclasses import asdict,replace
from pathlib import Path
from omni_v28.group_transport import AtomicSettings,Refused
from omni_v28.group_realization import *
from omnicompass.core import Params,State
class Fixture:
    """Explicit synthetic plant: original ODE with pair-only authority response.
    Transactional settings service is real; synthetic observations are not evidence
    about an existing external technology.
    """
    context="c"*64;entitlement="e"*64;engine="a"*64;key=b"x"*40;dt=.04
    def __init__(self,store):
        self.s=store;self.p=Params();self.initial=State(.2,.2,.1,.1,.1,0)
        self.controls=[Control(k,1,2,1,"count","fixture schema") for k in ("a","b")]
    def reading(self,rep,after=False,bad=False):
        vals=self.s.snapshot()["values"];joint=vals["a"]==2 and vals["b"]==2
        state=predict(self.initial,self.p,0,self.dt,10 if joint else 0) if after else self.initial
        return Reading(state.as_tuple(),self.dt if after else 0,self.context,rep,self.entitlement,100,100,0,8 if joint and after else 10,10 if not bad else 20)
    def commission(self):
        return commission_groups(self.s,self.controls,{digest(asdict(c)) for c in self.controls},[digest(i) for i in range(5)],lambda r:(self.reading(r),self.reading(r,True)),p=self.p,dt=self.dt,scales=[1]*6,tol=1e-7,action_spread=1e-5,context=self.context,entitlement=self.entitlement,pair_budget=5)
    def envelope(self,report):
        plan={"context":self.context,"entitlement":self.entitlement,"engine":self.engine,"evidence_sha256":digest(report),"issued":1,"expires":100,
            "native":report["native"],"controls":[asdict(c) for c in self.controls],"groups":[r["mapping"] for r in report["results"] if r["status"]=="mapping_observed"],"dt":self.dt,"scales":[1]*6,"tol":1e-7}
        return {"plan":plan,"mac":hmac.new(self.key,("omni-group:v1:"+canonical(plan)).encode(),hashlib.sha256).hexdigest()}
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"settings.db";self.clock=[10]
        self.s=AtomicSettings(self.path,{"a":1,"b":1,"unknown":7},clock=lambda:self.clock[0]);self.f=Fixture(self.s)
    def tearDown(self):self.s.close();self.tmp.cleanup()
    def test_end_to_end_math_selects_pair(self):
        report=self.f.commission()
        self.assertEqual(self.s.snapshot()["values"],{"a":1,"b":1,"unknown":7})
        groups=[r["mapping"] for r in report["results"]]
        self.assertEqual(len(groups),3)
        self.assertTrue(all(abs(g["action"])<1e-8 for g in groups if len(g["changes"])==1))
        self.assertAlmostEqual(next(g["action"] for g in groups if len(g["changes"])==2),10,places=7)
        before=self.f.reading("b"*64);native=self.f.reading("b"*64,True)
        result=Controller(self.s,self.f.key,self.f.engine,self.f.p,clock=lambda:20).decide(self.f.envelope(report),before,native,lambda:self.f.reading("b"*64,True))
        self.assertEqual(result["status"],"verified_lease");self.assertEqual(result["changes"],{"a":2,"b":2})
        self.assertEqual(self.s.snapshot()["values"],{"a":2,"b":2,"unknown":7})
        self.s.restore(result["token"]);self.assertEqual(self.s.snapshot()["values"],{"a":1,"b":1,"unknown":7})
    def test_harm_restores(self):
        report=self.f.commission();rep="b"*64
        r=Controller(self.s,self.f.key,self.f.engine,self.f.p,clock=lambda:20).decide(self.f.envelope(report),self.f.reading(rep),self.f.reading(rep,True),lambda:self.f.reading(rep,True,bad=True))
        self.assertEqual(r["status"],"native_restored");self.assertEqual(self.s.snapshot()["values"]["a"],1)
    def test_lease_expires_after_reopen(self):
        token,_=self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=2)
        self.s.close();self.clock[0]=13
        self.s=AtomicSettings(self.path,clock=lambda:self.clock[0])
        self.assertEqual(self.s.snapshot()["values"],{"a":1,"b":1,"unknown":7})
        self.assertFalse(self.s.snapshot()["leased"])
    def test_expired_confirm_commits_recovery(self):
        token,rev=self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=2)
        self.clock[0]=13
        with self.assertRaises(Refused):self.s.confirm(token,rev)
        self.assertEqual(self.s.row()[1],{"a":1,"b":1,"unknown":7})
    def test_boot_change_recovers_even_before_monotonic_expiry(self):
        self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=50)
        self.s.close()
        self.s=AtomicSettings(self.path,clock=lambda:self.clock[0],boot_id="new-boot")
        self.assertEqual(self.s.snapshot()["values"],{"a":1,"b":1,"unknown":7})
    def test_stop_blocks_external_reference_writer(self):
        self.s.stop()
        with self.assertRaises(Refused):self.s.external_write({"a":9,"b":1,"unknown":7})
    def test_atomic_foreign_write_refused(self):
        token,_=self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=2)
        with self.assertRaises(Refused):self.s.external_write({"a":9,"b":2,"unknown":7})
        self.s.restore(token)
    def test_stop_atomic(self):
        snap=self.s.snapshot();self.s.stop()
        with self.assertRaises(Refused):self.s.begin(snap,{"a":2,"b":2,"unknown":7},ttl=2)
        self.assertEqual(self.s.snapshot()["values"]["a"],1)
    def test_stop_restores_all(self):
        self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=2);self.s.stop()
        self.assertEqual(self.s.snapshot()["values"],{"a":1,"b":1,"unknown":7})
    def test_stale_revision(self):
        snap=self.s.snapshot();self.s.external_write({"a":1,"b":1,"unknown":7})
        with self.assertRaises(Refused):self.s.begin(snap,{"a":2,"b":2,"unknown":7},ttl=2)
    def test_unknown_control_and_budget(self):
        r=discover(self.s.snapshot()["values"],self.f.controls,{digest(asdict(c)) for c in self.f.controls},pair_budget=0)
        self.assertEqual(r["untested_pair_directions"],1);self.assertEqual(len(r["groups"]),2)
        self.assertIn({"id":"unknown","status":"observed_no_schema"},r["inventory"])
    def test_wrong_entitlement_rejects(self):
        report=self.f.commission();rep="b"*64;before=self.f.reading(rep);native=self.f.reading(rep,True)
        with self.assertRaises(Refused):Controller(self.s,self.f.key,self.f.engine,self.f.p,clock=lambda:20).decide(self.f.envelope(report),before,native,lambda:replace(self.f.reading(rep,True),entitlement="f"*64))
        self.assertEqual(self.s.snapshot()["values"]["a"],1)
    def test_corrupt_plan_refuses(self):
        report=self.f.commission();e=self.f.envelope(report);e["plan"]["native"]["a"]=9;rep="b"*64
        with self.assertRaises(Refused):Controller(self.s,self.f.key,self.f.engine,self.f.p,clock=lambda:20).decide(e,self.f.reading(rep),self.f.reading(rep,True),lambda:self.f.reading(rep,True))
    def test_independent_watchdog_process(self):
        import subprocess,sys,time,os
        path=Path(self.tmp.name)/"watchdog.db"
        x=AtomicSettings(path,{"a":1,"b":1})
        try:
            x.begin(x.snapshot(),{"a":2,"b":2},ttl=.05)
            time.sleep(.08)
            r=subprocess.run([sys.executable,"-m","omni_v28.group_transport",str(path),"--once"],capture_output=True,text=True,timeout=5)
            self.assertEqual(r.returncode,0,r.stderr)
            # Inspect directly; snapshot would itself perform recovery.
            self.assertEqual(x.row()[1],{"a":1,"b":1})
            self.assertIn("recovered",[e[0] for e in x.events()])
        finally:x.close()
    def test_second_process_connection_cannot_override(self):
        other=AtomicSettings(self.path,clock=lambda:self.clock[0])
        try:
            token,_=self.s.begin(self.s.snapshot(),{"a":2,"b":2,"unknown":7},ttl=2)
            with self.assertRaises(Refused):other.external_write({"a":9,"b":7,"unknown":7})
            self.s.restore(token)
        finally:other.close()
    def test_unmapped_state_rejected(self):
        a=self.f.reading("b"*64);b=self.f.reading("b"*64,True)
        invalid=replace(b,state=tuple([b.state[0]+.2,*b.state[1:]]))
        with self.assertRaises(Refused):infer_action(a,invalid,self.f.p,self.f.dt,[1]*6,1e-7)
if __name__=="__main__":unittest.main()
