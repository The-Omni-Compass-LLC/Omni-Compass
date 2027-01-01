#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Omni-Compass on top of Valkey: the lever audit wires the hands, the engine's own brain (omni_v28/brain.py, unchanged)
decides, this executor is the nerves. Native against Omni on Valkey's own workload.

The founder's words, as wired here:
  a hand           a muscle: one lever the audit found live, with notches each way (its ladder, every rung proven once)
  feeds the mouth  the brain keeps a notch only if the whole body shows a gain somewhere and a loss nowhere
                   (the engine's keep rule: every body cost within +0.5%, its 95% upper bound within +2%)
  stop feeding     the notch is refused, or pulled back when it is re-tested
  chop it off      back to native, and that notch is not asked again until the re-test time
  freeze the hand  the kept notch is held, and re-tested later (nothing permanent)
  disable nerves   every second the executor reads each hand back; if anything but Omni moved it, Omni's value is put
                   back and the event is written down (the hand cannot move on its own while Omni holds it)
  the organism     one brain over every hand; the body's costs per request: machines, the server's processor seconds,
                   the response time, failures

Fixed before any run:
  Valkey     9.2.2 from its own source, started as Valkey's own harness starts it (see tools/valkey_levers_v28.py),
             pinned to cores 0-1; the load on cores 2-3.
  Workload   Valkey's dashboard commands and settings (16-byte values, batches of 10, 10,000,000 keys), all 12 at once
             (one Valkey benchmark process each, 4 clients each: 48 clients), so the load is steady while the brain
             judges; the dashboard runs them one after another, which a live governor could never judge.
  Senses     each second: requests answered (the sum of the 12 processes' own live counts), the response time as the
             clients see it (their mean: Valkey's benchmark reports no live P95), the server's processor seconds (the
             system's own accounting of every thread), one machine. Electricity is not metered on these machines: the
             energy cost equals the machine cost and is written as not measured.
  Hands      every lever the audit (tools/lever_audit_v28.py) finds live whose verdict is a gain possible or a small
             gain no gauge shows, except the owner's record (latency tracking: the owner decides) and every lever that
             trades safety. Ladder: numbers x2, x4, x8 up and /2, /4, /8 down (threads capped at the cores the server
             may use), on/off to the other state; each rung written once and read back before the run, failures dropped.
  The line   native's own mean response time / 0.55 (native at the band's middle, as the Dragonfly vendor harness did).
  Brain      omni_v28.brain.Brain with its rules unchanged; only its clock is set for a one-second gauge (tick 1 s,
             settling 20 s, floor 2 s, cap 120 s, re-test after 600 s, the alarm after 300 s).

  python3 tools/govern_valkey_v28.py --server PATH --bench PATH --arm native|omni --minutes 25 --out DIR [--line-ms X]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.brain import Brain  # noqa: E402  the engine's brain, unchanged

PORT = 7401
COMMANDS = ["set", "get", "rpush", "lpush", "lpop", "sadd", "spop", "hset", "mget", "lrange_100", "zpopmin", "xadd"]
LOAD = ["-r", "10000000", "-d", "16", "-P", "10", "-c", "4"]
SERVER_CPUS, CLIENT_CPUS = "0-1", "2-3"
CLOCK = {"tick_s": 1.0, "settle_s": 20.0, "settle_floor_s": 2.0, "settle_cap_s": 120.0, "recheck_s": 600.0,
         "alarm_s": 300.0}
WARM_S = 60
OWNER_KEEPS = re.compile(r"^latency-tracking")
LIVE_LINE = re.compile(r"rps=([\d.]+) \(overall: [\d.]+\) avg_msec=([\d.]+)")


def sh(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


class Server:
    def __init__(self, binary, workdir):
        self.bin, self.dir = binary, Path(workdir).resolve()  # absolute: Valkey moves into --dir before its log opens
        self.cli = str(Path(binary).with_name("valkey-cli"))

    def c(self, *a):
        return sh([self.cli, "-p", str(PORT), *a]).stdout.strip()

    def start(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        sh(["taskset", "-c", SERVER_CPUS, self.bin, "--port", str(PORT), "--dir", str(self.dir), "--daemonize", "yes",
            "--logfile", str(self.dir / "server.log"), "--save", "", "--appendonly", "no", "--protected-mode", "no",
            "--maxmemory-policy", "allkeys-lru"])
        for _ in range(100):
            if self.c("ping") == "PONG":
                info = dict(x.split(":", 1) for x in self.c("info", "server").splitlines() if ":" in x)
                self.pid = int(info["process_id"])
                return
            time.sleep(0.1)
        raise SystemExit("server did not start")

    def get(self, k):
        out = self.c("config", "get", k).splitlines()
        return out[1] if len(out) >= 2 else None

    def set(self, k, v):
        return self.c("config", "set", k, v) == "OK"

    def cpu_s(self):
        hz = os.sysconf("SC_CLK_TCK"); tot = 0
        for t in Path(f"/proc/{self.pid}/task").iterdir():
            try:
                st = (t / "stat").read_text(); f = st[st.rindex(")") + 2:].split()
                tot += int(f[11]) + int(f[12])
            except (OSError, ValueError):
                pass
        return tot / hz

    def stop(self):
        self.c("shutdown", "nosave")


class Load:
    """The 12 commands at once, each its own Valkey benchmark process; each process's live line read as it prints."""

    def __init__(self, bench, seconds):
        self.latest = {}
        self.procs = []
        for t in COMMANDS:
            p = subprocess.Popen(["taskset", "-c", CLIENT_CPUS, bench, "-p", str(PORT), *LOAD, "-t", t,
                                  "--duration", str(int(seconds))], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.procs.append(p)
            threading.Thread(target=self._read, args=(t, p), daemon=True).start()

    def _read(self, name, p):
        buf = b""
        while True:
            ch = p.stdout.read(256)
            if not ch:
                return
            buf += ch
            parts = re.split(rb"[\r\n]", buf)
            buf = parts[-1]
            for line in parts[:-1]:
                m = LIVE_LINE.search(line.decode(errors="replace"))
                if m:
                    self.latest[name] = (float(m.group(1)), float(m.group(2)), time.time())

    def read(self):
        now = time.time()
        live = {k: v for k, v in self.latest.items() if now - v[2] < 3.0}
        work = sum(v[0] for v in live.values())
        rt = sum(v[0] * v[1] for v in live.values()) / work if work > 0 else 0.0
        return work, rt, len(live)

    def stop(self):
        for p in self.procs:
            if p.poll() is None:
                p.terminate()


def ladder(kind, value, cores):
    """Notches each way from the lever's own value: numbers x2 x4 x8 / 2 4 8, on/off to the other state."""
    v = str(value).strip().lower()
    if v in ("yes", "no"):
        return ([], ["no"]) if v == "yes" else (["yes"], [])
    if re.fullmatch(r"-\d+", v):            # a negative scale (list blocks: -1 smallest .. -5 largest)
        n = int(v)
        return [str(x) for x in range(n - 1, -6, -1)], [str(x) for x in range(n + 1, 0)]
    if not re.fullmatch(r"\d+", v):
        return [], []
    n = int(v)
    up = [n * 2, n * 4, n * 8] if n > 0 else [1, 2, 4]
    if kind == "threads":
        up = [x for x in range(n + 1, cores + 1)]
    down = sorted({n // 2, n // 4, n // 8} - {n}, reverse=True) if n > 1 else []
    return [str(x) for x in up], [str(x) for x in down]


def wire_hands(srv, audit_json, cores):
    """The hands: every lever the audit named with a gain possible or a small gain, live, not the owner's record; each
    rung written once and read back, then the lever is handed back."""
    a = json.loads(Path(audit_json).read_text())
    hands = []
    for x in a["levers"]:
        if x["verdict"] not in ("GAIN POSSIBLE", "NOT WIRED") or not x["live"] or OWNER_KEEPS.search(x["lever"]):
            continue
        up, down = ladder(x["kind"], x["value"], cores)
        native = srv.get(x["lever"])
        ok_up, ok_down = [], []
        for side, rungs in ((ok_up, up), (ok_down, down)):
            for r in rungs:
                if srv.set(x["lever"], r) and srv.get(x["lever"]) == r:
                    side.append(r)
                else:
                    break
        srv.set(x["lever"], native)
        if srv.get(x["lever"]) != native:
            raise SystemExit(f"hand-back failed on {x['lever']}")
        if ok_up or ok_down:
            hands.append({"id": x["lever"], "part": "valkey", "silo": "valkey", "native": native,
                          "up": ok_up, "down": ok_down, "max_more": len(ok_up), "max_less": len(ok_down),
                          "audit": x["verdict"]})
    return hands


def value_at(h, depth):
    return h["native"] if depth == 0 else (h["up"][depth - 1] if depth > 0 else h["down"][-depth - 1])


def run(a):
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    srv = Server(a.server, out / "server")
    srv.start()
    seconds = a.minutes * 60 + WARM_S
    load = Load(a.bench, seconds + 30)
    time.sleep(10)
    hands, brain, line = [], None, a.line_ms
    if a.arm == "omni":
        # the lever audit reads the body under its load and names the hands (self-wiring step 0)
        sh([sys.executable, str(ROOT / "tools" / "lever_audit_v28.py"), "--port", str(PORT), "--binary", a.server,
            "--window", "8", "--out", str(out / "audit")], timeout=600)
        hands = wire_hands(srv, out / "audit" / "LEVER_AUDIT.json", len(os.sched_getaffinity(srv.pid)))
        (out / "HANDS.json").write_text(json.dumps(hands, indent=1))
        params = dict(CLOCK); params["slo_ms"] = line
        brain = Brain([{k: h[k] for k in ("id", "part", "silo", "max_more", "max_less")} for h in hands], params)
        print(f"HANDS {len(hands)}: " + ", ".join(f"{h['id']} ({h['native']}: up {h['up']} down {h['down']})" for h in hands), flush=True)
    depth = {h["id"]: 0 for h in hands}
    byid = {h["id"]: h for h in hands}
    ticks, events, nerves = [], [], 0
    t0 = time.time(); c_prev = srv.cpu_s(); t_prev = t0
    next_t = t0 + 1.0
    while time.time() - t0 < seconds:
        time.sleep(max(0.0, next_t - time.time())); next_t += 1.0
        now = time.time(); c_now = srv.cpu_s()
        work, rt, nproc = load.read()
        cpu = c_now - c_prev; dt = now - t_prev; c_prev, t_prev = c_now, now
        s = {"t": round(now - t0, 3), "p95": rt, "fail": 0.0 if nproc == len(COMMANDS) else 1.0, "pending": 0, "pods": 1,
             "work": work, "nodes": 1.0, "power_w": 1.0, "resource_costs": {"cpu_s": cpu / dt if dt > 0 else 0.0},
             "parts": {"valkey": {"p95": rt, "fail": 0.0 if nproc == len(COMMANDS) else 1.0}}}
        rec = {"t": s["t"], "work": round(work, 1), "rt_ms": round(rt, 4), "cpu_cores": round(cpu / dt, 3), "procs": nproc}
        if brain is not None:
            # the nerves: a hand moved by anything but Omni is put back
            for h in hands:
                want = value_at(h, depth[h["id"]])
                got = srv.get(h["id"])
                if got != want:
                    srv.set(h["id"], want); nerves += 1
                    events.append({"t": s["t"], "kind": "nerve", "lever": h["id"], "found": got, "put_back": want})
            if work > 0 and rt > 0:
                d = brain.tick(s)
                for lever, dep in d["writes"]:
                    v = value_at(byid[lever], dep)
                    ok = srv.set(lever, v) and srv.get(lever) == v
                    depth[lever] = dep if ok else depth[lever]
                    events.append({"t": s["t"], "kind": "write", "lever": lever, "depth": dep, "value": v, "ok": ok})
                for e in d["events"]:
                    events.append({"t": s["t"], **e})
                rec.update({"p": round(d["p"], 4), "F": round(d["F"], 4), "trial": d["trial"]})
            rec["depths"] = {k: v for k, v in depth.items() if v}
        ticks.append(rec)
    load.stop()
    # hand back every hand to the native value, read back
    back = {}
    for h in hands:
        srv.set(h["id"], h["native"]); back[h["id"]] = srv.get(h["id"]) == h["native"]
    info = dict(x.split(":", 1) for x in srv.c("info", "memory").splitlines() if ":" in x)
    srv.stop()
    meas = [r for r in ticks if r["t"] >= WARM_S and r["procs"] == len(COMMANDS)]
    sum_work = sum(r["work"] for r in meas)
    res = {"arm": a.arm, "minutes": a.minutes, "seconds_measured": len(meas),
           "requests_per_s": sum_work / max(1, len(meas)),
           "response_ms": sum(r["work"] * r["rt_ms"] for r in meas) / sum_work if sum_work else None,
           "server_cores_busy": sum(r["cpu_cores"] for r in meas) / max(1, len(meas)),
           "cpu_us_per_request": 1e6 * sum(r["cpu_cores"] for r in meas) / sum_work if sum_work else None,
           "used_memory_mb": round(int(info.get("used_memory", 0)) / 2**20, 1),
           "hands": [h["id"] for h in hands], "nerve_events": nerves,
           "kept_at_end": {k: value_at(byid[k], v) for k, v in depth.items() if v},
           "writes": sum(1 for e in events if e.get("kind") == "write"),
           "handed_back": all(back.values()) if back else True, "line_ms": line}
    (out / "TICKS.jsonl").write_text("\n".join(json.dumps(r) for r in ticks) + "\n")
    (out / "EVENTS.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    (out / "ARM.json").write_text(json.dumps(res, indent=1))
    print("ARM " + json.dumps(res), flush=True)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--server", required=True)
    ap.add_argument("--bench", required=True)
    ap.add_argument("--arm", choices=["native", "omni"], required=True)
    ap.add_argument("--minutes", type=float, default=25)
    ap.add_argument("--line-ms", type=float, default=None, help="the line; omni needs it (native's mean / 0.55)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.arm == "omni" and not a.line_ms:
        ap.error("--line-ms is needed for the omni arm (native's own mean response time / 0.55)")
    run(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
