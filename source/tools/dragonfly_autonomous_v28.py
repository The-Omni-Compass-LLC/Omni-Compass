# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Actual RESP target commissioning and matched fresh-process evaluation; no preset field names."""
import sys, os, re, json, time, math, pathlib, hashlib, statistics, signal, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain
from resp_sandbox_v28 import Conn,start,enc,BIN
import resp_selfwire_v28 as S
OUT=pathlib.Path(os.environ.get('OMNI_RECEIPT','receipt.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
PORT=16379
SLO=50.
REPS=int(os.environ.get('OMNI_QUAL_PAIRS','2'))
TICKS=int(os.environ.get('OMNI_QUAL_TICKS','120'))
assert REPS>=2 and TICKS>=75
R={'scope':'isolated non-production qualification; not a production authorization','source':os.environ.get('GITHUB_SHA'),
   'run':os.environ.get('GITHUB_RUN_ID'),'energy_measured':False,'discovery':[],'arms':{},'errors':[]}
def save():
    tmp=OUT.with_suffix('.tmp');tmp.write_text(json.dumps(R,indent=2,allow_nan=False));tmp.replace(OUT)
def cpu(p):
    a=pathlib.Path(f'/proc/{p.pid}/stat').read_text().split(') ')[1].split()
    return (int(a[11])+int(a[12]))/os.sysconf('SC_CLK_TCK')
def info(c):
    out={}
    for row in c.cmd('INFO','STATS').splitlines():
        if ':' not in row:continue
        k,v=row.split(':',1)
        try:
            n=float(v)
            if math.isfinite(n) and n>=0:out[k]=n
        except ValueError:pass
    return out
# Predeclare independent commissioning and held-out patterns, different keys and burst sizes,
# deterministic independent of any discovered knob. Four concurrent connections.
def trace(profile,worker):
    widths=(16,64,128,96) if profile=='commission' else (24,48,112,160)
    prefix='q' if profile=='commission' else 'h'
    bursts=[]
    for i in range(40):
        n=widths[(i+worker)%len(widths)]
        ops=[]
        for j in range(n):
            key=f'{prefix}:{worker}:{i}:{j}'
            val=f'{worker}:{i}:{j}:'+('x'*(64 if i%2 else 256))
            ops.extend([('SET',key,val),('GET',key)])
        bursts.append((b''.join(enc(*a) for a in ops),[('OK' if a[0]=='SET' else ops[q-1][2]) for q,a in enumerate(ops)]))
    return bursts
TRACES={x:[trace(x,w) for w in range(4)] for x in ('commission','holdout')}
R['trace_sha256']={p:hashlib.sha256(b''.join(b[0] for w in t for b in w)).hexdigest() for p,t in TRACES.items()}
R['workload']={'clients':4,'bursts_per_client':40,'commission_and_holdout_distinct':True,'deadline_ms':SLO,
               'latency':'scheduled burst release through last verified response','pending':'bursts outstanding at nominal end of window'}
class Load:
    def __init__(self,port,p,profile):
        self.p=p;self.profile=profile;self.clients=[Conn(port) for _ in range(4)]
        self.stats=Conn(port); self.pool=ThreadPoolExecutor(max_workers=4)
    def close(self):
        self.pool.shutdown(wait=True)
        for c in self.clients+[self.stats]:c.close()
    def measure(self):
        pre=info(self.stats); c0=cpu(self.p); t=time.monotonic()+.02
        def work(w):
            c=self.clients[w]; samples=[]
            for i,(payload,expected) in enumerate(TRACES[self.profile][w]):
                # Same burstiness for each replay, staggered worker arrival.
                scheduled=t+(i//4)*.1+(i%4)*.005+w*.0007
                time.sleep(max(0.,scheduled-time.monotonic()))
                c.s.sendall(payload);good=bad=0
                for exp in expected:
                    try:
                        if c.read()==exp:good+=1
                        else:bad+=1
                    except RuntimeError:bad+=1
                end=time.monotonic()
                samples.append((1000*(end-scheduled),good,bad,end>t+1, good if end-scheduled<=SLO/1000 else 0))
            return samples
        fs=[self.pool.submit(work,w) for w in range(4)]
        res=[a for f in fs for a in f.result()]
        time.sleep(max(0.,t+1-time.monotonic()))
        delta=cpu(self.p)-c0; after=info(self.stats)
        lats=sorted(a[0] for a in res); good=sum(a[1] for a in res);bad=sum(a[2] for a in res)
        useful=sum(a[4] for a in res)
        p95=lats[math.ceil(.95*len(lats))-1]
        # Counter feedback uses actual monotone differences, normalized by verified work.
        # Exclude unqualified gauges and general operation/network volume (fixed trace).
        counters={k:(after[k]-pre[k])/max(1,good) for k in set(pre)&set(after)
                  if after[k]>=pre[k] and re.search(r'total|count|calls|commands|bytes|usec',k,re.I)
                  and re.search(r'queue|batch|pipeline|squash|yield|throttl|schedule|memory|defrag|garbage|preempt',k,re.I)}
        return {'offered':good+bad,'work':useful,'verified':good,'errors':bad,'fail':bad/max(1,good+bad),
            'p95':p95,'pending':sum(a[3] for a in res),'pods':len(res),'nodes':1,'power_w':0,
            'cpu_s':delta,'elapsed_s':time.monotonic()-t,
            'signals':{'p95_ms':p95,'cpu_per_verified':delta/max(1,good),'useful_fraction':useful/max(1,good),'pending_fraction':sum(a[3] for a in res)/len(res),**counters}}
def interrupt(signum,frame):raise KeyboardInterrupt('interrupted')
signal.signal(signal.SIGTERM,interrupt)
def stop(p,log):
    p.terminate()
    try:p.wait(timeout=10)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    log.close()
def check_correct(s):
    if s['errors'] or s['verified']!=s['offered']:raise RuntimeError('verification failed')
def discover():
    docs,manual=S.manual(BIN);pathlib.Path('vendor-manual.txt').write_text(manual)
    p,log=start(PORT);c=Conn(PORT);l=Load(PORT,p,'commission')
    try:
        def measure():
            s=l.measure();check_correct(s);return s
        measure()
        def checkpoint(records):R['discovery']=records;save()
        records,active=S.commission(c,docs,measure,checkpoint)
        R['qualified_fields']=active;R['config_count']=len(records);save()
        print('COMMISSION',json.dumps({'discovered':len(records),'states':{x:sum(r['status']==x for r in records) for x in sorted({r['status'] for r in records})},'active':active}),flush=True)
        return active
    finally:l.close();c.close();stop(p,log)
def run_arm(pair,mode,active):
    port=PORT+1+2*pair+(mode=='omni');p,log=start(port);c=Conn(port);l=Load(port,p,'holdout')
    arm={'samples':[],'writes':[],'events':[],'handback':{}};R['arms'][f'{pair+1}:{mode}']=arm
    mapping=active if mode=='omni' else {}
    try:
        # Fresh discovery and exact original-value verification from target; commissioning is independent of holdout.
        if mapping:
            native=S.live(c)
            for k,steps in mapping.items():
                if k not in native or not S.same(native[k],steps[0]):raise RuntimeError('configuration drift '+k)
        ms=[{'id':k,'part':'body','silo':'resp','max_more':int(1 in v),'max_less':int(-1 in v)} for k,v in mapping.items()]
        brain=Brain(ms,{'tick_s':1.,'settle_s':2.,'settle_floor_s':2.,'settle_cap_s':10.,'batch_ticks':2,'batches':4,'slo_ms':SLO,'recheck_s':1800.})
        check_correct(l.measure())
        prior_ctl=0.
        for i in range(TICKS):
            sample=l.measure();check_correct(sample);sample['t']=i+1;arm['samples'].append(sample)
            if mode=='omni':
                if i==TICKS-36:
                    for m in brain.ms:m['max_more']=m['max_less']=0
                # Real server CPU seconds + previous same-arm decision/executor CPU, per useful operation inside Brain.
                sample['resource_costs']={'cpu_seconds':sample['cpu_s']+prior_ctl}
                t0=time.process_time();dec=brain.tick(sample)
                for k,d in dec['writes']:
                    S.apply(c,k,mapping[k][d]);arm['writes'].append({'t':i+1,'field':k,'depth':d,'readback':S.get(c,k)})
                prior_ctl=time.process_time()-t0;sample['controller_cpu_s']=prior_ctl
                for e in dec['events']:arm['events'].append({'t':i+1,**e})
                if dec['events']:print(pair,mode,i+1,dec['events'],flush=True)
            if (i+1)%10==0:print(pair,mode,i+1,'useful',sample['work'],'p95',sample['p95'],'CPU',sample['cpu_s'],flush=True)
            save()
        arm['unfinished']=brain.trial is not None
        arm['summary']={'offered':sum(x['offered'] for x in arm['samples']),
            'verified':sum(x['verified'] for x in arm['samples']),'useful':sum(x['work'] for x in arm['samples']),
            'errors':sum(x['errors'] for x in arm['samples']),'mean_window_p95_ms':statistics.mean(x['p95'] for x in arm['samples']),
            'server_cpu_s':sum(x['cpu_s'] for x in arm['samples']),
            'controller_cpu_s':sum(x.get('controller_cpu_s',0) for x in arm['samples']),
            'elapsed_s':sum(x['elapsed_s'] for x in arm['samples'])}
    finally:
        try:
            for k,steps in mapping.items():
                try:S.apply(c,k,steps[0]);arm['handback'][k]=S.get(c,k)
                except Exception as e:R['errors'].append('handback '+k+':'+repr(e))
        finally:l.close();c.close();stop(p,log);save()
def main():
    global TICKS
    active=discover()
    TICKS=max(TICKS,36+30*len(active))
    R['ticks_per_arm']=TICKS;save()
    # No active response is a valid abstention outcome, not fabricated wires or gains.
    for pair in range(REPS):
        for mode in (('native','omni') if pair%2==0 else ('omni','native')):
            run_arm(pair,mode,active)
    R['qualification']={}
    for i in range(1,REPS+1):
        n=R['arms'][f'{i}:native'];a=R['arms'][f'{i}:omni']
        evaluated={m for e in a['events'] if e['kind'] in ('keep','refuse','step stays','pulled back') for m in e['muscles']}
        R['qualification'][str(i)]={'matched_offered':n['summary']['offered']==a['summary']['offered'],
            'correctness':n['summary']['errors']==a['summary']['errors']==0,
            'all_active_judged':set(active)<=evaluated,'trial_finished':not a['unfinished'],
            'all_restored':set(a['handback'])==set(active) and all(S.same(a['handback'][k],v[0]) for k,v in active.items()),
            'actual_governor_actuation':bool(a['writes']),'all_discovered_audited':R['config_count']==len(R['discovery'])}
    R['engineering_pass']=bool(active) and not R['errors'] and all(all(x.values()) for x in R['qualification'].values())
    save();print(json.dumps({'qualification':R['qualification'],'arms':{k:v['summary'] for k,v in R['arms'].items()},'engineering_pass':R['engineering_pass']},indent=2),flush=True)
    return 0 if R['engineering_pass'] else 1
if __name__=='__main__':sys.exit(main())
