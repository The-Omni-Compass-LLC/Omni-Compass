# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Actual reference authority process failure/race tests; no product workloads."""
import os,sys,subprocess,time,tempfile,unittest,threading,queue,select
from pathlib import Path
from omni_v28.group_transport import AtomicSettings,Refused

class ProcessFaults(unittest.TestCase):
    def test_actual_supervisor_sigkill_triggers_independent_restore(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"state.db";s=AtomicSettings(db,{"a":1,"b":1})
            code='''import sys,time
from omni_v28.group_transport import AtomicSettings
from omni_v28.reference_watchdog import ReferenceWatchdog
s=AtomicSettings(sys.argv[1]);w=ReferenceWatchdog(sys.argv[1],interval=.02)
s.begin(s.snapshot(),{"a":2,"b":2},ttl=30)
print("READY",flush=True)
time.sleep(120)
'''
            p=subprocess.Popen([sys.executable,"-c",code,str(db)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                readable,_,_=select.select([p.stdout],[],[],10)
                self.assertTrue(readable);self.assertEqual(p.stdout.readline().strip(),"READY")
                self.assertEqual(s.row()[1],{"a":2,"b":2})
                p.kill();p.wait(timeout=5)
                deadline=time.monotonic()+5
                # Direct row inspection: no supervisor-side recovery call.
                while s.row()[3] is not None and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(s.row()[1],{"a":1,"b":1});self.assertTrue(s.row()[2]);self.assertIsNone(s.row()[3])
            finally:
                if p.poll() is None:p.kill();p.wait(timeout=5)
                p.stdout.close();p.stderr.close();s.close()
    def test_actual_concurrent_cas_only_one_writer(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"state.db";s=AtomicSettings(db,{"a":1})
            snap=s.snapshot();barrier=threading.Barrier(2);results=queue.Queue()
            def worker(value):
                store=AtomicSettings(db)
                try:
                    barrier.wait(timeout=5)
                    try:results.put(("won",store.begin(snap,{"a":value},ttl=10)))
                    except Refused:results.put(("refused",None))
                finally:store.close()
            ts=[threading.Thread(target=worker,args=(v,)) for v in (2,3)]
            try:
                for t in ts:t.start()
                for t in ts:t.join(10);self.assertFalse(t.is_alive())
                a,b=results.get(timeout=2),results.get(timeout=2)
                self.assertEqual({a[0],b[0]},{"won","refused"})
                token=next(x[1][0] for x in (a,b) if x[0]=="won")
                s.restore(token);self.assertEqual(s.snapshot()["values"],{"a":1})
            finally:s.close()
if __name__=="__main__":unittest.main()
