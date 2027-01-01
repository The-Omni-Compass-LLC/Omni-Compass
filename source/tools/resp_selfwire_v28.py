# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Generic disposable RESP qualification. Never connects to an external server."""
import re, math, statistics, subprocess, pathlib, time
from decimal import Decimal, InvalidOperation
from tools import unseen_v28 as U

# Risk classes, NOT a product or field allowlist. Unknown meaning fails closed.
PROTECTED = re.compile(r'auth|password|credential|secret|tls|ssl|cert|acl|security|'
    r'listen|bind|port|address|network interface|keepalive|\btcp\b|replic|migration|cluster|master|'
    r'snapshot|persist|backup|rdb|journal|disk|tiered|offload|storage|'
    r'evict|expir|delete|flushall|flushdb|flush (?:all|the database|keys|data)|data loss|deadlock|oom|out.of.memory|'
    r'logging|log level|debug|profil|telemetry|monitor|tracking|'
    r'fail|timeout|retry|recover|heartbeat|script|lua|interpreter|'
    r'cuckoo|bloom|search|index|compression|serialization|'
    r'initial|startup|immutable|restart|experimental',re.I)
# For restart wires the setting is a start-up one by construction, so those words are not a risk class there; every other
# class stays protected (security, persistence, replication, eviction, logging, scripts, timeouts, experimental...).
PROTECTED_RESTART = re.compile(PROTECTED.pattern.replace('initial|startup|immutable|restart|experimental','experimental')
    +r'|\baof\b|append.only|\blog|warning',re.I)   # persistence files and log/warning settings: never tuned by restart
FUNC = re.compile(r'capacity|concurren|parallel|thread|worker|batch|pipeline|queue|buffer|'
    r'scheduler|schedule|budget|yield|throttl|limit|rate|poll|sleep|throughput|'
    r'request|connection|client|memory|size|latency|performance|process|utili[sz]ation|command|operation|count',re.I)
NUM = re.compile(r'^\d+(?:\.\d+)?$')

def manual(binary):
    r=subprocess.run([binary,'--helpfull'],capture_output=True,text=True,timeout=20)
    s=re.sub(r'\x1b\[[0-9;]*m','',r.stdout+'\n'+r.stderr)
    entries={}
    for match in re.finditer(r'^\s*--([\w.\-]+)\s+\((.*?)\);\s*default:',s,re.M|re.S):
        entries[match[1]]=' '.join(match[2].split())[:1000]
    return entries,s

def live(c):
    a=c.cmd('CONFIG','GET','*')
    if len(a)%2 or len(set(a[::2]))!=len(a)//2: raise RuntimeError('invalid live table')
    return dict(zip(a[::2],a[1::2]))

def get(c,k):
    a=c.cmd('CONFIG','GET',k)
    if len(a)!=2 or a[0].lower()!=k.lower(): raise RuntimeError('invalid readback '+k)
    return a[1]

def same(a,b):
    try: return Decimal(a)==Decimal(b)
    except InvalidOperation: return a==b

def apply(c,k,v):
    if c.cmd('CONFIG','SET',k,v)!='OK' or not same(get(c,k),str(v)):
        raise RuntimeError('write/readback failed: '+k)

def bounds(v,desc,fraction=Decimal(".05")):
    # Small perturbation within positive domain, and explicit percentage/proportion bounds.
    n=Decimal(v)
    if n<=0: return None
    integer='.' not in v
    step=max(Decimal(1), (n*fraction).to_integral_value()) if integer else n*fraction
    low=max(Decimal(1) if integer else n/2,n-step); high=n+step
    if re.search(r'probability|percentage|percent',desc,re.I):
        high=min(high,Decimal(100) if n>1 or integer else Decimal(1))
    elif re.search(r'ratio|fraction|share',desc,re.I) and n<=1:
        high=min(high,Decimal(1))
    return {str(d):format(x,'f') for d,x in [(-1,low),(0,n),(1,high)] if x>0}

