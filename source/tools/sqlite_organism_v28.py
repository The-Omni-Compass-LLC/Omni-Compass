# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Second actual local technology: CPython SQLite engine, private read-only DB.
Connection-local settings are exclusively owned; no global or external writes.
This is a wiring smoke test only, not an official SQLite benchmark.
"""
import argparse,hashlib,json,os,pathlib,sqlite3,tempfile,time,sys
from omni_v28.organism_meters import proc_sample,window_metrics
from omni_v28.group_realization import Control,discover,digest
from dataclasses import asdict
def queryset(db):
    c=sqlite3.connect(db)
    c.executescript("CREATE TABLE x(k INTEGER,v INTEGER); CREATE TABLE y(k INTEGER,w INTEGER);")
    xs=[(i%128,(i*17)%997) for i in range(512)]
    ys=[(i%128,(i*11)%101) for i in range(128)]
    c.executemany("INSERT INTO x VALUES(?,?)",xs)
    c.executemany("INSERT INTO y VALUES(?,?)",ys);c.commit();c.close()
    return [[(k,sum(v+w for kk,v in xs if kk==k for ky,w in ys if ky==k)) for k in range(off,off+32)] for off in range(0,96,8)]
def work(db,expected,changes):
    c=sqlite3.connect("file:"+str(db)+"?mode=ro",uri=True)
    try:
        available={r[0] for r in c.execute("PRAGMA pragma_list")}
        # Exact owned connection-only policy: current values and known legal one-step settings.
        # No resource ceilings, security, persistence or transaction durability knobs.
        keys={"automatic_index":(0,1),"threads":(0,1)}
        native={k:c.execute("PRAGMA "+k).fetchone()[0] for k in keys if k in available}
        for k,v in changes.items():
            if k not in native or v not in keys[k]:raise RuntimeError("not within disposable policy")
            c.execute(f"PRAGMA {k}={int(v)}")
            if c.execute("PRAGMA "+k).fetchone()[0]!=v:raise RuntimeError("readback refused")
        c.execute("PRAGMA query_only=ON")
        if c.execute("PRAGMA query_only").fetchone()[0]!=1:raise RuntimeError("read-only guard failed")
        before=proc_sample(os.getpid());t0=time.monotonic();cpu=time.process_time();samples=[];correct=0;late=0;max_late=0
        count=len(expected)*4
        for i in range(count):
            off=(i%len(expected))*8;scheduled=t0+i*.004
            delay=scheduled-time.monotonic()
            if delay>0:time.sleep(delay)
            lag=max(0,(time.monotonic()-scheduled)*1000);late+=lag>1;max_late=max(max_late,lag)
            got=c.execute("SELECT x.k,sum(x.v+y.w) FROM x JOIN y ON x.k=y.k WHERE x.k>=? AND x.k<? GROUP BY x.k ORDER BY x.k",(off,off+32)).fetchall()
            correct+=got==expected[i%len(expected)]
            samples.append((time.monotonic()-scheduled)*1000)
        end=time.monotonic();cpu_used=time.process_time()-cpu;after=proc_sample(os.getpid())
        # Database engine and client share this process. Do not double-count.
        metrics=window_metrics(offered=count,correct=correct,failed=count-correct,latencies=samples,deadline=20,elapsed=end-t0,before=before,after=after,client_cpu=cpu_used,late_batches=late,max_late=max_late,capacity=1,capacity_unit="evaluation process",work_source="SQL result compared with independent Python reference",latency_source="scheduled query release to full SQL result")
        metrics["economics"]["combined_cpu"]=metrics["economics"].pop("server_cpu")
        metrics["economics"]["combined_cpu"]["source"]="combined SQLite engine and harness process CPU; not separable"
        metrics["economics"]["correct_per_combined_cpu"]=metrics["economics"].pop("correct_per_server_cpu")
        metrics["economics"]["rss_attribution"]={"status":"unmeasured","value":None,"reason":"process lifetime high-water cannot isolate this connection"}
        metrics["economics"]["client_cpu"]={"status":"unmeasured","value":None,"reason":"client and SQLite share process; separate CPU unavailable"}
        return {"settings":changes,"readback":{k:c.execute("PRAGMA "+k).fetchone()[0] for k in native},"metrics":metrics,"latency_samples_ms":samples}
    finally:c.close()
def run(out):
    with tempfile.TemporaryDirectory() as d:
        db=pathlib.Path(d)/"fixture.db";expected=queryset(db)
        c=sqlite3.connect("file:"+str(db)+"?mode=ro",uri=True)
        available={r[0] for r in c.execute("PRAGMA pragma_list")}
        native={k:c.execute("PRAGMA "+k).fetchone()[0] for k in ("automatic_index","threads") if k in available}
        c.close()
        controls=[Control(k,0,1,1,"setting","owned connection-local adapter policy") for k,v in native.items() if v in (0,1)]
        selection=discover(native,controls,{digest(asdict(c)) for c in controls},pair_budget=4)
        rows=[]
        for g in selection["groups"]:
            blocks=[]
            for _ in range(3):
                arms={k:work(db,expected,ch) for k,ch in (("native_before",{}),("intervention",g),("native_after",{}))}
                for k,a in arms.items():
                    want=native|(g if k=="intervention" else {})
                    if a["readback"]!=want:raise RuntimeError("unexpected connection state")
                blocks.append(arms)
            rows.append({"changes":g,"blocks":blocks,"runtime_status":"native_abstain_no_certified_state_map"})
        r={"scope":"actual SQLite owned connection/discovery smoke; no original-core performance claim","sqlite_version":sqlite3.sqlite_version,"native":native,"pragma_count":len(available),"discovery":selection,"replay_sha256":digest(expected),"db_sha256":hashlib.sha256(db.read_bytes()).hexdigest(),"groups":rows,"all_connections_closed":True,"performance_claim":False}
        pathlib.Path(out).write_text(json.dumps(r,indent=1,allow_nan=False)+"\n")
        return {"version":sqlite3.sqlite_version,"pragma_count":len(available),"groups":len(rows),"verified_queries":sum(a["metrics"]["productivity"]["correct"]["value"] for g in rows for b in g["blocks"] for a in b.values())}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args();print(json.dumps(run(a.out),indent=2))
