#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor's gauges from a Prometheus: the reader a pilot needs on a buyer's own cluster.

  python3 tools/feed_prom_v28.py --prometheus auto --out FEED_DIR [--queries v28/feed_prom_example_kube.json]
                                 [--tick-s 5] [--until-s SECONDS] [--kubectl PATH]

--prometheus auto finds the cluster's own Prometheus by itself: the Services (read only) whose name holds "prometheus"
and that serve port 9090 (the Prometheus Operator's prometheus-operated first, then kube-prometheus-stack's, the
community chart's prometheus-server, OpenShift's prometheus-k8s, then any other; never an Alertmanager, exporter,
operator, push gateway or adapter). Inside the cluster it reads the Service's own address; outside, the address behind
the Service (its EndpointSlice), reached directly. --prometheus http://PROM:9090 names one by hand instead.

Every tick it asks the Prometheus (its HTTP API, instant queries) for the body's readings and each application's, and
writes them as FEED_DIR/ticks.csv and apps.csv, the same files and columns the plant writes, so the governor
(tools/govern_v28.py, omni_wire --mode govern) reads a buyer's cluster exactly as it reads the test stack:

  required   p95_ms (the body's 95th percentile response time), fail (its failed share), nodes (machines ready),
             pending (pods waiting for a place); if any one comes back empty or fails, that tick is not written at all:
             a reading is never invented. The governor's stale-feed guard then hands everything back if no tick comes
  optional   power_w (machines' power; absent: the brain judges without an energy cost), app_served, app_p95_ms,
             app_fail (each application, by app_label: the work served and the parts the per-part guard watches).
             The work is in whatever unit app_served gives (millicores served, good requests a second), one unit for
             the whole run. With no work reading the brain's load check fails, so it keeps nothing (it may still try,
             and every trial is undone); the count of such ticks is printed. No traffic at all makes the failed share
             0/0: no reading, no tick, and the stale-feed guard hands everything back

A restarted reader appends to the same files on the same clock (FEED_DIR/feed_start.json), so the feed's time never
runs back; each restart is noted in feed_restarts.jsonl. The queries are data (a JSON file). Without one, they read the test stack's own gauges (the plant's /metrics). For a
buyer, v28/feed_prom_example_kube.json maps the common exporters (an HTTP latency histogram and request counter,
kube-state-metrics, Kepler); the operator adjusts the metric names to the buyer's own.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

PLANT = {"p95_ms": "omni_plant_p95_ms", "fail": "omni_plant_fail_share", "nodes": "omni_plant_nodes",
         "pending": "omni_plant_pending_pods", "power_w": "omni_plant_power_watts",
         "app_served": "omni_plant_app_served_millicores", "app_p95_ms": "omni_plant_app_p95_ms",
         "app_fail": "omni_plant_app_fail_share", "app_label": "app"}
REQUIRED = ("p95_ms", "fail", "nodes", "pending")


PREFER = ("prometheus-operated", "kube-prometheus-stack-prometheus", "prometheus-server", "prometheus-k8s", "prometheus")
NOT_PROM = ("alertmanager", "exporter", "operator", "pushgateway", "adapter", "blackbox", "node-")


def find_prometheus(kubectl):
    """The cluster's own Prometheus, found by itself (read only): its address, or None if the cluster has none."""
    r = subprocess.run([kubectl, "get", "services", "-A", "-o", "jsonpath={range .items[*]}{.metadata.namespace} "
                        "{.metadata.name} {range .spec.ports[*]}{.port},{end}{\"\\n\"}{end}"],
                       capture_output=True, text=True, timeout=60)
    found = []
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        parts = line.split()
        if len(parts) < 3:
            continue
        ns, name, ports = parts[0], parts[1], [x for x in parts[2].split(",") if x]
        if "prometheus" not in name or any(w in name for w in NOT_PROM) or "9090" not in ports:
            continue
        rank = next((k for k, pre in enumerate(PREFER) if name == pre or name.endswith("-" + pre)), len(PREFER))
        found.append((rank, ns, name))
    if not found:
        return None
    _, ns, name = sorted(found)[0]
    if os.environ.get("KUBERNETES_SERVICE_HOST"):          # inside the cluster: the Service's own address
        return f"http://{name}.{ns}.svc:9090"
    # outside the cluster: the address behind the Service (its EndpointSlice, read only), reached directly
    r = subprocess.run([kubectl, "get", "endpointslices", "-n", ns, "-l", f"kubernetes.io/service-name={name}", "-o",
                        "jsonpath={range .items[*]}{range .endpoints[*]}{.addresses[0]} {end}|{range .ports[*]}{.port} "
                        "{end}{\"\\n\"}{end}"], capture_output=True, text=True, timeout=60)
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        addrs, _, ports = line.partition("|")
        if addrs.split() and ports.split():
            return f"http://{addrs.split()[0]}:{ports.split()[0]}"
    return None


