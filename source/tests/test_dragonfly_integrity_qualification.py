# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Deterministic adversarial checks, no physical performance claims."""
import os, sys, pathlib, unittest, random, math
from decimal import Decimal
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'tools')]
os.environ['OMNI_RESP_BINARY']='/nonexistent/dragonfly'
os.environ['OMNI_MEMTIER']='/nonexistent/memtier'
os.environ['OMNI_VENDOR_TESTS']='GETp512'
import resp_selfwire_v28 as S
import dragonfly_vendor_bench_v28 as V

class Mock:
    def __init__(self,name='worker_limit',native=100,lo=95,hi=105,sign=1,observable=True):
        self.name=name;self.native=self.value=Decimal(native);self.lo=Decimal(lo);self.hi=Decimal(hi)
        self.sign=sign;self.observable=observable;self.writes=[]
    def cmd(self,*a):
        if a[:2]==('CONFIG','GET'):return [self.name,str(self.value)]
        assert a[:3]==('CONFIG','SET',self.name)
        x=Decimal(a[3]);self.writes.append(x)
        if not self.lo<=x<=self.hi:raise RuntimeError('outside vendor range')
        self.value=x;return 'OK'
    def measure(self):
        d=float(self.value-self.native)
        useful=.60 + self.sign*d*.02 if self.observable else .60
        return {'errors':0,'p95':10.,'pending':0,'work':1000*useful,
                'signals':{'useful_fraction':useful,'cpu_per_verified':1.,'p95_ms':10.}}

class Qualification(unittest.TestCase):
    def test_1000_declared_bounds_and_empirical_direction(self):
        rng=random.Random(20261231)
        for i in range(1000):
            n=rng.randrange(100,1001);lo=n-5;hi=n+5;sign=(-1 if i%2 else 1)
            c=Mock(native=n,lo=lo,hi=hi,sign=sign)
            r,a=S.commission(c,{c.name:f'worker count allowed {lo} to {hi}'},c.measure,lambda _:None)
            with self.subTest(i=i):
                self.assertEqual(c.value,c.native)
                self.assertTrue(c.writes)
                self.assertTrue(all(c.lo<=x<=c.hi for x in c.writes))
                self.assertIn(c.name,a)
                for d,w in a[c.name].items():
                    if d:self.assertGreater((Decimal(w)-c.native)*sign*d,0)
    def test_unresolved_direction(self):
        self.assertIsNone(S.orient('+',{'1':('120',{'unrelated':{'A1':1,'B':2}})})[0])
    def test_conflicting_direction(self):
        response=lambda x:{'A1':1.,'B':x}
        self.assertIsNone(S.orient('+',{'1':('120',{'work_rate':response(2),'p95_ms':response(2)})})[0])
    def test_invalid_and_missing_screen(self):
        a=Mock().measure()
        for b in [dict(a,telemetry_valid=False),dict(a,p95=None),dict(a,p95=float('nan')),dict(a,work=0)]:
            self.assertFalse(S.safe(a,b,a))
    def test_correct_workload(self):
        self.assertEqual(V.SCREEN_TEST,'GETp512')
    def tick(self):
        return {'ops_sec':100,'errors':0,'cpu_s':.1,'dt':1.,**{v:1. for v in V.LAT_FIELDS.values()}}
    def test_missing_percentile_not_fabricated(self):
        t=self.tick();t.pop('latency_p99')
        s=V.sample([t])
        self.assertIsNone(s['p95']);self.assertIsNone(s['latency_ms']['p99'])
        self.assertNotIn('p95_ms',s['signals']);self.assertFalse(s['telemetry_valid'])
        self.assertFalse(S.safe(V.sample([self.tick()]),s,V.sample([self.tick()])))
    def test_full_telemetry(self):
        self.assertTrue(V.sample([self.tick()])['telemetry_valid'])
    def test_partial_batch_is_invalid(self):
        t=self.tick();t.pop('latency_p99_99')
        self.assertFalse(V.sample([self.tick(),t])['telemetry_valid'])
    def test_no_work_is_not_measured_latency(self):
        x=V.sample([dict(self.tick(),ops_sec=0)])
        self.assertIsNone(x['latency_ms']['p99']);self.assertFalse(x['telemetry_valid'])
    def test_no_actuation_no_claim(self):
        rows=[{'field':'total_cpu_us_per_op','native_mean':10,'omni_mean':8,'verdict':'GAIN'}]
        self.assertIsNone(V.tally(rows,False)['work_per_cpu_second_pct'])
        self.assertAlmostEqual(V.tally(rows,True)['work_per_cpu_second_pct'],25.)
        self.assertIsNone(V.tally(rows,True)['rows_index_pct'])
    def test_handover_value_mismatch_aborts_and_unpauses(self):
        class Endpoint:
            def __init__(self,val):self.val=val;self.commands=[];self.closed=False
            def cmd(self,*a):
                self.commands.append(a)
                if a[0]=='DBSIZE':return 2
                if a[0]=='INFO':return 'slave0:lag=0'
                if a[0]=='SCAN':return ['0',['k1','k2']]
                if a[0]=='MGET':return [self.val,'other']
                return 'OK'
            def close(self):self.closed=True
        srv=object.__new__(V.Server);srv.c=Endpoint('native')
        candidate=Endpoint('corrupt')
        with patch.object(V,'Conn',return_value=candidate):
            with self.assertRaises(RuntimeError):srv._pause_until_caught_up(1)
        self.assertIn(('CLIENT','UNPAUSE'),srv.c.commands);self.assertTrue(candidate.closed)
        good=Endpoint('native')
        with patch.object(V,'Conn',return_value=good):
            self.assertEqual(srv._pause_until_caught_up(1),2)
        self.assertEqual(srv.last_integrity['sampled_keys'],2)

if __name__=='__main__':unittest.main(verbosity=2)
