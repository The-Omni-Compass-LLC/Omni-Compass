#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, NOTICE, DISCLOSURES.md.
"""Read-only qualification of existing discovery; no new adapters or governor rules."""
import argparse
import csv
import importlib.util
import json
from pathlib import Path

def discovery(source):
    spec = importlib.util.spec_from_file_location("discover_v28", source / "tools/discover_v28.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

BASE = ["pod kube-system/kube-scheduler-kind-control-plane",
        "pod kube-system/kube-controller-manager-kind-control-plane",
        "apiservice v1.flowcontrol.apiserver.k8s.io True", "deploy kube-system/coredns"]

def expected_hpas(m, app):
    return [r["muscle"].split("/", 1)[1].rsplit(".", 1)[0]
            for r in m.read_csv("catalog_v28.csv")
            if r["family"].startswith("Standard stack")
            and r["muscle"].startswith(app + "/") and r["muscle"].endswith(".hpa_cpu_target")]

def fixtures(m):
    base = set(m.report(BASE)["selfwire"]["wire"])
    cases = [("Dynamo", ["deploy default/dynamo"], "dynamo", "GPU not physically tested"),
             ("AIPerf", ["deploy default/aiperf"], None, "load generator, not a governor"),
             ("vLLM", ["deploy default/vllm"], "vllm", "GPU not physically tested"),
             ("TensorRT-LLM", ["deploy default/tensorrt-llm"], None, "no dedicated discovery signal expected"),
             ("SGLang", ["deploy default/sglang"], None, "no dedicated discovery signal expected"),
             ("MLPerf Inference", [], None, "benchmark harness; GPU/CPU campaign separate"),
             ("MLPerf Training", [], None, "benchmark harness; GPU campaign separate"),
             ("ClickBench/ClickHouse", ["deploy default/clickhouse"], None, "no dedicated discovery signal expected"),
             ("Valkey", ["deploy default/valkey"], "valkey", "positive control; separate active run"),
             ("HammerDB", ["deploy default/hammerdb", "deploy default/postgres"], None, "load generator, no direct driver wire"),
             ("DeathStarBench Hotel", ["deploy hotel-001/frontend"], "hpa", "native HPA configuration required"),
             ("Online Boutique", ["deploy boutique-001/frontend"], "hpa", "native HPA configuration required"),
             ("Kubernetes", [], "kube-scheduler", "native infrastructure"),
             ("Slurm", ["deploy default/slurm"], None, "no dedicated Kubernetes discovery signal expected")]
    result=[]
    for name,facts,expected,note in cases:
        app = "boutique" if name=="Online Boutique" else "hotel" if name=="DeathStarBench Hotel" else None
        default = m.report(BASE+facts)
        fitted = m.report(BASE+facts+([f"hpa {app}-001/{x}" for x in expected_hpas(m,app)] if app else []))
        selected = fitted["selfwire"]["wire"]
        # Only classify selection; absence of a wire is an explicit result, not an invalid fixture.
        result.append({"source":name,"default_wire":default["selfwire"]["wire"],"configured_wire":selected,
                       "new_application_selection":sorted(set(selected)-base),
                       "expected_selector":expected,"expected_selected":expected in selected if expected else None,
                       "services_found":fitted["services"]["found"],"scope":note,
                       "evidence_class":"S","live_app_workload":False})
    assert next(r for r in result if r["source"]=="Valkey")["expected_selected"]
    assert next(r for r in result if r["source"]=="Online Boutique")["services_found"]==10
    assert next(r for r in result if r["source"]=="DeathStarBench Hotel")["services_found"]==8
    return result

def native_hpas(m, app, ns, inp):
    # Native, published standard-render HPA policy; no Omni wire is authored.
    # Preserve upstream replica floor and CPU target; no override of existing HPA.
    dep = {x["metadata"]["name"]:x for x in inp["items"]}
    expected = expected_hpas(m, app)
    absent=[n for n in expected if n not in dep]
    if absent:
        raise ValueError(f"missing catalogued native deployments: {absent}")
    items=[]
    for name in expected:
        d=dep[name]
        lo=max(1,int(d["spec"].get("replicas",1) or 1))
        if any(not c.get("resources",{}).get("requests",{}).get("cpu") for c in d["spec"]["template"]["spec"]["containers"]):
            raise ValueError(f"native CPU requests missing: {name}; do not invent HPA measurements")
        items.append({"apiVersion":"autoscaling/v2","kind":"HorizontalPodAutoscaler",
                      "metadata":{"name":name,"namespace":ns},
                      "spec":{"scaleTargetRef":{"apiVersion":"apps/v1","kind":"Deployment","name":name},
                              "minReplicas":lo,"maxReplicas":max(lo,10),
                              "metrics":[{"type":"Resource","resource":{"name":"cpu","target":{"type":"Utilization","averageUtilization":50}}}]}})
    return {"apiVersion":"v1","kind":"List","items":items}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--app",choices=["boutique","hotel"])
    p.add_argument("--namespace")
    p.add_argument("--deployments",type=Path)
    a=p.parse_args()
    m=discovery(a.source)
    if a.app:
        result=native_hpas(m,a.app,a.namespace,json.loads(a.deployments.read_text()))
    else:
        result=fixtures(m)
    a.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
