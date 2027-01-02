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
from collections import Counter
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


def settings_of(resource, j):
    """An object's settings as compared before and after: its spec and data; a workload's count of copies left out (the
    autoscaler's own field, which moves with the load)."""
    spec = j.get("spec")
    if resource.lower().endswith(".apps") and isinstance(spec, dict):
        spec = {k: v for k, v in spec.items() if k != "replicas"}
    return {"spec": spec, "data": j.get("data")}


def objects(out, kubectl):
    """Every object the sensed wires name, as the cluster holds it now (spec or data only): a wire over a whole type
    names every live object of the type (the second run's check read only named objects, so the autoscaler its two
    signed wires moved was checked by the governor's own read-back alone)."""
    got = {}
    p = out / "SENSED_OBJECTS.csv"
    if not p.exists():
        return got
    for o in csv.DictReader(p.open()):
        if not o.get("resource"):
            continue
        if not (o.get("namespace") and o.get("name")):
            r = subprocess.run([kubectl, "get", o["resource"].lower(), "-A", "-o", "json"], capture_output=True,
                               text=True, timeout=60)
            if r.returncode == 0:
                for j in json.loads(r.stdout).get("items", []):
                    md = j.get("metadata", {})
                    got[f"{o['resource']}/{md.get('namespace', '')}/{md.get('name')}"] = settings_of(o["resource"], j)
            continue
        r = subprocess.run([kubectl, "-n", o["namespace"], "get", o["resource"].lower(), o["name"], "-o", "json"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            got[f"{o['resource']}/{o['namespace']}/{o['name']}"] = settings_of(o["resource"], json.loads(r.stdout))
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
    ap.add_argument("--organs", choices=["on", "off"], default="on", help="the six-state organ takes the autoscalers "
                    "signed to it (the twenty-fourth stamp); off: the ladder brain alone")
    ap.add_argument("--commission-budget", type=float, default=4800.0, help="seconds after which commissioning begins "
                    "no new try (every try begun runs to its end and hands back; the step's own limit is an hour more)")
    ap.add_argument("--restarts", action="store_true", help="grant commissioning restarts (a test cluster: start-up "
                    "settings and settings files are tried too)")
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
        "--cost", "pods", "--key", str(key), "--cluster", a.cluster, "--budget", str(a.commission_budget)]
        + (["--restarts"] if a.restarts else []), log, steps, a.commission_budget + 3600)
    mid = objects(out, a.kubectl)
    run("sign", sw + ["sign", "--out", str(out), "--key", str(key), "--cluster", a.cluster, "--hours", "6"], log, steps, 120)
    signed = json.loads((out / "SENSED_SIGNED.json").read_text())["muscles"] if (out / "SENSED_SIGNED.json").exists() else []
    until = feed_clock(a.feed) + a.govern_s
    run("govern on what was signed", [py, "tools/govern_v28.py", "--managers", "sensed", "--sensed", str(out), "--feed",
        str(a.feed), "--state", str(out / "gov"), "--mode", "auto", "--until-s", str(until), "--params",
        json.dumps({"settle_s": 20, "batch_ticks": 2, "batches": 3, "recheck_s": 240}), "--kubectl", a.kubectl,
        "--arm-key", str(key), "--arm-token-file", str(out / "arm.token"), "--cluster", a.cluster, "--organs", a.organs], log, steps,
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
    # the six-state organ (the twenty-fourth stamp): what it was signed, what it wrote (only those autoscalers' own
    # settings: anything else is outside the grant), whether the brain kept it on, and the six states against the body
    sig = json.loads((out / "SENSED_SIGNED.json").read_text()) if (out / "SENSED_SIGNED.json").exists() else {}
    grant = set((sig.get("organs") or {}).get("k8s", []))
    audit = out / "gov" / "organ_k8s" / "audit.jsonl"
    organ_writes, outside = [], []
    for line in (audit.read_text().splitlines() if audit.exists() else []):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        w = r.get("write")
        if not isinstance(w, list):
            continue
        organ_writes.append(w)
        verb, kind = (w[1:3] + ["", ""])[:2]
        ns = w[w.index("-n") + 1] if "-n" in w else ""
        name = w[3] if len(w) > 3 else ""
        if not (verb in ("patch", "annotate") and kind in ("hpa", "horizontalpodautoscaler") and f"{ns}/{name}" in grant):
            outside.append(w)
    # one writer, object by object (the twenty-fifth stamp): with the organs on, the brain never writes a granted
    # autoscaler's floor or ceiling of copies (the organ's), while the same wires stay the brain's on every other one
    covered = {w["muscle_id"] for w in sensed if w.get("object") == "sensed horizontalpodautoscalers.autoscaling"
               and w.get("field") in ("spec.minReplicas", "spec.maxReplicas")}
    brain_on_granted = [w for w in writes if a.organs == "on" and w.get("muscle_id") in covered
                        and w.get("object") in grant] if grant else []
    import six_state_live_v28 as L
    switch = Counter()
    dl = out / "gov" / "decisions.jsonl"
    for line in (dl.read_text().splitlines() if dl.exists() else []):
        try:
            for e in json.loads(line).get("events", []):
                if "organs" in (e.get("muscles") or [e.get("muscle")]):
                    switch[e.get("kind")] += 1
        except ValueError:
            continue
    rec["organ"] = {"granted": sorted(grant), "writes": len(organ_writes), "outside_grant": outside,
                    "brain_wrote_granted": brain_on_granted,
                    "switch_events": dict(switch), "six_states": L.check(L.records(audit)) if audit.exists() else None}
    rec["passed"] = (all(s["exit"] == 0 for s in steps) and not rec["unsigned_written"] and not diffs and not outside
                     and not brain_on_granted)
    (out / "E2E.json").write_text(json.dumps(rec, indent=1) + "\n")
    rec["objects_checked"] = len(before)
    print("E2E RESULT " + json.dumps({k: rec[k] for k in ("passed", "sensed_wires", "dry_run_passed", "signed",
                                                          "governor_writes", "unsigned_written", "objects_checked",
                                                          "objects_changed_after_hand_back")}))
    print("E2E COMMISSIONED " + json.dumps(rec["commissioned"]))
    print("E2E ORGAN " + json.dumps(rec["organ"]))
    wires = {w["muscle_id"]: w for w in sensed}
    print("E2E SIGNED " + json.dumps({m: f"{wires.get(m, {}).get('object', '?')} {wires.get(m, {}).get('field', '?')}"
                                      for m in signed}))
    print("E2E UNTRIED " + json.dumps((com.get("result") or {}).get("untried", [])))
    gw = out / "gov" / "muscles.json"
    if gw.exists():
        print("E2E MUSCLES " + json.dumps([{k: m.get(k) for k in ("id", "joint", "max_more", "max_less")}
                                           for m in json.loads(gw.read_text())]))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
