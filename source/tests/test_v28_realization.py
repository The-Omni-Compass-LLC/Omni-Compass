# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC.
# Evaluation and Simulation use only. See LICENSE, NOTICE and DISCLOSURES.md.
import unittest, math
from omnicompass.core import State, Params, rk4_step
from omni_v28.realization import StrictBrain, StateObservation, realization_step

M=[{"id":"a","part":"body","silo":"s","max_more":1,"max_less":1}]
def tick(**kw):
    return dict(t=5.,work=90.,valid_work=90.,offered_work=100.,p95=20.,fail=0.,nodes=1,power_w=20.,pending=0,pods=1,
                parts={},resource_costs={"cpu_seconds":10.,"memory_byte_seconds":50.}, **{}) | kw
def batches(resource, work=90., offered=100., speed=20., fail=.001):
    return [{"~resource_total":resource,"~work":work,"~offered":offered,"speed":speed,"failed":fail} for i in range(6)]

class Tests(unittest.TestCase):
    def brain(self): return StrictBrain(M,resource="cpu_seconds",resource_limits={"cpu_seconds":20.,"memory_byte_seconds":100.})
    def test_missing_meter_returns_native(self):
        b=self.brain(); b.depth[0]=1
        d=b.tick(tick(resource_costs={}))
        self.assertEqual(d["writes"],[["a",0]])
        self.assertTrue(b.evidence_latched)
        self.assertEqual(b.tick(tick())["events"][0]["reason"],"latched")
    def test_missing_part(self):
        b=StrictBrain([dict(M[0],part="unknown")],resource="cpu_seconds",resource_limits={"cpu_seconds":20.,"memory_byte_seconds":100.})
        self.assertEqual(b.tick(tick())["events"][0]["reason"],"missing_or_invalid_part:unknown")
    def test_capacity_expansion_exceeds_explicit_envelope(self):
        b=self.brain()
        self.assertEqual(b.tick(tick(resource_costs={"cpu_seconds":8.,"memory_byte_seconds":101.}))["events"][0]["reason"],"missing_or_exceeded_resource:memory_byte_seconds")
    def test_naive_served_work_is_not_valid_work(self):
        b=self.brain();d=tick();del d["valid_work"]
        self.assertEqual(b.tick(d)["events"][0]["reason"],"invalid_valid_work")
    def test_nan_and_zero_are_not_measurements(self):
        for v in (math.nan,0.,-1.,True):
            self.assertEqual(self.brain().tick(tick(resource_costs={"cpu_seconds":v}))["events"][0]["kind"],"evidence_hold")
    def test_gain_and_resource_expansion(self):
        b=self.brain()
        a=batches(10); g=batches(8); h=batches(14,100)
        self.assertTrue(b.judge([(a,g),(a,g)])[0])
        self.assertFalse(b.judge([(a,h),(a,h)])[0])
    def test_cannot_hide_failure_latency_or_work_loss(self):
        for g in (batches(7,fail=.01),batches(7,speed=30),batches(7,work=80)):
            a=batches(10); self.assertFalse(self.brain().judge([(a,g),(a,g)])[0])
    def test_load_uses_offered_not_achieved(self):
        b=self.brain(); a=batches(10); g=batches(8,work=100)
        self.assertTrue(b.balanced({"A1":a,"B":g,"A2":a}))
        self.assertFalse(b.balanced({"A1":a,"B":batches(8,offered=120),"A2":a}))
    def test_required_measurement_cannot_disappear(self):
        a=batches(10); g=batches(8); del g[0]["~resource_total"]
        self.assertFalse(self.brain().judge([(a,g),(a,g)])[0])
    def test_ratio_of_batch_totals(self):
        a=batches(10); g=batches(10,work=100)
        self.assertTrue(self.brain().judge([(a,g),(a,g)])[0])
    def test_full_aba_decision_path(self):
        b=StrictBrain(M,{"settle_s":0.,"batch_ticks":1,"batches":4,"tick_s":5.},resource="cpu_seconds",resource_limits={"cpu_seconds":20.,"memory_byte_seconds":100.})
        depth=0;events=[]
        for i in range(1,15):
            r=b.tick(tick(t=i*5.,p95=300.,resource_costs={"cpu_seconds":8. if depth else 10.,"memory_byte_seconds":50.}))
            for _,d in r["writes"]:depth=d
            events.extend(e["kind"] for e in r["events"])
        self.assertIn("keep",events)
        self.assertEqual(depth,1)
    def test_realization_residual_not_claim(self):
        x=State(.12,.82,0.,.1,.1,0.)
        p=Params(); y=rk4_step(x,p,0.,.01,1.)
        a=StateObservation(0.,x,"fixture",(0.,)*6)
        b=StateObservation(.01,y,"fixture",(0.,)*6)
        r=realization_step(a,b,p,1.,scales=(1.,)*6)
        self.assertEqual(r["status"],"consistency_diagnostic_only")
        self.assertLess(max(abs(i) for i in r["normalized_residual"]),1e-7)
        bad=StateObservation(.01,State(10.,.82,0.,.1,.1,0.),"fixture",(0.,)*6)
        self.assertGreater(abs(realization_step(a,bad,p,1.,scales=(1.,)*6)["normalized_residual"][0]),1.)
    def test_realization_rejects_unknown_source_and_repeat_time(self):
        x=State(.12,.82,0.,.1,.1,0.); p=Params()
        a=StateObservation(0.,x,"fixture",(0.,)*6)
        for b in (StateObservation(.01,x,"other",(0.,)*6),a):
            with self.assertRaises(ValueError): realization_step(a,b,p,1.,scales=(1.,)*6)

if __name__=="__main__": unittest.main()
