# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
import sys, os, signal, re, time, json, hashlib, statistics, pathlib, traceback
from resp_sandbox_v28 import Conn,start,enc
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain, PARAMS
from tools import unseen_v28 as U
OUT=pathlib.Path(os.environ.get('OMNI_RECEIPT','receipt.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
PORT=16379
TICKS=int(os.environ.get('OMNI_QUAL_TICKS','110'))
PAIRS=int(os.environ.get('OMNI_QUAL_PAIRS','2'))
assert TICKS>=70 and PAIRS>=2
# Fixed trace, independent of discovery/governor, each burst includes SET and verified GET.
trace=[]
for i in range(128):
    burst=[]
    for j in range(16):
        key=f'qual:{(i*16+j)%2048}'
        value=f'{i:03d}:{j:02d}:'+('x'*128)
        burst.extend([('SET',key,value),('GET',key)])
    trace.append(burst)
trace_hash=hashlib.sha256(json.dumps(trace,separators=(',',':')).encode()).hexdigest()
params={'tick_s':1.,'settle_s':2.,'settle_floor_s':2.,'settle_cap_s':10.,'batch_ticks':2,'batches':4,'slo_ms':20.,'recheck_s':1800.}
r={'latency_definition':'p95 per 32-command burst, scheduled release to last reply (includes queue delay)','scope':'disposable local CPU process; new RESP transport; no production signature or deployment; engineering qualification only','trace_sha256':trace_hash,'ticks_per_arm':TICKS,'pairs':PAIRS,'github_sha':os.environ.get('GITHUB_SHA'),'github_run_id':os.environ.get('GITHUB_RUN_ID'),'energy_measured':False,'params':params,'discovery':[],'arms':{},'errors':[]}
def save():
    tmp=OUT.with_suffix('.tmp'); tmp.write_text(json.dumps(r,indent=2,allow_nan=False)); tmp.replace(OUT)
def get(c,k):
    a=c.cmd('CONFIG','GET',k)
    if len(a)!=2: raise RuntimeError('no readback '+k)
    return a[1]
def apply(c,k,v):
    assert c.cmd('CONFIG','SET',k,v)=='OK'
    if get(c,k)!=str(v): raise RuntimeError('readback mismatch '+k)
def discover(c):
    raw=c.cmd('CONFIG','GET','*'); pairs=dict(zip(raw[::2],raw[1::2]))
    r['config_count']=len(pairs)
    # Narrow sandbox policy by generic semantics; no product knob names supplied.
    # Only pipeline processing and its batch limits, no memory size or security controls.
    qualified={}
    for k,v in sorted(pairs.items()):
        candidate,_=U.setting('live CONFIG GET','RESP',k,v)
        if not candidate: continue
        rec={'field':k,'kind':candidate['moves'],'direction_guess':candidate['more_capacity_guess'],'status':'not in isolated trial scope'}
        r['discovery'].append(rec)
        if not re.fullmatch(r'[0-9]+',v) or int(v)<10: continue
        # Pipeline batching bounds only; no persistent, memory, security, networking changes.
        if not re.search(r'pipeline|squash|batch',k,re.I) or not re.search(r'limit|count|num|size',k,re.I): continue
        if re.search(r'buffer|memory|bytes|timeout|log',k,re.I): continue
        n=int(v)
        # direction is the V28 generic classifier guess, not a demonstrated performance direction.
        if candidate['more_capacity_guess']!='+': continue
        low=max(1,n-max(1,n//20)); high=n+max(1,n//20)
        rec.update(native=v,low=str(low),high=str(high))
        try:
            apply(c,k,v)
            apply(c,k,low)
            rec['changed_readback']=get(c,k)
            apply(c,k,v)
            apply(c,k,high)
            rec['upper_readback']=get(c,k)
            apply(c,k,v)
            rec['restored_readback']=get(c,k)
            rec['status']='reversible capability qualified; performance unqualified'
            qualified[k]={-1:str(low),0:v,1:str(high)}
            # Both steps have verified readback and handback; direction remains an empirical hypothesis.
        except Exception as e:
            rec['error']=str(e);rec['status']='rejected'
            if get(c,k)!=v: apply(c,k,v)
    r['qualified_count']=len(qualified);save();return qualified
def window(c):
    t=time.monotonic(); lat=[]; good=bad=0
    for i,burst in enumerate(trace):
        deadline=t+i/128
        time.sleep(max(0,deadline-time.monotonic()))
        s=time.perf_counter_ns()
        offer_delay=max(0.,time.monotonic()-deadline)
        c.s.sendall(b''.join(enc(*a) for a in burst))
        for a in burst:
            try:
                val=c.read()
                expected='OK' if a[0]=='SET' else burst[burst.index(a)-1][2]
                if val==expected:good+=1
                else:bad+=1
            except RuntimeError:bad+=1
        lat.append((time.perf_counter_ns()-s)/1e6+offer_delay*1000)
    time.sleep(max(0,t+1-time.monotonic()))
    return {'offered':good+bad,'work':good,'fail':bad/(good+bad),'errors':bad,'p95':sorted(lat)[int(.95*len(lat)+.999999)-1], 'pending':0,'pods':1,'nodes':1,'power_w':0,'elapsed_s':time.monotonic()-t}
def cpu(p):
    a=pathlib.Path(f'/proc/{p.pid}/stat').read_text().split(') ')[1].split()
    return (int(a[11])+int(a[12]))/os.sysconf('SC_CLK_TCK')
def interrupted(signum, frame):
    raise KeyboardInterrupt('qualification interrupted')
signal.signal(signal.SIGTERM, interrupted)
for pair in range(PAIRS):
 for mode in (('native','omni') if pair%2==0 else ('omni','native')):
    port=PORT+2*pair+(mode=='omni')
    p,log=start(port);c=Conn(port);w=Conn(port);qualified={}
    arm={'samples':[],'decisions':[],'writes':[]};r['arms'][f'{pair+1}:{mode}']=arm
    try:
        if mode=='omni':
            r['discovery']=[]
            qualified=discover(c)
            arm['discovery']=r['discovery'].copy();arm['config_count']=r['config_count'];arm['qualified_fields']=list(qualified)
            print('discovered',r['config_count'],'qualified',list(qualified),flush=True)
            assert qualified, 'No writable reversible candidate qualified'
            ms=[{'id':k,'part':'body','silo':'resp','max_more':1,'max_less':1} for k in qualified]
            brain=Brain(ms,params)
        for _ in range(2):window(w)
        for i in range(TICKS):
            oldcpu=cpu(p);sample=window(w);sample['cpu_s']=cpu(p)-oldcpu;sample['t']=i+1;arm['samples'].append(sample)
            if mode=='omni' and qualified:
                if i == TICKS-36:
                    for m in brain.ms: m['max_more']=m['max_less']=0
                ctl=time.process_time()
                decision=brain.tick(sample);arm['decisions'].append(decision)
                for k,d in decision['writes']:
                    apply(c,k,qualified[k][d]);arm['writes'].append({'t':i+1,'field':k,'depth':d,'readback':get(c,k)})
                sample['controller_cpu_s']=time.process_time()-ctl
                if decision['events']:print(i+1,decision['events'],flush=True)
            if (i+1)%10==0:print(mode,i+1,'p95',sample['p95'],'work',sample['work'],flush=True)
            save()
        if mode=='omni':
            arm['unresolved_trial']=brain.trial is not None
            arm['completed_trials']=[e for d in arm['decisions'] for e in d['events'] if e['kind'] in ('keep','refuse','step stays','pulled back')]
            arm['final_depths']=dict(zip(qualified,brain.depth))
            arm['trial_starts']=sum(e['kind']=='trial' for d in arm['decisions'] for e in d['events'])
        arm['summary']={'operations':sum(s['work'] for s in arm['samples']),'errors':sum(s['errors'] for s in arm['samples']),'mean_window_p95_ms':statistics.mean(s['p95'] for s in arm['samples']),'process_cpu_s':sum(s['cpu_s'] for s in arm['samples']),'elapsed_s':sum(s['elapsed_s'] for s in arm['samples']),'controller_cpu_s':sum(s.get('controller_cpu_s',0) for s in arm['samples'])}
    except Exception as e:
        r['errors'].append(repr(e));traceback.print_exc();raise
    finally:
        arm['handback']={}
        for k,values in qualified.items():
            try:
                apply(c,k,values[0]);arm['handback'][k]={'expected':values[0],'actual':get(c,k)}
            except Exception as e:r['errors'].append('handback '+k+': '+str(e))
        c.close();w.close();p.terminate();p.wait(timeout=10);log.close();save()
        if mode=='omni':
            assert not r['errors'], r['errors']
            assert all(q['expected']==q['actual'] for q in arm['handback'].values())
r['qualification']={}
for i in range(1,PAIRS+1):
    n=r['arms'][f'{i}:native']; a=r['arms'][f'{i}:omni']
    checks={'matched_workload':len(n['samples'])==len(a['samples'])==TICKS and [s['offered'] for s in n['samples']]==[s['offered'] for s in a['samples']],
            'no_errors':n['summary']['errors']==a['summary']['errors']==0,
            'actual_brain_write':bool(a['writes']),
            'complete_trial':bool(a['completed_trials']),
            'every_candidate_judged':set(a['qualified_fields']) <= {m for e in a['completed_trials'] for m in e['muscles']},
            'no_unresolved_trial':not a['unresolved_trial'],
            'handback':all(v['expected']==v['actual'] for v in a['handback'].values())}
    r['qualification'][str(i)]=checks
r['engineering_pass']=all(all(q.values()) for q in r['qualification'].values())
save()
print(json.dumps({'qualification':r['qualification'],'arms':{a:v.get('summary') for a,v in r['arms'].items()},'engineering_pass':r['engineering_pass']},indent=2))
if not r['engineering_pass']: sys.exit(1)
