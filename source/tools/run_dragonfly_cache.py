#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Dragonfly run exactly as the Redis cache test was run (tools/run_redis.py, docs/REDIS_PREREGISTRATION.md).

The founder's order of 1 January 2027: run Dragonfly the way Redis was run. Everything is run_redis.py's own code,
imported unchanged (it is an engine file under the omni-v28 fingerprint): the same application, the same working set that
widens and narrows (1 2 3 2 3 4 5 6 5 4 3 2 1 2 1, and the burst 1 6 1 8 1 6), the same 1,500 requests a second from 32
threads, the same 2 ms line, the same declared 5 ms store trip on a miss, the same operator ceiling (64 MB) and cover
[16, 512] MB, the same compass law and the same brain on the one knob, the memory ceiling, through the server's own console
(CONFIG SET maxmemory), handed back and read back at the end of every omni arm.

Only the server differs, and each difference is stated in the receipt:
  - Dragonfly v2.2.0 (pinned and checksummed by the workflow), as shipped (one thread a core), in its own cache mode
    (--cache_mode=true). Dragonfly has no maxmemory-policy setting; its cache mode is its own eviction, so allkeys-lru is not
    written (the one Redis setting the harness writes that Dragonfly lacks; the call is skipped, nothing else is changed).
  - Every memory size is sixteen times the Redis test's: Dragonfly refuses to start under 256 MB a thread (1 GB on the
    4-core machine), and it refuses writes once its own process holds more than 1.25 times the ceiling, which its bare
    process (about 35 MB) alone nearly is at the Redis test's 64 MB. So the operator's ceiling is 1,024 MB (64 x 16), the
    cover [256, 8,192] MB, a notch 128 MB, a fail-up 2,048 MB, and the working set sixteen times larger at every notch (each
    value four times larger and four times as many keys, so a hit still answers well inside the 2 ms line). The requests a
    second, the steps, the line, the store trip, the law and the brain are the Redis test's.
  - Dragonfly is started fresh before every arm, both arms alike (a process keeps memory it held in the arm before, and
    Dragonfly counts it against the ceiling); the Redis test reused one server with FLUSHALL.

  python3 tools/run_dragonfly_cache.py --setup --binary PATH      # start Dragonfly for the run (the workflow does this)
  python3 tools/run_dragonfly_cache.py --workloads tuning --reps 3 --out DIR
  python3 tools/run_dragonfly_cache.py --report-only DIR
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import redis  # noqa: E402
import tools.run_redis as R  # noqa: E402  (the Redis test's own code, unchanged)
from tools.legal import stamp as _legal_stamp  # noqa: E402

PORT = int(os.environ.get("DRAGONFLY_PORT", "6391"))
SCALE = 16                      # every memory size x16: Dragonfly's floor is 256 MB a thread (1 GB on 4 cores); Redis's test is 64 MB
START_MB = 64 * SCALE           # Dragonfly starts at the operator's ceiling (1,024 MB, its own floor on a 4-core machine)
LOG = Path(os.environ.get("DRAGONFLY_LOG", "/tmp/omni-dragonfly.log"))
PROC_NAME = "dragonfly"         # the binary is started under this name, so its CPU is read from /proc like redis-server's
SKIPPED = []                    # settings the Redis test writes that Dragonfly does not have

R.PORT = PORT
R.NATIVE, R.NATIVE_MB = "operator", 64 * SCALE          # the operator's ceiling, x16
R.COVER_MB = (R.COVER_MB[0] * SCALE, R.COVER_MB[1] * SCALE)
R.STEP_MB, R.FAILUP_MB = R.STEP_MB * SCALE, R.FAILUP_MB * SCALE
R.WORKLOADS = {n: (vb * 4, keys * 4, steps, tuning) for n, (vb, keys, steps, tuning) in R.WORKLOADS.items()}
BINARY = None                   # the server binary, named PROC_NAME, started fresh before every arm
_server = None
_orig_config_set = redis.Redis.config_set


