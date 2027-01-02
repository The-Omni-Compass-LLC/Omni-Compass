#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The self-wiring mechanism end to end on a live cluster, nobody naming a knob: sense (the organism's tables hidden),
dry-run, commission on the live body, sign, govern on what was signed, hand back. A test of the mechanism, never a
benchmark: no native arm, no gain claimed.

  python3 tools/e2e_selfwire_v28.py --kubectl K --feed FEED --out DIR [--cluster NAME] [--window 45] [--reps 2]
                                    [--pairs 3] [--govern-s 900]

Each step's exit code, time and outcome, and a read of every object the sensed wires name before commissioning and
after the governor stopped, are written to DIR/E2E.json; the test passes only if every step ran, the governor wrote
nothing that was not signed, and every object reads as it did before. The operator's key and arming token are made here
for the test cluster only and never leave DIR.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import secrets
import stat
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from omni_v28 import guard  # noqa: E402


def run(name, cmd, log, steps, timeout=None):
    t0 = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        rc, text = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        rc, text = 124, f"{e.stdout or ''}{e.stderr or ''}\n(timed out)"
    with open(log, "a") as f:
        f.write(f"===== {name}: {' '.join(map(str, cmd))}\n{text}\n")
    tail = [ln for ln in text.strip().splitlines() if ln.strip() and "©" not in ln and "omni-compass.com" not in ln
            and "Evaluation and Simulation" not in ln][-4:]
    steps.append({"step": name, "exit": rc, "seconds": round(time.time() - t0, 1), "said": tail})
    print(f"E2E {name}: exit {rc} in {time.time() - t0:.0f} s; {' | '.join(tail)[:400]}", flush=True)
    return rc


def objects(out, kubectl):
    """Every object the sensed wires name, as the cluster holds it now (spec or data only)."""
    got = {}
    p = out / "SENSED_OBJECTS.csv"
    if not p.exists():
        return got
    for o in csv.DictReader(p.open()):
        if not (o.get("namespace") and o.get("name")):
            continue
        r = subprocess.run([kubectl, "-n", o["namespace"], "get", o["resource"], o["name"], "-o", "json"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            j = json.loads(r.stdout)
            got[f"{o['resource']}/{o['namespace']}/{o['name']}"] = {"spec": j.get("spec"), "data": j.get("data")}
    return got


def feed_clock(feed):
    rows = (Path(feed) / "ticks.csv").read_text().strip().splitlines()
    return float(rows[-1].split(",")[0]) if len(rows) > 1 else 0.0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--feed", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cluster", default="kind-e2e")
    ap.add_argument("--window", type=float, default=45.0)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--pairs", type=int, default=3)
    ap.add_argument("--govern-s", type=float, default=900.0)
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    log, steps, py = out / "e2e.log", [], sys.executable
    key = out / "arm.key"                                  # the test cluster's operator key: made here, kept here
    key.write_text(secrets.token_hex(32))
    os.chmod(key, stat.S_IRUSR)
    token = guard.issue(guard.read_key(str(key)), a.cluster, int(time.time() + 6 * 3600), secrets.token_hex(8))
    (out / "arm.token").write_text(token)
    sw = [py, "tools/selfwire_v28.py"]
    run("sense (the organism's tables hidden)", sw + ["sense", "--kubectl", a.kubectl, "--out", str(out), "--blind"],
        log, steps, 600)
    run("dry-run", sw + ["try", "--kubectl", a.kubectl, "--out", str(out)], log, steps, 900)
    before = objects(out, a.kubectl)
    run("commission on the live body", sw + ["commission", "--kubectl", a.kubectl, "--out", str(out), "--feed",
        str(Path(a.feed) / "flat.csv"), "--window", str(a.window), "--reps", str(a.reps), "--pairs", str(a.pairs),
        "--cost", "pods", "--key", str(key), "--cluster", a.cluster], log, steps, 7200)
    mid = objects(out, a.kubectl)
    run("sign", sw + ["sign", "--out", str(out), "--key", str(key), "--cluster", a.cluster, "--hours", "6"], log, steps, 120)
    signed = json.loads((out / "SENSED_SIGNED.json").read_text())["muscles"] if (out / "SENSED_SIGNED.json").exists() else []
    until = feed_clock(a.feed) + a.govern_s
    run("govern on what was signed", [py, "tools/govern_v28.py", "--managers", "sensed", "--sensed", str(out), "--feed",
        str(a.feed), "--state", str(out / "gov"), "--mode", "auto", "--until-s", str(until), "--params",
        json.dumps({"settle_s": 20, "batch_ticks": 2, "batches": 3, "recheck_s": 240}), "--kubectl", a.kubectl,
        "--arm-key", str(key), "--arm-token-file", str(out / "arm.token"), "--cluster", a.cluster, "--organs", "off"], log, steps,
        a.govern_s + 600)
    after = objects(out, a.kubectl)
    writes = []
    wl = out / "gov" / "writes.jsonl"
    if wl.exists():
        writes = [json.loads(x) for x in wl.read_text().splitlines() if x.strip()]
    wrote = sorted({w.get("muscle_id") or "" for w in writes if w.get("ok", True)} - {""})
    com = json.loads((out / "SENSED_COMMISSIONED.json").read_text()) if (out / "SENSED_COMMISSIONED.json").exists() else {}
    sensed = list(csv.DictReader((out / "SENSED_WIRES.csv").open())) if (out / "SENSED_WIRES.csv").exists() else []
    tried = json.loads((out / "SENSED_TRIED.json").read_text()) if (out / "SENSED_TRIED.json").exists() else {}
    diffs = sorted(k for k in before if before.get(k) != after.get(k))
    rec = {"cluster": a.cluster, "steps": steps,
           "sensed_wires": len(sensed),
           "dry_run_passed": sum(1 for m in tried.get("muscles", []) if m.get("result") == "passed"),
           "commissioned": {k: com.get(k) for k in ("moved", "together", "moved_nothing", "not_screened")},
           "commission_stopped": (com.get("result") or {}).get("stopped"),
           "signed": signed, "governor_wrote": wrote, "governor_writes": len(writes),
           "unsigned_written": sorted(set(wrote) - set(signed)),
           "objects_changed_after_hand_back": diffs,
           "objects_changed_by_commissioning": sorted(k for k in before if before.get(k) != mid.get(k))}
    rec["passed"] = (all(s["exit"] == 0 for s in steps) and not rec["unsigned_written"] and not diffs)
    (out / "E2E.json").write_text(json.dumps(rec, indent=1) + "\n")
    print("E2E RESULT " + json.dumps({k: rec[k] for k in ("passed", "sensed_wires", "dry_run_passed", "signed",
                                                          "governor_writes", "unsigned_written",
                                                          "objects_changed_after_hand_back")}))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