UP=(Decimal('1.05'),Decimal('1.25'),Decimal(2),Decimal(4),Decimal(10))
DOWN=(Decimal('0.95'),Decimal('0.8'),Decimal('0.5'),Decimal('0.25'),Decimal('0.1'))
ZERO_OFF=re.compile(r'0 (?:means|to) disabl|0 disables|0 means off|set to 0 to disable',re.I)

def ladder(v,k,desc):
    """The values a probe may try, in escalation order, per side. A switch (true/false) tries its other state. A number
    tries x1.25, x2, x4, x10 up and x0.8, x0.5, x0.25, x0.1 down (the setting's own scale; a response at a small step
    stops the climb), capped by documented percentage/ratio bounds. A setting at 0 ("if non-zero ...") tries small
    positive values on its unit's scale (microseconds 10..1000; counts 1, 2, 4, 8, 16, 64). Where the vendor writes that 0
    turns the feature off, 0 is the last rung down."""
    if v.lower() in ('true','false'): return {'1':['false' if v.lower()=='true' else 'true']}
    if not NUM.fullmatch(v): return None
    n=Decimal(v); integer='.' not in v; off=bool(ZERO_OFF.search(desc))
    cap=None
    if re.search(r'probability|percentage|percent',desc,re.I): cap=Decimal(100) if n>1 or integer else Decimal(1)
    elif re.search(r'ratio|fraction|share',desc,re.I) and n<=1: cap=Decimal(1)
    if n==0:
        base=(10,50,200,1000) if re.search(r'usec|_us\b|microsecond',k+' '+desc,re.I) else (1,2,4,8,16,64)
        up=[Decimal(b) for b in base]; down=[]
    else:
        up=[n*f for f in UP]; down=[n*f for f in DOWN]+([Decimal(0)] if off else [])
        if integer: up=[max(x.to_integral_value(),n+1) for x in up]; down=[x.to_integral_value() for x in down]
    # Explicit documented numerical intervals override the exploratory ladder. No guessing
    # a range from a bare number in prose. Unrecognized grammar remains an open qualification gap.
    declared=re.search(r"\b(?:allowed|range(?:\s+is)?)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*(?:to|\.\.)\s*(\d+(?:\.\d+)?)\b",desc,re.I)
    floor=None
    if declared:
        floor,limit=map(Decimal,declared.groups())
        cap=min(cap,limit) if cap is not None else limit
        if not floor<=n<=cap:return None
    if cap is not None: up=[min(x,cap) for x in up]
    if floor is not None: down=[max(x,floor) for x in down]
    if integer:
        if cap is not None: up=[x.to_integral_value(rounding='ROUND_FLOOR') for x in up]
        if floor is not None: down=[x.to_integral_value(rounding='ROUND_CEILING') for x in down]
    out={}
    for side,xs in (('1',up),('-1',down)):
        rung=[]
        for x in xs:
            t=format(x,'f') if integer else format(x.normalize(),'f')
            if (x>0 or (side=='-1' and off)) and (floor is None or x>=floor) and (cap is None or x<=cap) and ((x>n) if side=='1' else (x<n)) and not same(t,v) and t not in rung: rung.append(t)
        if rung: out[side]=rung
    return out or None

def classify(k,v,desc,protected=PROTECTED):
    record={'field':k,'description':desc,'status':'unqualified'}
    why=U.set_aside(k,'number')
    if protected.search(k+' '+desc): return record|{'reason':'protected semantic class'}
    if not desc: return record|{'reason':'no matching vendor documentation'}
    if why: return record|{'reason':why}
    kind=U.kind_of(k,desc)
    switch=v.lower() in ('true','false')
    if not switch and not kind: return record|{'reason':'no supported functional classification'}
    if not FUNC.search(k+' '+desc): return record|{'reason':'no supported functional classification'}
    if not switch and not NUM.fullmatch(v): return record|{'reason':'nonpositive/non-numeric or unknown type/units'}
    if re.search(r'\benum\b|one of',desc,re.I): return record|{'reason':'enumerated choices; no ordered range'}
    rungs=ladder(v,k,desc)
    if not rungs: return record|{'reason':'no value to try inside documented bounds'}
    direction=U.direction(k)
    return record|{'status':'candidate','native':v,'role':kind or 'switch','direction_hypothesis':direction,'rungs':rungs,
                   'bounds':{side:xs[0] for side,xs in rungs.items()}}

