# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Actual RESP target commissioning and matched fresh-process evaluation; no preset field names."""
import sys, os, re, json, time, math, pathlib, hashlib, statistics, signal, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain
from resp_sandbox_v28 import Conn,start,enc,BIN,HARNESS
import resp_selfwire_v28 as S
OUT=pathlib.Path(os.environ.get('OMNI_RECEIPT','receipt.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
PORT=16379
CLIENTS=8
SCALE=1
SCALES=(1,2,4,8,12,16,24,32,48,64,96,128)
CPU_TARGET=.9
CPU_READER=set()
WINDOWS=2
SLO=50.
REPS=int(os.environ.get('OMNI_QUAL_PAIRS','2'))
TICKS=int(os.environ.get('OMNI_QUAL_TICKS','120'))
assert REPS>=2 and TICKS>=75
R={'scope':'isolated non-production qualification; not a production authorization','source':os.environ.get('GITHUB_SHA'),
   'run':os.environ.get('GITHUB_RUN_ID'),'energy_measured':False,'discovery':[],'arms':{},'errors':[]}
def save():
    tmp=OUT.with_suffix('.tmp');tmp.write_text(json.dumps(R,indent=2,allow_nan=False));tmp.replace(OUT)
def cpu(p):
    # Monotonic scheduler runtime in nanoseconds, summed over every thread of the server
    # (/proc/<pid>/task/*/schedstat, first field). Dragonfly keeps a fixed thread pool, so no
    # thread's time is lost between two readings. Iteration 3 read utime+stime in clock ticks
    # (10 ms each), too coarse for the 1 s windows the screen compares. Same reader in every arm.
    # A kernel without scheduler statistics reports zeros there; then fall back to clock ticks,
    # and the reader actually used is written into the receipt.
    total=0
    for t in pathlib.Path(f'/proc/{p.pid}/task').iterdir():
        try:total+=int((t/'schedstat').read_text().split()[0])
        except (OSError,ValueError,IndexError):pass
    if total>0:
        CPU_READER.add('schedstat ns, all server threads');return total/1e9
    CPU_READER.add('utime+stime clock ticks (schedstat unavailable)')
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
        expected=b''.join(b'+OK\r\n' if a[0]=='SET' else b'$%d\r\n'%len(ops[q-1][2].encode())+ops[q-1][2].encode()+b'\r\n' for q,a in enumerate(ops))
        bursts.append((b''.join(enc(*a) for a in ops),expected,len(ops)))
    return bursts
TRACES={x:[trace(x,w) for w in range(CLIENTS)] for x in ('commission','holdout')}
R['trace_sha256']={p:hashlib.sha256(b''.join(b[0] for w in t for b in w)).hexdigest() for p,t in TRACES.items()}
R['workload']={'clients':CLIENTS,'base_bursts_per_client':40,'commission_and_holdout_distinct':True,'deadline_ms':SLO,
               'latency':'scheduled burst release through last verified response','pending':'bursts outstanding at nominal end of window'}
class Load:
    def __init__(self,port,p,profile):
        self.p=p;self.profile=profile;self.clients=[Conn(port) for _ in range(CLIENTS)]
        self.stats=Conn(port); self.pool=ThreadPoolExecutor(max_workers=CLIENTS)
    def close(self):
        self.pool.shutdown(wait=True)
        for c in self.clients+[self.stats]:c.close()
    def measure(self,scale=None):
        scale=SCALE if scale is None else scale
        pre=info(self.stats); c0=cpu(self.p); client0=time.process_time(); t=time.monotonic()+.03
        def work(w):
            c=self.clients[w]; samples=[]
            for i,(payload,expected,count) in enumerate(TRACES[self.profile][w]*scale):
                scheduled=t+(i//4)*.1/scale+(i%4)*.005/scale+w*.0003
                time.sleep(max(0.,scheduled-time.monotonic()))
                c.s.sendall(payload)
                # Fast exact byte-for-byte response checking, including all SET/GET replies.
                # No Python per-command parsing bottleneck. One bounded receive per chunk.
                buf=bytearray()
                while len(buf)<len(expected):
                    part=c.s.recv(min(65536,len(expected)-len(buf)))
                    if not part:raise RuntimeError('connection closed before verified response')
                    buf.extend(part)
                good=count if buf==expected else 0;bad=count-good
                end=time.monotonic()
                samples.append((1000*(end-scheduled),good,bad,end>t+1, good if end-scheduled<=SLO/1000 else 0))
            return samples
        fs=[self.pool.submit(work,w) for w in range(CLIENTS)]
        res=[a for f in fs for a in f.result()]
        time.sleep(max(0.,t+1-time.monotonic()))
        delta=cpu(self.p)-c0; after=info(self.stats)
        lats=sorted(a[0] for a in res); good=sum(a[1] for a in res);bad=sum(a[2] for a in res)
        useful=sum(a[4] for a in res)
        p95=lats[math.ceil(.95*len(lats))-1]
        tails={f'p{k}':lats[math.ceil(q*len(lats))-1] for k,q in (('50',.5),('99',.99),('999',.999),('9999',.9999))}
        tails['max']=lats[-1]
        hist={}
        for x in lats:
            b=bucket(x);hist[b]=hist.get(b,0)+1
        # Counter feedback uses actual monotone differences, normalized by verified work.
        # Exclude unqualified gauges and general operation/network volume (fixed trace).
        counters={k:(after[k]-pre[k])/max(1,good) for k in set(pre)&set(after)
                  if after[k]>=pre[k] and re.search(r'total|count|calls|commands|bytes|usec',k,re.I)
                  and re.search(r'queue|batch|pipeline|squash|yield|throttl|schedule|memory|defrag|garbage|preempt',k,re.I)}
        return {'offered':good+bad,'work':useful,'verified':good,'errors':bad,'fail':bad/max(1,good+bad),
            'p95':p95,'latency_ms':tails,'hist':hist,'pending':sum(a[3] for a in res),'pods':len(res),'nodes':1,'power_w':0,
            'cpu_s':delta,'load_generator_cpu_s':time.process_time()-client0,'elapsed_s':time.monotonic()-t,
            'signals':{'p95_ms':p95,'cpu_per_verified':delta/max(1,good),'useful_fraction':useful/max(1,good),'pending_fraction':sum(a[3] for a in res)/len(res),**counters}}
# Burst latency histogram, log buckets 1% wide from 1 microsecond: pooled over a whole arm it gives the arm's P50 to
# P99.99 and its maximum over every burst (a burst: one pipelined send of 32 to 320 commands, timed from its scheduled
# release to its last verified reply). The receipt keeps the counts, not each of the million readings.
def bucket(ms):
    return max(0,int(math.log(max(ms*1000.,1.))/math.log(1.01)))
def pooled(samples):
    h={}
    for x in samples:
        for b,n in x.get('hist',{}).items():h[int(b)]=h.get(int(b),0)+n
    total=sum(h.values())
    if not total:return {}
    out={};acc=0;want=[('p50',.5),('p95',.95),('p99',.99),('p999',.999),('p9999',.9999)];i=0
    for b in sorted(h):
        acc+=h[b]
        while i<len(want) and acc>=want[i][1]*total:
            out[want[i][0]]=round(1.01**(b+1)/1000.,4);i+=1
    out['max']=round(max(x['latency_ms']['max'] for x in samples if 'latency_ms' in x),4);out['bursts']=total
    return out
def interrupt(signum,frame):raise KeyboardInterrupt('interrupted')
signal.signal(signal.SIGTERM,interrupt)
def stop(p,log):
    p.terminate()
    try:p.wait(timeout=10)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    log.close()
def check_correct(s):
    if s['errors'] or s['verified']!=s['offered']:raise RuntimeError('verification failed')
def calibrate():
    global SCALE
    p,log=start(PORT+30);l=Load(PORT+30,p,'commission')
    try:
        R['pressure_calibration']=[]
        # Iteration 3 stopped at scale 12 with the server at 0.60 CPU-s/s, short of its own 0.9 target,
        # so no setting was ever near its limit. Keep climbing until the target is met or the load
        # stops being safe (a miss, a pending burst or a deadline breach); the last safe scale is used.
        for scale in SCALES:
            try:
                x=l.measure(scale);check_correct(x)
            except Exception as e:
                R['pressure_calibration'].append({'scale':scale,'error':repr(e)});save();break
            safe=x['work']>=.99*x['offered'] and x['pending']==0 and x['p95']<=SLO
            R['pressure_calibration'].append({'scale':scale,'safe':safe,'sample':x});save()
            if not safe:break
            SCALE=scale
            if x['cpu_s']/max(.001,x['elapsed_s'])>=CPU_TARGET:break
        if not any(x.get('safe') for x in R['pressure_calibration']):
            R['stop_reason']='native pressure calibration found no safe load';save();raise RuntimeError(R['stop_reason'])
        R['workload']['scale']=SCALE
        R['workload']['cpu_reader']=sorted(CPU_READER)
        R['workload']['calibration_target_server_cpu_s_per_s']=CPU_TARGET
        R['workload']['pressure_target_met']=any(x.get('safe') and x['sample']['cpu_s']/max(.001,x['sample']['elapsed_s'])>=CPU_TARGET for x in R['pressure_calibration'])
        R['workload']['schedule']='eight concurrent clients, deterministic burst pattern repeated scale times per second'
        save();print('CALIBRATION',json.dumps(R['pressure_calibration']),flush=True)
    finally:l.close();stop(p,log)
def agg(xs):
    for x in xs:check_correct(x)
    s=dict(xs[0]);s['windows']=xs
    for key in ('offered','work','verified','errors','pending','pods','cpu_s','elapsed_s','load_generator_cpu_s'):s[key]=sum(x[key] for x in xs)
    s['p95']=statistics.mean(x['p95'] for x in xs)
    s['hist']={};[s['hist'].__setitem__(b,s['hist'].get(b,0)+n) for x in xs for b,n in x['hist'].items()]
    s['latency_ms']={k:max(x['latency_ms'][k] for x in xs) for k in xs[0]['latency_ms']}
    s['signals']={k:statistics.mean(x['signals'][k] for x in xs) for k in set.intersection(*(set(x['signals']) for x in xs))}
    return s
TRIALS=[0]
def trial(over):
    """A fresh server started with these start-up overrides, one unscored warm-up window, WINDOWS scored windows, stopped.
    Ports rotate so a closing socket never blocks the next start."""
    TRIALS[0]+=1;port=PORT+40+TRIALS[0]%16
    p,log=start(port,over);l=Load(port,p,'commission')
    try:
        l.measure()
        s=agg([l.measure() for _ in range(WINDOWS)])
        s['started_with']={k:S.flag_value(p.pid,k,v) for k,v in over.items()}
        return s
    finally:l.close();stop(p,log)
def restart_commission(live_names,manual_text):
    """Restart wires: the start-up settings the vendor's help lists and the running server does not let be changed.
    Restart shams first (fresh processes, nothing changed) must pass silent; if not, longer windows (to 8)."""
    global WINDOWS
    R['restart_noise_floor']=[]
    for w in sorted({WINDOWS,min(8,2*WINDOWS),8}):
        WINDOWS=w;trials=S.sham_restart(trial)
        clean=all(t['safe'] and not t['response'] for t in trials)
        R['restart_noise_floor'].append({'windows':w,'clean':clean,'trials':trials});save()
        print('RESTART NOISE',json.dumps({'windows':w,'clean':clean,'flags':[(sorted(t['response']),t['safe']) for t in trials]}),flush=True)
        if clean:break
    else:
        R['restart_stop']='restart shams not silent at 8 windows; restart wires not judged';save();return {}
    flags=S.startup_flags(manual_text);R['startup_flags_listed']=len(flags)
    def checkpoint(records):R['restart_discovery']=records;save()
    records,active=S.commission_restart(flags,live_names,HARNESS,trial,checkpoint)
    R['restart_qualified']=active;save()
    print('RESTART COMMISSION',json.dumps({'listed':len(flags),'judged':len(records),
          'states':{x:sum(r['status']==x for r in records) for x in sorted({r['status'] for r in records})},'active':active}),flush=True)
    return active
def noise_floor(measure):
    # Before any real setting is judged, sham probes (nothing written) must pass the same screen:
    # no response and safe on all three. If not, measure longer (2, 4, 8 one-second windows per
    # phase); if 8 is still noisy, step the load down one calibrated scale and try again (two steps
    # at most). The windows and scale that pass are used for every real probe. No threshold changes.
    global WINDOWS,SCALE
    R['noise_floor']=[]
    safe_scales=[x['scale'] for x in R.get('pressure_calibration',[]) if x.get('safe') and x['scale']<=SCALE]
    for scale in sorted(safe_scales,reverse=True)[:3]:
        SCALE=scale
        for w in (2,4,8):
            WINDOWS=w;trials=S.sham(measure)
            clean=all(t['safe'] and not t['response'] for t in trials)
            R['noise_floor'].append({'scale':scale,'windows':w,'clean':clean,'trials':trials});save()
            print('NOISE',json.dumps({'scale':scale,'windows':w,'clean':clean,
                  'flags':[(sorted(t['response']),t['safe']) for t in trials]}),flush=True)
            if clean:
                R['workload']['scale']=SCALE;R['workload']['windows_per_phase']=WINDOWS;save()
                return True
    R['stop_reason']='sham probes not silent at any tested load and window count; the screen cannot separate a setting from noise here'
    save();return False
def discover():
    docs,manual=S.manual(BIN);pathlib.Path('vendor-manual.txt').write_text(manual)
    p,log=start(PORT);c=Conn(PORT);l=Load(PORT,p,'commission')
    try:
        def measure():
            return agg([l.measure() for _ in range(WINDOWS)])
        measure()
        if not noise_floor(measure):
            R['config_count']=0;save()
            print('COMMISSION',json.dumps({'discovered':0,'stop':R['stop_reason']}),flush=True)
            return {}
        def checkpoint(records):R['discovery']=records;save()
        records,active=S.commission(c,docs,measure,checkpoint)
        R['qualified_fields']=active;R['config_count']=len(records);save()
        print('COMMISSION',json.dumps({'discovered':len(records),'states':{x:sum(r['status']==x for r in records) for x in sorted({r['status'] for r in records})},'active':active}),flush=True)
        live_names=set(S.live(c))
    finally:l.close();c.close();stop(p,log)
    restart=restart_commission(live_names,manual)
    return {**active,**{'flag:'+k:v for k,v in restart.items()}}
def run_arm(pair,mode,active):
    """One measured arm on the holdout trace. Live wires are written with CONFIG SET. A restart wire ('flag:<name>') is
    written by restarting the server with the new start-up value: the live wires' current values are put back on the new
    process, its start-up CPU is added to that tick's server CPU, and the restart's wall time is charged as lost work on
    that tick (useful work scaled by elapsed/(elapsed+downtime), the same share counted as failed): a restart is never
    free. The hand-back restarts the server native and checks its command line."""
    port=PORT+1+2*pair+(mode=='omni');p,log=start(port);c=Conn(port);l=Load(port,p,'holdout')
    arm={'samples':[],'writes':[],'events':[],'handback':{},'restarts':0,'downtime_s':0.,'restart_cpu_s':0.,
         'restart_mode':'handover: new process started first, clients moved between windows, old stopped; no state copied (stateless trace)'}
    R['arms'][f'{pair+1}:{mode}']=arm
    mapping=active if mode=='omni' else {}
    live={k:v for k,v in mapping.items() if not k.startswith('flag:')}
    flags={k[5:]:v for k,v in mapping.items() if k.startswith('flag:')}
    live_now={k:v[0] for k,v in live.items()};over={}
    ports=[port,port+100]
    def restart():
        # A handover, as a replica promotion does it: the new process starts on the other port with the new start-up
        # value (and the live wires' current values) while the old one still serves; between two windows the clients move
        # to it; then the old one stops. Charged: the clients' switch time as downtime, the new process's start-up CPU.
        # The trace keeps no data across bursts, so no state is copied; a store holding data would need a replica sync
        # first, whose cost this sandbox does not measure (written in the receipt).
        nonlocal p,log,c,l
        ports.reverse();np_,nlog=start(ports[0],{k:v for k,v in over.items()});nc=Conn(ports[0])
        for k,v in live_now.items():
            if not S.same(v,live[k][0]):S.apply(nc,k,v)
        boot=cpu(np_)
        t=time.monotonic();l.close();c.close()
        nl=Load(ports[0],np_,'holdout');down=time.monotonic()-t
        stop(p,log);p,log,c,l=np_,nlog,nc,nl
        arm['restarts']+=1;arm['downtime_s']+=down;arm['restart_cpu_s']+=boot
        return down,boot
    try:
        if live:
            native=S.live(c)
            for k,steps in live.items():
                if k not in native or not S.same(native[k],steps[0]):raise RuntimeError('configuration drift '+k)
        for k,steps in flags.items():
            if not S.same(str(S.flag_value(p.pid,k,steps[0])),steps[0]):raise RuntimeError('start-up drift '+k)
        ms=[{'id':k,'part':'body','silo':'resp','max_more':int(1 in v),'max_less':int(-1 in v)} for k,v in mapping.items()]
        brain=Brain(ms,{'tick_s':1.,'settle_s':2.,'settle_floor_s':2.,'settle_cap_s':10.,'batch_ticks':2,'batches':4,'slo_ms':SLO,'recheck_s':1800.})
        check_correct(l.measure())
        prior_ctl=0.;clock=time.monotonic();charge=None
        for i in range(TICKS):
            sample=l.measure();check_correct(sample);sample['t']=time.monotonic()-clock
            if charge:
                down,boot=charge;charge=None;share=sample['elapsed_s']/(sample['elapsed_s']+down)
                sample['raw']={'work':sample['work'],'fail':sample['fail'],'cpu_s':sample['cpu_s']}
                sample['work']=int(sample['work']*share);sample['fail']=max(sample['fail'],1-share)
                sample['cpu_s']+=boot;sample['restart_charged']={'downtime_s':down,'startup_cpu_s':boot}
            arm['samples'].append(sample)
            if mode=='omni':
                if i==TICKS-36:
                    for m in brain.ms:m['max_more']=m['max_less']=0
                # Real server CPU seconds + previous same-arm decision/executor CPU, per useful operation inside Brain.
                sample['resource_costs']={'cpu_seconds':sample['cpu_s']+prior_ctl}
                t0=time.process_time();dec=brain.tick(sample);again=False
                for k,d in dec['writes']:
                    if k.startswith('flag:'):
                        f=k[5:];v=flags[f][d]
                        if S.same(v,flags[f][0]):over.pop(f,None)
                        else:over[f]=v
                        again=True;arm['writes'].append({'t':i+1,'field':k,'depth':d,'restart':True})
                    else:
                        S.apply(c,k,mapping[k][d]);live_now[k]=mapping[k][d]
                        arm['writes'].append({'t':i+1,'field':k,'depth':d,'readback':S.get(c,k)})
                if again:
                    charge=restart()
                    for w in arm['writes']:
                        if w.get('restart') and 'readback' not in w:
                            f=w['field'][5:];w['readback']=S.flag_value(p.pid,f,flags[f][0])
                prior_ctl=time.process_time()-t0;sample['controller_cpu_s']=prior_ctl
                for e in dec['events']:arm['events'].append({'t':i+1,**e})
                if dec['events']:print(pair,mode,i+1,dec['events'],flush=True)
            if (i+1)%10==0:print(pair,mode,i+1,'useful',sample['work'],'p95',sample['p95'],'CPU',sample['cpu_s'],flush=True)
            save()
        arm['unfinished']=brain.trial is not None
        el=sum(x['elapsed_s'] for x in arm['samples'])
        arm['summary']={'offered':sum(x['offered'] for x in arm['samples']),
            'verified':sum(x['verified'] for x in arm['samples']),'useful':sum(x['work'] for x in arm['samples']),
            'errors':sum(x['errors'] for x in arm['samples']),'mean_window_p95_ms':statistics.mean(x['p95'] for x in arm['samples']),
            'server_cpu_s':sum(x['cpu_s'] for x in arm['samples']),
            'controller_cpu_s':sum(x.get('controller_cpu_s',0) for x in arm['samples']),
            'load_generator_cpu_s':sum(x['load_generator_cpu_s'] for x in arm['samples']),
            'elapsed_s':el,'restarts':arm['restarts'],'downtime_s':arm['downtime_s'],
            'useful_per_wall_s':sum(x['work'] for x in arm['samples'])/max(1e-9,el+arm['downtime_s']),
            'burst_latency_ms':pooled(arm['samples']),
            'pending_bursts':sum(x['pending'] for x in arm['samples'])}
    finally:
        try:
            if over:
                over.clear();restart()
            for f,steps in flags.items():arm['handback']['flag:'+f]=S.flag_value(p.pid,f,steps[0])
            for k,steps in live.items():
                try:S.apply(c,k,steps[0]);arm['handback'][k]=S.get(c,k)
                except Exception as e:R['errors'].append('handback '+k+':'+repr(e))
        except Exception as e:R['errors'].append('handback restart:'+repr(e))
        finally:l.close();c.close();stop(p,log);save()
def main():
    global TICKS
    calibrate()
    active=discover()
    # Each wire's trial takes about 27 ticks (A, B, A of 9) and the brain waits about 24 more before the next one (run
    # 53043745824: trials at ticks 1 and 52, verdicts at 28 and 79); with 30 ticks a wire, the third qualified wire never
    # had its turn before the last 36 ticks, where wires are frozen native. 60 ticks a wire lets every one be judged.
    TICKS=max(TICKS,36+60*len(active))
    R['ticks_per_arm']=TICKS;save()
    # Stop at commissioning failure; no more wasted native-versus-native holdout runs.
    if not active:
        R['engineering_pass']=False;R.setdefault('stop_reason','no response-qualified controls; no enhancement arms executed')
        save();print(R['stop_reason'],flush=True);return 2   # ran cleanly; nothing qualified (a verdict, not a crash)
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
    R['cpu_reader']=sorted(CPU_READER);save()
    if R['errors']:return 1                   # a hand-back or other execution error: the run is broken
    return 0 if R['engineering_pass'] else 2  # 2: ran and restored cleanly, qualification not met
if __name__=='__main__':sys.exit(main())
