# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The standard organism's modelled load and its gauges (docs/STANDARD_ORGANISM_PREREGISTRATION.md). Class S.

The cluster, the scalers, the machine autoscaler, the descheduler and Omni-Compass are the real programs; the machines
are KWOK nodes and the work is modelled here, the same way in both arms:

  * demand: service s of layer L at time t asks for  U_s x request_s x m_L(t)  millicores, m_L the load multiplier of
    the layer's public recording (standard/traces.py) at that bin; the day's 24 bins run STEP_S seconds each.
  * the CPU reading of each pod: KWOK's ClusterResourceUsage evaluates the same formula itself, divided by the pod's
    annotation omni.io/r, which this plant keeps equal to the service's ready pods (one write per pod when the count
    changes); a pod not yet counted reads exactly its request x 0.5, the scaler's target, so it pushes neither way.
  * service time: each web service answers in BASE_MS / (1 - rho), rho = demand / (ready pods x request x BURST),
    capped at rho 0.95; above rho 1 the share 1 - 1/rho of its requests fail (shed). An application's response time is
    its slowest web service's; its p95 is 3 x the mean (the exponential tail, ln 20). No ready pod: every request fails.
  * the queue (OMB consumers): messages arrive at A_PEAK x m(t) a second, each consumer serves MU a second; the backlog
    is what KEDA reads.  The functions: requests a second, A_FN x m(t), what KEDA reads.
  * batch: jobs arrive each bin, round(J_PEAK x m(t)) per copy (J_PEAK 2), cycling through the four job shapes; KWOK completes a
    job's pod after the shape's run time from the moment it runs.
  * power of a node: IDLE_W + (MAX_W - IDLE_W) x its modelled CPU use / its allocatable CPU (8-core node, 100 W idle,
    300 W busy); an empty node that is cordoned still draws idle until the machine autoscaler removes it.

Writes (OUT): latency.csv (the organism's response time, the feed Omni-Compass reads), ticks.csv (every gauge every
TICK_S), apps.csv (per application), events.jsonl (writes it made), and serves http://127.0.0.1:PORT/v?svc=ns/name for
KEDA's metrics-api scaler.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import atexit
import signal
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prices  # noqa: E402  standard/prices.py: each machine's price an hour

STEP_S = float(os.environ.get("STD_STEP_S", "108"))   # 108 s a bin (the wandering test); a smoke test may shorten it
TICK_S = 5.0
BASE_MS = 50.0
BURST = 2.0
SLO_MS = 500.0
A_PEAK, MU, LAG_TARGET = 400.0, 100.0, 500.0
A_FN, FN_TARGET = 60.0, 10.0
J_PEAK = 2
JOB_SHAPES = [("hibench-wordcount", 4, 120), ("hibench-kmeans", 4, 240), ("terasort", 8, 300), ("tpcds-q", 4, 180)]
IDLE_W, MAX_W = 100.0, 300.0
PATCH_WORKERS, PATCH_BATCH = 8, 3000    # the share writes go out 8 at a time, at most 3,000 a pass
TRACE_NAMES = ["wikipedia2026", "azurellm2024", "azurepods2026", "azurelmm2024"]


def milli(q) -> float:
    q = str(q)
    if q.endswith("m"):
        return float(q[:-1])
    if q.endswith("n"):
        return float(q[:-1]) / 1e6
    if q.endswith("u"):
        return float(q[:-1]) / 1e3
    return float(q) * 1000.0


def _die_with_parent():
    """The child gets SIGTERM when the plant goes, however it goes (Linux prctl PR_SET_PDEATHSIG)."""
    try:
        import ctypes
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGTERM)
    except Exception:  # noqa: BLE001
        pass


# A new machine's starting mark (preregistration 6x). The node controller's own not-ready mark could be lifted in the instant a
# booting node had no Ready reading yet; a pod placed then stayed not ready for good, in both arms (stamp-15 runs 46-52). This
# mark is put on by the machine manager (Karpenter's startup mark, the cluster autoscaler's template) and lifted only by the
# plant, once the node reads Ready; the cluster autoscaler is told it is a startup mark (--startup-taint).
STARTING = "omni.io/starting"

