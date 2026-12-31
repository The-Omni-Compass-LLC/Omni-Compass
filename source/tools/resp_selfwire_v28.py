# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Generic disposable RESP qualification. Never connects to an external server."""
import re, math, statistics, subprocess
from decimal import Decimal, InvalidOperation
from tools import unseen_v28 as U

# Risk classes, NOT a product or field allowlist. Unknown meaning fails closed.
PROTECTED = re.compile(r'auth|password|credential|secret|tls|ssl|cert|acl|security|'
    r'listen|bind|port|address|network interface|keepalive|\btcp\b|replic|migration|cluster|master|'
    r'snapshot|persist|backup|rdb|journal|disk|tiered|offload|storage|'
    r'evict|expir|delete|flush|data loss|deadlock|oom|out.of.memory|'
    r'logging|log level|debug|profil|telemetry|monitor|tracking|'
    r'fail|timeout|retry|recover|heartbeat|script|lua|interpreter|'
    r'cuckoo|bloom|search|index|compression|serialization|'
    r'initial|startup|immutable|restart|experimental',re.I)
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

def bounds(v,desc):
    # Small perturbation within positive domain, and explicit percentage/proportion bounds.
    n=Decimal(v)
    if n<=0: return None
    integer='.' not in v
    step=max(Decimal(1), (n*Decimal('.05')).to_integral_value()) if integer else n*Decimal('.05')
    low=max(Decimal(1) if integer else n/2,n-step); high=n+step
    if re.search(r'probability|percentage|percent',desc,re.I):
        high=min(high,Decimal(100) if n>1 or integer else Decimal(1))
    elif re.search(r'ratio|fraction|share',desc,re.I) and n<=1:
        high=min(high,Decimal(1))
    return {str(d):format(x,'f') for d,x in [(-1,low),(0,n),(1,high)] if x>0}

def classify(k,v,desc):
    record={'field':k,'description':desc,'status':'unqualified'}
    why=U.set_aside(k,'number')
    if PROTECTED.search(k+' '+desc): return record|{'reason':'protected semantic class'}
    if not desc: return record|{'reason':'no matching vendor documentation'}
    if why: return record|{'reason':why}
    kind=U.kind_of(k,desc)
    if not kind or not FUNC.search(k+' '+desc): return record|{'reason':'no supported functional classification'}
    if not NUM.fullmatch(v): return record|{'reason':'nonpositive/non-numeric or unknown type/units'}
    if re.search(r'0 (means|to) disable|0 means off|enabled if|enum|one of',desc,re.I): return record|{'reason':'switch/enum semantics; no inferred numeric range'}
    limits=bounds(v,desc)
    if not limits: return record|{'reason':'zero/sentinel or unknown safe boundary'}
    direction=U.direction(k)
    return record|{'status':'candidate','native':v,'role':kind,'direction_hypothesis':direction,'bounds':limits}

def signal(a,b,c,field,desc):
    # Screening, NOT evidence of a performance gain. Conservative two-sided excursion beyond
    # both native readings plus a floor; record all metrics regardless of sign.
    out={}
    words=set(U.split_words(field))|set(re.findall(r'[a-z]{4,}',desc.lower()))
    for metric in (set(a)&set(b)&set(c)):
        if metric not in ('p95_ms','cpu_per_verified','useful_fraction','pending_fraction') and not (words & set(U.split_words(metric))):continue
        x,y,z=a[metric],b[metric],c[metric]
        if not all(math.isfinite(t) for t in (x,y,z)): continue
        floor=1e-9 if metric!='p95_ms' else .02
        threshold=max(floor,.08*max(abs(x),abs(z)),2*abs(x-z))
        if y<min(x,z)-threshold or y>max(x,z)+threshold:
            out[metric]={'A1':x,'B':y,'A2':z,'screening_threshold':threshold}
    return out

def commission(c,docs,measure,checkpoint):
    records=[]; active={}
    for k,v in sorted(live(c).items()):
        rec=classify(k,v,docs.get(k,'')); records.append(rec); checkpoint(records)
        if rec['status']!='candidate': continue
        outcomes={}; limits=rec['bounds']; original=v
        for side in ('-1','1'):
            if same(limits[side],original): continue
            entry={};outcomes[side]=entry
            try:
                a=measure()
                apply(c,k,limits[side]);entry['readback']=get(c,k)
                b=measure()
            except Exception as e:
                entry['error']=repr(e)
            finally:
                # Mandatory restoration, even if write or measurement raises.
                if not same(get(c,k),original): apply(c,k,original)
                entry['restored']=get(c,k)
            if 'error' in entry: continue
            c2=measure()
            entry.update(A1=a,B=b,A2=c2)
            entry['response']=signal(a['signals'],b['signals'],c2['signals'],k,rec['description'])
            # Correctness and explicit safety wall; loss can indicate responsiveness,
            # but an unsafe step is never available to the controller.
            entry['safe']=b['errors']==0 and b['p95']<=max(50.,2*max(a['p95'],c2['p95'])) and b['pending']<=max(a['pending'],c2['pending'])+1
            if entry['safe'] and entry['response']:
                try:
                    a3=measure();apply(c,k,limits[side]);b2=measure()
                except Exception as e:
                    entry['repeat_error']=repr(e)
                finally:
                    if not same(get(c,k),original):apply(c,k,original)
                    entry['repeat_restored']=get(c,k)
                if 'repeat_error' not in entry:
                    a4=measure()
                    again=signal(a3['signals'],b2['signals'],a4['signals'],k,rec['description'])
                    entry['repeat']={'A1':a3,'B':b2,'A2':a4,'response':again}
                    entry['response']={m:v for m,v in entry['response'].items() if m in again and
                        (v['B']-v['A1'])*(again[m]['B']-again[m]['A1'])>0}
                    entry['safe']=b2['errors']==0 and b2['p95']<=max(50.,2*max(a3['p95'],a4['p95'])) and b2['pending']<=max(a3['pending'],a4['pending'])+1
                else:entry['response']={}
        rec['probes']=outcomes
        responsive={s for s,e in outcomes.items() if e.get('safe') and e.get('response')}
        direction=rec['direction_hypothesis']
        if direction not in ('+','-'):
            inferred=set()
            for side in responsive:
                for metric,sign in (('useful_fraction',1),('pending_fraction',-1)):
                    x=outcomes[side]['response'].get(metric)
                    if x and x['B']!=x['A1']:
                        improved=sign*(x['B']-x['A1'])>0
                        inferred.add('+' if (side=='1')==improved else '-')
            if len(inferred)==1:
                direction=inferred.pop();rec['empirical_direction']=direction
        if direction not in ('+','-'):
            rec['status']='abstain_direction_unresolved'
        elif not responsive:
            rec['status']='abstain_no_safe_measured_response'
        else:
            mapping={0:original}
            for side in responsive:
                d=int(side)*(1 if direction=='+' else -1)
                mapping[d]=limits[side]
            active[k]=mapping;rec['status']='response_screened';rec['depth_values']=mapping
        checkpoint(records)
    return records,active
