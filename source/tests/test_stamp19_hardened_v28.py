# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
import csv,json,os,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from omni_v28 import commission as C
from omni_v28.commission_host import LinuxPlug,ChipPlug
from omni_v28.commission_evidence import canonical,verify,verified_engine_digest
from omni_v28.guard import mac
import selfwire_v28 as S
import lever_audit_v28 as R
from test_commission_kube_v28 import Api,KNOBS
from omni_v28.commission_kube import KubePlug

class Hardened(unittest.TestCase):
    def test_linux_refuses_writes(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"cpu.weight";f.write_text("100\n")
            p=LinuxPlug(d)
            self.assertFalse(C.set_lever(p.read,p.write,"cpu.weight","100","200"))
            self.assertEqual(f.read_text(),"100\n")
            self.assertFalse(p.levers()[0]["live"])
    def test_gpu_refuses_writes(self):
        calls=[]
        def run(a,**kw):
            calls.append(a)
            return SimpleNamespace(stdout="200,100,300",returncode=0)
        p=ChipPlug(run=run)
        self.assertFalse(C.set_lever(p.read,p.write,"power_limit","200","220"))
        self.assertFalse(any("-pl" in a for a in calls))
        self.assertFalse(p.levers()[0]["live"])
    def test_redis_probe_no_network_mutation(self):
        class NoWrites:
            def execute_command(self,*a):raise AssertionError("unexpected write")
        self.assertIsNone(R.live_test(NoWrites(),"x","1")[0])
        self.assertFalse(R.wire(NoWrites(),1,"x","1",1)["proven"])
    def test_redis_cli_refuses_screen(self):
        with self.assertRaises(SystemExit):R.main(["--screen","--out","unused"])
    def test_off_during_native(self):
        s={"x":"1","off":False};writes=[]
        def write(k,v,e):writes.append(v);s[k]=v;return True
        def measure():s["off"]=True;return {"work":100,"cost":1}
        with self.assertRaises(C.Stopped):C.screen_lever(s.get,write,measure,"x","1","2",2,lambda:s["off"])
        self.assertEqual(writes,[]);self.assertEqual(s["x"],"1")
    def test_pair_restore_all_independent(self):
        s={"a":"1","b":"1"}
        def write(k,v,e):s[k]=v;return True
        def measure():
            if s=={"a":"2","b":"2"}:
                s["a"]="9";raise RuntimeError("failed measurement")
            return {"work":100,"cost":1}
        with self.assertRaises(C.RestorationUnverified) as err:
            C.pair_test(s.get,write,measure,("a","1","2"),("b","1","2"),2)
        self.assertIn("a",err.exception.failures)
        self.assertEqual(s,{"a":"9","b":"1"})
    def test_explicit_memory_envelope(self):
        s={"x":"1024"};writes=[]
        def write(k,v,e):writes.append(v);s[k]=v;return True
        C.screen([{"lever":"x","kind":"memory","value":"1024","live":True,"notches":["8192"],"envelope":1024}],s.get,write,lambda:{"work":100,"cost":1},2,0)
        self.assertEqual(writes,[])
    def test_numeric_bounds_and_missing(self):
        self.assertEqual(C.admissible_notches({"kind":"threads","value":"2","notches":["1","3","100"],"low":1,"high":4}),["1","3"])
        self.assertEqual(C.admissible_notches({"kind":"memory","value":"1024","notches":["2048"]}),[])
    def test_ambiguous_refusal_no_rebase(self):
        s={"x":"1"};writes=[]
        def write(k,v,e):writes.append(v);s[k]="9";return False
        with self.assertRaises(C.RestorationUnverified):C.screen_lever(s.get,write,lambda:{"work":100,"cost":1},"x","1","2",2)
        self.assertEqual(s["x"],"9");self.assertEqual(writes,["2"])
    def test_pair_candidate_not_flattened(self):
        s={"a":"1","b":"1"}
        def write(k,v,e):s[k]=v;return True
        r=C.screen([{"lever":k,"kind":"threads","live":True,"value":"1","notches":["2"]} for k in s],s.get,write,lambda:{"work":120 if s=={"a":"2","b":"2"} else 100,"cost":1},3,2)
        self.assertEqual(r["moved"],[])
        self.assertEqual(r["joint_candidates"],[{"pair":["a","b"],"notches":["2","2"],"status":"requires_atomic_group_governor"}])
        self.assertEqual(r["joint_execution"],"not_qualified")
    def test_duplicate_kube_target(self):
        with self.assertRaises(ValueError):KubePlug([KNOBS[0],dict(KNOBS[0],lever="alias")],run=Api())
    def test_kube_expected_required(self):
        p=KubePlug(KNOBS,run=Api())
        self.assertFalse(p.write("web.min","3"))
    def test_unsealed_engine_refused(self):
        with self.assertRaises(ValueError):verified_engine_digest(Path(__file__).resolve().parents[1])
    def test_fake_report_rejected_even_with_dummy_signing_key(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            with (out/S.WIRES).open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=S.WIRE_COLS);w.writeheader();w.writerow({k:"" for k in S.WIRE_COLS}|{"muscle_id":"a"})
            with (out/S.OBJECTS).open("w",newline="") as f:csv.DictWriter(f,fieldnames=S.OBJECT_COLS).writeheader()
            sha=S.tables_sha(out)
            (out/S.TRIED).write_text(json.dumps({"tables_sha256":sha,"muscles":[{"muscle_id":"a","result":"passed"}]}))
            (out/S.COMMISSIONED).write_text(json.dumps({"tables_sha256":sha,"moved":["a"]}))
            key=out/"key";key.write_bytes(b"k"*40);os.chmod(key,0o400)
            with self.assertRaises(SystemExit):S.sign(SimpleNamespace(out=str(out),key=str(key),cluster="fixture",hours=1))
            self.assertFalse((out/S.SIGNED).exists())
    def test_attestation_scope_tamper_and_pair(self):
        # Cryptographic fixture only; not evidence of a real plant or an issued license.
        a={"version":2,"cluster":"fixture","tables_sha256":"f"*64,"status":"qualified","issued":10,"expires":100,
           "native_restored":True,"matched_resources":True,"correct_work_verified":True,
           "controls":[{"id":"a","mode":"individual","qualified":True,"receipt_sha256":"b"*64}]}
        for k in ("engine_sha256","replay_sha256","entitlement_sha256","raw_receipts_sha256","policy_sha256","realization_sha256"):a[k]="a"*64
        key=b"k"*40
        def signed():return {"attestation":a,"mac":mac(key,"omni-commission:v2:"+canonical(a))}
        kw={"engine_digest":"a"*64}
        self.assertEqual(verify(signed(),key,"fixture","f"*64,20,**kw)[0],{"a"})
        with self.assertRaises(ValueError):verify(signed(),key,"wrong","f"*64,20,**kw)
        with self.assertRaises(ValueError):verify(signed(),key,"fixture","f"*64,101,**kw)
        report=signed();a["controls"][0]["id"]="b"
        with self.assertRaises(ValueError):verify(report,key,"fixture","f"*64,20,**kw)
        a["controls"][0]["mode"]="joint"
        with self.assertRaises(ValueError):verify(signed(),key,"fixture","f"*64,20,**kw)
if __name__=="__main__":unittest.main()