# Relative floor of the response screen. 8% unless the caller calibrates it: a harness sets the smallest floor at which
# sham probes (nothing written) stay silent on its machine, so a real change of a few percent can register.
REL_FLOOR=.08
RATE_METRICS=('p95_ms','cpu_per_verified','useful_fraction','pending_fraction','work_rate')

def signal(a,b,c,field,desc):
    # Screening, NOT evidence of a performance gain. Conservative two-sided excursion beyond
    # both native readings plus a floor; record all metrics regardless of sign.
    out={}
    words=set(U.split_words(field))|set(re.findall(r'[a-z]{4,}',desc.lower()))
    for metric in (set(a)&set(b)&set(c)):
        if metric not in RATE_METRICS and not (words & set(U.split_words(metric))):continue
        x,y,z=a[metric],b[metric],c[metric]
        if not all(math.isfinite(t) for t in (x,y,z)): continue
        floor=1e-9 if metric!='p95_ms' else .02
        threshold=max(floor,REL_FLOOR*max(abs(x),abs(z)),2*abs(x-z))
        if y<min(x,z)-threshold or y>max(x,z)+threshold:
            out[metric]={'A1':x,'B':y,'A2':z,'screening_threshold':threshold}
    return out

def safe(a,b,z):
    # The probe window B against its two native neighbours. Errors and lost work keep their fixed
    # bars. The pending-burst bar allows the native windows' own spread (as the response screen
    # allows 2|A1-A2|): at load, bursts still in flight at a window's edge vary between identical
    # native windows, and a fixed +1 read that edge noise as harm (iteration 3: an idle client cap
    # of 64,000 with 9 clients connected was marked unsafe).
    if any(x.get('telemetry_valid',True) is not True for x in (a,b,z)): return False
    required=('errors','p95','pending','work')
    if any(not isinstance(x.get(k),(int,float)) or not math.isfinite(x[k]) or x[k]<0
           for x in (a,b,z) for k in required): return False
    if min(x['work'] for x in (a,b,z))<=0 or min(x['p95'] for x in (a,b,z))<=0: return False
    return (b['errors']==0 and b['p95']<=max(50.,2*max(a['p95'],z['p95']))
            and b['pending']<=max(a['pending'],z['pending'])+max(1,2*abs(a['pending']-z['pending']))
            and b['work']>=min(a['work'],z['work'])-max(.01*min(a['work'],z['work']),2*abs(a['work']-z['work'])))

def sham(measure,rounds=3):
    # Sham probes: A/B/A with nothing written in B. The screen must stay silent and safe on every
    # one; a response or an unsafe flag here is noise, and the caller measures longer (or lighter)
    # before any real setting is judged. Same signal() and safe() as the real probes.
    out=[]
    for _ in range(rounds):
        a=measure();b=measure();z=measure()
        out.append({'response':signal(a['signals'],b['signals'],z['signals'],'sham',''),'safe':safe(a,b,z),
                    'p95':[a['p95'],b['p95'],z['p95']],'pending':[a['pending'],b['pending'],z['pending']]})
    return out

def orient(hypothesis,chosen):
    """Which side of a screened wire is the brain's 'spend' (depth +1: more resources, asked for under pressure) and which
    its 'give-back' (depth -1: fewer resources, offered when calm). The measured resource decides first: the side whose
    probe lowered CPU per operation is the give-back side, the side that raised it the spend side. Where CPU did not
    answer, the service readings decide (more work, a shorter tail or fewer failures: the spend side), a name's guess
    yielding to consistent measurement. Mixed or unnamed without a consistent measured orientation: abstain. A name is not causal evidence. Returns ('+' or '-', how), '+' meaning probe side '1' is depth +1."""
    res=set();svc=set()
    for side,(_,response) in chosen.items():
        x=response.get('cpu_per_verified')
        if x: res.add('-' if (side=='1')==(x['B']<x['A1']) else '+')
        for m,sign in (('useful_fraction',1),('pending_fraction',-1),('work_rate',1),('p95_ms',-1)):
            x=response.get(m)
            if x: svc.add('+' if (side=='1')==(sign*(x['B']-x['A1'])>0) else '-')
    if len(res)==1: d=res.pop();return d,'by CPU per operation: the side that lowers it is the give-back side'
    if len(svc)==1: return svc.pop(),'by service readings (work, tail, failures)'
    return None,'no consistent measured direction; abstain' if chosen else None

