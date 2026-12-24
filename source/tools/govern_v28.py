#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor: the brain (omni_v28/brain.py) drives the wires (tools/wire_v28.py) on a live cluster.

  python3 tools/govern_v28.py --managers hpa,keda,kueue,karpenter --feed RUN/omni --state DIR [--mode watch|auto]
                              [--until-s SECONDS] [--params '{"settle_s": 120}'] [--kubectl PATH]

Every tick of the feed (the plant's gauges: RUN/omni/ticks.csv and apps.csv, one row a tick; on a customer's cluster the
same numbers come from its own metrics) the brain reads the whole body, decides, and this governor turns each decision
(a wire's depth: + steps toward more capacity, - toward less, 0 native) into a value on every object the wire covers:
depth 0 is the snapshot's own value, put back exactly; depth k is the k-th distinct value of the wire's ladder inside
its safe range (omni_v28/wires.py plan_move, steps of a tenth of the range). A tick is read once the next tick's row is
there, so its applications' rows are complete.

watch  the brain runs and every decision is logged; nothing is written to the cluster
auto   registers with the master switch, records each setting's hand-back on disk before its first write, writes; at the
       end (--until-s on the feed's own clock), on the switch, on SIGTERM or SIGINT it hands every written setting back
       and reads them again to prove it; if it dies, tools/omni_switch.py watchdog runs the registered commands

Writes STATE/snapshot.json, decisions.jsonl (the brain's line each tick), writes.jsonl, summary.json and handback.json.
The C++ twin is cpp/v28/omni_wire.cpp --mode govern (the same decisions, line for line, on the same feed).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from omnicompass import master  # noqa: E402
from omni_v28.brain import BODY, Brain, dump  # noqa: E402
from omni_v28.wires import NOT_SET, plan_handback, plan_move, patch_for  # noqa: E402
import wire_v28 as W  # noqa: E402

STEP, RUNGS = 0.1, 10


def ladder(wire, original, copies, direction):
    """The distinct values one wire takes from its native value outward, a tenth of its safe range a step."""
    base = plan_move(wire, original, copies, direction, 0.0)
    if "value" not in base:
        return []
    out = []
    for k in range(1, RUNGS + 1):
        p = plan_move(wire, original, copies, direction, k * STEP)
        if "value" not in p:
            break
        v = p["value"]
        if v == original or v == base["value"] or (out and v == out[-1]):
            continue
        out.append(v)
    return out


def part_of(wire):
    """A scaled service answers to its application's part; a manager's setting to the whole body."""
    if wire["group"] == "scaled service":
        return wire["body"].split("-NNN/")[0]
    return BODY


class Feed:
    """The plant's gauges, read as they grow: a tick is handed on once the next tick's row exists."""

    def __init__(self, d):
        self.ticks, self.apps = Path(d) / "ticks.csv", Path(d) / "apps.csv"
        self.off_t = self.off_a = 0
        self.head_t = self.head_a = None
        self.rows, self.app_rows = [], {}

    def _read(self, path, off, head):
        if not path.exists():
            return off, head, []
        with open(path, "rb") as f:
            f.seek(off)
            data = f.read()
        cut = data.rfind(b"\n")
        if cut < 0:
            return off, head, []
        text = data[: cut + 1].decode()
        off += cut + 1
        lines = text.splitlines()
        if head is None and lines:
            head, lines = next(csv.reader([lines[0]])), lines[1:]
        return off, head, [dict(zip(head, r)) for r in csv.reader(io.StringIO("\n".join(lines))) if r]

    def poll(self):
        self.off_a, self.head_a, arows = self._read(self.apps, self.off_a, self.head_a)
        for r in arows:
            self.app_rows.setdefault(r["t"], []).append(r)
        self.off_t, self.head_t, trows = self._read(self.ticks, self.off_t, self.head_t)
        self.rows.extend(trows)
        out = []
        while len(self.rows) >= 2:
            r = self.rows.pop(0)
            apps = self.app_rows.pop(r["t"], [])
            work = 0.0
            parts = {}
            for a in apps:
                work += float(a["served_m"])
                if float(a["p95_ms"]) > 0.0:
                    parts[a["app"]] = {"p95": float(a["p95_ms"]), "fail": float(a["fail"])}
            out.append({"t": float(r["t"]), "p95": float(r["p95_ms"]), "fail": float(r["fail"]), "nodes": int(r["nodes"]),
                        "power_w": float(r["power_w"]), "pending": int(r["pending"]), "work": work, "parts": parts})
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--managers", default="hpa,keda,kueue,karpenter")
    ap.add_argument("--feed", required=True, help="the directory the plant writes ticks.csv and apps.csv into")
    ap.add_argument("--state", required=True)
    ap.add_argument("--mode", choices=["watch", "auto"], default="watch")
    ap.add_argument("--until-s", type=float, default=float("inf"), help="stop when the feed's clock reaches this")
    ap.add_argument("--params", default="{}", help="the brain's settings over its defaults (JSON)")
    ap.add_argument("--kubectl", default="kubectl")
    a = ap.parse_args()
    state = Path(a.state)
    state.mkdir(parents=True, exist_ok=True)
    cluster = W.Cluster(a.kubectl)
    wires = W.wires_for(set(a.managers.split(",")))
    snap = W.snapshot(cluster, wires)
    (state / "snapshot.json").write_text(json.dumps(snap, indent=1) + "\n")
    wmap = {w["muscle_id"]: w for w in wires}

    # the muscles: each wire with at least one setting read, in the table's order
    entries_of, order = {}, []
    for k, e in enumerate(snap["entries"]):
        if e["muscle_id"] not in entries_of:
            entries_of[e["muscle_id"]] = []
            order.append(e["muscle_id"])
        entries_of[e["muscle_id"]].append(k)
    rank = {w["muscle_id"]: k for k, w in enumerate(wires)}
    order.sort(key=lambda m: rank[m])
    ladders = {k: {d: ladder(wmap[e["muscle_id"]], e["original"], snap["copies"], d) for d in ("more", "less")}
               for k, e in enumerate(snap["entries"])}
    muscles = [{"id": m, "part": part_of(wmap[m]),
                "max_more": max(len(ladders[k]["more"]) for k in entries_of[m]),
                "max_less": max(len(ladders[k]["less"]) for k in entries_of[m])} for m in order]
    (state / "muscles.json").write_text(json.dumps(muscles, indent=1) + "\n")
    brain = Brain(muscles, json.loads(a.params))
    print(f"govern {a.mode}: {len(wires)} wires, {len(snap['entries'])} settings in {snap['copies']} copies, "
          f"{len(muscles)} muscles for the brain ({sum(1 for m in muscles if m['max_more'] or m['max_less'])} can move)",
          flush=True)

    current = {k: e["original"] for k, e in enumerate(snap["entries"])}
    restore, touched = [], set()
    handed = {"done": False}
    counts = Counter()
    decisions = open(state / "decisions.jsonl", "w")
    wlog = open(state / "writes.jsonl", "w")

    def target(k, depth):
        if depth == 0:
            return snap["entries"][k]["original"]
        lad = ladders[k]["more" if depth > 0 else "less"]
        return lad[min(abs(depth), len(lad)) - 1] if lad else snap["entries"][k]["original"]

    def record_restore(k):
        if k in touched:
            return True
        e = snap["entries"][k]
        ptype, body = plan_handback(e)
        cmd = cluster.patch_cmd(e["resource"], e["namespace"], e["name"], ptype, body)
        if cmd not in restore:
            restore.append(cmd)
        master._ME["rec"]["restore"] = restore
        master.heartbeat()
        try:
            on_disk = json.loads(Path(master._ME["path"]).read_text())["restore"]
        except (OSError, ValueError, KeyError):
            return False
        if cmd in on_disk:
            touched.add(k)
            return True
        return False

    def apply(t, muscle, depth):
        for k in entries_of[muscle]:
            e = snap["entries"][k]
            new = target(k, depth)
            if new == current[k]:
                continue
            rec = {"t": t, "muscle_id": muscle, "depth": depth, "object": f"{e['namespace']}/{e['name']}",
                   "from": current[k], "to": new, "ok": False, "error": ""}
            if not record_restore(k):
                rec["error"] = "hand-back not recorded on disk; not written"
            else:
                if depth == 0:
                    ptype, body = plan_handback(e)
                else:
                    ptype, body = patch_for(e["pointer"], e["in_list"], current[k], new,
                                            tuple(e["guard"]) if e["guard"] else None)
                r = subprocess.run(cluster.patch_cmd(e["resource"], e["namespace"], e["name"], ptype, body),
                                   capture_output=True, text=True, timeout=60)
                rec["ok"] = r.returncode == 0
                rec["error"] = r.stderr.strip()[:200] if r.returncode else ""
                if rec["ok"]:
                    current[k] = new
            counts["writes_ok" if rec["ok"] else "writes_failed"] += 1
            wlog.write(json.dumps(rec) + "\n")
            wlog.flush()

    def handback(why):
        if handed["done"]:
            return
        handed["done"] = True
        bad = W.run_cmds(restore) if a.mode == "auto" else 0
        diff = [r for r in W.reread(cluster, snap) if r[2] != r[3]]
        rec = {"why": why, "settings": len(snap["entries"]), "written": len(touched), "hand-back commands": len(restore),
               "failed_writes": bad, "not_back": [list(r) for r in diff]}
        (state / "handback.json").write_text(json.dumps(rec, indent=1) + "\n")
        (state / "summary.json").write_text(json.dumps({"mode": a.mode, "muscles": len(muscles),
                                                         "settings": len(snap["entries"]), "events": dict(counts),
                                                         "depths": {m["id"]: d for m, d in zip(muscles, brain.depth) if d}},
                                                        indent=1) + "\n")
        print(f"handback ({why}): {len(snap['entries'])} settings, {len(touched)} written, {bad} failed writes, "
              f"{len(diff)} not back", flush=True)

    if a.mode == "auto":
        master.refuse_if_off("omni-v28 governor")
        master.register("omni-v28 governor", restore=restore, stale_s=60.0)

    def on_signal(signum, _frame):
        handback(f"signal {signum}")
        sys.exit(0)

    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)
    feed = Feed(a.feed)
    try:
        while True:
            if a.mode == "auto" and master.is_off():
                handback("master switch OFF")
                return
            for s in feed.poll():
                out = brain.tick(s)
                decisions.write(dump(out) + "\n")
                decisions.flush()
                for e in out["events"]:
                    counts[e["kind"]] += 1
                if a.mode == "auto":
                    for muscle, depth in out["writes"]:
                        if master.is_off():
                            handback("master switch OFF")
                            return
                        apply(s["t"], muscle, depth)
                if s["t"] >= a.until_s:
                    return
            if a.mode == "auto":
                master.heartbeat()
            time.sleep(1.0)
    finally:
        handback("end of run")


if __name__ == "__main__":
    main()
