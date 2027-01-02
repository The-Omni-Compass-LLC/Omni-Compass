# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest
from dataclasses import asdict
from commission import *
class Plant:
    def __init__(self): self.r=0; self.s={"x":1,"y":1,"unknown":7}; self.writes=0
    def snapshot(self):return self.r,dict(self.s)
    def cas(self,r,expected,desired):
        if (r,expected)!=self.snapshot():return None
        self.r+=1;self.s=dict(desired);self.writes+=1;return self.r
    def frame(self):
        x,y=self.s["x"]-1,self.s["y"]-1
        return Frame("a"*64,"b"*64,100,100,0,{"work_cost":100-8*x*y,"latency":10+x+y},"c"*64)
def setup(p,**kw):
    cs=[Control(i,i,"count",1,2,1,"schema", "rig") for i in ("x","y")]
    return commission(p,kw.pop("measure",p.frame),cs,{digest(asdict(c)) for c in cs},isolated=True,bounds={"work_cost":(0,120),"latency":(0,20)},noise_floor={"work_cost":.1,"latency":.1},**kw)
class Tests(unittest.TestCase):
    def test_joint_effect_without_single_effect(self):
        p=Plant();r=setup(p)
        self.assertTrue(r["native_restored"]);self.assertEqual(p.s,{"x":1,"y":1,"unknown":7})
        self.assertTrue(all(not a["effects"]["work_cost"]["repeatable_screen"] for a in r["single_probes"]))
        self.assertEqual(r["pair_probes"][0]["interaction"]["work_cost"]["median"],-8)
        self.assertTrue(r["pair_probes"][0]["interaction"]["work_cost"]["repeatable_screen"])
        self.assertEqual(r["inventory"][0]["status"],"observed_no_authoritative_schema")
    def test_missing_measurement_restores(self):
        p=Plant()
        def bad():
            f=p.frame()
            return Frame(f.replay,f.entitlement,f.offered,f.correct,f.errors,{} if p.s["x"]==2 else f.outputs,f.context)
        with self.assertRaises(Halt):setup(p,measure=bad)
        self.assertEqual(p.s["x"],1)
    def test_foreign_writer_not_overwritten(self):
        p=Plant()
        def foreign():
            if p.s["x"]==2:p.s["x"]=9;p.r+=1
            return p.frame()
        with self.assertRaises(Halt):setup(p,measure=foreign)
        self.assertEqual(p.s["x"],9)
    def test_entitlement_change_rejects(self):
        p=Plant()
        def changed():
            f=p.frame();return Frame(f.replay,"d"*64 if p.s["x"]==2 else f.entitlement,100,100,0,f.outputs,f.context)
        with self.assertRaises(Halt):setup(p,measure=changed)
        self.assertEqual(p.s["x"],1)
    def test_budget(self):
        p=Plant();r=setup(p,max_pairs=0);self.assertEqual(r["untested_pairs"],1)
    def test_no_approval(self):
        p=Plant();c=Control("x","x","count",1,2,1,"schema","rig")
        i=inventory(p.s,[c],set());self.assertEqual(next(r for r in i if r["id"]=="x")["status"],"observed_not_authorized")
    def test_declared_unobserved_not_active(self):
        c=Control("z","z","count",1,2,1,"schema","rig")
        self.assertEqual(inventory({},[c],{digest(asdict(c))})[0]["status"],"declared_not_observed")
    def test_duplicate_target(self):
        cs=[Control(i,"same","count",1,2,1,"schema","rig") for i in ("x","y")]
        self.assertTrue(all(r["status"]=="alias_conflict" for r in inventory({"x":1,"y":1},cs,{digest(asdict(c)) for c in cs})))
if __name__=="__main__":unittest.main()