def query(prom, q, timeout=5.0):
    """An instant query: a list of (labels, value), or None if the call failed."""
    url = prom.rstrip("/") + "/api/v1/query?" + urllib.parse.urlencode({"query": q})
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            doc = json.loads(r.read())
    except (OSError, ValueError):
        return None
    if doc.get("status") != "success":
        return None
    res = doc.get("data", {}).get("result", [])
    out = []
    for item in res if isinstance(res, list) else []:
        try:
            v = float(item["value"][1])
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if v == v and v not in (float("inf"), float("-inf")):
            out.append((item.get("metric", {}), v))
    return out


def scalar(prom, q):
    r = query(prom, q) if q else None
    if not r:
        return None
    s = 0.0
    for _, v in r:
        s += v
    return s


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted():
        print(N.NOTICE)
        return 0
    N.announce("omni-v28 feed")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--prometheus", default="auto", help="auto (find the cluster's own Prometheus) or its address")
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--queries", default="", help="a JSON file of queries (default: the test stack's own gauges)")
    ap.add_argument("--tick-s", type=float, default=5.0)
    ap.add_argument("--until-s", type=float, default=float("inf"))
    a = ap.parse_args()
    if a.prometheus == "auto":
        while True:                                        # a cluster whose Prometheus is not up yet: wait, never guess
            found = find_prometheus(a.kubectl)
            if found:
                a.prometheus = found
                break
            print("feed: no Prometheus found yet; looking again in 30 s", flush=True)
            time.sleep(30)
        print(f"feed: found the cluster's Prometheus: {a.prometheus}", flush=True)
    Q = dict(PLANT)
    if a.queries:
        Q.update({k: v for k, v in json.loads(Path(a.queries).read_text()).items() if not k.startswith("_")})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ticks, apps = open(out / "ticks.csv", "a"), open(out / "apps.csv", "a")
    if ticks.tell() == 0:
        ticks.write("t,step,p95_ms,fail,nodes,schedulable,alloc_m,use_m,power_w,pending,pods,writes,jobs\n")
    if apps.tell() == 0:
        apps.write("t,step,app,demand_m,served_m,ready_pods,req_m,worst_rho,p95_ms,fail\n")
    start = out / "feed_start.json"
    if start.exists():                                # a restarted reader keeps the feed's clock: time never runs back
        t0 = float(json.loads(start.read_text())["unix_time"])
        with open(out / "feed_restarts.jsonl", "a") as f:
            f.write(json.dumps({"unix_time": time.time(), "t": time.time() - t0}) + "\n")
    else:
        t0 = time.time()
        start.write_text(json.dumps({"unix_time": t0, "prometheus": a.prometheus, "queries": Q}) + "\n")
    written = skipped = no_work = 0
    label = Q.get("app_label", "app")
    while True:
        now = time.time()
        t = now - t0
        if t > a.until_s:
            break
        body = {k: scalar(a.prometheus, Q.get(k, "")) for k in REQUIRED + ("power_w",)}
        if any(body[k] is None for k in REQUIRED):
            skipped += 1                                   # never invent a reading: no tick at all
        else:
            per = {}
            for key in ("app_served", "app_p95_ms", "app_fail"):
                rows = query(a.prometheus, Q[key]) if Q.get(key) else None
                for labels, v in rows or []:
                    name = labels.get(label)
                    if name:
                        per.setdefault(name, {})[key] = v
            if not any("app_served" in d for d in per.values()):
                no_work += 1
            ts = f"{t:.1f}"
            for name in sorted(per):
                d = per[name]
                apps.write(f"{ts},0,{name},0,{d.get('app_served', 0.0):.0f},0,0,0,{d.get('app_p95_ms', 0.0):.1f},"
                           f"{d.get('app_fail', 0.0):.5f}\n")
            apps.flush()
            ticks.write(f"{ts},0,{body['p95_ms']:.1f},{body['fail']:.5f},{int(round(body['nodes']))},0,0,0,"
                        f"{(body['power_w'] or 0.0):.0f},{int(round(body['pending']))},0,0,0\n")
            ticks.flush()
            written += 1
        time.sleep(max(0.0, a.tick_s - (time.time() - now)))
    print(json.dumps({"ticks_written": written, "ticks_skipped_blind": skipped, "ticks_without_work": no_work}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
