# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest,math,os,json,pathlib
from omni_v28.organism_meters import measured,unavailable,percentile,proc_sample,window_metrics
from omni_v28.response_graph import response_graph
from tools.live_organism_v28 import policy
from tools.sqlite_organism_v28 import queryset
class TestMeters(unittest.TestCase):
    def sample(self,**kw):
        a={"start_ticks":1,"cpu_seconds":1,"VmHWM":10}
        b={"start_ticks":1,"cpu_seconds":2,"VmHWM":12}
        args=dict(offered=4,correct=4,failed=0,latencies=[1,2,3,4],deadline=3,elapsed=1,before=a,after=b,client_cpu=.1,late_batches=0,max_late=0)
        args.update(kw);return window_metrics(**args)
    def test_percentiles(self):
        self.assertEqual(percentile([1,2,3,4],50),2)
        self.assertEqual(percentile([1,2,3,4],99.99),4)
    def test_missing(self):
        self.assertIsNone(self.sample()["economics"]["energy"]["value"])
        self.assertIsNone(self.sample()["preservation"]["disk_write_bytes"]["value"])
    def test_invalid(self):
        with self.assertRaises(ValueError):measured(math.nan,"s","test")
        with self.assertRaises(ValueError):percentile([-1],95)
    def test_work_conservation(self):
        with self.assertRaises(ValueError):self.sample(correct=3)
    def test_identity(self):
        with self.assertRaises(ValueError):self.sample(after={"start_ticks":2})
    def test_zero_cpu_not_zero_efficiency(self):
        m=self.sample(after={"start_ticks":1,"cpu_seconds":1})
        self.assertIsNone(m["economics"]["correct_per_server_cpu"]["value"])
    def test_meters_separate(self):
        m=self.sample();self.assertEqual(len(m),7);self.assertEqual(m["reliability"]["in_deadline_responses"]["value"],3)
    def test_proc_identity(self):
        self.assertEqual(proc_sample(os.getpid())["start_ticks"],proc_sample(os.getpid())["start_ticks"])
    def test_unknown_policy_refused(self):
        self.assertEqual(policy({"unknown":"1"},{"unknown":("change memory","1")})[0],[])
    def test_graph_no_verdict(self):
        m=self.sample();a={"metrics":m}
        g=response_graph({"replay_sha256":"x","groups":[{"changes":{},"blocks":[{"native_before":a,"intervention":a,"native_after":a}]}]})
        self.assertFalse(g["runtime_authorized"]);r=g["groups"][0]["blocks"][0]
        self.assertEqual(r["economics.energy"]["status"],"unavailable")
        self.assertEqual(r["productivity.correct"]["intervention_minus_native_midpoint"],0)
    def test_graph_missing_replay(self):
        with self.assertRaises(ValueError):response_graph({"groups":[]})
if __name__=="__main__":unittest.main()
