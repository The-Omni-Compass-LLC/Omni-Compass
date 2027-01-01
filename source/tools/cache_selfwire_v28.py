#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""One mechanism for every cache: Omni-Compass wires itself onto whatever cache it meets, proves the wire, and governs it
with the cache test's own brain (tools/run_redis.py, unchanged), native against Omni on top.

The founder's order of 1 January 2027: Omni is not told which knob is which. On each server it
  1. reads what the server is (its own INFO) and every setting it has (CONFIG GET *);
  2. finds the memory ceiling by proof, not by name: each size-valued setting whose name speaks of memory is moved once
     and read back; the one whose move shows up in the server's own report of its limit is the ceiling (then handed back);
  3. finds the memory-used gauge by proof: probe keys of a known size are written and the report that grows by about
     that much is the gauge (the probe keys are deleted after);
  4. finds how the server behaves when full, by proof: with the ceiling just above what it holds, probe keys are written
     past it; a server that drops keys is a cache (the ceiling is a safe lever: it never refuses an order), one that
     refuses writes is a store (Omni leaves its ceiling native); its eviction counter, if it reports one, is noted;
  5. proves the wire: one notch up, read back, handed back, read back equal.
The wiring map (what it found, the evidence for each piece) is written beside the receipt. The same code runs on every
server; the only per-server part is the test rig that starts the server (the operator's own start-up: its cache mode and
the operator's ceiling), which Omni never reads.

The cache test is the Redis test (docs/REDIS_PREREGISTRATION.md) with every memory size x16, the same for every server:
Dragonfly will not start under 256 MB a thread (1 GB on a 4-core machine), so the operator's ceiling is 1,024 MB, the cover
[256, 8,192] MB, a notch 128 MB, a fail-up 2,048 MB, each value four times larger and four times as many keys. A fresh
server every arm, both arms alike.

  python3 tools/cache_selfwire_v28.py --server dragonfly --binary PATH --discover-only --out DIR
  python3 tools/cache_selfwire_v28.py --server valkey --binary PATH --workloads tuning --reps 3 --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import redis  # noqa: E402
import tools.run_redis as R  # noqa: E402  (the cache test's own code, unchanged)
from tools.legal import stamp as _legal_stamp  # noqa: E402

MB = 1024 * 1024
SCALE = 16
PORT = int(os.environ.get("CACHE_PORT", "6392"))
LOG = Path(os.environ.get("CACHE_LOG", "/tmp/omni-cache-server.log"))
PROTECTED = re.compile(r"aof|append|replic|repl|cluster|readcache|read-cache|buffer|index|heap|page|segment|client|"
                       r"query|proto|lua|script|log-memory-budget|network|tls|password|acl", re.I)
# the rig: how the operator starts each server in its own cache mode (Omni never reads this). Garnet's memory can be
# lowered live but never raised above the size it started with, so its operator starts it at the cover's top and the
# operator's ceiling is then set live before every arm, as for the others
RIG = {
    "redis": "{bin} --port {port} --save '' --appendonly no --maxmemory {mb}mb --maxmemory-policy allkeys-lru",
    "valkey": "{bin} --port {port} --save '' --appendonly no --maxmemory {mb}mb --maxmemory-policy allkeys-lru",
    "dragonfly": "{bin} --port {port} --maxmemory={mb}mb --cache_mode=true --dbfilename= --logtostderr",
    "garnet": "{bin} --port {port} --memory {top}m",
}
PROC = {"redis": "redis-server", "valkey": "valkey-server", "dragonfly": "dragonfly", "garnet": "GarnetServer"}

R.PORT = PORT
R.NATIVE, R.NATIVE_MB = "operator", 64 * SCALE
R.COVER_MB = (R.COVER_MB[0] * SCALE, R.COVER_MB[1] * SCALE)
R.STEP_MB, R.FAILUP_MB = R.STEP_MB * SCALE, R.FAILUP_MB * SCALE
R.WORKLOADS = {n: (vb * 4, keys * 4, steps, tuning) for n, (vb, keys, steps, tuning) in R.WORKLOADS.items()}

SERVER = None                     # the rig's server kind and binary (set in main)
BINARY = None
WIRING = None                     # what discovery proved (set before any arm)
_server = None
_orig_pid_of = R.pid_of


# ----------------------------------------------------------------------------------------------------- sizes and reports
def parse_size(v):
    """Bytes from a setting's value: 1073741824, 1gb, 1g, 512mb, 512m, 64kb; None if it is not a size."""
    s = str(v).strip().lower()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([kmgt]?)(b?)", s)
    if not m:
        return None
    n = float(m.group(1)); unit = m.group(2)
    return int(n * {"": 1, "k": 1024, "m": MB, "g": 1024 * MB, "t": 1024 ** 4}[unit])


def fmt_like(example, nbytes):
    """A value written the way the server wrote its own (plain bytes, or a unit it used)."""
    s = str(example).strip().lower()
    if re.fullmatch(r"\d+", s):
        return str(int(nbytes))
    suffix = "mb" if s.endswith("b") else "m"
    return f"{int(round(nbytes / MB))}{suffix}"


def report(r):
    """Every numeric field the server reports in INFO (all sections it answers), flattened."""
    out = {}
    for section in ("server", "memory", "stats", "keyspace", None):
        try:
            d = r.info(section) if section else r.info()
        except Exception:
            continue
        for k, v in d.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out[k] = float(v)
    return out


def versions(r):
    try:
        d = r.info("server")
    except Exception:
        d = {}
    return {k: str(v) for k, v in d.items() if "version" in k.lower() or k.lower() in ("server_name", "redis_mode")}


def config_all(r):
    try:
        a = r.execute_command("CONFIG", "GET", "*")
    except Exception:
        return {}
    if isinstance(a, dict):
        a = [x for kv in a.items() for x in kv]
    a = [x.decode() if isinstance(x, bytes) else str(x) for x in a]
    return dict(zip(a[::2], a[1::2]))


def manual_names(binary):
    """Setting names from the server's own manual (--help, and --helpfull where it has one), each with the default the
    manual shows (its way of writing a size): a server may take settings live that its live list does not show."""
    names = {}
    for flag in ("--help", "--helpfull"):
        try:
            out = subprocess.run([str(binary), flag], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            continue
        text = out.stdout + out.stderr
        for m in re.finditer(r"(?<![\w-])--([A-Za-z][\w.-]*)(?:[^\n]*?Default:\s*\"?([^\")\s]*))?", text):
            if m.group(1) not in names or (m.group(2) and not names[m.group(1)]):
                names[m.group(1)] = m.group(2) or None
    return names


def cget(r, k):
    a = r.execute_command("CONFIG", "GET", k)
    if isinstance(a, dict):
        a = [x for kv in a.items() for x in kv]
    a = [x.decode() if isinstance(x, bytes) else str(x) for x in a]
    d = dict(zip(a[::2], a[1::2]))
    for kk, vv in d.items():
        if kk.lower() == k.lower():
            return vv
    raise RuntimeError(f"no read-back for {k}")


def cset(r, k, v):
    r.execute_command("CONFIG", "SET", k, v)


def same_size(a, b):
    """Two sizes read back as the same setting: equal to within 0.1% (one unit of the server's own way of writing it)."""
    return a is not None and b is not None and abs(a - b) <= 0.001 * max(abs(b), 1)


def write_size(r, k, example, nbytes, read):
    """Write a size the way the server writes its own and read back what it took. A server may take a write without
    effect: Garnet ignores a memory size equal to its start-up size ("same as configured, nothing to do",
    libs/server/ServerConfig.cs), so its report keeps the last other value. Such a write is sent once more at the
    nearest value one unit of the server's format below, which it does take."""
    cset(r, k, fmt_like(example, nbytes))
    got = read()
    if got is None or same_size(got, nbytes):
        return got
    unit = 1 if re.fullmatch(r"\d+", str(example).strip()) else MB
    cset(r, k, fmt_like(example, nbytes - unit))
    return read()


def knob_now(r, w):
    """The proven ceiling's live value in bytes: read back from the server, or from its own report where it reads none."""
    if w.get("read_via", "config") == "config":
        return parse_size(cget(r, w["knob"]))
    time.sleep(0.3)                                           # a setting read through a report: the server given a moment
    return int(report(r).get(w["read_via"], 0)) or None


# ----------------------------------------------------------------------------------------------------------- discovery
def probe_write(r, prefix, n, size, pause_s=0.0):
    v = b"p" * size; ok = refused = 0
    pipe = r.pipeline(transaction=False)
    for i in range(n):
        pipe.set(f"{prefix}{i}", v)
        if i % 256 == 255 or i == n - 1:
            for res in pipe.execute(raise_on_error=False):
                if isinstance(res, Exception):
                    refused += 1
                else:
                    ok += 1
            pipe = r.pipeline(transaction=False)
            if pause_s:
                time.sleep(pause_s)
    return ok, refused


def probe_delete(r, prefix, n):
    pipe = r.pipeline(transaction=False)
    for i in range(n):
        pipe.delete(f"{prefix}{i}")
        if i % 512 == 511:
            pipe.execute(raise_on_error=False); pipe = r.pipeline(transaction=False)
    pipe.execute(raise_on_error=False)


def discover(r):
    """The wiring, found by proof on the live server; every step and its evidence recorded."""
    w = {"server_says": versions(r), "settings_read": 0, "candidates": [], "knob": None, "knob_native": None,
         "limit_report": None, "used_report": None, "evict_report": None, "behaviour": None, "wire_proven": False, "steps": []}
    cfg = config_all(r); w["settings_read"] = len(cfg)
    manual_extra, unread = {}, {}
    for n, dflt in manual_names(BINARY).items():            # settings the manual names that the live list does not show
        if "memory" in n.lower() and n not in cfg and not PROTECTED.search(n):
            try:
                manual_extra[n] = cget(r, n)
            except Exception:
                unread[n] = dflt or "1g"
    w["read_from_manual"] = manual_extra; cfg.update(manual_extra); w["manual_not_read_live"] = unread
    w["read_via"] = "config"; w["format_example"] = None
    cands = [k for k, v in cfg.items() if "memory" in k.lower() and parse_size(v) is not None and not PROTECTED.search(k)]
    cands.sort(key=lambda k: (0 if "max" in k.lower() else 1, len(k)))
    w["candidates"] = cands
    # 2. the ceiling, by proof: its move shows up in the server's own report of its limit
    for k in cands[:6]:
        v0 = cfg[k]; b0 = parse_size(v0)
        if not b0:
            w["steps"].append({"step": "ceiling", "setting": k, "result": "zero or unset: not a ceiling in force"}); continue
        m0 = report(r)
        for factor_add in (64 * MB, b0):                    # one notch, or doubled where the server takes only whole sizes
            try:
                cset(r, k, fmt_like(v0, b0 + factor_add)); b1 = parse_size(cget(r, k))
            except Exception as e:
                w["steps"].append({"step": "ceiling", "setting": k, "tried_mb": (b0 + factor_add) // MB, "result": f"refused: {e}"}); continue
            if b1 and b1 != b0:
                break
        else:
            continue
        m1 = report(r)
        moved = [f for f in m1 if f in m0 and abs(m0[f] - b0) <= 0.01 * b0 and abs(m1[f] - b1) <= 0.01 * b1]
        try:
            cset(r, k, v0); back = parse_size(cget(r, k))
        except Exception as e:
            back = None
        w["steps"].append({"step": "ceiling", "setting": k, "from_mb": b0 / MB, "to_mb": b1 / MB, "report_moved_with_it": moved,
                           "handed_back": back == b0})
        if moved and back == b0:
            w["knob"], w["knob_native"], w["limit_report"] = k, v0, moved[0]
            break
    if not w["knob"]:
        # a setting the server takes but will not read back: written a notch below a size the server reports; whichever
        # report then shows the value written is the setting's live read (every report is looked at after every write,
        # the server given a moment to report); the setting is then written back to that report's first value
        for k, example in unread.items():
            first = report(r)
            sizes = {f: v for f, v in first.items() if v >= 2 * R.STEP_MB * MB and f.lower() not in ("total_system_memory",)}
            for f, v in sorted(sizes.items(), key=lambda kv: kv[1]):
                target = v - R.STEP_MB * MB
                try:
                    cset(r, k, fmt_like(example, target))
                except Exception:
                    continue
                time.sleep(0.5)
                now = report(r)
                follows = [g for g in now if g in first and abs(now[g] - target) <= 0.01 * target and abs(first[g] - target) > 0.01 * target]
                if not follows:
                    w["steps"].append({"step": "ceiling", "setting": k, "read_live": False, "wrote_mb": target / MB,
                                       "result": "taken, but no report showed it"})
                    continue
                g = follows[0]; original = first[g]

                def read_g(g=g):
                    time.sleep(0.5)                            # the report given a moment
                    return report(r).get(g)
                try:
                    back = write_size(r, k, example, original, read_g)   # written back to its first value
                except Exception:
                    back = None
                ok = same_size(back, original)
                w["steps"].append({"step": "ceiling", "setting": k, "read_live": False, "its_report": g, "first_mb": original / MB,
                                   "wrote_mb": target / MB, "handed_back": ok})
                if ok:
                    w["knob"], w["knob_native"], w["limit_report"] = k, fmt_like(example, original), g
                    w["read_via"], w["format_example"] = g, example
                break
            if w["knob"]:
                break
    if not w["knob"]:
        w["behaviour"] = "no memory ceiling proven: Omni leaves memory native"
        return w
    # 3. the used gauge, by proof: probe keys of a known size make it grow by about their size
    n, size = 4096, 16 * 1024                              # 64 MB of probe keys: more than one page of any allocator
    m0 = report(r); ok, refused = probe_write(r, "omni:probe:u:", n, size); time.sleep(0.5); m1 = report(r)
    wrote = ok * size
    grew = [f for f in m1 if f in m0 and 0.5 * wrote <= m1[f] - m0[f] <= 4 * wrote]
    probe_delete(r, "omni:probe:u:", n); time.sleep(0.5); m2 = report(r)
    fell = [f for f in grew if m1[f] - m2.get(f, m1[f]) >= 0.5 * (m1[f] - m0[f])]
    w["steps"].append({"step": "used", "probe_mb": wrote / MB, "reports_that_grew": sorted(grew), "fell_after_delete": sorted(fell)})
    if not grew:
        w["behaviour"] = "no memory-used report proven: Omni leaves memory native"
        return w
    evict_fields = [f for f in report(r) if "evict" in f.lower()]
    # 4. full: a cache drops keys, a store refuses writes; a memory-used report stays near the ceiling when the cache is
    # overfilled (a running count of bytes received does not), which proves which report is memory held
    ceiling_now = knob_now(r, w) or parse_size(w["knob_native"])
    held = [f for f in grew if m2.get(f, 0.0) <= ceiling_now]  # memory in use sits under the ceiling (an address-space
    w["steps"][-1]["under_the_ceiling"] = sorted(held)         # size, far above it, is not memory in use)
    if not held:
        w["behaviour"] = "no memory-used report under the ceiling: Omni leaves memory native"
        return w
    grew = held
    used_now = max(m2.get(f, 0.0) for f in grew)
    # the operator's ceiling (the same for every server): a fair fill, above what is in use, never above the start ceiling
    tight = min(max(R.NATIVE_MB * MB, int(used_now) + 64 * MB), ceiling_now)
    e0 = report(r)
    cset(r, w["knob"], fmt_like(w["knob_native"], tight)); time.sleep(0.5)
    n2 = int(2 * tight / size) + 256
    ok, refused = probe_write(r, "omni:probe:f:", n2, size, pause_s=0.002); time.sleep(0.5)
    e1 = report(r)
    first_gone = sum(1 for i in range(64) if r.get(f"omni:probe:f:{i}") is None)
    evicted = {f: e1.get(f, 0) - e0.get(f, 0) for f in evict_fields if e1.get(f, 0) - e0.get(f, 0) > 0}
    bounded = [f for f in grew if e1.get(f, 0.0) <= 1.3 * tight and e1.get(f, 0.0) - e0.get(f, 0.0) > 0.25 * tight]
    probe_delete(r, "omni:probe:f:", n2)
    ex = w.get("format_example") or w["knob_native"]
    back = write_size(r, w["knob"], ex, parse_size(w["knob_native"]), lambda: knob_now(r, w))
    w["steps"].append({"step": "full", "ceiling_mb": tight / MB, "probe_mb": n2 * size / MB, "written": ok, "refused": refused,
                       "earliest_64_gone": first_gone, "evict_reports_rose": evicted,
                       "used_reports_held_near_ceiling": sorted(bounded), "handed_back": same_size(back, parse_size(w["knob_native"]))})
    overflow = max(1, n2 - int(tight / size))
    if not evicted and first_gone == 0 and refused > 0.5 * overflow:
        w["behaviour"] = "store: refuses writes when full instead of dropping keys; Omni leaves its ceiling native"
        return w
    if not evicted and first_gone == 0:
        w["behaviour"] = "never filled in the probe: not proven a cache; Omni leaves memory native"
        return w
    if not bounded:
        w["behaviour"] = "no report held near the ceiling when overfilled: memory used not proven; Omni leaves memory native"
        return w
    # the memory-used report: the one the server itself holds at its ceiling when overfilled (the number its eviction
    # keeps under the limit), preferring one that also fell when keys were deleted
    pick = [f for f in bounded if f in fell] or bounded
    under = [f for f in pick if e1[f] <= 1.02 * tight] or pick
    w["used_report"] = min(under, key=lambda f: abs(tight - e1[f]))
    w["steps"][-1]["used_report_at_fill_mb"] = {f: round(e1[f] / MB, 1) for f in pick}
    w["behaviour"] = ("cache: drops keys when full; the ceiling is a safe lever" +
                      (f" (it refused {refused} of {n2} probe writes sent as a flood while dropping keys)" if refused else ""))
    w["evict_report"] = max(evicted, key=evicted.get) if evicted else None
    # 5. the wire, proven: one notch up, read back, handed back, read back equal
    b0 = parse_size(w["knob_native"])
    down = write_size(r, w["knob"], ex, b0 - R.STEP_MB * MB, lambda: knob_now(r, w))
    back = write_size(r, w["knob"], ex, b0, lambda: knob_now(r, w))
    w["steps"].append({"step": "wire", "native_mb": b0 / MB, "down_mb": None if down is None else down / MB,
                       "back_mb": None if back is None else back / MB})
    w["wire_proven"] = bool(down and down < b0 and same_size(down, b0 - R.STEP_MB * MB) and same_size(back, b0))
    return w


# ------------------------------------------------------------------------------------- the plug on what discovery proved
class Plug(R.Ceiling):
    """The cache test's plug (read once, write, read back, one writer, hand back) on the setting discovery proved."""

    def __init__(self, r):
        super().__init__(r); self.raw = None

    def _get(self):
        return knob_now(self.r, WIRING)

    def attach(self):
        self.snapshot = self._get(); self.last_written = self.snapshot
        self.raw = fmt_like(WIRING["format_example"] or WIRING["knob_native"], self.snapshot)
        return self.snapshot

    def lever(self):
        cur = self._get()
        if self.last_written is not None and cur != self.last_written:
            raise RuntimeError(f"another writer set {WIRING['knob']} to {cur} (we wrote {self.last_written}): Omni stops writing")
        return cur

    def write(self, mb):
        back = write_size(self.r, WIRING["knob"], self.raw, int(mb) * MB, self._get); self.last_written = back
        return back // MB

    def restore(self):
        try:
            return same_size(write_size(self.r, WIRING["knob"], self.raw, self.snapshot, self._get), self.snapshot)
        except Exception:
            return False

    def evicted(self):
        return int(report(self.r).get(WIRING["evict_report"], 0)) if WIRING.get("evict_report") else 0

    def used_mb(self):
        return report(self.r).get(WIRING["used_report"], 0.0) / MB


class Sampler(R.Sampler):
    def run(self):
        c0 = time.thread_time()
        while not self.stop_flag.is_set():
            try:
                rep = report(self.r)
                self.rows.append(((knob_now(self.r, WIRING) or 0) / MB, rep.get(WIRING["used_report"], 0.0) / MB,
                                  int(rep.get(WIRING["evict_report"], 0)) if WIRING.get("evict_report") else 0))
            except Exception:
                pass
            self.cpu_s = time.thread_time() - c0
            time.sleep(R.DT)


R.Ceiling, R.Sampler = Plug, Sampler
R.pid_of = lambda name: _orig_pid_of(PROC[SERVER])
_orig_config_set = redis.Redis.config_set


def _config_set(self, name, value, *a, **k):
    """The cache test writes the operator's ceiling (maxmemory) and its eviction rule before each arm: the ceiling goes to
    the setting discovery proved, in the server's own unit; the rule is the rig's start-up setting, left as started."""
    if name == "maxmemory" and WIRING and WIRING.get("knob"):
        write_size(self, WIRING["knob"], WIRING["format_example"] or WIRING["knob_native"], int(value), lambda: knob_now(self, WIRING))
        return True
    if name == "maxmemory-policy":
        return True
    return _orig_config_set(self, name, value, *a, **k)


redis.Redis.config_set = _config_set
_orig_resetstat = redis.Redis.config_resetstat


def _resetstat(self, *a, **k):
    try:
        return _orig_resetstat(self, *a, **k)
    except Exception:
        return True                                           # a server without CONFIG RESETSTAT: counters read as deltas


redis.Redis.config_resetstat = _resetstat
_orig_flushall = redis.Redis.flushall


def _flushall(self, *a, **k):
    try:
        return _orig_flushall(self, *a, **k)
    except Exception:
        return True                                           # every arm starts on a fresh server anyway


redis.Redis.flushall = _flushall


# --------------------------------------------------------------------------------------------------------- the test rig
def start_server():
    global _server
    stop_server()
    cmd = RIG[SERVER].format(bin=shlex.quote(str(BINARY)), port=PORT, mb=R.NATIVE_MB, top=R.COVER_MB[1])
    _server = subprocess.Popen(cmd, shell=True, stdout=open(LOG, "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(240):
        try:
            if redis.Redis(host=R.HOST, port=PORT, socket_timeout=2).ping():
                return
        except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError, redis.exceptions.ResponseError):
            pass
        time.sleep(0.5)
    raise RuntimeError(f"{SERVER} did not start")


def stop_server():
    global _server
    if _server is not None:
        try:
            os.killpg(_server.pid, 15)
        except ProcessLookupError:
            pass
        try:
            _server.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(_server.pid, 9)
    _server = None
    time.sleep(0.5)


_orig_run_arm = R.run_arm


def _run_arm(arm, *a, **k):
    start_server()                                           # a fresh server before every arm, both arms alike
    return _orig_run_arm(arm, *a, **k)


R.run_arm = _run_arm


# ------------------------------------------------------------------------------------------------------------- receipt
def write_wiring(out: Path, w):
    out.mkdir(parents=True, exist_ok=True)
    (out / "WIRING.json").write_text(json.dumps({"server_rig": SERVER, **w}, indent=1))
    L = [f"# How Omni-Compass wired itself onto {SERVER}", "",
         f"The server says: {', '.join(f'{k} {v}' for k, v in w['server_says'].items()) or 'nothing about its version'}. "
         f"Settings read: {w['settings_read']}. Size-valued settings that speak of memory: {', '.join(w['candidates']) or 'none'}.", "",
         "| Piece | What Omni proved | Evidence |", "|---|---|---|",
         f"| The memory ceiling | `{w['knob']}` (native {w['knob_native']}) | its move showed in the server's own `{w['limit_report']}` |",
         f"| Memory used | `{w['used_report']}` | grew by about the probe's size |",
         f"| Evictions | `{w['evict_report'] or 'no counter; keys seen gone'}` | rose when the probe passed the ceiling |",
         f"| Behaviour when full | {w['behaviour']} | |",
         f"| The wire | {'proven' if w['wire_proven'] else 'NOT proven'} | one notch up, read back, handed back, read back equal |", "",
         "Every step:", "", "```", json.dumps(w["steps"], indent=1), "```"]
    (out / "WIRING.md").write_text("\n".join(_legal_stamp(L)) + "\n")


def report_md(recs, out: Path):
    L = [f"# {SERVER}: the cache test, native against Omni-Compass on top (self-wired)", "",
         f"The operator's ceiling {R.NATIVE_MB} MB (the Redis test's 64 MB x16, the same for every server), the cover "
         f"[{R.COVER_MB[0]}, {R.COVER_MB[1]}] MB, {R.RATE:.0f} requests a second, the {R.LINE_MS:.0f} ms line, a miss costs the "
         f"declared {R.MISS_PENALTY_MS:.0f} ms store trip. The ceiling Omni governs is the one it proved: `{WIRING['knob']}`. "
         "The cache test's own code and brain (tools/run_redis.py). Every row reported, losses included.", ""]
    for rec in recs:
        L += [f"## {rec['workload']}: {rec['value_bytes']} B values, {rec['base_keys']:,} keys x notch, steps {rec['steps']} x {rec['step_s']} s"
              + (" (the tuning workload)" if rec.get("tuning") else ""), "",
              f"{len(rec['reps'])} paired repetitions; engine {rec['engine']['version']} at `{rec['engine']['commit']}`.", "",
              "| Gauge | native | omni | change | 95% interval of the difference | reading |", "|---|---:|---:|---:|---:|---|"]
        for key, label, direction in R.GAUGES:
            p = rec.get("paired", {}).get(key)
            if not p:
                continue
            ch = "" if p["native"] == 0 else f"{100 * p['diff'] / abs(p['native']):+.1f}%"
            L.append(f"| {label.replace('redis-server', SERVER)} | {R.fmt(p['native'])} | {R.fmt(p['omni'])} | {ch} | "
                     f"{R.fmt(p['ci95'][0])} to {R.fmt(p['ci95'][1])} | {p['reading']} |")
        hb = all(r["omni"]["handed_back"] for r in rec["reps"])
        L += ["", f"Every omni arm handed back to native's ceiling: {'yes' if hb else 'NO'}.", ""]
    (out / "CACHE.md").write_text("\n".join(_legal_stamp(L)) + "\n")
    return out / "CACHE.md"


def main(argv=None):
    global SERVER, BINARY, WIRING
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--server", required=True, choices=sorted(RIG))
    ap.add_argument("--binary", required=True)
    ap.add_argument("--discover-only", action="store_true")
    ap.add_argument("--workloads", default="tuning")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--step-s", type=float, default=30.0)
    ap.add_argument("--out", default="cache-out")
    a = ap.parse_args(argv)
    SERVER, BINARY = a.server, a.binary
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    try:
        start_server()
        WIRING = discover(redis.Redis(host=R.HOST, port=PORT, socket_timeout=10))
        write_wiring(out, WIRING)
        print("WIRING " + json.dumps({k: WIRING[k] for k in ("server_says", "knob", "knob_native", "limit_report", "used_report",
                                                             "evict_report", "behaviour", "wire_proven")}), flush=True)
        if a.discover_only:
            return 0 if WIRING["wire_proven"] else 2
        if not WIRING["wire_proven"]:
            print("the wire is not proven: Omni leaves this server native; no omni arm is run", flush=True)
            return 2
        recs = []
        for name in (list(R.WORKLOADS) if a.workloads == "all" else a.workloads.split(",")):
            rec = R.run_workload(name, out, a.reps, a.step_s, R.LINE_MS, R.DEFAULT_OBJECTIVE)
            rec.update({"server": SERVER, "wiring": {k: WIRING[k] for k in ("knob", "limit_report", "used_report", "evict_report", "behaviour")},
                        "memory_scale": SCALE, "fresh_server_each_arm": True})
            (out / f"redis-{name}" / f"{name}.json").write_text(json.dumps(rec, indent=1))
            recs.append(rec)
        print(report_md(recs, out))
        return 0
    finally:
        stop_server()


if __name__ == "__main__":
    sys.exit(main())
