#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""One column of Autothrottle's own hotel test (NSDI '24, github.com/microsoft/autothrottle), on one GitHub machine.

Everything is theirs except the machine layer (tools/rivals/autothrottle_port.py) and the Omni column:
  the app          their hotel-reservation file (DeathStarBench, 17 controlled services, images pinned by digest)
  the settings     read from their evaluation.py, not copied by hand: the services on each worker, the services their
                   brain treats apart, the line (their SLO, 100 ms at the 99th percentile), the traffic patterns and
                   each pattern's Kubernetes targets, their starting limit (32), their three-minute warm-up ramp
  the traffic      their Locust script and their recorded patterns (diurnal, diurnal-2, noisy, bursty, or a constant
                   rate), at their multiplier x SCALE: their machines hold 160 cores, a GitHub machine 4
  the columns      k8s-cpu and k8s-cpu-fast (their copies of Kubernetes' processor autoscaling, at their tuned targets),
                   autothrottle (their Captain on every service and their brain: their exploration warm-ups, then their
                   learned brain), omni (tools/rivals/omni_scaler.py)
  the score        theirs: the average of every service's limit summed, over the measured part, counted only if the
                   99th percentile response time stays within the line

  python3 tools/rivals/autothrottle_bench.py --at-dir DIR --column k8s-cpu --trace diurnal --scale 0.05 --out DIR
"""
import argparse
import ast
import datetime
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]


def their_settings(at_dir: pathlib.Path, app: str):
    """The application() call inside their function for this app, read as literals from their evaluation.py."""
    tree = ast.parse((at_dir/"evaluation.py").read_text())
    fn = {"hotel-reservation": "hotel_reservation"}[app]
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == fn:
            for call in ast.walk(node):
                if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "application":
                    kw = {k.arg: k.value for k in call.keywords}
                    out = {k: ast.literal_eval(kw[k]) for k in ("name", "slo", "nodes", "target1components",
                                                             "traces_and_targets", "trace_multiplier", "aggregate_samples")}
                    return out
    raise SystemExit(f"no application() call for {app} in their evaluation.py")


def their_constants(at_dir: pathlib.Path):
    """warmup_minutes, initial_limit and tower_targets as their application() sets them."""
    src = (at_dir/"evaluation.py").read_text()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "application":
            vals = {}
            for st in node.body:
                if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                    if st.targets[0].id in ("warmup_minutes", "initial_limit", "tower_targets"):
                        vals[st.targets[0].id] = ast.literal_eval(st.value)
            return vals
    raise SystemExit("no application() in their evaluation.py")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--at-dir", type=pathlib.Path, required=True)
    ap.add_argument("--app", default="hotel-reservation")
    ap.add_argument("--column", required=True, choices=["k8s-cpu", "k8s-cpu-fast", "autothrottle", "omni"])
    ap.add_argument("--trace", required=True, help="diurnal, diurnal-2, noisy, bursty, or a constant rate (their number)")
    ap.add_argument("--scale", type=float, required=True, help="x their multiplier, for a smaller machine")
    ap.add_argument("--trace-seconds", type=int, default=3600, help="their patterns are 3600 s; fewer for a smoke run")
    ap.add_argument("--warmups", type=int, default=2, help="autothrottle: exploration warm-ups before its measured run")
    ap.add_argument("--locust-workers", type=int, default=2)
    ap.add_argument("--out", type=pathlib.Path, required=True)
    a = ap.parse_args(argv)
    at = a.at_dir.resolve()
    out = a.out.resolve(); out.mkdir(parents=True, exist_ok=True)
    os.chdir(at)
    sys.path.insert(0, str(at))
    sys.path.insert(0, str(ROOT/"tools"/"rivals"))
    import utils as U  # theirs, unchanged
    S = their_settings(at, a.app)
    C = their_constants(at)
    slo, nodes, t1 = S["slo"], S["nodes"], set(S["target1components"])
    components = sorted(sum(nodes.values(), []))
    mult = S["trace_multiplier"] * a.scale
    warmup_seconds = C["warmup_minutes"] * 60
    initial_limit = C["initial_limit"]
    name = S["name"]
    locustfile = f"{name}/locustfile.py"
    url = "http://localhost:30001"

    def make_trace(trace_name):
        if trace_name.isdigit():
            trace = [max(1, round(int(trace_name) * a.scale))] * a.trace_seconds
        else:
            trace = [max(1, round(i * mult)) for i in U.load_trace(f"traces/{trace_name}.txt")][:a.trace_seconds]
        warm = []
        for i in range(warmup_seconds):  # their ramp: x1.1 every 5 seconds up to the pattern's first second
            warm.append(max(1, round(trace[0] * 1.1 ** ((i - warmup_seconds) / 5))))
        U.dump_trace(warm + trace, "rps.txt")
        return trace

    def deploy():  # their hotel deploy, the warm-up burst scaled to this machine
        U.kubectl_apply(f"{name}/1.json", name, 19)
        time.sleep(180)
        stamp = datetime.datetime.utcnow().isoformat() + "Z"
        tmp = pathlib.Path("tmp")/stamp
        tmp.mkdir(parents=True, exist_ok=True)
        keep = U.load_trace("rps.txt")
        U.dump_trace([max(1, round(200 * a.scale))] * 15, "rps.txt")
        p, ws = U.with_locust(tmp, locustfile, url, a.locust_workers)
        p.wait()
        for w in ws:
            w.wait()
        U.dump_trace(keep, "rps.txt")
        time.sleep(60)

    def teardown():
        U.kubectl_delete(f"{name}/1.json", name)

    def score(path, trace_len):
        alloc = U.TimeSeries.zip_with(lambda *x: sum(x), *[v for k, v in U.load_cpu_limit(path).items()]) \
            .downsample_time_weighted_average(60).slice(warmup_seconds + 30, float("inf")).average()
        lat = U.load_request_latency(path).slice(warmup_seconds, float("inf"))
        p99 = lat.percentage(99)
        return {"allocation_cores": alloc, "p99_latency_s": p99, "slo_s": slo, "slo_met": p99 <= slo,
                "average_rps": len(lat) / trace_len, "their_result": round(alloc, 2) if p99 <= slo else "N/A"}

    def run(path, scalers, tower):
        ok = U.benchmark(output_dir=path, namespace=name, locustfile=locustfile, url=url, nodes=nodes, deploy=deploy,
                         teardown=teardown, scalers=scalers, tower=tower, locust_workers=a.locust_workers)
        if not ok:
            raise SystemExit(f"benchmark did not run: {path}")

    record = {"app": name, "column": a.column, "trace": a.trace, "scale": a.scale, "their_multiplier":
              S["trace_multiplier"], "trace_seconds": a.trace_seconds, "slo_s": slo, "components": components,
              "machine": {"cores": os.cpu_count()}, "runs": []}
    samples = []
    if a.column == "autothrottle":
        make_trace("diurnal-2")  # their warm-ups run on diurnal-2
        for i in range(a.warmups):
            path = f"data/{name}/autothrottle-warmup/a{i + 1}"
            run(path, {c: {"type": "captain", "params": (0.0, initial_limit)} for c in components},
                U.ExploreTower(scaler="captain", targets=C["tower_targets"], target1components=t1, samples=[],
                               warmup=C["warmup_minutes"]))
            samples += U.load_samples(path)
            record["runs"].append({"warmup": i + 1, **score(path, min(3600, a.trace_seconds))})
        trace = make_trace(a.trace)
        path = f"data/{name}/{a.trace}/autothrottle"
        run(path, {c: {"type": "captain", "params": (0.0, initial_limit)} for c in components},
            U.VwTower(scaler="captain", targets=C["tower_targets"], target1components=t1, slo=slo, samples=samples,
                      explore=0.0, drop_samples=C["warmup_minutes"], aggregate_samples=S["aggregate_samples"]))
    elif a.column == "omni":
        from omni_scaler import OmniTower
        trace = make_trace(a.trace)
        path = f"data/{name}/{a.trace}/omni"
        tower = OmniTower(slo=slo, source=str(ROOT))
        run(path, {c: {"type": "omni", "params": (0.5, initial_limit)} for c in components}, tower)
        record["omni_tower"] = tower.log
    else:
        key = int(a.trace) if a.trace.isdigit() else a.trace
        target = S["traces_and_targets"][key][a.column][0]
        record["target"] = target
        trace = make_trace(a.trace)
        path = f"data/{name}/{a.trace}/{a.column}/{target}"
        run(path, {c: {"type": a.column, "params": (target, initial_limit)} for c in components}, U.DummyTower())
    record["result"] = score(path, len(trace))
    (out/"RESULT.json").write_text(json.dumps(record, indent=1, default=str))
    print("RESULT " + json.dumps({k: record[k] for k in ("column", "trace", "scale", "trace_seconds")} | record["result"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