def commission(c,docs,measure,checkpoint):
    records=[];active={}
    for k,v in sorted(live(c).items()):
        rec=classify(k,v,docs.get(k,''));records.append(rec);checkpoint(records)
        if rec['status']!='candidate':continue
        results={};native=v;chosen={};rec['probes']=results
        # Each candidate determines its own responsive scale. Stop escalating on first
        # repeatable response or any safety barrier. No named field or target gain.
        for side in ('-1','1'):
            attempts=[];results[side]=attempts;seen=set()
            for target in rec['rungs'].get(side,[]):
                if same(target,native) or target in seen:continue
                seen.add(target);e={'target':target};attempts.append(e)
                def once():
                    a=measure()
                    try:
                        apply(c,k,target);readback=get(c,k);b=measure()
                    finally:
                        if not same(get(c,k),native):apply(c,k,native)
                    z=measure()
                    return {'A1':a,'B':b,'A2':z,'readback':readback,'restored':get(c,k),
                      'response':signal(a['signals'],b['signals'],z['signals'],k,rec['description']),
                      'safe':safe(a,b,z)}
                try:x=once();e['first']=x
                except Exception as err:
                    e['error']=repr(err);checkpoint(records)
                    if not same(get(c,k),native): raise RuntimeError('rollback not verified: '+k) from err
                    break
                if not x['safe']:
                    e['verdict']='unsafe; no escalation';checkpoint(records);break
                if not x['response']:
                    e['verdict']='no response; escalate';checkpoint(records);continue
                try:y=once();e['repeat']=y
                except Exception as err:
                    e['error']=repr(err);checkpoint(records)
                    if not same(get(c,k),native): raise RuntimeError('rollback not verified: '+k) from err
                    break
                if not y['safe']:
                    e['verdict']='unsafe repeat; no escalation';checkpoint(records);break
                xresp,yresp=x['response'],y['response']
                repeat={m:w for m,w in xresp.items() if m in yresp and
                    (w['B']-w['A1'])*(yresp[m]['B']-yresp[m]['A1'])>0}
                e['repeatable_response']=repeat
                if repeat:
                    e['verdict']='response-qualified';chosen[side]=(target,repeat);checkpoint(records);break
                e['verdict']='nonrepeatable response; escalate';checkpoint(records)
        direction,how=orient(rec['direction_hypothesis'],chosen)
        if how:rec['empirical_direction']=how
        if not chosen:rec['status']='abstain_no_safe_measured_response'
        elif direction not in ('+','-'):rec['status']='abstain_direction_unresolved'
        else:
            mapping={0:native}
            for side,(value,_) in chosen.items():
                mapping[int(side)*(1 if direction=='+' else -1)]=value
            active[k]=mapping;rec['status']='response_screened';rec['depth_values']=mapping
        checkpoint(records)
    return records,active


# ---- restart wires: start-up settings, changed only by restarting the target with a new value ----
def startup_flags(text):
    """Every start-up setting the vendor's own help lists, with its default: {name: (description, default)}."""
    out={}
    for m in re.finditer(r'^\s*--([\w.\-]+)\s+\((.*?)\);\s*default:\s*(.*?);?\s*$',text,re.M|re.S):
        out[m[1]]=(' '.join(m[2].split())[:1000],m[3].strip().strip('"'))
    return out

def flag_value(pid,k,native):
    """The value the running process was started with: its own command line, else the native value (not overridden)."""
    try:args=pathlib.Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
    except OSError:return None
    for a in args:
        a=a.decode(errors='replace')
        if a.startswith(f'--{k}='):return a.split('=',1)[1]
    return native

