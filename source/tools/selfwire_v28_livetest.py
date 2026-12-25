#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring on a live cluster: a manager stopped and started while both governors run, nobody naming one.

  python3 tools/selfwire_v28_livetest.py --kubectl PATH --feed RUN --out DIR --cpp BUILD/omni_wire
                                         --stop-pid PID --restart 'COMMAND' [--restart-env K=V ...] [--rediscover-s 30]

Both governors start with --managers auto: the Python one watching (tools/govern_v28.py), the C++ one writing (omni_wire
--mode govern, under its own master switch kept in DIR). Each reads the cluster itself (discovery, read only) and wires
what it finds running. Then the manager whose controller is PID is stopped: its lease is no longer renewed, discovery
stops counting it as running, and each governor must drop it at its next reading (the C++ one hands every written setting
back first). Then the controller is started again (COMMAND): each governor must wire it again. At the end both are stopped
(SIGTERM): the C++ one hands everything back, and a fresh reading of every setting must equal the one taken before they
began. Every write is checked against its wire's safe range. Writes DIR/SELFWIRE_TEST.json. A test of the mechanism on
one copy, never a benchmark.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from wire_v28_livetest import same, snapshot  # noqa: E402
from govern_v28_livetest import TEST  # noqa: E402
import discover_v28 as D  # noqa: E402

PY = sys.executable


def readings(path):
    try:
        return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    except OSError:
        return []


def wait_both(conds, since, timeout, step=2.0):
    """Seconds from `since` until each condition first held (None if it never did), all watched together."""
    got = {k: None for k in conds}
    while time.time() - since < timeout and any(v is None for v in got.values()):
        for k, c in conds.items():
            if got[k] is None and c():
                got[k] = round(time.time() - since, 1)
        time.sleep(step)
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--feed", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cpp", required=True)
    ap.add_argument("--stop-pid", type=int, required=True)
    ap.add_argument("--restart", required=True)
    ap.add_argument("--restart-env", action="append", default=[])
    ap.add_argument("--manager", default="argo", help="the manager the stopped controller belongs to")
    ap.add_argument("--rediscover-s", type=float, default=30.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMNI_MASTER_OFF=str(out / "switch" / "OFF"), OMNI_REGISTRY=str(out / "switch" / "running"))
    subprocess.run([PY, str(ROOT / "tools" / "omni_switch.py"), "on"], env=env, capture_output=True)
    first = D.report(D.collect(a.kubectl))["selfwire"]["wire"]

    class A:  # the snapshot helper's arguments: every manager the cluster offers to wire now
        managers, kubectl = ",".join(first), a.kubectl
    s0 = snapshot(out / "s0", A, env)
    params = json.dumps(TEST)
    common = ["--managers", "auto", "--feed", a.feed, "--kubectl", a.kubectl, "--params", params,
              "--rediscover-s", str(a.rediscover_s)]
    py = subprocess.Popen([PY, str(ROOT / "tools/govern_v28.py"), *common, "--state", str(out / "py"), "--mode", "watch"],
                          env=env, stdout=open(out / "py.log", "w"), stderr=subprocess.STDOUT)
    cpp = subprocess.Popen([a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), *common, "--state", str(out / "cpp"),
                            "--mode", "govern"], env=env, stdout=open(out / "cpp.log", "w"), stderr=subprocess.STDOUT)
    report = {"manager toggled": a.manager, "wired at the start (the test's own reading)": first,
              "rediscover_s": a.rediscover_s}
    time.sleep(a.rediscover_s * 2 + 30)                    # both wired and the C++ one writing

    def has(twin, m, present):
        rs = readings(out / twin / "selfwire.jsonl")
        return bool(rs) and ((m in rs[-1]["wire"]) == present)

    os.kill(a.stop_pid, signal.SIGTERM)                    # the controller stops: its lease is no longer renewed
    t_stop = time.time()
    dropped = wait_both({t: (lambda t=t: has(t, a.manager, False)) for t in ("py", "cpp")}, t_stop, 300)
    report["stopped: dropped after (s)"] = dropped
    renv = dict(os.environ, **dict(kv.split("=", 1) for kv in a.restart_env))
    restarted = subprocess.Popen(a.restart.split(), env=renv, stdout=open(out / "restarted.log", "w"),
                                 stderr=subprocess.STDOUT, start_new_session=True)
    t_start = time.time()
    rewired = wait_both({t: (lambda t=t: has(t, a.manager, True)) for t in ("py", "cpp")}, t_start, 300)
    report["started again: wired again after (s)"] = rewired
    report["restarted controller pid"] = restarted.pid
    time.sleep(a.rediscover_s)
    for p in (cpp, py):
        p.send_signal(signal.SIGTERM)
    for p in (cpp, py):
        try:
            p.wait(timeout=180)
        except subprocess.TimeoutExpired:
            p.kill()
    report["each governor's readings of the cluster"] = {
        t: [{"wire": r["wire"]} for r in readings(out / t / "selfwire.jsonl")] for t in ("py", "cpp")}
    report["re-wirings (each governor's log)"] = {
        t: [ln.strip() for ln in (out / f"{t}.log").read_text().splitlines() if "re-wired" in ln] for t in ("py", "cpp")}
    hb = readings(out / "cpp" / "handbacks.jsonl")
    report["C++ hand-backs"] = hb
    writes = readings(out / "cpp" / "writes.jsonl")
    report["C++ writes"] = {"ok": sum(1 for w in writes if w.get("ok")), "refused": sum(1 for w in writes if not w.get("ok"))}
    s9 = snapshot(out / "s9", A, env)
    report["after: every setting as before"] = same(s0, s9)
    report["all held"] = bool(all(v is not None for v in dropped.values()) and all(v is not None for v in rewired.values())
                              and all(h.get("settings_not_back", 1) == 0 and h.get("specs_not_back", 1) == 0 for h in hb)
                              and report["after: every setting as before"]["equal"])
    (out / "SELFWIRE_TEST.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    print(json.dumps({k: report[k] for k in ("stopped: dropped after (s)", "started again: wired again after (s)",
                                            "C++ writes", "all held")}))
    return 0 if report["all held"] else 1


if __name__ == "__main__":
    sys.exit(main())
