#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The v28 wires on a live cluster, end to end: watch, recommend, auto with the kill switch, auto killed outright.

  python3 tools/wire_v28_livetest.py --kubectl PATH --out DIR [--managers hpa,keda,kueue]

1 watch       snapshot every setting; nothing written
2 recommend   plan every move; a second snapshot must equal the first (nothing written)
3 auto, then the kill switch: moves one step at a time; mid-run tools/omni_switch.py off; the wire hands every setting
              back and reads them again; a fresh snapshot must equal the first, every touched object's whole spec too
4 auto, then killed outright (SIGKILL, no chance to hand back): tools/omni_switch.py watchdog --once runs the restore
              commands the wire registered before its first write; a fresh snapshot must equal the first
Every move is checked to have stayed inside its safe range and gone the asked way. Writes DIR/LIVE_WIRE_TEST.json.
The master switch and its registry are kept in DIR, apart from any other governor on the machine.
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
from omni_v28.wires import NOT_SET, go_in_unit, quantity  # noqa: E402

UNITS = {}                           # each wire's unit: a duration is read in it ("2m" on a setting in seconds is 120)


def _num(v, muscle):
    """A written value as a number in its wire's unit (a duration converted), or None."""
    g = go_in_unit(v, UNITS.get(muscle, ""))
    if g is not None:
        return g
    q = quantity(v)
    return q[0] if q else None

PY = sys.executable


EXTRA = []                           # --sensed DIR --key KEY --cluster NAME, passed to every wire_v28.py run
EXTRA_CPP = []                       # the same for the C++ executor (its key option is --arm-key)


def wire(args, env, **kw):
    return subprocess.run([PY, str(ROOT / "tools" / "wire_v28.py"), *args, *EXTRA], env=env, capture_output=True, text=True,
                          **kw)


def auto_cmd(a, state, direction):
    common = ["--managers", a.managers, "--mode", "auto", "--state", str(state), "--kubectl", a.kubectl,
              "--direction", direction, "--steps", str(a.steps), "--hold", str(a.hold)]
    if a.cpp:
        return [a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), *common, *EXTRA_CPP]
    return [PY, str(ROOT / "tools/wire_v28.py"), *common, *EXTRA]


def snapshot(state, a, env):
    r = wire(["--managers", a.managers, "--mode", "watch", "--state", str(state), "--kubectl", a.kubectl], env)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    return json.loads((state / "snapshot.json").read_text())


def same(s0, s1):
    """Every setting and every touched object's spec as in s0."""
    k = lambda e: (e["muscle_id"], e["namespace"], e["name"])  # noqa: E731
    a = {k(e): e["original"] for e in s0["entries"]}
    b = {k(e): e["original"] for e in s1["entries"]}
    spec_a = {x: json.dumps(v, sort_keys=True) for x, v in s0["objects"].items()}
    spec_b = {x: json.dumps(v, sort_keys=True) for x, v in s1["objects"].items()}
    settings_diff = sorted(str(x) for x in set(a) | set(b) if a.get(x) != b.get(x))
    spec_diff = sorted(x for x in set(spec_a) | set(spec_b) if spec_a.get(x) != spec_b.get(x))
    return {"settings": len(a), "objects": len(spec_a), "settings_differ": settings_diff, "specs_differ": spec_diff,
            "equal": not settings_diff and not spec_diff}


def server_refused(writes):
    """The steps the server itself refused (its own limit): each must leave the setting where it was, and the setting must
    never be stepped again in the run; one stepped again after its refusal is a fault (in check_writes)."""
    return [w for w in writes if not w["ok"] and w.get("error") != "hand-back not recorded on disk; not written"]


