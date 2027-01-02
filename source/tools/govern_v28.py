#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 governor: the brain (omni_v28/brain.py) drives the wires (tools/wire_v28.py) on a live cluster.

  python3 tools/govern_v28.py --managers auto --feed RUN/omni --state DIR [--mode watch|auto]
                              [--rediscover-s 300] [--until-s SECONDS] [--params '{"settle_s": 120}'] [--kubectl PATH]

--managers auto is self-wiring: discovery (tools/discover_v28.py, read only) reads what the cluster runs and the governor
wires every manager it finds running with a v28 wire built and live-tested, and the scaled services under a running
scaler; everything else stays native, each with its reason (STATE/discovery.json, STATE/selfwire.jsonl). Every
--rediscover-s seconds it reads the cluster again: a manager that appeared is wired, one that went is dropped; any change
hands every written setting back first, then the governor reads every setting again and starts a new brain. Nobody names
a manager. --managers keda,kueue,... names them by hand instead (a test, or an operator who wants fewer).

Every tick of the feed (the plant's gauges: RUN/omni/ticks.csv and apps.csv, one row a tick; on a customer's cluster the
same numbers come from its own metrics) the brain reads the whole body, decides, and this governor turns each decision
(a wire's depth: + steps toward more capacity, - toward less, 0 native) into a value on every object the wire covers:
depth 0 is the snapshot's own value, put back exactly; depth k is the k-th distinct value of the wire's ladder inside
its safe range (omni_v28/wires.py plan_move, steps of a tenth of the range). A tick is read once the next tick's row is
there, so its applications' rows are complete. The governor starts at the end of the feed: ticks already there when it
starts are passed over, and so is the first new tick if its applications' rows were being written at that moment; a
restarted governor never acts on readings taken before it began. --from-start reads the feed from its first row instead
(an audit replay, and the twins' test): it never writes, whatever the mode or the live switch says.

watch  the brain runs and every decision is logged; nothing is written to the cluster
auto   registers with the master switch, records each setting's hand-back on disk before its first write, writes; at the
       end (--until-s on the feed's own clock), on the switch, on SIGTERM or SIGINT it hands every written setting back
       and reads them again to prove it; if it dies, tools/omni_switch.py watchdog runs the registered commands

The live switch (--mode-file): a file holding AUTO, WATCH or RECOMMEND, read every second. AUTO to WATCH hands every
written setting back, proves it, and keeps watching; WATCH to AUTO reads every setting again (a fresh snapshot) and
governs. No restart. While writing, a feed that stops (--stale-s) hands everything back until ticks come again. The wires
table is fingerprinted (SHA-256) at the start; if it changes while running, everything is handed back and the governor
stops (exit 3), never to resume by itself.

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
from types import SimpleNamespace
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from omnicompass import master  # noqa: E402
from omni_v28.brain import BODY, Brain, dump  # noqa: E402

# the organs' switch (sixteenth stamp): the engine's proven governors write only while the brain keeps this muscle at one
# step toward more, tried A/B/A and judged on the body's cost like any wire, re-tested and under the self-check; at zero
# (native, the start) they watch and every setting of theirs is handed back
ORGANS = "organs"
from omni_v28.wires import NOT_SET, plan_handback, plan_move, patch_for  # noqa: E402
from omni_v28 import organs as O  # noqa: E402
from omni_v28 import guard as G  # noqa: E402
import wire_v28 as W  # noqa: E402
import discover_v28 as D  # noqa: E402

ladder = W.ladder          # the wire's steps from native outward (tools/wire_v28.py ladder), the one commissioning tests


JOINT = "J28-"            # a joint muscle: a signed pair commissioning proved helps only together, moved as one


def joint_id(group):
    """The joint muscle's name: its wires and their ways, hashed (cpp/v28/omni_wire.cpp joint_id, the same)."""
    import hashlib
    text = ",".join(f"{m}{'+' if d > 0 else '-'}" for m, d in sorted(group))
    return JOINT + hashlib.sha256(text.encode()).hexdigest()[:10]


def order_of(v):
    """A setting's value on one line, to read which way a ladder goes: a switch yes above no, else a plain finite
    number; None when there is no such order."""
    t = str(v).strip().lower()
    if t in ("yes", "true"):
        return 1.0
    if t in ("no", "false"):
        return 0.0
    if "x" in t or "_" in t:                  # no hexadecimal, no digit separators (the C++ twin reads neither)
        return None
    try:
        x = float(t)
    except ValueError:
        return None
    return x if x == x and x not in (float("inf"), float("-inf")) else None


def more_goes_up(ladders, original):
    """True when the ladder toward "more" raises the value, False when it lowers it, None when neither ladder says."""
    o = order_of(original)
    if o is None:
        return None
    for d, up in (("more", True), ("less", False)):
        x = order_of(ladders[d][0]) if ladders[d] else None
        if x is not None and x != o:
            return (x > o) == up
    return None


def part_of(wire):
    """A scaled service answers to its application's part; a manager's setting to the whole body."""
    if wire["group"] == "scaled service":
        return wire["body"].split("-NNN/")[0]
    return BODY


class Feed:
    """The plant's gauges, read as they grow: a tick is handed on once the next tick's row exists."""

    def __init__(self, d, from_start=False):
        self.ticks, self.apps = Path(d) / "ticks.csv", Path(d) / "apps.csv"
        self.off_t = self.off_a = 0
        self.head_t = self.head_a = None
        self.rows, self.app_rows = [], {}
        self.skip_t = None
        if not from_start:                               # start at the end: nothing read before the governor began
            self.off_a, self.head_a, self.skip_t = self._end(self.apps)
            self.off_t, self.head_t, _ = self._end(self.ticks)

    @staticmethod
    def _end(path):
        """The offset after the last complete row, the header, and the last row's t (None where there is none)."""
        if not path.exists():
            return 0, None, None
        with open(path, "rb") as f:
            data = f.read()
        cut = data.rfind(b"\n")
        if cut < 0:
            return 0, None, None
        lines = data[: cut + 1].decode().splitlines()
        head = next(csv.reader([lines[0]]))
        rows = [ln for ln in lines[1:] if ln.strip()]
        last = next(csv.reader([rows[-1]]))[0] if rows else None
        return cut + 1, head, last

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
        self.rows.extend(r for r in trows if r["t"] != self.skip_t)   # its applications' rows may be cut at the start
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
                        "power_w": float(r["power_w"]), "pending": int(r["pending"]), "pods": int(float(r.get("pods") or 0)),
                        "work": work, "parts": parts})
        return out


def file_sha(path):
    """The wires tables' fingerprint: SHA-256 over the tables' bytes, in order (path: the main table; its siblings
    wires_more_v28.csv and the object table wire_objects_v28.csv are included when present)."""
    import hashlib
    h = hashlib.sha256()
    for t in W.TABLES + (W.OBJECTS,):
        q = Path(path).parent / t
        if q.exists():
            h.update(q.read_bytes())
    return h.hexdigest()


def read_mode(path, default):
    """The live switch: AUTO writes; WATCH or RECOMMEND only decide and log. A missing or unreadable file keeps the
    command line's mode."""
    try:
        m = Path(path).read_text().strip().upper() if path else ""
    except OSError:
        m = ""
    return {"AUTO": "auto", "ON": "auto", "WATCH": "watch", "RECOMMEND": "watch", "OFF": "watch"}.get(m, default)


class Governor:
    """One governed cluster: its snapshot, its muscles and their ladders, the brain, and what has been written."""

    def __init__(self, a, cluster, wires, state):
        self.a, self.cluster, self.state = a, cluster, state
        self.restore, self.touched = [], set()
        self.counts = Counter()
        self.registered = False
        self.organs, self.organ_mode, self.organ_sets, self.organ_gate = [], None, {}, False
        self.guard, self.depth_now = None, {}
        self.split(wires)
        self.fresh()

    def split(self, wires):
        """The knobs the wires table gives an organ (the engine's proven governors, omni_v28/organs.py) go to that organ;
        the rest to the ladder brain. An organ whose knobs changed is built again (it was stopped by the hand-back)."""
        # an autoscaler signed to the six-state organ (the twenty-fourth stamp) is the organ's only with the organs on;
        # with them off its row is dropped and the signed floor and ceiling of copies stay the ladder brain's
        W.ORGANS_ON = self.a.organs == "on"     # the granted autoscalers' floor and ceiling: the organ's, else the brain's
        brain, organ_wires = O.split(wires) if self.a.organs == "on" else \
            ([w for w in wires if w.get("group") != O.ORGAN_GROUP], {})
        sets = {k: sorted(w["muscle_id"] for w in v) for k, v in organ_wires.items()}
        if sets != self.organ_sets:
            self.organs_to(None, "the organs' knobs changed")
            self.organs = O.build(self.state, organ_wires, self.a.kubectl, self.a.feed)
            self.organ_sets = sets
        self.wires = brain
        self.wmap = {w["muscle_id"]: w for w in brain}

    def organs_to(self, mode, why):
        """Every organ to one mode: "write" (governing), "watch" (deciding, never writing) or None (stopped, every setting
        handed back and proved back)."""
        if mode == self.organ_mode:
            return
        for o in self.organs:
            rec = o.stop(why)
            if rec:
                print(f"organ {o.name} stopped ({why}): exit {rec['exit']}, restore proof {rec['restore_only_exit']}",
                      flush=True)
                self.counts[f"organ {o.name} stopped"] += 1
        if mode is not None:
            for o in self.organs:
                o.start(mode == "write")
                if o.procs:
                    print(f"organ {o.name}: {mode}, {len(o.procs)} governor(s)", flush=True)
                    self.counts[f"organ {o.name} {mode}"] += 1
        self.organ_mode = mode

    def fresh(self):
        """Read every setting again (the snapshot) and start a new brain: at the start, and each time governing
        resumes after a hand-back."""
        a, wires = self.a, self.wires
        self.snap = W.snapshot(self.cluster, wires)
        # commissioning (tools/wire_v28.py commission): every muscle's planned write is first judged by the API server as
        # a dry-run; a muscle it refuses is left native, with the server's own words, and is never written
        recs = W.commission(self.cluster, self.snap, wires)
        refused = {r["muscle_id"]: r["why"] for r in recs if r["result"] == "refused"}
        self.commissioned = {r["muscle_id"] for r in recs if r["result"] == "passed"}
        self.barred = {r["muscle_id"]: set(r.get("barred", [])) for r in recs if r.get("barred")}
        if refused:
            self.snap["refused"] += [{"muscle_id": e["muscle_id"], "object": e["name"],
                                      "why": f"commissioning: the API server refused its write ({refused[e['muscle_id']]})"}
                                     for e in self.snap["entries"] if e["muscle_id"] in refused]
            self.snap["entries"] = [e for e in self.snap["entries"] if e["muscle_id"] not in refused]
        (self.state / "commission.json").write_text(json.dumps(recs, indent=1) + "\n")
        print(f"commission: {len(recs)} muscles, {sum(1 for r in recs if r['result'] == 'passed')} passed, "
              f"{len(refused)} refused and left native", flush=True)
        (self.state / "snapshot.json").write_text(json.dumps(self.snap, indent=1) + "\n")
        entries_of, order = {}, []
        for k, e in enumerate(self.snap["entries"]):
            if e["muscle_id"] not in entries_of:
                entries_of[e["muscle_id"]] = []
                order.append(e["muscle_id"])
            entries_of[e["muscle_id"]].append(k)
        rank = {w["muscle_id"]: k for k, w in enumerate(wires)}
        order.sort(key=lambda m: rank[m])
        self.entries_of = entries_of
        self.ladders = {k: {d: ([] if d in self.barred.get(e["muscle_id"], ()) else  # a direction the server refused
                                ladder(self.wmap[e["muscle_id"]], e["original"], self.snap["copies"], d))
                            for d in ("more", "less")} for k, e in enumerate(self.snap["entries"])}
        order = self.join(order)
        self.muscles = [self.muscle_row(m) for m in order]
        if self.organ_sets:
            self.muscles.append({"id": ORGANS, "part": BODY, "silo": ORGANS, "max_more": 1, "max_less": 0})
        self.organ_gate = False
        (self.state / "muscles.json").write_text(json.dumps(self.muscles, indent=1) + "\n")
        self.brain = Brain(self.muscles, json.loads(a.params))
        self.current = {k: e["original"] for k, e in enumerate(self.snap["entries"])}

    def join(self, order):
        """The joint wires (the twenty-first stamp): each pair the operator signed as proven to help only together
        (tools/selfwire_v28.py joint_of) becomes one muscle in the place of its two. One step of it moves every setting
        of both wires at once, each the way it moved in the trial that proved the pair (a ladder turned around where that
        way is its "less"); the brain tries and judges it as one. A pair with a wire not governed here (refused, not in
        the snapshot, or in a joint already), or whose ladders read no order, stays two single muscles."""
        self.joint, self.swapped = {}, {}
        used = set()
        for g in sorted(W.SENSED_JOINT or [], key=lambda g: sorted(map(tuple, g))):
            mids = [m for m, _ in g]
            if len(set(mids)) != len(mids) or used & set(mids) or not all(m in self.entries_of for m in mids):
                continue
            turn = {}
            for m, d in g:
                for k in self.entries_of[m]:
                    up = more_goes_up(self.ladders[k], self.snap["entries"][k]["original"])
                    if up is None:
                        turn = None
                        break
                    turn[k] = (d > 0) != up
                if turn is None:
                    break
            if turn is None:
                continue
            gid = joint_id(g)
            for k, t in turn.items():
                if t:
                    lad = self.ladders[k]
                    lad["more"], lad["less"] = lad["less"], lad["more"]
                self.swapped[k] = t
            at = min(order.index(m) for m in mids)
            order = [x for x in order if x not in mids]
            order.insert(at, gid)
            self.entries_of[gid] = [k for m in mids for k in self.entries_of[m]]
            self.joint[gid] = [list(x) for x in sorted(map(tuple, g))]
            used |= set(mids)
        return order

    def muscle_row(self, m):
        ks = self.entries_of[m]
        if m in self.joint:
            mids = [x for x, _ in self.joint[m]]
            parts = {part_of(self.wmap[x]) for x in mids}
            return {"id": m, "part": parts.pop() if len(parts) == 1 else BODY,
                    "silo": self.wmap[mids[0]].get("software", ""), "joint": self.joint[m],
                    "max_more": min(len(self.ladders[k]["more"]) for k in ks),   # every step moves every setting
                    "max_less": min(len(self.ladders[k]["less"]) for k in ks)}
        return {"id": m, "part": part_of(self.wmap[m]), "silo": self.wmap[m].get("software", ""),
                "max_more": max(len(self.ladders[k]["more"]) for k in ks),
                "max_less": max(len(self.ladders[k]["less"]) for k in ks)}

    def rewire(self, wires):
        """A new set of wires (self-wiring found a change): every setting read again and a new brain. The caller hands every
        written setting back first."""
        self.split(wires)
        self.fresh()

    def target(self, k, depth):
        if depth == 0:
            return self.snap["entries"][k]["original"]
        lad = self.ladders[k]["more" if depth > 0 else "less"]
        return lad[min(abs(depth), len(lad)) - 1] if lad else self.snap["entries"][k]["original"]

    def register(self):
        if not self.registered:
            master.refuse_if_off("omni-v28 governor")
            master.register("omni-v28 governor", restore=self.restore, stale_s=60.0)
            self.registered = True

    def record_restore(self, k):
        if k in self.touched:
            return True
        e = self.snap["entries"][k]
        hb = W.handback_cmds(self.cluster, e)
        for cmd in hb:
            if cmd not in self.restore:
                self.restore.append(cmd)
        cmd = hb[-1]
        master._ME["rec"]["restore"] = self.restore
        master.heartbeat()
        try:
            on_disk = json.loads(Path(master._ME["path"]).read_text())["restore"]
        except (OSError, ValueError, KeyError):
            return False
        if cmd in on_disk:
            self.touched.add(k)
            return True
        return False

    def apply(self, t, muscle, depth, wlog):
        if muscle == ORGANS:                # the organs' switch: no setting of its own; the loop turns the organs to it
            rec = {"t": t, "muscle_id": muscle, "depth": depth, "object": "the organs", "from": self.organ_gate,
                   "to": depth > 0, "ok": True, "error": ""}
            self.organ_gate = depth > 0
            self.depth_now[muscle] = depth
            self.counts["organs on" if depth > 0 else "organs off"] += 1
            wlog.write(json.dumps(rec) + "\n")
            wlog.flush()
            return
        # the guard (omni_v28/guard.py): a move away from native is checked again on its own, apart from the brain, before
        # anything is sent; a move toward native, the safe direction, never waits on it
        # a joint muscle: each of its wires checked as its own (its value, range, commissioning and bars; each write counted
        # toward the writes a minute), the joint one muscle away from native; every one must pass or nothing is sent
        members = [m for m, _ in self.joint[muscle]] if muscle in self.joint else [muscle]
        if self.guard is not None:
            if abs(depth) > abs(self.depth_now.get(muscle, 0)):
                lim = self.guard.limits
                before = (list(lim.times), set(lim.off))
                for m in members:
                    w, k0 = self.wmap[m], self.entries_of[m][0]
                    barred = self.barred.get(m, set())
                    if self.swapped.get(k0):              # its ladders turned around in the joint: so are their bars
                        barred = {{"more": "less", "less": "more"}[x] for x in barred}
                    why = lim.check(time.time(), muscle, depth, self.target(k0, depth), w.get("low"), w.get("high"),
                                    m in self.commissioned, barred)
                    if why:
                        lim.times, lim.off = before  # a wire of the joint passed before this one: its count undone
                        self.counts["guard refused"] += 1
                        self.guard.chain.append({"t": t, "refused": muscle, "depth": depth, "why": why}
                                                | ({"wire": m} if m != muscle else {}))
                        return
            elif depth == 0:
                self.guard.limits.off.discard(muscle)
        self.depth_now[muscle] = depth
        oks = []
        for k in self.entries_of[muscle]:
            e = self.snap["entries"][k]
            new = self.target(k, depth)
            if new == self.current[k]:
                continue
            rec = {"t": t, "muscle_id": e["muscle_id"], "depth": depth, "object": f"{e['namespace']}/{e['name']}",
                   "from": self.current[k], "to": new, "ok": False, "error": ""} | (
                       {"joint": muscle} if muscle in self.joint else {})
            if not self.record_restore(k):
                rec["error"] = "hand-back not recorded on disk; not written"
            else:
                cmds = W.handback_cmds(self.cluster, e) if depth == 0 else W.write_cmds(self.cluster, e, self.current[k], new)
                for cmd in cmds:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                    if r.returncode != 0:
                        break
                rec["ok"] = r.returncode == 0
                rec["error"] = r.stderr.strip()[:200] if r.returncode else ""
                if rec["ok"]:
                    self.current[k] = new
                elif depth != 0:            # the server itself refused this step (its own limit; nothing changed): the
                    d = "more" if depth > 0 else "less"   # steps from it on are taken away, and the setting stays at
                    self.ladders[k][d] = self.ladders[k][d][:abs(depth) - 1]   # the last one it took
            self.counts["writes_ok" if rec["ok"] else "writes_failed"] += 1
            oks.append(rec["ok"])
            wlog.write(json.dumps(rec) + "\n")
            wlog.flush()
        if self.guard is not None and oks:
            self.guard.chain.append({"t": t, "write": muscle, "depth": depth, "settings": len(oks), "ok": sum(oks)})

    def handback(self, why, writing):
        """Every written setting back to its snapshot, read again to prove it; the brain starts over. The organs hand back
        with it, each proved back by its own way back."""
        self.organs_to(None, why)
        bad = W.run_cmds(self.restore) if writing else 0
        self.depth_now = {}
        if self.guard is not None:
            self.guard.limits.off.clear()
        first, diff = W.settled(self.cluster, self.snap)
        rec = {"why": why, "settings": len(self.snap["entries"]), "written": len(self.touched),
               "hand-back commands": len(self.restore), "failed_writes": bad, "not_back": [list(r) for r in diff],
               "not_back_at_first_read": [list(r) for r in first]}
        with open(self.state / "handbacks.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        (self.state / "handback.json").write_text(json.dumps(rec, indent=1) + "\n")
        self.counts["handbacks"] += 1
        if self.guard is not None:
            self.guard.chain.append({"handback": why, "written": len(self.touched), "failed_writes": bad,
                                     "not_back": len(diff)})
        print(f"handback ({why}): {len(self.snap['entries'])} settings, {len(self.touched)} written, {bad} failed "
              f"writes, {len(diff)} not back", flush=True)
        self.restore.clear()
        self.touched.clear()
        if self.registered:
            master._ME["rec"]["restore"] = self.restore
            master.heartbeat()
        self.current = {k: e["original"] for k, e in enumerate(self.snap["entries"])}
        self.brain = Brain(self.muscles, json.loads(self.a.params))
        return not diff

    def summary(self, mode):
        (self.state / "summary.json").write_text(json.dumps({
            "mode": mode, "muscles": len(self.muscles), "settings": len(self.snap["entries"]), "events": dict(self.counts),
            "organs": {k: len(v) for k, v in self.organ_sets.items()},
            "depths": {m["id"]: d for m, d in zip(self.muscles, self.brain.depth) if d}}, indent=1) + "\n")


def guard_view(s):
    """The guard's check of one reading (omni_v28/guard.py sane_tick): its own numbers, then each part's, in the parts'
    order; the brain names the response time p95, the guard p95_ms. "" when the body can show it; else why not."""
    why = G.sane_tick({("p95_ms" if k == "p95" else k): v for k, v in s.items() if k != "parts"})
    if why:
        return why
    for name, part in sorted((s.get("parts") or {}).items()):
        why = G.sane_tick({("p95_ms" if k == "p95" else k): v for k, v in part.items()})
        if why:
            return f"part {name}: {why}"
    return ""


def selfwire(kubectl, state):
    """Self-wiring: read the cluster (discovery, read only) and return the managers to wire and the report."""
    rep = D.report(D.collect(kubectl))
    (state / "discovery.json").write_text(D.dump(rep))
    with open(state / "selfwire.jsonl", "a") as f:
        f.write(json.dumps({"time": time.time(), **rep["selfwire"]}) + "\n")
    return rep["selfwire"]["wire"], rep


def main():
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted():
        print(N.NOTICE)
        return 0
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--managers", default="auto", help="auto (self-wiring: discovery decides) or a comma list")
    ap.add_argument("--rediscover-s", type=float, default=300.0, help="with --managers auto, read the cluster again this "
                    "often and re-wire on a change (0: never)")
    ap.add_argument("--feed", required=True, help="the directory the plant writes ticks.csv and apps.csv into")
    ap.add_argument("--state", required=True)
    ap.add_argument("--mode", choices=["watch", "auto"], default="watch")
    ap.add_argument("--mode-file", default="", help="the live switch: a file holding AUTO, WATCH or RECOMMEND, read every "
                    "second; AUTO to WATCH hands every setting back and keeps watching, WATCH to AUTO reads every "
                    "setting again and governs; no restart")
    ap.add_argument("--stale-s", type=float, default=60.0, help="while writing, no new tick for this long hands every "
                    "setting back until ticks come again")
    ap.add_argument("--until-s", type=float, default=float("inf"), help="stop when the feed's clock reaches this")
    ap.add_argument("--from-start", action="store_true", help="read the feed from its first row (an audit replay); never "
                    "writes")
    ap.add_argument("--params", default="{}", help="the brain's settings over its defaults (JSON)")
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--guard", choices=["on", "off"], default="on", help="the seal, the arming, the write limits and the "
                    "signed audit chain (omni_v28/guard.py); off only for a replay")
    ap.add_argument("--arm-key", default="", help="the operator's arming key, a file only the governor may read")
    ap.add_argument("--arm-token-file", default="", help="the arming token the operator issued for this cluster")
    ap.add_argument("--cluster", default="omni", help="the cluster's name, as the arming token names it")
    ap.add_argument("--sensed", default="", help="the wires self-wiring sensed on this body (tools/selfwire_v28.py): "
                    "governed only where the operator signed them with the arming key")
    ap.add_argument("--organs", choices=["on", "off"], default="on", help="the engine's proven governors take the knobs "
                    "the wires table gives them (omni_v28/organs.py); off: the ladder brain takes every knob")
    a = ap.parse_args()
    if a.from_start and a.mode == "auto":
        ap.error("--from-start replays readings already taken: watch only")
    state = Path(a.state)
    state.mkdir(parents=True, exist_ok=True)
    N.announce("omni-v28 governor", state)               # the owners' notice on the log and in STATE/NOTICE.txt
    cluster = W.Cluster(a.kubectl)
    wires_path = ROOT / "v28" / "wires_v28.csv"
    sealed = file_sha(wires_path)                   # the wires table the governor started with; any change stops it
    auto = a.managers == "auto"
    if auto:
        managers, rep = selfwire(a.kubectl, state)
        print(f"self-wire: {rep['summary']}", flush=True)
        print(f"self-wire: wiring {', '.join(managers) or 'nothing yet'}; "
              f"{len(rep['selfwire']['native'])} found and left native", flush=True)
    else:
        managers = a.managers.split(",")
    if a.sensed:                                      # the wires self-wiring sensed: only those the operator signed
        W.SENSED = Path(a.sensed)
        W.set_sensed_signed(a.arm_key, a.cluster)
        managers = list(managers) + ["sensed"]
    wires = W.wires_for(set(managers))
    g = Governor(a, cluster, wires, state)
    print(f"organs: {', '.join(f'{k} {len(v)} wires' for k, v in g.organ_sets.items()) or 'none'}", flush=True)
    print(f"govern {a.mode}: {len(g.wires)} wires, {len(g.snap['entries'])} settings in {g.snap['copies']} copies, "
          f"{len(g.muscles)} muscles for the brain ({sum(1 for m in g.muscles if m['max_more'] or m['max_less'])} can "
          f"move), wires table sha256 {sealed[:16]}", flush=True)
    if a.guard == "on":
        # the guard: the seal of the tables, then the operator's arming; either missing keeps the governor watching
        key = G.read_key(a.arm_key) if a.arm_key else None
        chain = G.Chain(state / "audit_chain.jsonl", key)
        broken = G.seal_check(ROOT)
        armed_until, why_not = 0, ""
        if broken:
            why_not = "the seal is broken: " + "; ".join(f"{p} {w}" for p, w in broken)
        elif not key or not a.arm_token_file:
            why_not = "no arming key or token: watching only"
        else:
            nonces = state / "nonces.txt"
            used = set(nonces.read_text().split()) if nonces.exists() else set()
            token = Path(a.arm_token_file).read_text().strip()
            ok, got = G.verify(token, key, a.cluster, time.time(), used)
            if ok:
                with nonces.open("a") as f:
                    f.write(got + "\n")
                armed_until = int(token.split(":")[4])
            else:
                why_not = f"the arming token is refused: {got}"
        chain.append({"start": a.mode, "cluster": a.cluster, "sealed": not broken, "armed_until": armed_until,
                      "why_not": why_not})
        print(f"guard: {'armed until ' + time.strftime('%H:%M:%S', time.localtime(armed_until)) if armed_until else why_not}",
              flush=True)
        g.guard = SimpleNamespace(limits=G.Limits(len(g.muscles)), chain=chain, armed_until=armed_until)
    decisions = open(state / "decisions.jsonl", "w")
    wlog = open(state / "writes.jsonl", "w")
    def mode_of():
        if a.from_start:
            return "watch"
        m = read_mode(a.mode_file, a.mode)
        if m == "auto" and g.guard is not None and time.time() >= g.guard.armed_until:
            return "watch"                    # not armed, or the arming has expired: every setting handed back, watching
        return m
    st = {"mode": mode_of(), "stalled": False, "last_tick": time.time(), "done": False}
    if st["mode"] == "auto":
        g.register()

    def finish(why, code=0):
        if not st["done"]:
            st["done"] = True
            g.handback(why, st["mode"] == "auto" and not st["stalled"])
            g.summary(st["mode"])
            if g.guard is not None:
                g.guard.chain.append({"stop": why, "exit": code})
        sys.exit(code)

    signal.signal(signal.SIGTERM, lambda s, _f: finish(f"signal {s}"))
    signal.signal(signal.SIGINT, lambda s, _f: finish(f"signal {s}"))
    feed = Feed(a.feed, a.from_start)
    last_disc = time.time()
    try:
        while True:
            if auto and a.rediscover_s > 0 and time.time() - last_disc >= a.rediscover_s:
                last_disc = time.time()
                new, rep = selfwire(a.kubectl, state)
                if a.sensed:
                    new = list(new) + ["sensed"]
                if new != managers:
                    added, gone = sorted(set(new) - set(managers)), sorted(set(managers) - set(new))
                    why = f"re-wired: + {', '.join(added) or 'none'}, - {', '.join(gone) or 'none'}"
                    if st["mode"] == "auto" and not st["stalled"]:
                        g.handback(why, True)
                    g.rewire(W.wires_for(set(new)))
                    g.counts["rewired"] += 1
                    managers = new
                    print(f"self-wire: {why}; {len(g.wires)} wires, {len(g.snap['entries'])} settings", flush=True)
            writing = st["mode"] == "auto" and not st["stalled"]
            if writing and master.is_off():
                finish("master switch OFF")
            if file_sha(wires_path) != sealed:
                g.counts["tamper"] += 1
                finish("the wires table changed while running", 3)
            want = mode_of()
            if want != st["mode"]:
                if st["mode"] == "auto" and not st["stalled"]:
                    g.handback("switched to watch", True)
                if want == "auto":
                    g.register()
                    g.fresh()
                g.counts[f"switched to {want}"] += 1
                print(f"switch: {st['mode']} -> {want}", flush=True)
                st["mode"] = want
                writing = want == "auto" and not st["stalled"]
            ticks = feed.poll()
            if ticks:
                st["last_tick"] = time.time()
                if st["stalled"]:
                    st["stalled"] = False
                    g.counts["feed back"] += 1
                    if st["mode"] == "auto":
                        g.fresh()
                    writing = st["mode"] == "auto"
            elif writing and time.time() - st["last_tick"] > a.stale_s:
                g.handback(f"feed stale for {a.stale_s:.0f} s", True)
                st["stalled"] = True
                g.counts["feed stale"] += 1
                writing = False
            if g.guard is not None:
                kept = []
                for s in ticks:
                    why = guard_view(s)
                    if why:
                        g.counts["readings refused"] += 1
                        g.guard.chain.append({"t": s.get("t"), "reading refused": why})
                    else:
                        kept.append(s)
                ticks = kept
            for s in ticks:
                out = g.brain.tick(s)
                decisions.write(dump(out) + "\n")
                decisions.flush()
                for e in out["events"]:
                    g.counts[e["kind"]] += 1
                if writing:
                    for muscle, depth in out["writes"]:
                        if master.is_off():
                            finish("master switch OFF")
                        g.apply(s["t"], muscle, depth, wlog)
                        if g.guard is not None and g.guard.limits.tripped:
                            finish(f"the guard tripped after {g.guard.limits.refusals} refused writes", 4)
                if s["t"] >= a.until_s:
                    finish("end of run")
            g.organs_to("write" if writing and g.organ_gate else "watch",
                        "govern" if writing and g.organ_gate else ("the brain keeps them native" if writing else "watch"))
            if writing:
                master.heartbeat()
            time.sleep(1.0)
    finally:
        if not st["done"]:
            st["done"] = True
            g.handback("end of run", st["mode"] == "auto" and not st["stalled"])
            g.summary(st["mode"])


if __name__ == "__main__":
    main()
