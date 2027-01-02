#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The live body's feed for the governor and for commissioning, from real meters only: the load generator's own counts
(requests answered and failed, the 95th percentile of their response times) and Kubernetes' own (machines ready, the
application's pods running, pods waiting anywhere). Every tick it appends:

  FEED/ticks.csv  t, p95_ms, fail, nodes, power_w, pending, pods     (the governor's plant files)
  FEED/apps.csv   t, app, served_m, p95_ms, fail
  FEED/flat.csv   t, work, pods, nodes, p95_ms                       (commissioning's window: work and its cost)

power_w is a declared model, 100 W a machine (class S; no meter reads it here): it moves with the machines only, so the
brain counts it as the same reading as machines, once. A harness for tools/e2e_selfwire_v28.py; it decides nothing.

  python3 tools/kind_feed_v28.py --stats stats.jsonl --app php-apache --namespace default --out FEED [--tick 5]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path


def kube(kubectl, *args):
    r = subprocess.run([kubectl, *args, "-o", "json"], capture_output=True, text=True, timeout=30, check=True)
    return json.loads(r.stdout)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--stats", required=True)
    ap.add_argument("--app", required=True)
    ap.add_argument("--namespace", default="default")
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--tick", type=float, default=5.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = {"ticks.csv": "t,p95_ms,fail,nodes,power_w,pending,pods\n", "apps.csv": "t,app,served_m,p95_ms,fail\n",
             "flat.csv": "t,work,pods,nodes,p95_ms\n",
             # the response-time file the six-state organ reads (omni_controller/muscles.py latency_window): one row a
             # second of the load's own meter, its 95th percentile, ok when the second served anything (twenty-fourth stamp)
             "latency.csv": "elapsed_seconds,latency_ms,ok\n"}
    for name, head in files.items():
        (out / name).write_text(head)
    t0, seen, off = time.time(), -1, 0
    while True:
        time.sleep(a.tick)
        t = round(time.time() - t0, 1)
        rows = []
        p = Path(a.stats)
        if p.exists():
            with p.open() as f:
                f.seek(off)
                data = f.read()
            cut = data.rfind("\n")
            if cut >= 0:
                off += cut + 1
                rows = [json.loads(x) for x in data[:cut].splitlines() if x.strip()]
        rows = [r for r in rows if r["t"] > seen]
        if rows:
            seen = max(r["t"] for r in rows)
        if rows:
            with (out / "latency.csv").open("a") as f:
                for r in rows:
                    f.write(f"{r['t']},{r['p95_ms']},{1 if r['ok'] else 0}\n")
        ok, fail = sum(r["ok"] for r in rows), sum(r["fail"] for r in rows)
        p95 = max([r["p95_ms"] for r in rows if r["ok"]] or [0.0])    # the tick's worst second, never an average
        try:
            nodes = sum(1 for n in kube(a.kubectl, "get", "nodes")["items"]
                        if any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"].get("conditions", []))
                        and "node-role.kubernetes.io/control-plane" not in n["metadata"].get("labels", {}))
            pods_all = kube(a.kubectl, "get", "pods", "-A")["items"]
        except (subprocess.SubprocessError, json.JSONDecodeError):
            continue                                       # a tick the cluster could not be read is left out whole
        pending = sum(1 for q in pods_all if q["status"].get("phase") == "Pending")
        pods = sum(1 for q in pods_all if q["metadata"].get("namespace") == a.namespace
                   and q["metadata"].get("labels", {}).get("app") == a.app and q["status"].get("phase") == "Running")
        share = fail / (ok + fail) if ok + fail else 0.0
        with (out / "apps.csv").open("a") as f:
            f.write(f"{t},{a.app},{ok},{p95},{share:.6f}\n")
        with (out / "flat.csv").open("a") as f:
            f.write(f"{t},{ok},{pods},{nodes},{p95}\n")
        with (out / "ticks.csv").open("a") as f:          # last: the governor hands a tick on once its apps are written
            f.write(f"{t},{p95},{share:.6f},{nodes},{100 * nodes},{pending},{pods}\n")


if __name__ == "__main__":
    main()
