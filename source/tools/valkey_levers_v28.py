#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""How big is each Valkey lever's gain? One lever setting against Valkey as shipped, on Valkey's own dashboard workload.

Written before any run (the founder's order of 1 January 2027: measure the levers the lever audit named):

  Valkey     9.2.2 built from its own source (tag 9.2.2, commit c949477343c6), started the way Valkey's own benchmark
             harness starts it (valkey-io/valkey-perf-benchmark, commit aca36188713e): --save '' --appendonly no
             --protected-mode no --maxmemory-policy allkeys-lru, no memory ceiling, no I/O threads. Pinned to cores 0-1,
             the benchmark to cores 2-3, as Valkey's own harness pins server and client apart.
  Workload   Valkey's dashboard settings (configs/benchmark-configs.json): 50 clients, batches of 10, 16-byte values,
             10,000,000 keys, 2 benchmark threads, in the dashboard's order: SET, GET, RPUSH, LPUSH, LPOP, SADD, SPOP,
             HSET, MGET, LRANGE, ZPOPMIN, XADD. XRANGE is on the dashboard list but Valkey's own harness and benchmark tool
             cannot run it, so it is left out. Each command 5 s warm-up then 30 s measured (the dashboard uses 10 s and
             120 s; shortened so 13 settings x 3 runs fit in GitHub's time, the same for every arm).
  Arms       native (as shipped) and the setting, in the order native, setting, setting, native: two pairs a run, a
             fresh server every arm. The job is run three times (A, B, C), each on its own machine.
  A sham     one job's "setting" changes nothing: its spread is this machine's noise.
  Measured   per command: requests a second, P50 and P99 (Valkey's own benchmark), the server's processor seconds
             (from the system's own accounting of every thread), memory used after.
  Readings   per command and for all 12 (geometric mean): the paired change; a lever counts when A, B and C agree in sign
             and the change is larger than the sham's largest.

  python3 tools/valkey_levers_v28.py --server PATH --bench PATH --setting io-threads=2 [--base ...] --out DIR
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

PORT = 7301
COMMANDS = ["set", "get", "rpush", "lpush", "lpop", "sadd", "spop", "hset", "mget", "lrange_100", "zpopmin", "xadd"]
LOAD = ["-r", "10000000", "-d", "16", "-P", "10", "-c", "50", "--threads", "2"]
WARM_S, RUN_S = int(os.environ.get("LEVERS_WARM_S", 5)), int(os.environ.get("LEVERS_RUN_S", 30))
SERVER_CPUS, CLIENT_CPUS = "0-1", "2-3"


def sh(args, timeout=600):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def cli(server, *a):
    c = Path(server).with_name("valkey-cli")
    return sh([str(c), "-p", str(PORT), *a]).stdout.strip()


def start(server, settings, workdir):
    # an absolute folder: Valkey moves into --dir before it opens its log file, so a relative path would point nowhere
    d = Path(workdir).resolve(); d.mkdir(parents=True, exist_ok=True)
    cmd = ["taskset", "-c", SERVER_CPUS, server, "--port", str(PORT), "--dir", str(d), "--daemonize", "yes",
           "--logfile", str(d / "server.log"), "--save", "", "--appendonly", "no", "--protected-mode", "no",
           "--maxmemory-policy", "allkeys-lru"]
    for k, v in settings.items():
        cmd += [f"--{k}", v]
    sh(cmd)
    for _ in range(100):
        if cli(server, "ping") == "PONG":
            return int(dict(x.split(":", 1) for x in cli(server, "info", "server").splitlines() if ":" in x)["process_id"])
        time.sleep(0.1)
    raise SystemExit("server did not start")


def stop(server):
    cli(server, "shutdown", "nosave")
    for _ in range(100):
        if cli(server, "ping") != "PONG":
            return
        time.sleep(0.1)


def cpu_s(pid):
    hz = os.sysconf("SC_CLK_TCK"); tot = 0
    for t in Path(f"/proc/{pid}/task").iterdir():
        try:
            st = (t / "stat").read_text(); f = st[st.rindex(")") + 2:].split()
            tot += int(f[11]) + int(f[12])
        except (OSError, ValueError):
            pass
    return tot / hz


def bench(benchbin, test, seconds):
    r = sh(["taskset", "-c", CLIENT_CPUS, benchbin, "-p", str(PORT), *LOAD, "-t", test, "--duration", str(seconds),
            "--csv"], timeout=seconds + 120)
    rows = list(csv.reader(io.StringIO(r.stdout)))
    if len(rows) < 2:
        return None
    h, v = rows[0], rows[-1]
    get = lambda k: float(v[h.index(k)]) if k in h else None  # noqa: E731
    return {"rps": get("rps"), "p50_ms": get("p50_latency_ms"), "p99_ms": get("p99_latency_ms")}


def arm(server, benchbin, settings, workdir):
    pid = start(server, settings, workdir)
    read_back = {k: cli(server, "config", "get", k).splitlines()[-1] for k in settings}
    out = {"settings": settings, "read_back": read_back, "commands": {}}
    for t in COMMANDS:
        bench(benchbin, t, WARM_S)
        c0 = cpu_s(pid)
        m = bench(benchbin, t, RUN_S)
        c1 = cpu_s(pid)
        mem = dict(x.split(":", 1) for x in cli(server, "info", "memory").splitlines() if ":" in x)
        if m:
            m.update({"server_cpu_s": round(c1 - c0, 3), "cpu_us_per_request": 1e6 * (c1 - c0) / max(1.0, m["rps"] * RUN_S),
                      "used_memory_mb": round(int(mem.get("used_memory", 0)) / 2**20, 1)})
        out["commands"][t] = m
        print(f"    {t:10s} {m}", flush=True)
    stop(server)
    return out


def parse_settings(items):
    d = {}
    for s in items or []:
        for kv in s.split(","):
            if kv.strip():
                k, v = kv.split("=", 1); d[k.strip()] = v.strip()
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--server", required=True)
    ap.add_argument("--bench", required=True)
    ap.add_argument("--setting", action="append", default=[], help="the lever arm's settings, k=v[,k=v]; empty = sham")
    ap.add_argument("--base", action="append", default=[], help="settings both arms share (e.g. io-threads=2)")
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    base, lever = parse_settings(a.base), parse_settings(a.setting)
    lever_arm = {**base, **lever}
    a.out.mkdir(parents=True, exist_ok=True)
    arms = []
    for i, (label, s) in enumerate([("native", base), ("lever", lever_arm), ("lever", lever_arm), ("native", base)]):
        print(f"ARM {i + 1} {label} {s}", flush=True)
        arms.append({"arm": label, **arm(a.server, a.bench, s, a.out / f"arm{i + 1}")})
    pairs = [(arms[0], arms[1]), (arms[3], arms[2])]
    res = {"name": a.name, "base": base, "lever": lever, "commands": {}}
    for t in COMMANDS:
        ch = []
        for n, l in pairs:
            nm, lm = n["commands"].get(t), l["commands"].get(t)
            if nm and lm and nm["rps"] and lm["rps"]:
                ch.append({"rps_pct": 100 * (lm["rps"] / nm["rps"] - 1),
                           "p99_pct": 100 * (lm["p99_ms"] / nm["p99_ms"] - 1) if nm["p99_ms"] else None,
                           "cpu_per_req_pct": 100 * (lm["cpu_us_per_request"] / nm["cpu_us_per_request"] - 1)
                           if nm["cpu_us_per_request"] else None})
        res["commands"][t] = {"pairs": ch, "rps_pct": sum(c["rps_pct"] for c in ch) / len(ch) if ch else None}
    logs = [math.log(1 + c["rps_pct"] / 100) for t in COMMANDS for c in res["commands"][t]["pairs"]]
    res["all_12_rps_pct"] = 100 * (math.exp(sum(logs) / len(logs)) - 1) if logs else None
    cpu = [math.log(1 + c["cpu_per_req_pct"] / 100) for t in COMMANDS for c in res["commands"][t]["pairs"]
           if c["cpu_per_req_pct"] is not None]
    res["all_12_cpu_per_request_pct"] = 100 * (math.exp(sum(cpu) / len(cpu)) - 1) if cpu else None
    (a.out / "ARMS.json").write_text(json.dumps(arms, indent=1))
    (a.out / "RESULT.json").write_text(json.dumps(res, indent=1))
    print("RESULT " + json.dumps({"name": a.name, "all_12_rps_pct": res["all_12_rps_pct"],
                                  "all_12_cpu_per_request_pct": res["all_12_cpu_per_request_pct"],
                                  "per_command_rps_pct": {t: res["commands"][t]["rps_pct"] for t in COMMANDS}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
