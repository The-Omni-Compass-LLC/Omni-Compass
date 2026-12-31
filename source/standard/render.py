# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The standard organism: every standard test stacked into one cluster, N copies (docs/STANDARD_ORGANISM_PREREGISTRATION.md).

One copy holds the seven standard web applications from their makers' own Kubernetes files (standard/fetch.sh) and the
data, queue, function and batch layers of the standard database, messaging and function tests, at those tests' default
sizes. Every copy lives in its own namespaces (<app>-<copy>). The same objects go to both arms; nothing here depends on
the arm.

Rules, written before any run:
  * kept: Deployment, StatefulSet, Service, ConfigMap, Secret, ServiceAccount; dropped (counted in the manifest):
    Namespace, PersistentVolume, PersistentVolumeClaim, Ingress and anything else. A volume backed by a claim or a host
    path becomes an emptyDir; a StatefulSet's claim templates are dropped.
  * placed on the KWOK nodes: nodeSelector type=kwok and the KWOK toleration; the maker's node selector and affinity are
    replaced (counted).
  * CPU and memory requests: the maker's; a container with limits and no requests gets requests equal to its limits
    (what Kubernetes itself does); a container with neither gets 100m and 128Mi (counted, the same in both arms).
  * roles, by the image's name: data (mongo, mysql, mariadb, postgres, redis, memcached, cassandra, kafka, rabbitmq,
    *-db), infra (consul, jaeger, the TeaStore registry, exporters), load (the tests' own load generators), web (the rest).
  * every web Deployment gets the standard Kubernetes scaler: an autoscaling/v2 HPA on CPU at 50%, from the maker's
    replica count (at least 1) to 10.
  * the modelled CPU of a pod (standard/plant.py and the KWOK ClusterResourceUsage it writes): the service's demand is
    U x its CPU request x the layer's load multiplier at that moment, shared by its ready pods; U = 2.0 web,
    0.6 data and infra, 0.8 load.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

APPS = ["boutique", "teastore", "sockshop", "hotel", "social", "media", "trainticket"]
KEEP = {"Deployment", "StatefulSet", "Service", "ConfigMap", "Secret", "ServiceAccount"}
DATA_IMAGES = {"mongo", "mysql", "mariadb", "postgres", "redis", "memcached", "cassandra", "kafka", "rabbitmq"}
INFRA_IMAGES = {"consul", "all-in-one", "jaeger", "teastore-registry", "rabbitmq-exporter"}
LOAD_RE = re.compile(r"^(loadgenerator|locust|wrk2|ycsb|hammerdb|pgbench|memtier|openmessaging)")
U100 = {"web": 200, "data": 60, "infra": 60, "load": 80, "queue": 200, "function": 200, "batch": 100}
TRACE_OF = {"web": "wikipedia2026", "data": "azurelmm2024", "infra": "wikipedia2026", "load": "wikipedia2026",
            "queue": "azurelmm2024", "function": "azurellm2024", "batch": "azurepods2026"}
TRACE_INDEX = {"wikipedia2026": 0, "azurellm2024": 1, "azurepods2026": 2, "azurelmm2024": 3}
KWOK_TOL = {"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}
DEFAULT_REQ = {"cpu": "100m", "memory": "128Mi"}
HPA_TARGET, HPA_MAX = 50, 10
# the company layers (--company, preregistration 6q): what a company's platform team sets around every workload, the same in
# both arms. Priority classes by role (the services people wait on first, then the stores and queues, then batch, which never
# preempts); a disruption budget on every workload that runs or may run more than one pod (at most one pod away at a time,
# which Karpenter's consolidation, the descheduler and VPA's updater all respect); a quota in each team's namespace sized to
# what its workloads may reach at their autoscalers' ceilings, with a quarter more as headroom; a limit range giving default
# requests to any container that sets none (no default limits)
PRIORITY = {"web": "omni-critical", "function": "omni-critical", "data": "omni-standard", "infra": "omni-standard",
            "queue": "omni-standard", "load": "omni-standard", "batch": "omni-batch"}
PRIORITY_VALUE = {"omni-critical": 100000, "omni-standard": 1000, "omni-batch": 100}
QUOTA_HEADROOM = 1.25


def company_cluster_objects():
    """The priority classes, once for the cluster. No global default: a pod that names none (the day's batch jobs, made
    by the plant) runs at priority 0, below every class."""
    return [{"apiVersion": "scheduling.k8s.io/v1", "kind": "PriorityClass",
             "metadata": {"name": n, "labels": {"omni.io/organism": "standard", "omni.io/layer": "company"}},
             "value": v, "globalDefault": False,
             "preemptionPolicy": "Never" if n == "omni-batch" else "PreemptLowerPriority",
             "description": "the standard organism's company layer (render.py --company)"} for n, v in PRIORITY_VALUE.items()]


def company_namespace_objects(ns, workloads):
    """workloads: [(object, role, req_m, ceiling_replicas)] of one namespace. Returns its disruption budgets, quota and limit
    range, and sets each workload's priority class."""
    out, cpu_m, pods = [], 0, 0
    for o, role, req_m, ceiling in workloads:
        o["spec"]["template"]["spec"]["priorityClassName"] = PRIORITY.get(role, "omni-standard")
        cpu_m += req_m * ceiling
        pods += ceiling
        if ceiling >= 2:
            out.append({"apiVersion": "policy/v1", "kind": "PodDisruptionBudget",
                        "metadata": {"name": o["metadata"]["name"] + "-pdb", "namespace": ns,
                                     "labels": {"omni.io/organism": "standard", "omni.io/layer": "company"}},
                        "spec": {"maxUnavailable": 1, "selector": copy.deepcopy(o["spec"]["selector"])}})
    if workloads:
        out.append({"apiVersion": "v1", "kind": "ResourceQuota",
                    "metadata": {"name": "team-quota", "namespace": ns,
                                 "labels": {"omni.io/organism": "standard", "omni.io/layer": "company"}},
                    "spec": {"hard": {"requests.cpu": f"{int(cpu_m * QUOTA_HEADROOM) + 100}m",
                                      "pods": str(int(pods * QUOTA_HEADROOM) + 10)}}})
    out.append({"apiVersion": "v1", "kind": "LimitRange",
                "metadata": {"name": "team-defaults", "namespace": ns,
                             "labels": {"omni.io/organism": "standard", "omni.io/layer": "company"}},
                # requests only (preregistration 6x): a default *limit* of 1 core and 1 GiB sat below the requests some
                # stores set without a limit of their own, and the API server refused those pods as invalid (request above
                # limit), in both arms of the stamp-15 runs; a default request leaves every workload's own sizes alone
                "spec": {"limits": [{"type": "Container", "defaultRequest": {"cpu": "100m", "memory": "128Mi"}}]}})
    return out


def milli(q) -> int:
    q = str(q)
    if q.endswith("m"):
        return int(float(q[:-1]))
    return int(round(float(q) * 1000))


def base(image: str) -> str:
    return image.split("/")[-1].split("@")[0].split(":")[0].lower()


def image_role(images, name: str) -> str:
    bases = [base(i) for i in images]
    if any(LOAD_RE.match(b) for b in bases) or LOAD_RE.match(name):
        return "load"
    if any(b in DATA_IMAGES or b.endswith("-db") for b in bases):
        return "data"
    if all(b in INFRA_IMAGES or b.startswith("jaeger") for b in bases):
        return "infra"
    return "web"


def layer_docs():
    """The data, queue, function and batch layers of one copy: the standard tests' default topologies."""
    def sts(name, image, n, cpu, mem):
        return ("StatefulSet", name, image, n, cpu, mem)

    def dep(name, image, n, cpu, mem):
        return ("Deployment", name, image, n, cpu, mem)
    return {
        "ycsb": [sts("cassandra", "cassandra:4.1", 3, "1000m", "4Gi"), dep("ycsb-client", "ycsb:0.17.0", 1, "500m", "512Mi")],
        "tpcc": [sts("postgres", "postgres:16", 1, "2000m", "4Gi"), dep("hammerdb-client", "hammerdb:4.12", 1, "1000m", "1Gi")],
        "pgbench": [sts("postgres", "postgres:16", 1, "1000m", "2Gi"), dep("pgbench-client", "pgbench:16", 1, "500m", "256Mi")],
        "memtier": [sts("redis", "redis:7.2", 1, "1000m", "1Gi"), dep("memtier-client", "memtier_benchmark:2.1", 1, "500m", "256Mi")],
        "omb": [sts("kafka", "kafka:3.8", 3, "1000m", "2Gi"), dep("omb-driver", "openmessaging-benchmark:0.0.1", 1, "500m", "512Mi"),
                dep("omb-workers", "openmessaging-benchmark:0.0.1", 2, "1000m", "1Gi"),
                ("Deployment", "consumers", "omb-consumer:0.0.1", 1, "250m", "256Mi", "queue")],
        "functions": [("Deployment", f, f"vswarm-{f}:latest", 1, "250m", "128Mi", "function") for f in ("aes", "auth", "fibonacci")],
    }


def workload(kind, name, ns, image, n, cpu, mem):
    lab = {"app": name}
    obj = {"apiVersion": "apps/v1", "kind": kind, "metadata": {"name": name, "namespace": ns},
           "spec": {"replicas": n, "selector": {"matchLabels": lab},
                    "template": {"metadata": {"labels": dict(lab)},
                                 "spec": {"containers": [{"name": name, "image": image,
                                                          "resources": {"requests": {"cpu": cpu, "memory": mem}}}]}}}}
    if kind == "StatefulSet":
        obj["spec"]["serviceName"] = name
    return obj


class Renderer:
    def __init__(self, src: Path, company: bool = False):
        self.company = company
        self.src = src
        self.count = Counter()
        self.apps = {}
        for app in APPS:
            docs = [d for d in yaml.safe_load_all((src / f"{app}.yaml").read_text()) if isinstance(d, dict) and d.get("kind")]
            self.apps[app] = docs

    def place(self, obj, app, copy_i, role):
        ps = obj["spec"]["template"]["spec"]
        if ps.get("nodeSelector") or ps.get("affinity"):
            self.count["maker placement replaced"] += 1
        ps["nodeSelector"] = {"type": "kwok"}
        ps.pop("affinity", None)
        ps["tolerations"] = [KWOK_TOL]
        vols = []
        for v in ps.get("volumes", []) or []:
            if "persistentVolumeClaim" in v or "hostPath" in v:
                self.count["claim or host volume made emptyDir"] += 1
                v = {"name": v["name"], "emptyDir": {}}
            vols.append(v)
        if vols:
            ps["volumes"] = vols
        if obj["kind"] == "StatefulSet" and obj["spec"].pop("volumeClaimTemplates", None):
            self.count["claim templates dropped"] += 1
            names = {v["name"] for v in vols}
            for c in ps["containers"]:
                for m in c.get("volumeMounts", []) or []:
                    if m["name"] not in names:
                        vols.append({"name": m["name"], "emptyDir": {}}); names.add(m["name"])
            ps["volumes"] = vols
        req_m = 0
        for c in ps["containers"]:
            r = c.setdefault("resources", {}) or {}
            c["resources"] = r
            if not r.get("requests"):
                if r.get("limits"):
                    r["requests"] = {k: v for k, v in r["limits"].items() if k in ("cpu", "memory")}
                    self.count["requests set to limits"] += 1
                else:
                    r["requests"] = dict(DEFAULT_REQ)
                    self.count["default requests 100m/128Mi"] += 1
            r["requests"].setdefault("cpu", DEFAULT_REQ["cpu"])
            r["requests"].setdefault("memory", DEFAULT_REQ["memory"])
            req_m += milli(r["requests"]["cpu"])
        tm = obj["spec"]["template"].setdefault("metadata", {})
        tm.setdefault("labels", {}).update({"omni.io/app": app, "omni.io/copy": str(copy_i), "omni.io/role": role})
        tm.setdefault("annotations", {}).update({
            "omni.io/r": "0", "omni.io/u100": str(U100[role]), "omni.io/req-m": str(max(1, req_m)),
            "omni.io/trace": str(TRACE_INDEX[TRACE_OF[role]]), "omni.io/svc": obj["metadata"]["name"]})
        return req_m

    def hpa(self, obj, ns):
        lo = max(1, int(obj["spec"].get("replicas", 1) or 1))
        return {"apiVersion": "autoscaling/v2", "kind": "HorizontalPodAutoscaler",
                "metadata": {"name": obj["metadata"]["name"], "namespace": ns, "labels": {"omni.io/organism": "standard"}},
                "spec": {"scaleTargetRef": {"apiVersion": "apps/v1", "kind": obj["kind"], "name": obj["metadata"]["name"]},
                         "minReplicas": lo, "maxReplicas": max(lo, HPA_MAX),
                         "metrics": [{"type": "Resource", "resource": {"name": "cpu", "target": {
                             "type": "Utilization", "averageUtilization": HPA_TARGET}}}]}}

    def copy_objects(self, i: int):
        out, services = [], []
        for app in APPS:
            ns = f"{app}-{i:03d}"
            out.append({"apiVersion": "v1", "kind": "Namespace",
                        "metadata": {"name": ns, "labels": {"omni.io/organism": "standard", "omni.io/app": app}}})
            team = []
            for d in self.apps[app]:
                k = d["kind"]
                if k not in KEEP:
                    self.count[f"dropped {k}"] += 1
                    continue
                o = copy.deepcopy(d)
                o["metadata"]["namespace"] = ns
                o["metadata"].pop("resourceVersion", None)
                if k in ("Deployment", "StatefulSet"):
                    images = [c.get("image", "") for c in o["spec"]["template"]["spec"]["containers"]]
                    role = image_role(images, o["metadata"]["name"])
                    req_m = self.place(o, app, i, role)
                    out.append(o)
                    self.count[f"{app} {role}"] += 1
                    ceiling = max(1, int(o["spec"].get("replicas", 1) or 1))
                    if role == "web" and k == "Deployment":
                        out.append(self.hpa(o, ns))
                        services.append(f"{ns}/{o['metadata']['name']}")
                        ceiling = max(ceiling, HPA_MAX)
                    team.append((o, role, req_m, ceiling))
                else:
                    if k == "Service":
                        o.get("spec", {}).pop("clusterIP", None)
                        o.get("spec", {}).pop("clusterIPs", None)
                        if (o.get("spec", {}) or {}).get("type") in ("LoadBalancer", "NodePort"):
                            o["spec"]["type"] = "ClusterIP"
                            for p in o["spec"].get("ports", []):
                                p.pop("nodePort", None)
                    out.append(o)
            if self.company:
                out += company_namespace_objects(ns, team)
        for layer, items in layer_docs().items():
            ns = f"{layer}-{i:03d}"
            out.append({"apiVersion": "v1", "kind": "Namespace",
                        "metadata": {"name": ns, "labels": {"omni.io/organism": "standard", "omni.io/app": layer}}})
            team = []
            for it in items:
                kind, name, image, n, cpu, mem = it[:6]
                o = workload(kind, name, ns, image, n, cpu, mem)
                role = it[6] if len(it) > 6 else image_role([image], name)
                req_m = self.place(o, layer, i, role)
                out.append(o)
                self.count[f"{layer} {role}"] += 1
                ceiling = max(1, int(n))
                if role in ("queue", "function"):
                    services.append(f"{ns}/{name}")
                    ceiling = max(ceiling, HPA_MAX)
                team.append((o, role, req_m, ceiling))
            if self.company:
                out += company_namespace_objects(ns, team)
        out.append({"apiVersion": "v1", "kind": "Namespace",       # the batch jobs arrive here during the day (plant.py)
                    "metadata": {"name": f"batch-{i:03d}", "labels": {"omni.io/organism": "standard", "omni.io/app": "batch"}}})
        return out, services


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="render the standard organism")
    ap.add_argument("--sources", required=True, help="directory written by standard/fetch.sh")
    ap.add_argument("--copies", type=int, required=True)
    ap.add_argument("--out", required=True, help="the objects, one YAML stream")
    ap.add_argument("--manifest", required=True, help="JSON: counts, rules applied, scaled services")
    ap.add_argument("--company", action="store_true", help="the company layers: priority classes, disruption budgets, "
                    "team quotas and limit ranges (preregistration 6q)")
    a = ap.parse_args(argv)
    r = Renderer(Path(a.sources), company=a.company)
    total, services, req = Counter(), [], 0
    with open(a.out, "w") as f:
        if a.company:
            for o in company_cluster_objects():
                total[o["kind"]] += 1
                f.write("---\n" + yaml.safe_dump(o, sort_keys=False))
        for i in range(1, a.copies + 1):
            objs, svc = r.copy_objects(i)
            services += svc
            for o in objs:
                total[o["kind"]] += 1
                if o["kind"] in ("Deployment", "StatefulSet"):
                    n = int(o["spec"].get("replicas", 1) or 1)
                    req += n * int(o["spec"]["template"]["metadata"]["annotations"]["omni.io/req-m"])
                f.write("---\n" + yaml.safe_dump(o, sort_keys=False))
    man = {"copies": a.copies, "objects": dict(total), "rules_applied": dict(r.count),
           "starting_cpu_requests_m": req, "scaled_services": len(services),
           "hpa": {"target_cpu_pct": HPA_TARGET, "max": HPA_MAX}, "u100": U100, "trace_of_role": TRACE_OF,
           "trace_index": TRACE_INDEX}
    Path(a.manifest).write_text(json.dumps(man, indent=1))
    print(json.dumps({k: man[k] for k in ("copies", "objects", "starting_cpu_requests_m", "scaled_services")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