class Api:
    """The API server through one `kubectl proxy` (plain HTTP on 127.0.0.1)."""

    def __init__(self, kubectl: str, port: int):
        self.base = f"http://127.0.0.1:{port}"
        self.proc = subprocess.Popen([kubectl, "proxy", f"--port={port}", "--accept-hosts=^127\\.0\\.0\\.1$"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=_die_with_parent)
        atexit.register(self.close)          # a stopped plant never leaves its proxy holding the port
        for _ in range(100):
            try:
                urllib.request.urlopen(self.base + "/version", timeout=2).read()
                return
            except Exception:  # noqa: BLE001
                time.sleep(0.2)
        raise SystemExit("kubectl proxy did not start")

    def get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=60) as r:
            return json.loads(r.read())

    def patch(self, path, body):
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode(), method="PATCH",
                                     headers={"Content-Type": "application/merge-patch+json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()

    def post(self, path, body):
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()

    def delete(self, path):
        req = urllib.request.Request(self.base + path, method="DELETE")
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()

    def watch(self, path, on_event, stop):
        """List then watch, forever (re-listing on any break)."""
        while not stop.is_set():
            try:
                lst = self.get(path)
                on_event("SYNC", lst.get("items", []))
                rv = lst["metadata"]["resourceVersion"]
                sep = "&" if "?" in path else "?"
                url = f"{self.base}{path}{sep}watch=1&resourceVersion={rv}&allowWatchBookmarks=true&timeoutSeconds=300"
                with urllib.request.urlopen(url, timeout=330) as r:
                    for line in r:
                        if stop.is_set():
                            return
                        ev = json.loads(line)
                        if ev.get("type") == "ERROR":
                            break
                        if ev.get("type") != "BOOKMARK":
                            on_event(ev["type"], [ev["object"]])
            except Exception as e:  # noqa: BLE001  the watch is re-established
                print(f"watch {path}: {e}", file=sys.stderr)
                time.sleep(1)

    def close(self):
        if self.proc.poll() is None:
            self.proc.terminate()


def day_table(traces: dict) -> list:
    """The day's multipliers in the plant's order. All four recordings or none: a missing one stops the run
    (docs/STANDARD_ORGANISM_PREREGISTRATION.md, section 5: "A recording that cannot be read stops the run; nothing is
    substituted"). A flat 1.0 once stood in for a missing recording, so a day without one ran that layer at its peak."""
    missing = [n for n in TRACE_NAMES if n not in traces]
    if missing:
        raise SystemExit(f"recording(s) missing from the day's file: {', '.join(missing)}; the run stops "
                         f"(nothing is substituted)")
    return [traces[n]["multiplier"] for n in TRACE_NAMES]


class Plant:
    def __init__(self, a):
        self.a = a
        self.out = Path(a.out); self.out.mkdir(parents=True, exist_ok=True)
        tr = json.loads(Path(a.traces).read_text())["traces"]
        self.mult = day_table(tr)
        self.t0 = a.t0
        self.api = Api(a.kubectl, a.proxy_port)
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.pods = {}          # uid -> dict(ns, name, svc, r, phase, node, ready, role, app, req, u100, trace, job)
        self.svc_ready = defaultdict(int)
        self.svc_meta = {}      # ns/svc -> dict(role, app, req_per_pod, u100, trace)
        self.nodes = {}         # name -> dict(cpu_m, schedulable, ready, annotated)
        self.writes = 0
        self.started = 0      # starting marks lifted (one per machine that came up)
        self.backlog = defaultdict(float)
        self.jobs_made = 0
        self.ev = open(self.out / "events.jsonl", "a")
        from concurrent.futures import ThreadPoolExecutor
        self.pool = ThreadPoolExecutor(max_workers=PATCH_WORKERS)

    # ---- time and demand ----
    def k(self, now=None):
        e = (now or time.time()) - self.t0
        return 0 if e < 0 else min(23, int(e // STEP_S))

    def m(self, trace, now=None):
        return self.mult[trace][self.k(now)]

    # ---- watches ----
    def on_pod(self, typ, items):
        with self.lock:
            if typ == "SYNC":
                self.pods = {}
            for p in items:
                md, st, sp = p["metadata"], p.get("status", {}), p.get("spec", {})
                uid = md["uid"]
                if typ == "DELETED":
                    self.pods.pop(uid, None)
                    continue
                ann, lab = md.get("annotations", {}) or {}, md.get("labels", {}) or {}
                if "omni.io/svc" not in ann:
                    continue
                ready = any(c.get("type") == "Ready" and c.get("status") == "True" for c in st.get("conditions", []) or [])
                self.pods[uid] = {"ns": md["namespace"], "name": md["name"], "svc": f"{md['namespace']}/{ann['omni.io/svc']}",
                                  "r": int(ann.get("omni.io/r", "0") or 0), "phase": st.get("phase"), "node": sp.get("nodeName"),
                                  "ready": ready and st.get("phase") == "Running", "role": lab.get("omni.io/role", "web"),
                                  "app": lab.get("omni.io/app", "?"), "req": float(ann.get("omni.io/req-m", "100")),
                                  "u100": float(ann.get("omni.io/u100", "200")), "trace": int(ann.get("omni.io/trace", "0")),
                                  "job": bool(lab.get("job-name"))}

    def on_node(self, typ, items):
        with self.lock:
            if typ == "SYNC":
                self.nodes = {}
            for n in items:
                md, st, sp = n["metadata"], n.get("status", {}), n.get("spec", {})
                if typ == "DELETED":
                    self.nodes.pop(md["name"], None)
                    continue
                if (md.get("labels", {}) or {}).get("type") != "kwok":
                    continue
                ready = any(c.get("type") == "Ready" and c.get("status") == "True" for c in st.get("conditions", []) or [])
                cpu_m = milli((st.get("allocatable") or {}).get("cpu", "8"))
                self.nodes[md["name"]] = {"cpu_m": cpu_m, "ready": ready,
                                          "price_h": prices.price_of(md.get("labels") or {}, cpu_m),
                                          "schedulable": not sp.get("unschedulable", False),
                                          "annotated": "metrics.k8s.io/resource-metrics-path" in (md.get("annotations") or {}),
                                          "taints": list(sp.get("taints") or []), "rv": md.get("resourceVersion")}

    # ---- the writes the model needs ----
    def keep_annotations(self):
        with self.lock:
            ready = defaultdict(int)
            for p in self.pods.values():
                if p["ready"] and not p["job"]:
                    ready[p["svc"]] += 1
            self.svc_ready = ready
            todo = [(p["ns"], p["name"], ready.get(p["svc"], 0)) for p in self.pods.values()
                    if p["ready"] and not p["job"] and p["r"] != ready.get(p["svc"], 0)]
            todo_jobs = [(p["ns"], p["name"], 1) for p in self.pods.values() if p["job"] and p["ready"] and p["r"] != 1]
            nodes = [n for n, v in self.nodes.items() if not v["annotated"]]
            up = [(n, v["rv"], [t for t in v["taints"] if t.get("key") != STARTING]) for n, v in self.nodes.items()
                  if v["ready"] and any(t.get("key") == STARTING for t in v["taints"])]
        def one(item):
            ns, name, r = item
            try:
                self.api.patch(f"/api/v1/namespaces/{ns}/pods/{name}", {"metadata": {"annotations": {"omni.io/r": str(r)}}})
                return 1
            except Exception:  # noqa: BLE001  the pod went away; the next pass sees it
                return 0
        work = (todo + todo_jobs)[:PATCH_BATCH]          # a bounded pass, so a burst never stalls the day's clock
        if work:
            self.writes += sum(self.pool.map(one, work))
        for n in nodes:
            try:
                self.api.patch(f"/api/v1/nodes/{n}", {"metadata": {"annotations": {
                    "metrics.k8s.io/resource-metrics-path": f"/metrics/nodes/{n}/metrics/resource"}}})
            except Exception:  # noqa: BLE001
                pass
        for n, rv, rest in up:
            # lift the starting mark from a machine that reads Ready; the other marks kept as they are. The node's own version
            # rides along, so a write that crosses another one is refused and the next pass reads the node again.
            try:
                self.api.patch(f"/api/v1/nodes/{n}", {"metadata": {"resourceVersion": rv}, "spec": {"taints": rest}})
                self.started += 1
            except Exception:  # noqa: BLE001
                pass

    def make_jobs(self, step):
        n = round(J_PEAK * self.mult[2][step])
        for c in range(1, self.a.copies + 1):
            ns = f"batch-{c:03d}"
            for j in range(n):
                shape, par, run_s = JOB_SHAPES[(step * J_PEAK + j) % len(JOB_SHAPES)]
                name = f"{shape}-s{step:02d}-{j}"
                tmpl = {"metadata": {"labels": {"omni.io/app": "batch", "omni.io/copy": str(c), "omni.io/role": "batch"},
                                     "annotations": {"omni.io/r": "1", "omni.io/fixed-m": "1000", "omni.io/u100": "100", "omni.io/req-m": "1000",
                                                     "omni.io/trace": "2", "omni.io/svc": name,
                                                     "omni.io/run-ms": str(run_s * 1000)}},
                        "spec": {"restartPolicy": "Never", "nodeSelector": {"type": "kwok"},
                                 "tolerations": [{"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}],
                                 "containers": [{"name": "job", "image": f"{shape}:standard",
                                                 "resources": {"requests": {"cpu": "1000m", "memory": "2Gi"}}}]}}
                job = {"apiVersion": "batch/v1", "kind": "Job",
                       "metadata": {"name": name, "namespace": ns, "labels": {"omni.io/app": "batch"}},
                       "spec": {"parallelism": par, "completions": par, "backoffLimit": 0, "ttlSecondsAfterFinished": 600,
                                "template": tmpl}}
                if self.a.scheduler:
                    tmpl["spec"]["schedulerName"] = self.a.scheduler     # the batch layer's own scheduler (scheduler-plugins)
                if self.a.kueue:
                    job["metadata"]["labels"]["kueue.x-k8s.io/queue-name"] = "batch"
                    job["spec"]["suspend"] = True
                try:
                    self.api.post(f"/apis/batch/v1/namespaces/{ns}/jobs", job)
                    self.jobs_made += 1
                except Exception as e:  # noqa: BLE001
                    print(f"job {ns}/{name}: {e}", file=sys.stderr)

    # ---- the gauges ----
    def gauges(self, now):
        with self.lock:
            pods = list(self.pods.values()); nodes = dict(self.nodes); ready = dict(self.svc_ready)
        svc = {}
        for p in pods:
            s = svc.setdefault(p["svc"], {"role": p["role"], "app": p["app"], "req": p["req"], "u100": p["u100"],
                                          "trace": p["trace"], "pending": 0, "job": p["job"]})
            if p["phase"] == "Pending":
                s["pending"] += 1
        node_use = defaultdict(float)
        apps = defaultdict(lambda: {"demand_m": 0.0, "served_m": 0.0, "worst_rho": 0.0, "fail": 0.0, "weight": 0.0,
                                    "pods": 0, "req_m": 0.0})
        for name, s in svc.items():
            if s["job"]:
                continue
            m = self.mult[s["trace"]][self.k(now)]
            demand = s["u100"] / 100.0 * s["req"] * m
            r = ready.get(name, 0)
            cap = r * s["req"] * BURST
            rho = demand / cap if cap > 0 else math.inf
            app = s["app"].split("-")[0]
            g = apps[(s["app"])]
            g["demand_m"] += demand; g["served_m"] += min(demand, cap); g["pods"] += r; g["req_m"] += r * s["req"]
            if s["role"] == "web":
                g["worst_rho"] = max(g["worst_rho"], rho)
            del app
        for p in pods:
            if p["ready"] and p["node"]:
                m = self.mult[p["trace"]][self.k(now)]
                r = max(1, ready.get(p["svc"], 1)) if not p["job"] else 1
                node_use[p["node"]] += p["u100"] / 100.0 * p["req"] * m / r if not p["job"] else p["req"]
        lat = {}
        for app, g in apps.items():
            rho = g["worst_rho"]
            if rho == 0.0:
                continue
            fail = 1.0 if math.isinf(rho) else max(0.0, 1.0 - 1.0 / rho) if rho > 1.0 else 0.0
            mean = BASE_MS / (1.0 - min(rho, 0.95))
            g["fail"] = fail; g["p95_ms"] = 3.0 * mean; g["weight"] = g["demand_m"]
            lat[app] = g
        wsum = sum(g["weight"] for g in lat.values()) or 1.0
        p95 = sum(g["p95_ms"] * g["weight"] for g in lat.values()) / wsum
        fail = sum(g["fail"] * g["weight"] for g in lat.values()) / wsum
        n_ready = [n for n, v in nodes.items() if v["ready"]]
        # a machine counts from its launch, as a cloud bills it: one still starting (preregistration 6v) is paid for and
        # draws its idle power before it is Ready; only a Ready machine takes pods. A machine's power scales with its size:
        # 100 W idle and 300 W busy for every 8 cores (the menu's 8-core type, the one machine of every earlier run, reads
        # exactly as before)
        power = sum((IDLE_W + (MAX_W - IDLE_W) * min(1.0, node_use.get(n, 0.0) / max(1.0, nodes[n]["cpu_m"])))
                    * nodes[n]["cpu_m"] / 8000.0 for n in nodes)
        pending = sum(1 for p in pods if p["phase"] == "Pending")
        return {"p95": p95, "fail": fail, "apps": apps, "nodes": len(nodes), "starting": len(nodes) - len(n_ready),
                "schedulable": sum(1 for n in n_ready if nodes[n]["schedulable"]),
                "alloc_m": sum(nodes[n]["cpu_m"] for n in n_ready), "use_m": sum(node_use.values()),
                "power_w": power, "pending": pending, "pods": len(pods),
                "price_h": sum(nodes[n].get("price_h", 0.0) for n in nodes)}

    # ---- KEDA's metrics-api ----
    def prom_text(self):
        """The latest tick's gauges as Prometheus gauges (served at /metrics): what a buyer's own exporters give, so the
        v28 governor's Prometheus reader (tools/feed_prom_v28.py) is tested against a real Prometheus scraping these."""
        last = getattr(self, "last_metrics", None)
        if last is None:
            return "# no tick yet\n"
        _, g = last
        out = []
        def gauge(name, help_, rows):
            out.append(f"# HELP {name} {help_}")
            out.append(f"# TYPE {name} gauge")
            for labels, v in rows:
                lab = ("{" + ",".join(f'{k}="{w}"' for k, w in labels.items()) + "}") if labels else ""
                out.append(f"{name}{lab} {float(v):.6g}")
        gauge("omni_plant_p95_ms", "the organism's 95th percentile response time (ms)", [({}, g["p95"])])
        gauge("omni_plant_fail_share", "the organism's failed share of requests", [({}, g["fail"])])
        gauge("omni_plant_nodes", "machines launched (paid for from launch; a starting one included)", [({}, g["nodes"])])
        gauge("omni_plant_pending_pods", "pods waiting for a place", [({}, g["pending"])])
        gauge("omni_plant_power_watts", "the machines' modelled power (W)", [({}, g["power_w"])])
        apps = sorted(g["apps"].items())
        gauge("omni_plant_app_served_millicores", "work served by each application", [({"app": a}, v["served_m"]) for a, v in apps])
        gauge("omni_plant_app_p95_ms", "each application's 95th percentile (ms)",
              [({"app": a}, v.get("p95_ms", 0.0)) for a, v in apps])
        gauge("omni_plant_app_fail_share", "each application's failed share", [({"app": a}, v["fail"]) for a, v in apps])
        return "\n".join(out) + "\n"

    def keda_value(self, svc):
        with self.lock:
            role = next((p["role"] for p in self.pods.values() if p["svc"] == svc), None)
        if role == "queue":
            return self.backlog[svc]
        if role == "function":
            return A_FN * self.m(1)
        return 0.0

    def serve(self):
        plant = self

        class H(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                if self.path.startswith("/metrics"):       # the gauges in Prometheus's text format, for a real scrape
                    body = plant.prom_text().encode()
                    self.send_response(200); self.send_header("Content-Type", "text/plain; version=0.0.4")
                    self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
                    return
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                v = plant.keda_value(q.get("svc", [""])[0])
                body = json.dumps({"value": round(v, 3)}).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

            def log_message(self, *a):
                pass
        srv = ThreadingHTTPServer(("127.0.0.1", self.a.port), H)   # KEDA runs beside it on this machine
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        return srv

    def run(self):
        threading.Thread(target=self.api.watch, args=("/api/v1/pods?labelSelector=omni.io%2Fapp", self.on_pod, self.stop),
                         daemon=True).start()
        threading.Thread(target=self.api.watch, args=("/api/v1/nodes", self.on_node, self.stop), daemon=True).start()
        srv = self.serve()
        lat = open(self.out / "latency.csv", "a"); ticks = open(self.out / "ticks.csv", "a"); appf = open(self.out / "apps.csv", "a")
        if lat.tell() == 0:
            lat.write("elapsed_seconds,latency_ms,ok\n")
        if ticks.tell() == 0:
            ticks.write("t,step,p95_ms,fail,nodes,schedulable,alloc_m,use_m,power_w,pending,pods,writes,jobs,price_h\n")
        if appf.tell() == 0:
            appf.write("t,step,app,demand_m,served_m,ready_pods,req_m,worst_rho,p95_ms,fail\n")
        end = self.t0 + 24 * STEP_S + self.a.tail_s

        def gauge_loop():
            last_tick = 0.0
            while not self.stop.is_set():
                now = time.time()
                dt = now - last_tick if last_tick else TICK_S
                last_tick = now
                with self.lock:
                    queues = {p["svc"] for p in self.pods.values() if p["role"] == "queue"}
                    ready = dict(self.svc_ready)
                for q in queues:
                    self.backlog[q] = max(0.0, self.backlog[q] + (A_PEAK * self.m(3, now) - ready.get(q, 0) * MU) * dt)
                try:
                    g = self.gauges(now)
                except Exception as e:  # noqa: BLE001  a reading that fails is skipped, never invented
                    print(f"gauges: {e!r}", file=sys.stderr); time.sleep(TICK_S); continue
                e = now - self.t0
                self.last_metrics = (e, g)
                ok = 1 if g["fail"] < 0.01 else 0
                lat.write(f"{e:.2f},{g['p95']:.1f},{ok}\n"); lat.flush()
                ticks.write(f"{e:.1f},{self.k(now)},{g['p95']:.1f},{g['fail']:.5f},{g['nodes']},{g['schedulable']},{g['alloc_m']:.0f},"
                            f"{g['use_m']:.0f},{g['power_w']:.0f},{g['pending']},{g['pods']},{self.writes},{self.jobs_made},{g['price_h']:.4f}\n")
                ticks.flush()
                for app, v in sorted(g["apps"].items()):
                    appf.write(f"{e:.1f},{self.k(now)},{app},{v['demand_m']:.0f},{v['served_m']:.0f},{v['pods']},{v['req_m']:.0f},"
                               f"{v['worst_rho']:.4f},{v.get('p95_ms', 0):.1f},{v['fail']:.5f}\n")
                appf.flush()
                time.sleep(max(0.0, TICK_S - (time.time() - now)))
        threading.Thread(target=gauge_loop, daemon=True).start()
        last_step = -1
        while time.time() < end and not self.stop.is_set():
            now = time.time()
            if now - self.t0 >= 0 and self.k(now) != last_step:
                last_step = self.k(now)
                if self.a.batch:
                    threading.Thread(target=self.make_jobs, args=(last_step,), daemon=True).start()
            self.keep_annotations()
            time.sleep(1.0)
        self.stop.set(); srv.shutdown(); self.api.close()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="the standard organism's modelled load")
    ap.add_argument("--traces", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--t0", type=float, required=True, help="unix time of bin 0 (the same constant the usage expression holds)")
    ap.add_argument("--copies", type=int, required=True)
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--proxy-port", type=int, default=8011)
    ap.add_argument("--port", type=int, default=8090)
    ap.add_argument("--tail-s", type=float, default=60.0)
    ap.add_argument("--batch", action="store_true")
    ap.add_argument("--kueue", action="store_true")
    ap.add_argument("--scheduler", default="", help="the schedulerName of the batch layer's pods (scheduler-plugins)")
    a = ap.parse_args(argv)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))     # a stopped plant runs its exit handlers
    Plant(a).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