def check_writes(writes, wires_more, direction):
    """Every write inside its range and the asked way; a setting the server refused never stepped again."""
    bad = []
    for n, w in enumerate(writes):
        if not w["ok"]:
            if w.get("error") == "hand-back not recorded on disk; not written":
                bad.append({"write": w, "why": "hand-back not recorded"})
            elif any(x["muscle_id"] == w["muscle_id"] and x["object"] == w["object"] for x in writes[n + 1:]):
                bad.append({"write": w, "why": "stepped again after the server refused it"})
            continue
        m = w["muscle_id"]
        q = _num(w["to"], m)
        if "range" in w:
            lo, hi = _num(w["range"][0], m), _num(w["range"][1], m)
            if q is not None and lo is not None and hi is not None and not (lo <= q <= hi):
                bad.append({"write": w, "why": "outside the safe range"})
        f = _num(w["from"], m) if w.get("from", NOT_SET) != NOT_SET else None
        sign = wires_more[w["muscle_id"]]
        # a numeric choice has no capacity side: "more" is the higher number (omni_v28.wires.step)
        want = (1 if direction == "more" else -1) * (-1 if sign == "-" else 1)
        if f is not None and q is not None and (q - f) * want < 0:
            bad.append({"write": w, "why": "the wrong way"})
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--managers", default="hpa,keda,kueue")
    ap.add_argument("--run-s", type=float, default=30.0, help="seconds the wire runs in auto before the switch or the kill")
    ap.add_argument("--steps", type=int, default=3, help="auto steps (each moves every setting one step)")
    ap.add_argument("--hold", type=float, default=20.0, help="seconds held after each auto step")
    ap.add_argument("--cpp", help="the C++ executor (omni_wire): it plans, writes and hands back in steps 2 to 4, and its "
                    "plan is compared line by line with the Python's; the Python's snapshots stay the referee")
    ap.add_argument("--sensed", help="the wires self-wiring sensed (tools/selfwire_v28.py), with --key and --cluster")
    ap.add_argument("--key", help="the operator's arming key file, for the sensed wires' signature")
    ap.add_argument("--cluster", default="", help="the cluster's name, as the sensed wires' signature names it")
    a = ap.parse_args()
    if a.sensed:
        EXTRA.extend(["--sensed", a.sensed] + (["--key", a.key] if a.key else []) + ["--cluster", a.cluster])
        EXTRA_CPP.extend(["--sensed", a.sensed] + (["--arm-key", a.key] if a.key else []) + ["--cluster", a.cluster])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMNI_MASTER_OFF=str(out / "switch" / "OFF"), OMNI_REGISTRY=str(out / "switch" / "running"))
    switch = [PY, str(ROOT / "tools" / "omni_switch.py")]
    subprocess.run(switch + ["on"], env=env, capture_output=True)
    import csv
    wires_more = {w["muscle_id"]: w["more_capacity"] for t in ("wires_v28.csv", "wires_more_v28.csv")
                  if (ROOT / "v28" / t).exists() for w in csv.DictReader((ROOT / "v28" / t).open())}
    UNITS.update({w["muscle_id"]: w["unit"] for t in ("wires_v28.csv", "wires_more_v28.csv")
                  if (ROOT / "v28" / t).exists() for w in csv.DictReader((ROOT / "v28" / t).open())})
    if a.sensed:                          # the wires self-wiring sensed on this body
        wires_more.update({w["muscle_id"]: w["more_capacity"]
                           for w in csv.DictReader((Path(a.sensed) / "SENSED_WIRES.csv").open())})
    report = {"managers": a.managers}

    s0 = snapshot(out / "s0", a, env)
    report["1 watch"] = {"settings read": len(s0["entries"]), "objects": len(s0["objects"]), "copies": s0["copies"],
                         "left native": len(s0["refused"]),
                         "left native, why": sorted({r["why"] for r in s0["refused"]})}

    r = wire(["--managers", a.managers, "--mode", "recommend", "--state", str(out / "rec"), "--kubectl", a.kubectl,
              "--direction", "more"], env)
    planned = [x for x in r.stdout.splitlines() if x.startswith("  V28-")]
    report["2 recommend"] = {"moves planned": len(planned), "examples": planned[:6]}
    if a.cpp:
        for d in ("more", "less"):
            py_out = wire(["--managers", a.managers, "--mode", "recommend", "--state", str(out / f"rec-py-{d}"),
                           "--kubectl", a.kubectl, "--direction", d], env).stdout
            cpp_out = subprocess.run([a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), "--managers", a.managers,
                                      "--mode", "recommend", "--state", str(out / f"rec-cpp-{d}"), "--kubectl", a.kubectl,
                                      "--direction", d, *EXTRA_CPP], env=env, capture_output=True, text=True).stdout
            pl, cl = py_out.splitlines(), cpp_out.splitlines()
            report["2 recommend"][f"C++ against Python, {d}"] = {
                "lines": len(pl), "identical": pl == cl,
                "first differences": [[x, y] for x, y in zip(pl, cl) if x != y][:3] + ([["lengths", f"{len(pl)} {len(cl)}"]] if len(pl) != len(cl) else [])}
    report["2 recommend"]["cluster unchanged"] = same(s0, snapshot(out / "s1", a, env))

    # 3: auto, then the kill switch
    p = subprocess.Popen(auto_cmd(a, out / "auto1", "more"), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True)
    time.sleep(a.run_s)
    mid = snapshot(out / "mid1", a, env)
    moved = same(s0, mid)
    t0 = time.time()
    sw = subprocess.run(switch + ["off", "--reason", "live wire test", "--wait", "120"], env=env, capture_output=True,
                        text=True)
    log, _ = p.communicate(timeout=180)
    hb = json.loads((out / "auto1" / "handback.json").read_text())
    writes = json.loads((out / "auto1" / "writes.json").read_text())
    subprocess.run(switch + ["on"], env=env, capture_output=True)
    report["3 auto, then the kill switch"] = {
        "writes": len(writes), "write steps": sorted({w["step"] for w in writes}),
        "settings moved while running": len(moved["settings_differ"]), "objects changed while running": len(moved["specs_differ"]),
        "writes outside range, the wrong way or refused": check_writes(writes, wires_more, "more"),
        "steps the server itself refused (nothing changed; never stepped again)": server_refused(writes),
        "switch off took s": round(time.time() - t0, 1), "switch exit": sw.returncode,
        "hand-back": hb, "after": same(s0, snapshot(out / "s3", a, env)), "wire log": log.splitlines()[-4:]}

    # 4: auto, then killed outright; the watchdog restores
    p = subprocess.Popen(auto_cmd(a, out / "auto2", "less"), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True)
    time.sleep(a.run_s)
    mid2 = same(s0, snapshot(out / "mid2", a, env))
    os.kill(p.pid, signal.SIGKILL)
    p.wait()
    time.sleep(1)
    wd = subprocess.run(switch + ["watchdog", "--once"], env=env, capture_output=True, text=True)
    writes2 = json.loads((out / "auto2" / "writes.json").read_text()) if (out / "auto2" / "writes.json").exists() else []
    report["4 auto, then SIGKILL; the watchdog restores"] = {
        "writes before the kill": len(writes2), "settings moved while running": len(mid2["settings_differ"]),
        "writes outside range, the wrong way or refused": check_writes(writes2, wires_more, "less"),
        "steps the server itself refused (nothing changed; never stepped again)": server_refused(writes2),
        "watchdog exit": wd.returncode, "watchdog said": wd.stdout.strip().splitlines()[-3:],
        "after": same(s0, snapshot(out / "s4", a, env))}

    ok = (report["2 recommend"]["cluster unchanged"]["equal"]
          and report["3 auto, then the kill switch"]["settings moved while running"] > 0
          and not report["3 auto, then the kill switch"]["writes outside range, the wrong way or refused"]
          and report["3 auto, then the kill switch"]["after"]["equal"]
          and report["4 auto, then SIGKILL; the watchdog restores"]["settings moved while running"] > 0
          and not report["4 auto, then SIGKILL; the watchdog restores"]["writes outside range, the wrong way or refused"]
          and report["4 auto, then SIGKILL; the watchdog restores"]["after"]["equal"])
    if a.cpp:
        ok = ok and all(v["identical"] for k, v in report["2 recommend"].items() if k.startswith("C++ against Python"))
    report["engine"] = "C++ (omni_wire)" if a.cpp else "Python (tools/wire_v28.py)"
    report["all held"] = ok
    (out / "LIVE_WIRE_TEST.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    print(json.dumps({k: (v if k == "all held" else "...") for k, v in report.items()}))
    for k in ("3 auto, then the kill switch", "4 auto, then SIGKILL; the watchdog restores"):
        r = report[k]
        print(k, "| moved:", r["settings moved while running"], "| bad writes:",
              len(r["writes outside range, the wrong way or refused"]), "| after equal:", r["after"]["equal"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
