#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor on a live cluster, end to end: the brain choosing the direction and the wires writing it.

  python3 tools/govern_v28_livetest.py --kubectl PATH --feed RUN/native --out DIR --cpp BUILD/omni_wire
                                       [--managers hpa,keda,kueue,karpenter] [--auto-s 420]

1 watch, both twins   the Python governor (tools/govern_v28.py --mode watch) and the C++ one (omni_wire --mode
                      govern-watch) read the same live feed from its first row (--from-start) for the same span; every
                      decision line must be the same, and
                      the cluster must be unchanged
2 C++ auto, switch    the C++ governor decides and writes for --auto-s seconds, then tools/omni_switch.py off: it hands
                      every written setting back; a fresh snapshot must equal the first, every touched object's spec too
3 C++ auto, SIGKILL   the C++ governor runs until it has written, then is killed outright (no chance to hand back);
                      tools/omni_switch.py watchdog --once runs the commands it registered; the snapshot must equal the
                      first
4 Python auto, end    the Python governor runs to the end of its span (--until-s) and hands back on its own
Every write is checked: inside its wire's safe range, the way its depth says (+ toward more capacity, - toward less,
0 exactly the snapshot's value), accepted by the API server. The brain runs here at short test settings (settle 20 s,
three batches of two ticks, recheck 240 s): a test of the mechanism on one copy, never a benchmark. Writes
DIR/LIVE_GOVERN_TEST.json. The master switch and its registry are kept in DIR, apart from any other governor.
"""
from __future__ import annotations

import argparse
import csv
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
from omni_v28.wires import NOT_SET, plan_move, quantity  # noqa: E402
from wire_v28_livetest import same, snapshot  # noqa: E402

PY = sys.executable
TEST = {"settle_s": 20, "batch_ticks": 2, "batches": 3, "recheck_s": 240}


def feed_now(feed):
    rows = (Path(feed) / "ticks.csv").read_text().strip().splitlines()
    return float(rows[-1].split(",")[0])


def py_cmd(a, state, mode, until):
    return [PY, str(ROOT / "tools/govern_v28.py"), "--managers", a.managers, "--feed", a.feed, "--state", str(state),
            "--mode", mode, "--until-s", str(until), "--params", json.dumps(TEST), "--kubectl", a.kubectl]


def cpp_cmd(a, state, mode, until):
    return [a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), "--managers", a.managers, "--feed", a.feed,
            "--state", str(state), "--mode", mode, "--until-s", str(until), "--params", json.dumps(TEST),
            "--kubectl", a.kubectl]


def read_jsonl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def events(decisions):
    out = {}
    for d in decisions:
        for e in d["events"]:
            out[e["kind"]] = out.get(e["kind"], 0) + 1
    return out


def check_writes(writes, s0, wires):
    """Every write inside its wire's safe range, the way its depth says, accepted by the API server."""
    orig = {(e["muscle_id"], f"{e['namespace']}/{e['name']}"): e["original"] for e in s0["entries"]}
    bad = []
    for w in writes:
        if not w["ok"]:
            bad.append({"write": w, "why": "refused by the API server"})
            continue
        o = orig.get((w["muscle_id"], w["object"]), NOT_SET)
        wire = wires[w["muscle_id"]]
        if w["depth"] == 0:
            if w["to"] != o:
                bad.append({"write": w, "why": "depth 0 but not the snapshot's own value"})
            continue
        rng = plan_move(wire, o, s0["copies"], "more", 0.0)
        q = quantity(w["to"])
        lo, hi = quantity(rng.get("low")), quantity(rng.get("high"))
        if q and lo and hi and not (min(lo[0], hi[0]) <= q[0] <= max(lo[0], hi[0])):
            bad.append({"write": w, "why": "outside the safe range"})
        base = quantity(o) if o != NOT_SET else quantity(wire["native_default"].split(" ")[0])
        sign = 1 if wire["more_capacity"] == "+" else -1
        if q and base and (q[0] - base[0]) * sign * (1 if w["depth"] > 0 else -1) < 0:
            bad.append({"write": w, "why": "the wrong way for its depth"})
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--feed", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cpp", required=True)
    ap.add_argument("--managers", default="hpa,keda,kueue,karpenter")
    ap.add_argument("--watch-s", type=float, default=300.0)
    ap.add_argument("--auto-s", type=float, default=420.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMNI_MASTER_OFF=str(out / "switch" / "OFF"), OMNI_REGISTRY=str(out / "switch" / "running"))
    switch = [PY, str(ROOT / "tools" / "omni_switch.py")]
    subprocess.run(switch + ["on"], env=env, capture_output=True)
    wires = {w["muscle_id"]: w for t in ("wires_v28.csv", "wires_more_v28.csv")
             if (ROOT / "v28" / t).exists() for w in csv.DictReader((ROOT / "v28" / t).open())}

    class A:  # the snapshot helper's arguments
        managers, kubectl = a.managers, a.kubectl
    report = {"managers": a.managers, "test settings": TEST}
    if a.managers == "auto":
        # self-wiring: both governors are given no manager; the test reads the cluster itself (discovery, read only) to
        # know what they should wire, takes its reference snapshots of exactly that, and checks each governor's own choice
        sys.path.insert(0, str(ROOT / "tools"))
        import discover_v28 as D
        rep = D.report(D.collect(a.kubectl))
        A.managers = ",".join(rep["selfwire"]["wire"])
        report["selfwire (the test's own reading)"] = rep["selfwire"]
    s0 = snapshot(out / "s0", A, env)

    # 1: both twins watch the same live feed
    until = feed_now(a.feed) + a.watch_s
    pp = subprocess.Popen(py_cmd(a, out / "watch-py", "watch", until) + ["--from-start"], env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
    pc = subprocess.Popen(cpp_cmd(a, out / "watch-cpp", "govern-watch", until) + ["--from-start"], env=env,
                          stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
    lp, _ = pp.communicate(timeout=a.watch_s + 600)
    lc, _ = pc.communicate(timeout=a.watch_s + 600)
    if a.managers == "auto":
        chose = {}
        for twin in ("py", "cpp"):
            try:
                chose[twin] = json.loads((out / f"watch-{twin}" / "discovery.json").read_text())["selfwire"]["wire"]
            except (OSError, ValueError, KeyError):
                chose[twin] = None
        report["selfwire chosen by each governor"] = {
            "python": chose["py"], "c++": chose["cpp"],
            "both the same as the test's reading": chose["py"] == chose["cpp"] == A.managers.split(",")}
    dp = (out / "watch-py" / "decisions.jsonl").read_text().splitlines()
    dc = (out / "watch-cpp" / "decisions.jsonl").read_text().splitlines()
    first = next(([k, x, y] for k, (x, y) in enumerate(zip(dp, dc)) if x != y), None)
    report["1 watch, both twins"] = {
        "ticks decided": len(dp), "identical": dp == dc, "first difference": first, "lengths": [len(dp), len(dc)],
        "muscles": json.loads((out / "watch-py" / "muscles.json").read_text()).__len__(),
        "muscles the same": json.loads((out / "watch-py" / "muscles.json").read_text()) ==
        json.loads((out / "watch-cpp" / "muscles.json").read_text()),
        "events": events(json.loads(x) for x in dp), "python said": lp.splitlines()[:1], "c++ said": lc.splitlines()[:1],
        "cluster unchanged": same(s0, snapshot(out / "s1", A, env))}

    # 2: C++ auto, then the kill switch
    p = subprocess.Popen(cpp_cmd(a, out / "auto-cpp", "govern", 1e12), env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    t_end = time.time() + a.auto_s
    while time.time() < t_end and p.poll() is None:
        time.sleep(5)
    mid = same(s0, snapshot(out / "mid2", A, env))
    t0 = time.time()
    sw = subprocess.run(switch + ["off", "--reason", "live governor test", "--wait", "120"], env=env,
                        capture_output=True, text=True)
    log, _ = p.communicate(timeout=180)
    subprocess.run(switch + ["on"], env=env, capture_output=True)
    w2 = read_jsonl(out / "auto-cpp" / "writes.jsonl")
    d2 = read_jsonl(out / "auto-cpp" / "decisions.jsonl")
    report["2 C++ auto, then the kill switch"] = {
        "ticks decided": len(d2), "events": events(d2), "writes": len(w2),
        "settings moved at the end of the run": len(mid["settings_differ"]),
        "bad writes": check_writes(w2, s0, wires), "switch off took s": round(time.time() - t0, 1),
        "switch exit": sw.returncode, "hand-back": json.loads((out / "auto-cpp" / "handback.json").read_text()),
        "summary": json.loads((out / "auto-cpp" / "summary.json").read_text()),
        "after": same(s0, snapshot(out / "s2", A, env)), "log": log.splitlines()[-3:]}

    # 3: C++ auto, killed outright once it has written; the watchdog restores
    p = subprocess.Popen(cpp_cmd(a, out / "auto-cpp-kill", "govern", 1e12), env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    t_end = time.time() + a.auto_s
    while time.time() < t_end and p.poll() is None:
        if any(w["ok"] and w["depth"] != 0 for w in read_jsonl(out / "auto-cpp-kill" / "writes.jsonl")):
            time.sleep(5)
            break
        time.sleep(3)
    mid3 = same(s0, snapshot(out / "mid3", A, env))
    os.kill(p.pid, signal.SIGKILL)
    p.wait()
    time.sleep(1)
    wd = subprocess.run(switch + ["watchdog", "--once"], env=env, capture_output=True, text=True)
    w3 = read_jsonl(out / "auto-cpp-kill" / "writes.jsonl")
    report["3 C++ auto, then SIGKILL; the watchdog restores"] = {
        "writes before the kill": len(w3), "settings moved when killed": len(mid3["settings_differ"]),
        "bad writes": check_writes(w3, s0, wires), "watchdog exit": wd.returncode,
        "watchdog said": wd.stdout.strip().splitlines()[-3:], "after": same(s0, snapshot(out / "s3", A, env))}

    # 4: Python auto, to the end of its span
    until = feed_now(a.feed) + a.auto_s
    r = subprocess.run(py_cmd(a, out / "auto-py", "auto", until), env=env, capture_output=True, text=True,
                       timeout=a.auto_s + 900)
    w4 = read_jsonl(out / "auto-py" / "writes.jsonl")
    d4 = read_jsonl(out / "auto-py" / "decisions.jsonl")
    report["4 Python auto, to the end"] = {
        "ticks decided": len(d4), "events": events(d4), "writes": len(w4), "bad writes": check_writes(w4, s0, wires),
        "hand-back": json.loads((out / "auto-py" / "handback.json").read_text()),
        "after": same(s0, snapshot(out / "s4", A, env)), "log": r.stdout.splitlines()[-2:]}

    r1, r2 = report["1 watch, both twins"], report["2 C++ auto, then the kill switch"]
    r3, r4 = report["3 C++ auto, then SIGKILL; the watchdog restores"], report["4 Python auto, to the end"]
    report["all held"] = bool(
        r1["identical"] and r1["muscles the same"] and r1["cluster unchanged"]["equal"]
        and not r2["bad writes"] and r2["after"]["equal"] and r2["switch exit"] == 0
        and not r3["bad writes"] and r3["after"]["equal"]
        and not r4["bad writes"] and r4["after"]["equal"]
        and (a.managers != "auto" or report["selfwire chosen by each governor"]["both the same as the test's reading"]))
    report["the brain wrote"] = {"C++ switch run": r2["writes"], "C++ killed run": r3["writes before the kill"],
                                 "Python run": r4["writes"]}
    (out / "LIVE_GOVERN_TEST.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    print(json.dumps({"all held": report["all held"], "identical decisions": r1["identical"], "ticks": r1["ticks decided"],
                      "the brain wrote": report["the brain wrote"],
                      "after equal": [r2["after"]["equal"], r3["after"]["equal"], r4["after"]["equal"]],
                      "events C++": r2["events"]}, indent=1))
    sys.exit(0 if report["all held"] else 1)


if __name__ == "__main__":
    main()
