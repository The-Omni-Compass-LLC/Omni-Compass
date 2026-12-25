# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Where the omni-v28 governor starts reading its feed, both twins: never on readings taken before it began.

  python3 tools/govern_v28_feedtest.py --cpp BUILD/omni_wire [--out results/organism_v28/GOVERN_FEED_TEST.json]

No cluster: the governors run in watch against a kubectl that answers every list with no objects (a script this test
writes), so the brain has no muscle and decides each tick on the feed alone; what is checked is which ticks it reads.
Each case starts both governors on a prepared feed, then appends ticks the way the plant and the reader do (an
application's rows first, then the tick's row) and reads the decision lines:

  a  ten whole ticks already there          the first decision is the first tick appended
  b  the next tick's application rows        that tick is passed over (its application rows may be cut); the first
     already there, its tick row not yet      decision is the tick after it
  c  no feed yet                             every tick is read
  d  --from-start (the audit replay)         every tick from the first row is read
  e  --from-start with writing asked for     refused (exit 2) by both twins
  f  --from-start with the live switch on    the switch is ignored: nothing written, no registration
  g  a feed that ends in a blank line        read on from there, as in a

Both twins must write the same decision lines, byte for byte, in every case. Writes the report as JSON.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
TICK_HEAD = "t,step,p95_ms,fail,nodes,schedulable,alloc_m,use_m,power_w,pending,pods,writes,jobs\n"
APP_HEAD = "t,step,app,demand_m,served_m,ready_pods,req_m,worst_rho,p95_ms,fail\n"
FAKE_KUBECTL = """#!/bin/sh
# answers every list with no objects; refuses anything else
if [ "$1" = "get" ]; then echo '{"apiVersion": "v1", "kind": "List", "items": []}'; exit 0; fi
exit 1
"""


def tick_rows(k):
    t = f"{5.0 * k:.1f}"
    p95 = 150.0 + 40.0 * ((k * 7) % 5)
    apps = [f"{t},0,{name},0,{1000 + 10 * k + j},0,0,0,{p95 + j:.1f},0.00000\n" for j, name in enumerate(("alpha", "beta"))]
    tick = f"{t},0,{p95:.1f},0.00000,{4 + k % 3},0,0,0,{900 + k},0,0,0,0\n"
    return apps, tick


def write_ticks(d, ks, with_tick=True):
    with open(d / "apps.csv", "a") as fa, open(d / "ticks.csv", "a") as ft:
        if fa.tell() == 0:
            fa.write(APP_HEAD)
        if ft.tell() == 0:
            ft.write(TICK_HEAD)
        for k in ks:
            apps, tick = tick_rows(k)
            fa.writelines(apps)
            fa.flush()
            if with_tick:
                ft.write(tick)
                ft.flush()


def append_tick_row(d, k):
    with open(d / "ticks.csv", "a") as ft:
        ft.write(tick_rows(k)[1])