def _config_set(self, name, value, *a, **k):
    if name == "maxmemory-policy":           # Dragonfly has no such setting; its eviction is its cache mode, set at start
        if (name, value) not in SKIPPED:
            SKIPPED.append((name, value))
        return True
    return _orig_config_set(self, name, value, *a, **k)


redis.Redis.config_set = _config_set
_orig_pid_of = R.pid_of
R.pid_of = lambda name: _orig_pid_of(PROC_NAME)    # the server's own CPU: Dragonfly's process in place of redis-server


def start_server():
    """A fresh Dragonfly: as shipped, in its cache mode, at the operator's ceiling; waits for its answer."""
    global _server
    stop_server()
    _server = subprocess.Popen([str(BINARY), "--port", str(PORT), f"--maxmemory={START_MB}mb", "--cache_mode=true", "--dbfilename=",
                                "--logtostderr"], stdout=open(LOG, "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(60):
        try:
            if redis.Redis(host=R.HOST, port=PORT, socket_timeout=2).ping():
                return
        except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
            pass
        time.sleep(0.5)
    raise RuntimeError("dragonfly did not start")


def stop_server():
    """Stop the Dragonfly this harness started (by its own process handle, or the one named PROC_NAME it left from setup)."""
    global _server
    pid = _server.pid if _server else _orig_pid_of(PROC_NAME)
    if pid:
        try:
            os.kill(pid, 15)
        except ProcessLookupError:
            pass
        for _ in range(60):
            if not Path(f"/proc/{pid}").exists() or (_server and _server.poll() is not None):
                break
            time.sleep(0.5)
    _server = None


_orig_run_arm = R.run_arm


def _run_arm(arm, *a, **k):
    start_server()                             # a fresh process before every arm, both arms alike
    return _orig_run_arm(arm, *a, **k)


R.run_arm = _run_arm


def server_info():
    info = redis.Redis(host=R.HOST, port=PORT).info("server")
    return {"dragonfly_version": info.get("dragonfly_version", "?"), "reports_redis_version": info.get("redis_version", "?"),
            "threads": info.get("thread_count") or info.get("num_threads") or "as shipped (one a core)"}


def run_workload(name, out: Path, reps, step_s, line_ms, objective):
    start_server()                             # the Redis test reads the server's version first; every arm starts it fresh again
    rec = R.run_workload(name, out, reps, step_s, line_ms, objective)
    rec.update({"server": "dragonfly", **server_info(), "cache_mode": True, "start_mb": START_MB, "memory_scale": SCALE,
                "fresh_server_each_arm": True,
                "skipped_settings": [f"{n} {v}" for n, v in SKIPPED]})
    (out / f"redis-{name}" / f"{name}.json").write_text(json.dumps(rec, indent=1))
    return rec


def report(recs, out: Path):
    L = ["# Dragonfly, run exactly as the Redis cache test: Omni-Compass on top of a cache's operator-set memory ceiling", "",
         f"Dragonfly as shipped in its cache mode, with the operator's ceiling ({recs[0]['native_mb'] if recs else R.NATIVE_MB} MB), is "
         f"native; omni is the compass law on the ceiling through Dragonfly's own console inside [{R.COVER_MB[0]}, {R.COVER_MB[1]}] MB, "
         f"holding the application's own request latency at {R.CENTER:.0%} of the {R.LINE_MS:.0f} ms line (a hit is inside, a miss and "
         f"its {R.MISS_PENALTY_MS:.0f} ms store trip outside; the store trip is declared, not a real database). The same requests "
         "in both arms, the Redis test's own code. Memory held is the resource; the host's CPU seconds include the compass's own "
         "cost. Every row is reported, losses included.", "",
         "What differs from the Redis test: the server is Dragonfly as shipped in its own cache mode (its own eviction; Dragonfly "
         f"has no maxmemory-policy, so allkeys-lru is not written); every memory size is {SCALE} times the Redis test's (the "
         f"operator's ceiling {R.NATIVE_MB} MB, the cover [{R.COVER_MB[0]}, {R.COVER_MB[1]}] MB, a notch {R.STEP_MB} MB, each value "
         "four times larger and four times as many keys), because Dragonfly will not start under 256 MB a thread and refuses "
         "writes once its own process holds 1.25 times the ceiling; Dragonfly is started fresh before every arm, both arms alike.", ""]
    for rec in recs:
        L += [f"## {rec['workload']}: {rec['value_bytes']} B values, working set {rec['base_keys']:,} keys × notch, steps {rec['steps']} × {rec['step_s']} s"
              + (" (the tuning workload)" if rec.get("tuning") else ""), "",
              f"Dragonfly {rec.get('dragonfly_version', '?')} (it reports Redis {rec.get('reports_redis_version', rec.get('redis_version', '?'))}); "
              f"{rec['rate_rps']:.0f} requests a second offered; {len(rec['reps'])} paired repetitions; engine "
              f"{rec['engine']['version']} at `{rec['engine']['commit']}`; settings the Redis test writes that Dragonfly lacks: "
              f"{', '.join(rec.get('skipped_settings') or []) or 'none'}.", "",
              "| Gauge | native | omni | change | 95% interval of the difference | reading |", "|---|---:|---:|---:|---:|---|"]
        for k, label, direction in R.GAUGES:
            p = rec.get("paired", {}).get(k)
            if not p:
                continue
            ch = "" if p["native"] == 0 else f"{100 * p['diff'] / abs(p['native']):+.1f}%"
            L.append(f"| {label.replace('redis-server', 'dragonfly')} | {R.fmt(p['native'])} | {R.fmt(p['omni'])} | {ch} | "
                     f"{R.fmt(p['ci95'][0])} to {R.fmt(p['ci95'][1])} | {p['reading']} |")
        hb = all(r["omni"]["handed_back"] for r in rec["reps"]); fw = any(r["omni"]["foreign_writer"] for r in rec["reps"])
        L += ["", f"Every omni arm handed back to native's ceiling ({rec['native_mb'] or 'none'} MB): {'yes' if hb else 'NO'}; another "
              f"writer seen: {'yes' if fw else 'no'}; fail-ups: {sum(r['omni']['failups'] for r in rec['reps'])}.", ""]
    path = out / "DRAGONFLY.md"
    path.write_text("\n".join(_legal_stamp(L)) + "\n")
    return path


def named_binary(binary):
    """The binary under the name PROC_NAME beside it (so its CPU is read from /proc by name, as redis-server's is)."""
    exe = Path(binary).resolve()
    named = exe.parent / PROC_NAME
    if exe != named and not named.exists():
        named.write_bytes(exe.read_bytes()); named.chmod(0o755)
    return named


def setup():
    """Start Dragonfly once (the workflow's check that it runs) and print what it is."""
    start_server()
    r = redis.Redis(host=R.HOST, port=PORT, socket_timeout=2)
    print(json.dumps({**server_info(), "maxmemory_mb": int(r.config_get("maxmemory")["maxmemory"]) // R.MB,
                      "scale": SCALE, "cover_mb": list(R.COVER_MB), "workloads": R.WORKLOADS}))
    stop_server()
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--binary", default="dragonfly")
    ap.add_argument("--workloads", default="tuning")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--step-s", type=float, default=20.0)
    ap.add_argument("--line-ms", type=float, default=R.LINE_MS)
    ap.add_argument("--out", default="dragonfly-cache-out")
    ap.add_argument("--objective", default=R.DEFAULT_OBJECTIVE, choices=R.OBJECTIVES)
    ap.add_argument("--report-only", default="")
    a = ap.parse_args(argv)
    global BINARY
    BINARY = named_binary(a.binary)
    if a.setup:
        return setup()
    out = Path(a.out)
    if a.report_only:
        recs = [json.loads(f.read_text()) for f in sorted(Path(a.report_only).rglob("redis-*/*.json"))]
        print(report(recs, Path(a.report_only)))
        return 0
    names = list(R.WORKLOADS) if a.workloads == "all" else a.workloads.split(",")
    out.mkdir(parents=True, exist_ok=True)
    try:
        recs = [run_workload(n, out, a.reps, a.step_s, a.line_ms, a.objective) for n in names]
    finally:
        stop_server()
    print(report(recs, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
