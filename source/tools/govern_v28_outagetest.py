# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor when the Prometheus stops answering: no reading, no tick, everything handed back; then back.

  python3 tools/govern_v28_outagetest.py --cpp BUILD/omni_wire --kubectl PATH --feed READER_FEED --prom-pid PID --out DIR
                                         [--managers hpa,keda,kueue,karpenter] [--stale-s 30] [--outage-s 90]

The reader (tools/feed_prom_v28.py) writes READER_FEED from a real Prometheus. The C++ governor runs in AUTO on that feed
at short test settings. Once it has written, the Prometheus is frozen (SIGSTOP to PID, a process this test's operator
started): its queries time out, the reader writes no tick (a reading is never invented), and after --stale-s the
governor must hand every written setting back. The settings are read again by the Python snapshot (the referee); they
must equal the snapshot taken before the governor started. The Prometheus is then thawed (SIGCONT): ticks come again and
the governor must read every setting afresh before it writes again. At the end the governor is stopped (SIGTERM) and
must hand back again; the settings must again equal the first snapshot. Writes DIR/OUTAGE_TEST.json. A test of the
mechanism on one copy, never a benchmark.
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
sys.path.insert(0, str(ROOT / "tools"))
from wire_v28_livetest import same, snapshot  # noqa: E402

PY = sys.executable
TEST = {"settle_s": 20, "batch_ticks": 2, "batches": 3, "recheck_s": 240}


def lines(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def feed_rows(feed):
    p = Path(feed) / "ticks.csv"
    return len(p.read_text().splitlines()) - 1 if p.exists() else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cpp", required=True)
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--feed", required=True)
    ap.add_argument("--prom-pid", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--managers", default="hpa,keda,kueue,karpenter")
    ap.add_argument("--stale-s", type=float, default=30.0)
    ap.add_argument("--outage-s", type=float, default=90.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMNI_MASTER_OFF=str(out / "switch" / "OFF"), OMNI_REGISTRY=str(out / "switch" / "running"))

    class A:  # the snapshot helper's arguments
        managers, kubectl = a.managers, a.kubectl
    s0 = snapshot(out / "s0", A, env)
    gov = subprocess.Popen([a.cpp, "--wires", str(ROOT / "v28/wires_v28.csv"), "--managers", a.managers, "--mode",
                            "govern", "--feed", a.feed, "--state", str(out / "gov"), "--params", json.dumps(TEST),
                            "--stale-s", str(a.stale_s), "--kubectl", a.kubectl],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    report = {"managers": a.managers, "test settings": TEST, "stale_s": a.stale_s}
    t_end = time.time() + 400
    while time.time() < t_end and not any(w["ok"] for w in lines(out / "gov" / "writes.jsonl")):
        time.sleep(2)
    writes_before = len(lines(out / "gov" / "writes.jsonl"))
    rows_before = feed_rows(a.feed)
    os.kill(a.prom_pid, signal.SIGSTOP)
    t_stop = time.time()
    try:
        time.sleep(a.outage_s)
        rows_during = feed_rows(a.feed) - rows_before
        hb = lines(out / "gov" / "handbacks.jsonl")
        s_mid = snapshot(out / "s_mid", A, env)
    finally:
        os.kill(a.prom_pid, signal.SIGCONT)
    t_cont = time.time()
    time.sleep(60)
    rows_after = feed_rows(a.feed) - rows_before - rows_during
    gov.send_signal(signal.SIGTERM)
    said, _ = gov.communicate(timeout=180)
    s_end = snapshot(out / "s_end", A, env)
    hb_all = lines(out / "gov" / "handbacks.jsonl")
    summary = json.loads((out / "gov" / "summary.json").read_text()) if (out / "gov" / "summary.json").exists() else {}
    stale = [h for h in hb_all if "stale" in h.get("why", "")]
    report.update({
        "writes before the outage": writes_before,
        "outage (Prometheus frozen) s": round(t_cont - t_stop, 1),
        "ticks written by the reader during the outage": rows_during,
        "ticks written in the 60 s after": rows_after,
        "hand-backs during the outage": [h for h in hb if "stale" in h.get("why", "")],
        "settings during the outage, against the first snapshot": same(s0, s_mid),
        "events": summary.get("events", {}),
        "hand-backs": hb_all,
        "settings at the end, against the first snapshot": same(s0, s_end),
        "governor said": said.strip().splitlines()[-8:],
    })
    ev = summary.get("events", {})
    report["all held"] = (writes_before > 0 and rows_during == 0 and rows_after > 0 and len(stale) >= 1
                          and stale[0].get("failed_writes", 1) == 0 and stale[0].get("settings_not_back", 1) == 0
                          and stale[0].get("specs_not_back", 1) == 0
                          and report["settings during the outage, against the first snapshot"]["equal"]
                          and ev.get("feed back", 0) >= 1
                          and report["settings at the end, against the first snapshot"]["equal"])
    (out / "OUTAGE_TEST.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("writes before the outage", "ticks written by the reader during the outage",
                                             "ticks written in the 60 s after", "all held")}))
    return 0 if report["all held"] else 1


if __name__ == "__main__":
    sys.exit(main())
