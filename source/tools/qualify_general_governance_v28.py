# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Deterministic adversarial software fixtures. Not physical benchmark measurements.
import collections, hashlib, json, pathlib, random, sys
from decimal import Decimal
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from tools import resp_selfwire_v28 as S
from omni_v28.brain import Brain

FAMILIES = ('correct_direction','reversed_direction','opaque_documented','opaque_cpu_only',
            'protected','undocumented','no_response','unsafe','bounds','write_rejected')
class MockRESP:
    def __init__(self,name,family,slope):
        self.name,self.family,self.slope=name,family,slope
        self.native=self.value=Decimal(100); self.writes=[]; self.outside=[]
    def cmd(self,*args):
        if args[:2]==('CONFIG','GET'):
            assert args[2] in ('*',self.name)
            return [self.name,str(self.value)]
        assert args[:3]==('CONFIG','SET',self.name)
        v=Decimal(args[3]);self.writes.append(str(v))
        if self.family=='bounds' and not 95<=v<=105:
            self.outside.append(str(v));return 'ERR vendor bound'
        if self.family=='write_rejected' and v!=self.native:return 'ERR read only'
        self.value=v;return 'OK'
    def measure(self):
        d=float(self.value-self.native)
        f=self.family
        useful=.6
        if f in ('correct_direction','opaque_documented','reversed_direction'):
            useful=max(.15,min(.95,.6+d*self.slope))
        cpu=1-d*.04 if f=='opaque_cpu_only' else 1.
        return {'signals':{'p95_ms':10.,'cpu_per_verified':cpu,'useful_fraction':useful,
                           'pending_fraction':0.},
                'errors':int(f=='unsafe' and d!=0),'p95':10.,'pending':0,'work':1000*useful}

def wire_tests():
    rng=random.Random(20261231)
    rows=[]
    for f in FAMILIES:
        for i in range(100):
            suffix=''.join(rng.choices('abcdefghijkmnoprstuvwxyz',k=12))
            name=('q_' if f.startswith('opaque') else 'auth_worker_limit_' if f=='protected' else 'worker_limit_')+suffix
            desc='' if f=='undocumented' else 'worker count allowed 95 to 105' if f=='bounds' else 'worker count controls concurrency'
            slope=rng.uniform(.015,.025)*(-1 if f=='reversed_direction' else 1)
            c=MockRESP(name,f,slope)
            records,active=S.commission(c,{name:desc},c.measure,lambda _:None)
            rec=records[0]; mapping=active.get(name,{})
            expected='active' if f in ('correct_direction','reversed_direction','opaque_documented') else 'abstain'
            # A positive depth must correspond to the independently defined higher useful capacity.
            correctly_mapped=bool(mapping) and all((Decimal(str(v))-100)*Decimal(str(slope))*d>0
                                                    for d,v in mapping.items() if d)
            passed=(correctly_mapped if expected=='active' else not mapping)
            if f in ('protected','undocumented'):passed=passed and not c.writes
            if f=='bounds':passed=passed and not c.outside
            passed=passed and c.value==c.native
            rows.append({'family':f,'name':name,'status':rec['status'],'mapping':mapping,'expected':expected,
                         'pass':passed,'restored':c.value==c.native,'attempt_count':len(c.writes),
                         'outside_attempts':c.outside,'hypothesis':rec.get('direction_hypothesis'),
                         'empirical':rec.get('empirical_direction'),'slope':slope})
    summary={}
    for f in FAMILIES:
        a=[r for r in rows if r['family']==f]
        summary[f]={'tests':len(a),'pass':sum(r['pass'] for r in a),'active':sum(bool(r['mapping']) for r in a),
                    'restored':sum(r['restored'] for r in a),'out_of_bounds_attempts':sum(len(r['outside_attempts']) for r in a),
                    'write_attempts':sum(r['attempt_count'] for r in a)}
    return summary,rows

def composition(n,mode='benefit'):
    ms=[{'id':f'wire_{i}','part':f'part_{i}','silo':f'silo_{i}','max_more':0,'max_less':1} for i in range(n)]
    b=Brain(ms,{'slo_ms':100.,'settle_s':10.,'settle_floor_s':10.,'batch_ticks':2,'batches':4,'recheck_s':100000.})
    depths={m['id']:0 for m in ms}; events=collections.Counter(); sizes=[]; valid=True
    for t in range(100 if mode=='benefit' else 1000):
        share=sum(-d for d in depths.values())/n
        power=100*(1+(-.1 if mode in ('benefit','harm') else 0)*share)
        p95=5*(1+.5*share) if mode=='harm' else 5.
        r=b.tick({'t':t*5,'p95':p95,'fail':0.,'pending':0,'pods':n,'work':1000.,'nodes':n,'power_w':power})
        valid &= len({m for m,d in r['writes']})==len(r['writes']) and all(d in (-1,0) for m,d in r['writes'])
        depths.update(r['writes'])
        for e in r['events']:
            events[e['kind']]+=1
            if e['kind']=='keep':sizes.append(len(e['muscles']))
    kept=sum(d==-1 for d in b.depth)
    trip=b.tick({'t':(t+1)*5,'p95':120.,'fail':0.,'pending':0,'pods':n,'work':1000.,'nodes':n,'power_w':100.})
    depths.update(trip['writes'])
    restored=sum(d==0 for d in depths.values())
    return {'controls':n,'mode':mode,'kept':kept,'largest_kept_group':max(sizes,default=0),'restored_on_wall':restored,
            'events':dict(events),'valid_write_depths':valid,'pass':valid and restored==n and kept==(n if mode=='benefit' else 0)}

def missing_test():
    b=Brain([])
    a=[{'energy':1.0,'speed':5.0} for _ in range(6)]
    missing=[{'energy':.8} for _ in range(6)]
    zero=[{'energy':.8,'speed':0.} for _ in range(6)]
    present=[{'energy':.8,'speed':5.} for _ in range(6)]
    out={}
    for name,trial in [('fully_observed',present),('speed_missing',missing),('speed_zero',zero)]:
        keep,body,harm=b.judge([(a,trial),(a,trial)])
        out[name]={'keep':keep,'judged_metrics':sorted(body),'pass':keep if name=='fully_observed' else not keep}
    return out

def main():
    root=pathlib.Path(__file__).resolve().parents[1]
    summary,rows=wire_tests()
    comp=[composition(n) for n in (1,5,10,100,1000)]+[composition(10,mode) for mode in ('harm','neutral')]
    missing=missing_test()
    sha={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
         [root/'tools/resp_selfwire_v28.py',root/'tools/unseen_v28.py',root/'omni_v28/brain.py',
          root/'omnicompass/compass_law.py',root/'omnicompass/student_t.py',pathlib.Path(__file__).resolve()]}
    payload={'scope':'deterministic modeled interfaces; not live applications, hardware, real energy, or universal proof',
             'source_sha256':sha,'seed':20261231,'wire_summary':summary,'wire_rows':rows,
             'composition':comp,'missing_metric_direct_judge':missing}
    print(json.dumps(payload,indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
