# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Reproduction against explicitly selected Python source trees, not a physical benchmark.
import importlib, json, sys, pathlib
def run(path):
    sys.path.insert(0,str(path))
    from omni_v28.brain import Brain
    def check(a,b):
        pairs=[([a.copy() for _ in range(6)],[b.copy() for _ in range(6)])]*2
        keep,body,harm=Brain([]).judge(pairs)
        return {'keep':keep,'metrics':sorted(body),'harm':harm}
    baseline={'speed':5.,'resource_cpu_seconds':1.}
    improved={'speed':5.,'resource_cpu_seconds':.8}
    results={}
    for name,ea,eb in [('no_meter',0.,0.),('valid_meter',1.,1.),('meter_dropout',1.,0.),('meter_disappears',1.,None),('energy_unavailable_omitted',None,None)]:
        a=baseline.copy();b=improved.copy()
        if ea is not None:a['energy']=ea
        if eb is not None:b['energy']=eb
        results[name]=check(a,b)
    results['missing_speed']=check(dict(baseline,energy=0),{'energy':0,'resource_cpu_seconds':.8})
    results['zero_speed']=check(dict(baseline,energy=0),dict(improved,energy=0,speed=0))
    # Actual common brain tick, one prequalified simulated wire, no energy meter, CPU savings.
    brain=Brain([{'id':'w','part':'body','silo':'w','max_more':0,'max_less':1}],{'slo_ms':100.,'settle_s':10.,'settle_floor_s':10.,'batch_ticks':2,'batches':4,'recheck_s':100000.})
    depth=0;keeps=0
    for t in range(100):
        r=brain.tick({'t':t*5,'p95':5.,'fail':0.,'pending':0,'pods':1,'work':1000.,'nodes':1,'power_w':0.,'resource_costs':{'cpu_seconds':.8 if depth==-1 else 1.}})
        for _,d in r['writes']:depth=d
        keeps+=sum(e['kind']=='keep' for e in r['events'])
    results['integrated_no_meter']={'keeps':keeps,'committed_depth':brain.depth[0]}
    for k in list(sys.modules):
        if k.startswith(('omni_v28','omnicompass')):del sys.modules[k]
    sys.path.pop(0)
    return results
if __name__=='__main__':
    out={name:run(pathlib.Path(path).resolve()) for name,path in zip(('original','flawed_candidate','revised_candidate'),sys.argv[1:])}
    print(json.dumps(out,indent=2,sort_keys=True))