def start(a, kubectl, feed, state, env, extra_py=(), extra_cpp=(), until=1e9):
    py = subprocess.Popen([PY, str(ROOT / "tools/govern_v28.py"), "--managers", "hpa", "--feed", str(feed), "--state",
                           str(state / "py"), "--until-s", str(until), "--kubectl", str(kubectl), *extra_py],
                          env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    cpp = subprocess.Popen([a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), "--managers", "hpa", "--mode",
                            "govern-watch", "--feed", str(feed), "--state", str(state / "cpp"), "--until-s", str(until),
                            "--kubectl", str(kubectl), *extra_cpp],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return py, cpp


def decisions(state, twin):
    p = state / twin / "decisions.jsonl"
    return p.read_text().splitlines() if p.exists() else []


def first_t(lines):
    return json.loads(lines[0])["t"] if lines else None


def run_case(a, kubectl, base, name, prepare, append, until, env, extra=()):
    d = base / name
    feed, state = d / "feed", d / "state"
    feed.mkdir(parents=True)
    prepare(feed)
    py, cpp = start(a, kubectl, feed, state, env, extra, extra, until)
    time.sleep(4.0)                                 # both read the feed's end before anything is appended
    append(feed)
    out_py, _ = py.communicate(timeout=120)
    out_cpp, _ = cpp.communicate(timeout=120)
    dp, dc = decisions(state, "py"), decisions(state, "cpp")
    return {"exit": [py.returncode, cpp.returncode], "decisions": len(dp), "first tick read (t)": first_t(dp),
            "identical": dp == dc and len(dp) > 0,
            "wrote nothing": not (state / "py" / "writes.jsonl").read_text().strip()
            and not ((state / "cpp" / "writes.jsonl").exists() and (state / "cpp" / "writes.jsonl").read_text().strip())}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cpp", required=True)
    ap.add_argument("--out", default=str(ROOT / "results/organism_v28/GOVERN_FEED_TEST.json"))
    a = ap.parse_args()
    base = Path(tempfile.mkdtemp(prefix="omni-feedtest-"))
    kubectl = base / "kubectl"
    kubectl.write_text(FAKE_KUBECTL)
    kubectl.chmod(0o755)
    env = dict(os.environ, OMNI_MASTER_OFF=str(base / "switch" / "OFF"), OMNI_REGISTRY=str(base / "switch" / "running"))
    report = {}

    def appender(ks):
        def go(feed):
            for k in ks:
                write_ticks(feed, [k])
                time.sleep(0.05)
        return go

    # a: ten whole ticks there; append 11..16; the last waits for a next row, so 11..15 are decided
    r = run_case(a, kubectl, base, "a", lambda f: write_ticks(f, range(1, 11)), appender(range(11, 17)), 5.0 * 15, env)
    r["expected first t"] = 55.0
    r["held"] = r["identical"] and r["first tick read (t)"] == 55.0 and r["decisions"] == 5 and r["wrote nothing"]
    report["a ten whole ticks already there"] = r

    # b: tick 11's application rows there, its tick row not yet; then its tick row arrives, then 12..16
    def prep_b(f):
        write_ticks(f, range(1, 11))
        write_ticks(f, [11], with_tick=False)

    def app_b(f):
        append_tick_row(f, 11)
        appender(range(12, 17))(f)
    r = run_case(a, kubectl, base, "b", prep_b, app_b, 5.0 * 15, env)
    r["expected first t"] = 60.0
    r["held"] = r["identical"] and r["first tick read (t)"] == 60.0 and r["decisions"] == 4 and r["wrote nothing"]
    report["b a tick's application rows there, its row not yet"] = r

    # c: no feed yet
    r = run_case(a, kubectl, base, "c", lambda f: None, appender(range(1, 7)), 5.0 * 5, env)
    r["expected first t"] = 5.0
    r["held"] = r["identical"] and r["first tick read (t)"] == 5.0 and r["decisions"] == 5 and r["wrote nothing"]
    report["c no feed yet"] = r

    # d: the audit replay from the first row
    r = run_case(a, kubectl, base, "d", lambda f: write_ticks(f, range(1, 11)), appender(range(11, 14)), 5.0 * 12, env,
                 ("--from-start",))
    r["expected first t"] = 5.0
    r["held"] = r["identical"] and r["first tick read (t)"] == 5.0 and r["decisions"] == 12 and r["wrote nothing"]
    report["d --from-start reads every tick"] = r

    # e: replay with writing asked for: refused by both
    feed = base / "e" / "feed"
    feed.mkdir(parents=True)
    write_ticks(feed, range(1, 4))
    e_py = subprocess.run([PY, str(ROOT / "tools/govern_v28.py"), "--managers", "hpa", "--feed", str(feed), "--state",
                           str(base / "e" / "py"), "--mode", "auto", "--from-start", "--kubectl", str(kubectl)],
                          env=env, capture_output=True, text=True, timeout=60)
    e_cpp = subprocess.run([a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), "--managers", "hpa", "--mode", "govern",
                            "--feed", str(feed), "--state", str(base / "e" / "cpp"), "--from-start", "--kubectl",
                            str(kubectl)], env=env, capture_output=True, text=True, timeout=60)
    report["e --from-start with --mode auto or govern"] = {
        "exit": [e_py.returncode, e_cpp.returncode], "held": e_py.returncode == 2 and e_cpp.returncode == 2,
        "said": [e_py.stderr.strip().splitlines()[-1:], e_cpp.stderr.strip().splitlines()[-1:]]}

    # f: replay with the live switch saying AUTO: ignored
    mode = base / "f-mode"
    mode.write_text("AUTO\n")
    r = run_case(a, kubectl, base, "f", lambda f: write_ticks(f, range(1, 11)), appender(range(11, 14)), 5.0 * 12, env,
                 ("--from-start", "--mode-file", str(mode)))
    reg = base / "switch" / "running"
    r["registered"] = bool(reg.exists() and any(reg.iterdir()))
    r["held"] = r["identical"] and r["decisions"] == 12 and r["wrote nothing"] and not r["registered"]
    report["f --from-start with the switch on AUTO"] = r

    # g: a blank line at the end of both files
    def prep_g(f):
        write_ticks(f, range(1, 11))
        for name in ("apps.csv", "ticks.csv"):
            with open(f / name, "a") as fh:
                fh.write("\n")
    r = run_case(a, kubectl, base, "g", prep_g, appender(range(11, 17)), 5.0 * 15, env)
    r["expected first t"] = 55.0
    r["held"] = r["identical"] and r["first tick read (t)"] == 55.0 and r["decisions"] == 5 and r["wrote nothing"]
    report["g a feed that ends in a blank line"] = r

    report["all held"] = all(v["held"] for v in report.values() if isinstance(v, dict))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    if report["all held"]:
        shutil.rmtree(base, ignore_errors=True)        # kept for a look when a case fails
    return 0 if report["all held"] else 1


if __name__ == "__main__":
    sys.exit(main())