def sham_restart(trial,rounds=3):
    """Restart shams: A/B/A where B is a fresh process with nothing changed. Cold starts must not read as an effect."""
    out=[]
    for _ in range(rounds):
        a=trial({});b=trial({});z=trial({})
        out.append({'response':signal(a['signals'],b['signals'],z['signals'],'sham',''),'safe':safe(a,b,z),
                    'p95':[a['p95'],b['p95'],z['p95']],'pending':[a['pending'],b['pending'],z['pending']]})
    return out

def commission_restart(flags,live_names,harness,trial,checkpoint,order=None,deadline=None):
    """flags: startup_flags(); live_names: settings changeable while running (handled by commission()); harness: the
    harness's own start-up values (native there). trial(overrides) starts a fresh process with those overrides, measures it
    and stops it, returning the sample and the process's own command-line value of each override ('started_with').
    Same classification rules (restart-protected classes), same probe ladder, same signal() and safe()
    as commission(); A, B and A2 are three fresh processes. Missing evidence: abstention."""
    records=[];active={}
    items=sorted(flags.items(),key=(lambda kv:(order(kv[0],kv[1][0]),kv[0])) if order else None)
    for k,(desc,default) in items:
        if k in live_names or k in ('port','bind','dir','dbfilename','logtostderr'):continue
        native=str(harness.get(k,default))
        rec=classify(k,native,desc,PROTECTED_RESTART);rec['wire']='restart';records.append(rec);checkpoint(records)
        if rec['status']!='candidate':continue
        if deadline is not None and time.monotonic()>deadline:
            rec['status']='not_judged_time_budget';checkpoint(records);continue
        results={};chosen={};rec['probes']=results
        for side in ('-1','1'):
            attempts=[];results[side]=attempts;seen=set()
            for target in rec['rungs'].get(side,[]):
                if deadline is not None and time.monotonic()>deadline:
                    rec['budget_exhausted']=True;break
                if same(target,native) or target in seen:continue
                seen.add(target);e={'target':target};attempts.append(e)
                def once():
                    a=trial({});b=trial({k:target});z=trial({})
                    return {'A1':a,'B':b,'A2':z,'readback':b['started_with'].get(k),'restored':z['started_with'].get(k,native),
                            'response':signal(a['signals'],b['signals'],z['signals'],k,desc),'safe':safe(a,b,z)}
                try:x=once();e['first']=x
                except Exception as err:
                    e['error']=repr(err);checkpoint(records);break
                if not same(str(x['readback']),target):
                    e['verdict']='start-up value not taken; abstain';checkpoint(records);break
                if not x['safe']:
                    e['verdict']='unsafe; no escalation';checkpoint(records);break
                if not x['response']:
                    e['verdict']='no response; escalate';checkpoint(records);continue
                try:y=once();e['repeat']=y
                except Exception as err:
                    e['error']=repr(err);checkpoint(records);break
                if not same(str(y['readback']),target):
                    e['verdict']='repeat start-up value not taken; abstain';checkpoint(records);break
                if not y['safe']:
                    e['verdict']='unsafe repeat; no escalation';checkpoint(records);break
                xresp,yresp=x['response'],y['response']
                repeat={m:w for m,w in xresp.items() if m in yresp and (w['B']-w['A1'])*(yresp[m]['B']-yresp[m]['A1'])>0}
                e['repeatable_response']=repeat
                if repeat:
                    e['verdict']='response-qualified';chosen[side]=(target,repeat);checkpoint(records);break
                e['verdict']='nonrepeatable response; escalate';checkpoint(records)
        direction,how=orient(rec['direction_hypothesis'],chosen)
        if how:rec['empirical_direction']=how
        if not chosen:rec['status']='abstain_no_safe_measured_response'
        elif direction not in ('+','-'):rec['status']='abstain_direction_unresolved'
        else:
            mapping={0:native}
            for side,(value,_) in chosen.items():
                mapping[int(side)*(1 if direction=='+' else -1)]=value
            active[k]=mapping;rec['status']='response_screened';rec['depth_values']=mapping
        checkpoint(records)
    return records,active

