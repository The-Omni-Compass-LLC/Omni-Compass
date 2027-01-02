# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest
from omni_v28.feedback_wiring import Capability, Frame, qualify, RestorationFailure

class Rig:
    def __init__(self): self.value=2.;self.writes=[]
    def capabilities(self):
        return [Capability("opaque-parameter","count",1,3,1,True,"fixture-schema","rig"),
                Capability("unknown","",0,1,1,False,"","rig")]
    def read(self,k):return self.value
    def compare_and_set(self,k,expected,value):
        if self.value!=expected:return False
        self.value=value;self.writes.append(value);return True
    def measure(self):return Frame("a"*64,100,100,0,{"cpu":self.value},{"lat":10/self.value})
def run(r,measure=None):return qualify(r,measure or r.measure,isolated=True,allowed_owners={"rig"},drift_bound=.01)
class Tests(unittest.TestCase):
    def test_two_directions_and_restore(self):
        r=Rig();a,b=run(r)
        self.assertEqual(r.writes,[1,2,3,2])
        self.assertEqual(a["probes"][0]["effects"]["resources:cpu"]["slope"],1.)
        self.assertEqual(b["status"],"native_unqualified")
        self.assertEqual(r.value,2)
    def test_foreign_writer_not_overwritten(self):
        r=Rig()
        def measure():
            if r.value==1:r.value=3
            return r.measure()
        with self.assertRaises(RestorationFailure):run(r,measure)
        self.assertEqual(r.value,3)
    def test_foreign_replay_unqualified(self):
        r=Rig()
        def measure():return Frame(("a" if r.value==2 else "b")*64,100,100,0,{"cpu":r.value},{"lat":1})
        self.assertTrue(all(p["status"]=="unqualified" for p in run(r,measure)[0]["probes"]))
    def test_measure_error_restores(self):
        r=Rig()
        def measure():
            if r.value!=2:raise RuntimeError("fault")
            return r.measure()
        with self.assertRaises(RuntimeError):run(r,measure)
        self.assertEqual(r.value,2)
if __name__=="__main__":unittest.main()
