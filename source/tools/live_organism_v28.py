# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Real owned Dragonfly commissioning via fresh disposable instances.
No CONFIG SET, no production endpoint, no vendor binary redistribution.
Launch policy is deliberately narrow: documented response batching switches.
A/B/A and pair probes run under common resource/workload contract; no performance verdict.
"""
import argparse,hashlib,json,math,os,pathlib,re,socket,subprocess,tempfile,time,sys
from contextlib import contextmanager
from omni_v28.organism_meters import proc_sample,window_metrics
from omni_v28.group_realization import Control,discover,digest,Reading,infer_action,Refused
from omnicompass.core import Params,State,control_command
from omni_v28.group_realization import predict

def enc(*args):
    a=[str(x).encode() for x in args]
    return b'*%d\r\n'%len(a)+b''.join(b'$%d\r\n'%len(x)+x+b'\r\n' for x in a)
class Conn:
    def __init__(self,port):
        self.s=socket.create_connection(("127.0.0.1",port),timeout=3);self.f=self.s.makefile("rb")
    def close(self):self.f.close();self.s.close()
    def read(self):
        line=self.f.readline()
        if not line.endswith(b'\r\n'):raise RuntimeError("lost RESP stream")
        t,x=line[:1],line[1:-2]
        if t==b'+':return x.decode()
        if t==b'-':raise RuntimeError(x.decode())
        if t==b':':return int(x)
        if t==b'*':return [self.read() for _ in range(int(x))]
        if t==b'$':
            n=int(x)
            if n==-1:return None
            data=self.f.read(n)
            if len(data)!=n or self.f.read(2)!=b'\r\n':raise RuntimeError("truncated value")
            return data.decode()
        raise RuntimeError("unknown RESP")
    def cmd(self,*a):self.s.sendall(enc(*a));return self.read()
    def config(self):
        a=self.cmd("CONFIG","GET","*")
        if len(a)%2 or len(set(a[::2]))!=len(a)//2:raise RuntimeError("malformed config")
        return dict(zip(a[::2],a[1::2]))
def docs(binary):
    r=subprocess.run([str(binary),"--helpfull"],capture_output=True,text=True,timeout=15)
    text=r.stdout+r.stderr
    out={}
    for m in re.finditer(r'^\s*--([\w.\-]+)\s+\(((?:(?!\n\s*--).)*?)\);\s*default:\s*([^;\n]+);',text,re.M|re.S):
        out[m[1]]=(" ".join(m[2].split()),m[3].strip())
    return out,hashlib.sha256(text.encode()).hexdigest()
@contextmanager
def server(binary,overrides):
    with tempfile.TemporaryDirectory() as d:
        with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
        args=[str(binary),"--bind=127.0.0.1",f"--port={port}","--proactor_threads=2","--maxmemory=768mb","--force_epoll=true","--dbfilename=",f"--dir={d}","--logtostderr"]
        args += [f"--{k}={v}" for k,v in sorted(overrides.items())]
        with open(pathlib.Path(d)/"log","wb") as log:
            start=time.monotonic();p=subprocess.Popen(args,stdout=log,stderr=log)
            c=None
            try:
                for _ in range(100):
                    if p.poll() is not None:raise RuntimeError("owned server exited")
                    try:c=Conn(port);break
                    except OSError:time.sleep(.025)
                if c is None:raise RuntimeError("startup timeout")
                if f"process_id:{p.pid}\r\n" not in c.cmd("INFO","SERVER"):raise RuntimeError("wrong process")
                cfg=c.config()
                for k,v in overrides.items():
                    if cfg.get(k)!=str(v):raise RuntimeError("setting not confirmed: "+k)
                yield p,c,cfg,time.monotonic()-start
            finally:
                if c:c.close()
                if p.poll() is None:p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()
                if p.poll() is None:raise RuntimeError("owned process not destroyed")

def policy(cfg,manual):
    """Match exact vendor descriptions for two narrowly scoped batching types.
    Engineering-preapproved bounded domain for disposable process only; not a general
    inference of safe parameter range. No field name hard-coded as candidate.
    """
    controls=[];native={};encode_value={}
    for k,(desc,default) in sorted(manual.items()):
        v=cfg.get(k)
        if re.fullmatch(r"if true will flush pipeline response after each pipeline squashing",desc,re.I) and v in ("true","false"):
            native[k]=int(v=="true");encode_value[k]=lambda x:"true" if x else "false"
            controls.append(Control(k,0,1,1,"boolean","vendor help; bounded disposable batching policy"))
        elif re.fullmatch(r"Number of queued pipelined commands above which squashing is enabled, 0 means disabled",desc,re.I) and v=="1":
            native[k]=1;encode_value[k]=lambda x:str(int(x))
            controls.append(Control(k,1,2,1,"commands","vendor help; bounded disposable batching policy"))
    return controls,native,encode_value

def workload(c,pid,phase,*,batches=128,batch=16,period=.002,deadline=20):
    a=proc_sample(pid);cpu0=time.process_time()
    latency=[];correct=failed=late=0;max_late=0
    start=time.monotonic()
    for i in range(batches):
        scheduled=start+i*period
        wait=scheduled-time.monotonic()
        if wait>0:time.sleep(wait)
        release_delay=max(0,(time.monotonic()-scheduled)*1000)
        if release_delay>1:late+=1
        max_late=max(max_late,release_delay)
        cmds=[];expected=[]
        for j in range(batch//2):
            key=f"omni-live:{phase}:{i}:{j}";val=f"payload-{phase}-{i}-{j}"
            cmds += [enc("SET",key,val),enc("GET",key)];expected+=["OK",val]
        c.s.sendall(b''.join(cmds))
        for v in expected:
            result=c.read();latency.append((time.monotonic()-scheduled)*1000)
            if result==v:correct+=1
            else:failed+=1
    elapsed=time.monotonic()-start;client_cpu=time.process_time()-cpu0;b=proc_sample(pid)
    meter=window_metrics(offered=batches*batch,correct=correct,failed=failed,latencies=latency,deadline=deadline,elapsed=elapsed,before=a,after=b,client_cpu=client_cpu,late_batches=late,max_late=max_late)
    return meter,latency,a,b

def observed_state(m,proc,prior_b=None,dt=.04):
    """EXPLICIT unvalidated state-observation hypothesis. These are not certified
    six-state physical coordinates. The realization screen is allowed to reject it.
    """
    n=m["productivity"]["offered"]["value"]
    U=m["reliability"]["in_deadline_responses"]["value"]/n
    E=m["economics"]["server_cpu"]["value"]/max(m["speed"]["elapsed"]["value"]*2,1e-12)
    I=1-U
    if proc["VmRSS"] is None:raise Refused("missing RSS; no state observation")
    S=proc["VmRSS"]*1024/(768*1024**2)
    B=m["reliability"]["late_batches"]["value"]/128
    Bd=0 if prior_b is None else (B-prior_b)/dt
    return (E,U,I,S,B,Bd)

def run(binary,out):
    binary=pathlib.Path(binary).resolve()
    manual,help_hash=docs(binary)
    with server(binary,{}) as (p,c,cfg,startup):
        controls,native,encoders=policy(cfg,manual)
        observed_count=len(cfg)
    if not controls:raise RuntimeError("no controls match authorized policy")
    selection=discover(native,controls,{digest(dict(id=x.id,low=x.low,high=x.high,step=x.step,unit=x.unit,source=x.source)) for x in controls},pair_budget=8)
    contract={"threads":2,"memory_cap_bytes":768*1024**2,"client_batches":128,"batch_ops":16,"period_s":.002,"deadline_ms":20,"phases":2,"binary_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),"storage":"fresh disposable directory"}
    replay=digest({"algorithm":"fixed SET GET pairs","batches":128,"batch_ops":16,"phases":[0,1],"period_s":.002})
    entitlement=digest(contract);context=digest({"help":help_hash,"contract":contract})
    # 3 native/changed/native blocks per group: whole process restarted, exact input trace.
    rows=[];launches=0
    def arm(changes):
        nonlocal launches
        chosen={k:encoders[k](v) for k,v in changes.items()}
        with server(binary,chosen) as (p,c,cfg,startup):
            launches+=1
            expected={k:encoders[k](v) for k,v in (native|changes).items()}
            if any(cfg.get(k)!=v for k,v in expected.items()):raise RuntimeError("native or intervention readback changed")
            m0,l0,_,pr0=workload(c,p.pid,0)
            m1,l1,_,pr1=workload(c,p.pid,1)
            return {"settings":changes,"readback":{k:cfg[k] for k in native},"startup_s":startup,"identity_verified":True,"lifecycle":"owned process terminated on context exit","windows":[m0,m1],
                    "latency_samples_ms":[l0,l1],"model_observation_hypothesis":[observed_state(m0,pr0),observed_state(m1,pr1,observed_state(m0,pr0)[4])]}
    for group in selection["groups"]:
        blocks=[];mapping=[]
        for repeat in range(3):
            A1,B,A2=arm({}),arm(group),arm({})
            blocks.append({"native_before":A1,"intervention":B,"native_after":A2})
            # Empirical state hypothesis checked against unchanged core; no forced fit,
            # no runtime authorization unless independently mapped and qualified.
            a,b=B["model_observation_hypothesis"]
            w0,w1=B["windows"]
            def obs(x,t,w):
                return Reading(tuple(x),t,context,replay,entitlement,w["productivity"]["offered"]["value"],w["productivity"]["correct"]["value"],w["reliability"]["failed"]["value"],w["economics"]["server_cpu"]["value"],w["speed"]["p95"]["value"])
            before=obs(a,0,w0);after=obs(b,.04,w1)
            try:
                u,res=infer_action(before,after,Params(),.04,[1]*6,.01)
                mapping.append({"status":"diagnostic_fit_only","action":u,"residual":res,"core_command":control_command(State(*a),Params(),0,1)[0]})
            except (Refused,ValueError) as e:
                command=control_command(State(*a),Params(),0,1)[0]
                predicted=predict(State(*a),Params(),0,.04,command).as_tuple()
                mapping.append({"status":"unqualified","reason":str(e),"core_command":command,"command_prediction":list(predicted),"observed_state":list(b),"prediction_residual":[y-x for x,y in zip(predicted,b)],"coordinates":["E","U","I_U","S","B","B_dot"]})
        rows.append({"changes":group,"blocks":blocks,"model_mapping_diagnostics":mapping,"runtime_status":"native_abstain_no_independently_certified_map"})
    final={"scope":"actual local software commissioning, not statistically qualified commercial performance","license":"user-held binary; no binary distributed","contract":contract,"replay_sha256":replay,"entitlement_sha256":entitlement,"context_sha256":context,
       "help_flags":len(manual),"live_settings":observed_count,"discovery":selection,"groups":rows,"processes_started_for_trials":launches,"native_return":"fresh native after each trial; all owned processes terminated","autonomous_runtime":"not armed; map hypothesis unqualified","performance_claim":False}
    pathlib.Path(out).write_text(json.dumps(final,indent=1,allow_nan=False)+"\n")
    return {"live_settings":observed_count,"help_flags":len(manual),"controls":list(native),"groups":len(rows),"arms":launches,"mapping_diagnostics":[[x["status"] for x in r["model_mapping_diagnostics"]] for r in rows],"verified_ops":sum(w["productivity"]["correct"]["value"] for r in rows for b in r["blocks"] for a in b.values() for w in a["windows"])}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("binary");p.add_argument("--out",required=True);a=p.parse_args()
    print(json.dumps(run(a.binary,a.out),indent=2))
