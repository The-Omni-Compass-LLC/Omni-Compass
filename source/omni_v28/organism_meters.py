# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Explicit measurement registry: absence is not zero; no unrelated composite."""
import math,statistics,os
from pathlib import Path
def measured(value,unit,source):
    if type(value) not in (int,float) or not math.isfinite(value):raise ValueError("invalid measured value")
    return {"status":"measured","value":value,"unit":unit,"source":source}
def unavailable(reason):return {"status":"unmeasured","value":None,"reason":reason}
def not_applicable(reason):return {"status":"not_applicable","value":None,"reason":reason}
def percentile(samples,p):
    if not samples or not 0<p<=100 or any(not math.isfinite(x) or x<0 for x in samples):raise ValueError("invalid latency observations")
    return sorted(samples)[max(0,math.ceil(len(samples)*p/100)-1)]
def proc_sample(pid):
    raw=Path(f"/proc/{pid}/stat").read_text()
    f=raw[raw.rfind(")")+2:].split()
    hz=os.sysconf("SC_CLK_TCK")
    result={"cpu_seconds":(int(f[11])+int(f[12]))/hz,"start_ticks":int(f[19])}
    st=Path(f"/proc/{pid}/status").read_text().splitlines()
    for key in ("VmRSS","VmHWM","Threads","voluntary_ctxt_switches","nonvoluntary_ctxt_switches"):
        match=next((s.split(":",1)[1].strip() for s in st if s.startswith(key+":")),None)
        result[key]=int(match.split()[0]) if match else None
    try:
        io=dict(s.split(": ",1) for s in Path(f"/proc/{pid}/io").read_text().splitlines())
        result["write_bytes"]=int(io["write_bytes"]);result["read_bytes"]=int(io["read_bytes"])
    except (OSError,ValueError,KeyError):result["write_bytes"]=result["read_bytes"]=None
    return result
def window_metrics(*,offered,correct,failed,latencies,deadline,elapsed,before,after,client_cpu,late_batches,max_late,capacity=2,capacity_unit='proactor threads',work_source='verified RESP value',latency_source='scheduled batch release to individual RESP response'):
    if correct+failed!=offered or len(latencies)!=offered or offered<=0 or not elapsed>0:raise ValueError("unbalanced workload")
    if before["start_ticks"]!=after["start_ticks"]:raise ValueError("process identity changed")
    def delta(k,unit):
        a,b=before.get(k),after.get(k)
        return measured(b-a,unit,"/proc owned process") if a is not None and b is not None and b>=a else unavailable("counter inaccessible or reset")
    cpu=delta("cpu_seconds","s")
    tail={k:measured(percentile(latencies,p),"ms",latency_source) for k,p in [("p50",50),("p95",95),("p99",99),("p99_9",99.9),("p99_99",99.99),("max",100)]}
    tail["mean"]=measured(statistics.fmean(latencies),"ms",latency_source)
    deadline_ok=sum(x<=deadline for x in latencies)
    mem=after.get("VmHWM")
    return {
      "productivity":{"offered":measured(offered,"operations","replayed trace"),"correct":measured(correct,"operations",work_source),"work_rate":measured(correct/elapsed,"correct operations/s","trace and monotonic clock")},
      "speed":{**tail,"elapsed":measured(elapsed,"s","monotonic wall clock")},
      "reliability":{"failed":measured(failed,"operations","response verification"),"in_deadline_responses":measured(deadline_ok,"responses","fixed deadline; correctness separately recorded"),"deadline_ms":measured(deadline,"ms","frozen test contract"),"late_batches":measured(late_batches,"batches","actual release vs scheduled release"),"max_release_delay":measured(max_late,"ms","monotonic clock")},
      "economics":{"server_cpu":cpu,"client_cpu":measured(client_cpu,"s","process_time"),"correct_per_server_cpu":measured(correct/cpu["value"],"correct operations/CPU-s","verified work and process CPU") if cpu["status"]=="measured" and cpu["value"]>0 else unavailable("CPU counter zero/unavailable at its resolution"),"energy":unavailable("no attributable power meter"),"money":not_applicable("local owned evaluation; no metered commercial invoice"),"capacity":measured(capacity,capacity_unit,"frozen evaluation contract")},
      "preservation":{"rss_high_water":measured(mem*1024,"bytes","/proc VmHWM, lifetime high-water not window peak") if mem is not None else unavailable("VmHWM unavailable"),"disk_write_bytes":delta("write_bytes","bytes"),"disk_read_bytes":delta("read_bytes","bytes"),"thermal":unavailable("no attributable temperature sensor"),"hardware_life":unavailable("not measurable in this smoke test")},
      "security":{"process_identity_verified":measured(1,"boolean","owned PID and process start tick"),"cyber_resilience":unavailable("no independent adversarial security campaign")},
      "autonomy":{"human_intervention_count":unavailable("no independent human operational-labor observer"),"operator_time":unavailable("not measured"),"automatic_lifecycle":unavailable("recorded at campaign level")}
    }
