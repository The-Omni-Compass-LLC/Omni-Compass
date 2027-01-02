#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring step 0: the lever audit. Before Omni-Compass touches anything, it recognises every lever the running
system has, reads what the body is showing, and says for each lever whether any of its scope is left unused.

The founder's order of 1 January 2027: some muscles will never give a gain; the self-wiring mechanism must find out, by
itself, which levers are not using their full scope, and leave the rest native. This is that step, for any server that
speaks the Redis protocol (Valkey, Redis, Dragonfly, Garnet). It runs no benchmark and moves no lever: it reads.

  1. Recognise every lever: every setting the server lists live (CONFIG GET *) and every one its own manual names
     (--help), so start-up-only settings are counted too.
  2. Say what each trades, by a written rule on its name (RULES below): durability, security, replication, process and
     addresses, protection limits, measuring, memory ceiling, threads, batching, background pacing, data layout.
  3. Test which can change while running: the setting's own value is written back to it (no change); the server says
     yes or no. Settings that trade safety are never written, not even with their own value.
  4. Read the body over a window: every thread of the server and how busy it is, the cores the server may use and
     those left idle on the machine, memory used against the ceiling and the machine, evictions and misses, expiring
     keys, fragmentation, and the workload's own command mix (INFO commandstats).
  5. Judge each lever's scope: NO GAIN, with the reason the body shows; GAIN POSSIBLE, with how much is
     unused, an upper bound and the cost; or NOT WIRED where no gauge shows a gain (small levers at most).
  6. Wire only a lever with a gain possible (--wire): one notch, the server's own gauges must show it, handed back.
     No gain possible: nothing is wired, every lever stays native and Omni does nothing.
  7. Screen every lever it may touch (--screen, nineteenth stamp): one notch each way, native, notch, native, repeated;
     the work (operations a second) and the cost (server processor time per operation) read each time; a lever is kept
     only where its change clears the noise (the 95% interval of its repeats excludes zero). Safety settings are never
     touched, a memory ceiling is only raised and never one that means "no limit", and a lever found at a value Omni did
     not write is left alone and the screen stops (one writer).
  8. Test the pairs (--pairs K): among the K levers that moved most, every pair set both, one, the other and neither,
     in a balanced order that cancels drift; the interaction (both, less each alone, plus neither, on the log scale)
     says whether two levers help each other, get in each other's way or act apart. Limit, stated: a pair that does
     nothing unless both move is not seen by the one-at-a-time screen (the screen keeps only levers that move alone).

  python3 tools/lever_audit_v28.py --port 6379 [--binary PATH] [--window 10] --out DIR
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import redis  # noqa: E402
except ImportError:          # the screen's logic is tested without a server library; a live run needs it (pip install redis)
    redis = None
from omnicompass.student_t import t95  # noqa: E402

# What changing a lever trades, by its name. The first rule that matches wins. Written once, for every server.
RULES = [
    ("durability", r"^(aof|append|auto-aof|rdb|save$|dbfilename|dir$|stop-writes|no-appendfsync|forkless|snapshot|bgsave|"
                   r"df_snapshot|checkpoint|recover|commitfreq|enable-aof|aof-)"),
    ("security", r"(^acl|requirepass|password|auth|protected-mode|enable-debug|enable-module|enable-protected|^tls|"
                 r"lua-enable|hide-user|hash-seed|cert|^key-file|admin_)"),
    ("replication", r"^(repl|replica|slave|master|primary|min-replicas|min-slaves|cluster|slot-migration|"
                    r"dual-channel|availability-zone|import-mode|propagation)"),
    ("process", r"^(daemonize|supervised|pidfile|logfile|loglevel|log-|log_|syslog|always-show|set-proc|proc-title|"
                r"port$|bind|announce|unixsocket|rdma|mptcp|socket-mark|shutdown|crash-|oom-score|use-exit|watchdog|"
                r"debug|key-load-delay|loading-process|req-res|ignore-warnings|locale|databases|dbnum|"
                r"client-default-resp|extended-redis|notify-keyspace|version|alsologtostderr|logtostderr|"
                r"stderrthreshold|vmodule|minloglevel|flagfile|tryfromenv|fromenv|undefok|help|config|sentinel|test-memory|"
                r"check-system)"),
    ("protection", r"^(maxclients|maxmemory-clients|maxmemory-scripts|client-output|client-query|proto-max|timeout$|"
                   r"tcp-keepalive|busy-reply|tracking-table|max-new-|priority-|max_client_iobuf|max_bulk|"
                   r"max_multi_bulk|conn_.*timeout|lua_.*limit|lua-time)"),
    ("measuring", r"(^latency-|commandlog|hotkeys|slowlog|^slow|stats|metrics|monitor)"),
    ("memory", r"(maxmemory|^lfu-|lazyfree|defrag|jemalloc|disable-thp|memory|^mem|cache_mode|evict|index$|"
               r"^heap|^page|segment|log-memory)"),
    ("threads", r"(thread|worker|proactor|shard|^num_)"),
    ("batching", r"(batch|pipeline|prefetch|squash|^min-io-threads|avoid-copy)"),
    ("pacing", r"(^hz$|dynamic-hz|interval|_sleep|sleep_|budget|cycle|effort|busy_poll|busy_read|activerehashing|"
               r"active-expire|warrant|tcp-backlog|cpulist|affinity|backlog)"),
    ("layout", r"(listpack|ziplist|intset|node-max|compress|hll-|table_growth)"),
]
NEVER = {"durability": "changing it gives up data kept on disk", "security": "changing it gives up security",
         "replication": "changing it touches copies and cluster safety", "process": "process, files, logs or addresses"}

# Which commands use which data type (the Redis protocol's own families).
FAMILY = {
    "list": r"^(l|r)(push|pop|pushx|range|index|set|insert|rem|trim|len|move|mpop|pos)|^(b|bl|br)(pop|move|mpop)|^rpoplpush",
    "hash": r"^h(set|get|del|incr|keys|vals|len|scan|exists|mset|mget|setnx|strlen|randfield|getall|expire|ttl|persist)",
    "set": r"^s(add|pop|rem|members|ismember|mismember|card|inter|union|diff|move|scan|randmember|intercard)",
    "zset": r"^z(add|pop|range|rem|card|score|rank|incr|count|scan|union|inter|diff|mscore|randmember|mpop)|^bz",
    "stream": r"^x(add|range|revrange|read|len|del|trim|group|ack|claim|autoclaim|pending|info|setid)",
    "hll": r"^pf(add|count|merge)",
}


def sh(args, timeout=30):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


def kind_of(name):
    n = name.lower()
    for k, rx in RULES:
        if re.search(rx, n):
            return k
    return "other"


def config_all(r):
    a = r.execute_command("CONFIG", "GET", "*")
    if isinstance(a, dict):
        a = [x for kv in a.items() for x in kv]
    a = [x.decode() if isinstance(x, bytes) else str(x) for x in a]
    return dict(zip(a[::2], a[1::2]))


def manual_names(binary):
    names = set()
    if not binary:
        return names
    for flag in ("--help", "--helpfull"):
        out = sh([str(binary), flag])
        if out is None:
            continue
        names |= set(re.findall(r"(?<![\w-])--([A-Za-z][\w.-]*)", out.stdout + out.stderr))
    return names


def norm(name):
    """One spelling for a setting's other names (dash or underscore; the old words for the same thing)."""
    n = name.lower().replace("_", "-")
    for old, new in (("ziplist", "listpack"), ("slave", "replica"), ("master", "primary")):
        n = n.replace(old, new)
    return n


def dedupe(cfg):
    """Keep one name per setting: a server lists some settings twice, under an old and a new name."""
    out, seen = {}, {}
    for name in sorted(cfg, key=lambda n: ("_" in n, any(w in n for w in ("ziplist", "slave", "master")), n)):
        key = (norm(name), cfg[name])
        if key in seen:
            continue
        seen[key] = name
        out[name] = cfg[name]
    return out


def live_test(r, name, value, exclusive=False):
    """Write the setting's own value back to it: the server answers whether it takes it while running. Even that write
    could land over another writer's change (the protocol has no test in the same write), so it is made only with sole
    control granted (--exclusive); otherwise the lever's liveness is left unknown and nothing is written."""
    if not exclusive:
        return None, "not tested: writing even its own value back needs sole control (--exclusive)"
    try:
        r.execute_command("CONFIG", "SET", name, value)
        return True, "takes a change while running"
    except redis.ResponseError as e:
        return False, str(e)[:120]
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {str(e)[:100]}"


def threads_of(pid):
    """CPU ticks and name of every thread of the process."""
    out = {}
    for t in Path(f"/proc/{pid}/task").iterdir():
        try:
            stat = (t / "stat").read_text()
            f = stat[stat.rindex(")") + 2:].split()
            out[t.name] = ((t / "comm").read_text().strip(), int(f[11]) + int(f[12]))
        except (OSError, ValueError):
            continue
    return out


def cpu_ticks():
    """Total and idle ticks of every core of the machine."""
    out = {}
    for line in Path("/proc/stat").read_text().splitlines():
        m = re.match(r"cpu(\d+)\s+(.*)", line)
        if m:
            f = [int(x) for x in m.group(2).split()]
            out[int(m.group(1))] = (sum(f), f[3] + f[4])
    return out


def info(r, section):
    try:
        return r.info(section)
    except Exception:  # noqa: BLE001
        return {}


def read_body(r, pid, window):
    hz = os.sysconf("SC_CLK_TCK")
    t0, s0, m0 = time.time(), info(r, "stats"), cpu_ticks()
    c0, th0 = info(r, "commandstats"), threads_of(pid)
    time.sleep(window)
    t1, s1, m1 = time.time(), info(r, "stats"), cpu_ticks()
    c1, th1 = info(r, "commandstats"), threads_of(pid)
    dt = t1 - t0
    thr = []
    for tid, (name, ticks) in th1.items():
        if tid in th0:
            thr.append({"thread": name, "busy": (ticks - th0[tid][1]) / hz / dt})
    thr.sort(key=lambda x: -x["busy"])
    ncpu = os.cpu_count() or 1
    idle_of = {c: ((m1[c][1] - m0[c][1]) / (m1[c][0] - m0[c][0]) if m1[c][0] > m0[c][0] else 1.0)
               for c in m1 if c in m0}
    try:
        mine = sorted(os.sched_getaffinity(pid))
    except OSError:
        mine = sorted(idle_of)
    allowed = len(mine)
    # idle cores the server may use: only its own cores count (the other programs' cores are theirs)
    spare = sum(idle_of.get(c, 0.0) for c in mine)
    machine_busy_cores = sum(1 - v for v in idle_of.values())
    calls = {}
    for k, v in c1.items():
        n = k.replace("cmdstat_", "").lower()
        before = c0.get(k, {}).get("calls", 0) if isinstance(c0.get(k), dict) else 0
        d = (v.get("calls", 0) if isinstance(v, dict) else 0) - before
        if d > 0:
            calls[n] = d
    total_calls = sum(calls.values()) or 1
    mem, ks = info(r, "memory"), info(r, "keyspace")
    expires = sum(int(v.get("expires", 0)) for v in ks.values() if isinstance(v, dict))
    keys = sum(int(v.get("keys", 0)) for v in ks.values() if isinstance(v, dict))
    delta = lambda k: float(s1.get(k, 0) or 0) - float(s0.get(k, 0) or 0)  # noqa: E731
    memavail = 0
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            memavail = int(line.split()[1]) * 1024
    return {
        "window_s": round(dt, 2), "ops_per_s": round(delta("total_commands_processed") / dt, 1),
        "threads": thr, "server_cores_busy": round(sum(x["busy"] for x in thr), 3),
        "busiest_thread": thr[0] if thr else None, "cores_allowed": allowed, "cores_machine": ncpu,
        "machine_cores_busy": round(machine_busy_cores, 3),
        "spare_cores": round(spare, 2), "server_cores": mine,
        "command_mix": {k: round(v / total_calls, 4) for k, v in sorted(calls.items(), key=lambda kv: -kv[1])},
        "used_memory": float(mem.get("used_memory", 0) or 0), "maxmemory": float(mem.get("maxmemory", 0) or 0),
        "machine_memory_available": memavail,
        "fragmentation": float(mem.get("allocator_frag_ratio", mem.get("mem_fragmentation_ratio", 1)) or 1),
        "evicted": delta("evicted_keys"), "misses": delta("keyspace_misses"), "hits": delta("keyspace_hits"),
        "rejected_connections": delta("rejected_connections"),
        "buffer_disconnects": delta("client_output_buffer_limit_disconnections") if "client_output_buffer_limit_disconnections" in s1 else None,
        "keys": keys, "expires": expires,
        "server_thread_gauges": {k: v for k, v in s1.items() if "thread" in k.lower()},
    }


def family_share(mix, fam):
    rx = re.compile(FAMILY[fam])
    return sum(v for k, v in mix.items() if rx.search(k))


def num(v):
    try:
        return float(str(v).strip())
    except ValueError:
        return None


def judge(name, kind, value, live, body, cfg):
    """NO GAIN / GAIN POSSIBLE / NOT WIRED for one lever, with the reason the body shows."""
    n = name.lower()
    mix = body["command_mix"]
    if kind in NEVER:
        return "NO GAIN", NEVER[kind] + ": never touched"
    if kind == "protection":
        if n == "maxclients" and body["rejected_connections"] > 0:
            return "GAIN POSSIBLE", f"{body['rejected_connections']:.0f} connections refused in the window; raising the limit is the owner's call"
        if n.startswith("client-output") and body["buffer_disconnects"]:
            return "GAIN POSSIBLE", f"{body['buffer_disconnects']:.0f} clients cut off at the buffer limit; the owner's call"
        return "NO GAIN", "the limit is not reached"
    if not live:
        note = "start-up only: a change needs a restart (a hand-over wire)"
    else:
        note = "changes while running"
    if kind == "memory":
        if re.search(r"(^maxmemory$|^memory$)", n):
            cap = body["maxmemory"]
            if cap <= 0:
                return "NO GAIN", f"no memory ceiling is set; {body['used_memory'] / 2**20:.0f} MB used, nothing is evicted"
            used = body["used_memory"] / cap
            if body["evicted"] <= 0 and used < 0.9:
                return "NO GAIN", f"ceiling not reached: {100 * used:.0f}% used, 0 evictions in the window"
            return "GAIN POSSIBLE", (f"ceiling binding: {100 * used:.0f}% used, {body['evicted']:.0f} evictions, "
                                    f"{body['machine_memory_available'] / 2**30:.1f} GB still available on the machine; "
                                    f"gain at most the misses ({body['misses']:.0f} in the window)")
        if n.startswith("maxmemory-") or n.startswith("lfu-") or "evict" in n:
            return ("NO GAIN", "nothing is evicted, so eviction settings do no work") if body["evicted"] <= 0 else \
                   ("NOT WIRED", f"{body['evicted']:.0f} evictions in the window; how they are chosen may matter")
        if "lazyfree" in n:
            if str(value).lower() in ("yes", "1", "true"):
                return "NO GAIN", "already on the fast side (freeing in the background)"
            return "NOT WIRED", "freeing on the main thread; background freeing may help if large deletes happen"
        if "defrag" in n:
            return ("NO GAIN", f"memory is not fragmented (ratio {body['fragmentation']:.2f})") if body["fragmentation"] < 1.1 else \
                   ("NOT WIRED", f"fragmentation {body['fragmentation']:.2f}: defragmenting trades CPU for memory")
        return "NOT WIRED", "a memory setting no gauge here shows the effect of; " + note
    if kind == "threads":
        v = num(value)
        busiest = body["busiest_thread"] or {"thread": "?", "busy": 0.0}
        allowed, spare = body["cores_allowed"], body["spare_cores"]
        if v is None:
            return "NOT WIRED", f"thread setting with a non-number value ({value}); " + note
        if v == 0 or v >= allowed:
            return "NO GAIN", f"already uses all {allowed} cores it may use"
        if busiest["busy"] < 0.7:
            return "NO GAIN", (f"no thread is a bottleneck now (busiest '{busiest['thread']}' at {100 * busiest['busy']:.0f}%); "
                               f"re-checked at every audit, it opens when load rises")
        if spare < 0.5:
            return "NO GAIN", f"busiest thread at {100 * busiest['busy']:.0f}% but none of its {allowed} cores is idle ({spare:.1f} spare)"
        top = min(allowed, v + spare)
        return "GAIN POSSIBLE", (f"{v:.0f} of {allowed} cores in use; busiest thread '{busiest['thread']}' at "
                                f"{100 * busiest['busy']:.0f}%; {spare:.1f} cores idle. Upper bound x{top / v:.2f} work if the "
                                f"work spreads fully (it spreads only partly; the trial measures how much); each awake "
                                f"thread costs a core. {note}")
    if kind == "batching":
        if "prefetch" in n or "io-threads" in n or "avoid-copy" in n:
            it = num(cfg.get("io-threads", "1")) or 1
            if it <= 1:
                return "NO GAIN", "works only with I/O threads on, and they are off"
        return "NOT WIRED", "batching: no gauge shows its effect; small; " + note
    if kind == "pacing":
        if "expire" in n:
            return ("NO GAIN", "no key expires") if body["expires"] == 0 else \
                   ("NOT WIRED", f"{body['expires']} keys expire: expiry effort trades CPU for memory")
        if "cpulist" in n or "affinity" in n or "backlog" in n:
            return "NOT WIRED", "core placement or connection queue: small; " + note
        return "NOT WIRED", "background pacing: no gauge shows a gain (small at most); " + note
    if kind == "layout":
        for fam in FAMILY:
            if re.search({"list": r"^list", "hash": r"^hash", "set": r"^set-", "zset": r"^zset", "stream": r"^stream",
                          "hll": r"^hll"}[fam], n):
                share = family_share(mix, fam)
                if share == 0:
                    return "NO GAIN", f"the workload sends no {fam} commands"
                return "NOT WIRED", f"{100 * share:.0f}% of commands use {fam}s: block size trades memory for speed; " + note
        return "NOT WIRED", "data layout: " + note
    if kind == "measuring":
        if str(value).lower() in ("no", "0", "", "false") or n.startswith(("commandlog", "slowlog", "hotkeys")):
            return "NO GAIN", "off, or only records slow or large commands"
        return "NOT WIRED", "measures every command: a small cost each; turning it off gives up the record"
    return "NOT WIRED", "no rule says what it trades; " + note


def hidden_settings(r, binary, listed):
    """Settings the program keeps but does not list: every setting name is stored as text inside the program file,
    so each word there that looks like a setting name is asked for by name; those the server answers are settings."""
    if not binary:
        return {}
    try:
        data = Path(binary).read_bytes()
    except OSError:
        return {}
    words = set(m.decode() for m in re.findall(rb"(?<![a-z0-9_-])([a-z][a-z0-9]*(?:[-_][a-z0-9]+){1,6})(?![a-z0-9_-])", data))
    known = {norm(n) for n in listed}
    found = {}
    for w in sorted(words):
        if norm(w) in known or len(w) > 48:
            continue
        try:
            a = r.execute_command("CONFIG", "GET", w)
        except Exception:  # noqa: BLE001
            continue
        if isinstance(a, dict):
            a = [x for kv in a.items() for x in kv]
        a = [x.decode() if isinstance(x, bytes) else str(x) for x in (a or [])]
        d = dict(zip(a[::2], a[1::2]))
        if w in d:
            found[w] = d[w]
    return found


def read_file(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def read_building(pid):
    """The building and the room: the start command, the names of the environment settings (never their values), the
    engine parts loaded, the container's limits, and the operating system's machine-wide settings."""
    out = {}
    cmd = read_file(f"/proc/{pid}/cmdline")
    out["start_command"] = cmd.replace("\x00", " ").strip() if cmd else None
    try:
        env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\x00")
        out["environment_names"] = sorted({e.split(b"=", 1)[0].decode(errors="replace") for e in env if b"=" in e})
    except OSError:
        out["environment_names"] = None
    libs = set()
    try:
        for line in Path(f"/proc/{pid}/maps").read_text().splitlines():
            f = line.split()
            if len(f) >= 6 and (".so" in f[5]):
                libs.add(Path(f[5]).name)
    except OSError:
        pass
    out["engine_parts"] = sorted(libs)
    room = {}
    for line in (read_file(f"/proc/{pid}/cgroup") or "").splitlines():
        parts = line.split(":", 2)
        if len(parts) != 3:
            continue
        ctrl, path = parts[1], parts[2]
        if ctrl == "":  # one tree (cgroup v2)
            base = f"/sys/fs/cgroup{path}"
            for f in ("cpu.max", "cpu.weight", "memory.max", "memory.high", "cpuset.cpus.effective", "pids.max", "io.max"):
                v = read_file(f"{base}/{f}")
                if v is not None:
                    room[f] = v
        else:
            for c in ctrl.split(","):
                base = f"/sys/fs/cgroup/{c}{path}"
                for f in {"cpu": ("cpu.cfs_quota_us", "cpu.cfs_period_us", "cpu.shares"),
                          "memory": ("memory.limit_in_bytes",), "cpuset": ("cpuset.cpus",),
                          "pids": ("pids.max",)}.get(c, ()):
                    v = read_file(f"{base}/{f}")
                    if v is not None:
                        room[f] = v
    out["room"] = room
    os_set = {}
    for k, path in {"network queue (somaxconn)": "/proc/sys/net/core/somaxconn",
                    "new-connection queue": "/proc/sys/net/ipv4/tcp_max_syn_backlog",
                    "memory overcommit": "/proc/sys/vm/overcommit_memory", "swappiness": "/proc/sys/vm/swappiness",
                    "large memory pages": "/sys/kernel/mm/transparent_hugepage/enabled",
                    "processor speed rule": "/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"}.items():
        os_set[k] = read_file(path)
    out["operating_system"] = os_set
    rapl = read_file("/sys/class/powercap/intel-rapl:0/energy_uj")
    out["electricity_meter"] = "readable" if rapl else "not readable on this machine"
    return out


def read_lines(r, port):
    """Where work waits: the clients' buffers the server reports, and the bytes queued on its network connections."""
    cl = info(r, "clients")
    out = {k: cl.get(k) for k in ("connected_clients", "blocked_clients", "client_recent_max_input_buffer",
                                  "client_recent_max_output_buffer", "pubsub_clients", "watching_clients")
           if k in cl}
    # the system's own connection table: every open connection on the server's port and the bytes queued on it
    recv = send = conns = 0
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        for line in (read_file(table) or "").splitlines()[1:]:
            f = line.split()
            if len(f) < 5 or f[3] != "01":  # 01 = an established connection
                continue
            if int(f[1].rsplit(":", 1)[1], 16) != port:
                continue
            tx, rx = (int(x, 16) for x in f[4].split(":"))
            send += tx; recv += rx; conns += 1
    out.update({"connections": conns, "bytes_waiting_in": recv, "bytes_waiting_out": send})
    return out


def read_product(r):
    """The product's timing as the server measures it (per command: the time from start to answer)."""
    ls = info(r, "latencystats")
    out = {}
    for k, v in ls.items():
        if isinstance(v, dict):
            out[k.replace("latency_percentiles_usec_", "")] = v
    return out


def gaps(body, lines, building, levers, cfg):
    """The five places a gain can be: checked on the whole body, not only on the switches."""
    b = body
    busiest = b["busiest_thread"] or {"thread": "?", "busy": 0}
    out = []
    full = busiest["busy"] >= 0.9
    out.append({"gap": "idle worker beside a full one",
                "seen": full and b["spare_cores"] >= 0.5,
                "evidence": f"busiest thread '{busiest['thread']}' at {100 * busiest['busy']:.0f}%, "
                            f"{b['spare_cores']:.2f} of its {b['cores_allowed']} cores idle"})
    waiting = (lines.get("bytes_waiting_in", 0) or 0) + (lines.get("bytes_waiting_out", 0) or 0)
    out.append({"gap": "work waiting in line while the worker is full",
                "seen": waiting > 0 and full,
                "evidence": f"{waiting} bytes waiting on {lines.get('connections')} connections; "
                            f"largest client buffers in {lines.get('client_recent_max_input_buffer')} / out "
                            f"{lines.get('client_recent_max_output_buffer')}"})
    cap = b["maxmemory"]
    room = building.get("room", {})
    out.append({"gap": "stock at its limit while room sits unused",
                "seen": cap > 0 and (b["evicted"] > 0 or b["used_memory"] >= 0.9 * cap),
                "evidence": (f"no memory ceiling; {b['used_memory'] / 2**20:.0f} MB used; "
                             f"container memory limit {room.get('memory.max', room.get('memory.limit_in_bytes', 'none read'))}")
                            if cap <= 0 else f"{100 * b['used_memory'] / cap:.0f}% of the ceiling, {b['evicted']:.0f} evicted"})
    idle_threads = [t["thread"] for t in b["threads"] if t["busy"] < 0.01]
    busy_no_product = [t for t in b["threads"] if t["busy"] > 0.2 and t is not b["threads"][0]]
    out.append({"gap": "work that produces nothing",
                "seen": bool(busy_no_product) and b["ops_per_s"] < 1,
                "evidence": f"{len(idle_threads)} of {len(b['threads'])} threads idle (they cost nothing); "
                            f"threads busy with no product: {[t['thread'] for t in busy_no_product] if b['ops_per_s'] < 1 else 'none'}"})
    capped = [x["lever"] for x in levers if x["verdict"] == "GAIN POSSIBLE" and x["kind"] == "threads"]
    out.append({"gap": "a foreman held back by a switch",
                "seen": bool(capped),
                "evidence": f"the server's own thread manager is capped by {capped}" if capped else "no foreman is capped"})
    return out


def wire(r, pid, lever, value, window):
    """Prove the wire on a lever with a gain possible: one notch, read back, the server's own gauges must show it, then
    handed back and read back equal. The lever is left exactly as it was."""
    v = num(value)
    if v is None:
        return {"proven": False, "why": "not a number"}
    step = str(int(v + 1)) if float(v).is_integer() else str(v * 1.25)
    before = read_body(r, pid, window)
    r.execute_command("CONFIG", "SET", lever, step)
    back1 = config_all(r).get(lever)
    time.sleep(1.0)
    after = read_body(r, pid, window)
    names0 = {t["thread"] for t in before["threads"] if t["busy"] > 0.05}
    names1 = {t["thread"] for t in after["threads"] if t["busy"] > 0.05}
    g0, g1 = before["server_thread_gauges"], after["server_thread_gauges"]
    moved = {k: (g1.get(k, 0) or 0) - (g0.get(k, 0) or 0) for k in g1
             if isinstance(g1.get(k), (int, float)) and (g1.get(k, 0) or 0) > (g0.get(k, 0) or 0)}
    # gauges that count since start keep rising by themselves; only growth the notch switched on counts
    moved = {k: d for k, d in moved.items() if not (g0.get(k, 0) or 0)}
    r.execute_command("CONFIG", "SET", lever, value)
    back2 = config_all(r).get(lever)
    shows = bool(names1 - names0) or bool(moved)
    return {"notch": step, "read_back": back1, "new_busy_threads": sorted(names1 - names0), "gauges_switched_on": moved,
            "cores_busy_before": before["server_cores_busy"], "cores_busy_after": after["server_cores_busy"],
            "handed_back": back2 == value, "proven": back1 == step and shows and back2 == value,
            "why": "the server's own gauges show the notch and the lever is back as it was" if shows and back2 == value
                   else "the notch did not show in the server's own gauges" if not shows else "hand-back failed"}


# ---------------------------------------------------------------------------------------------------------------------
# step 7 and 8 (nineteenth stamp): the engine's commissioning mechanism (omni_v28/commission.py), this file its plug for
# a server speaking the Redis protocol
from omni_v28.commission import SCREEN_KINDS, Foreign, Stopped, notches, screen  # noqa: E402,F401


def gauges(body):
    """The two readings every trial compares: the work done and its processor cost, both positive, else None."""
    ops, cores = body.get("ops_per_s") or 0.0, body.get("server_cores_busy") or 0.0
    if not (ops > 0.0 and cores > 0.0):
        return None
    return {"work": ops, "cost": cores / ops}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=6379)
    ap.add_argument("--binary", default=None, help="the server's binary, to read start-up settings from its manual")
    ap.add_argument("--window", type=float, default=10.0)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wire", action="store_true", help="prove the wire on every lever with a gain possible")
    ap.add_argument("--screen", action="store_true", help="screen every lever it may touch: one notch each way, A/B/A")
    ap.add_argument("--reps", type=int, default=3, help="repeats of each screen and pair trial")
    ap.add_argument("--pairs", type=int, default=0, help="test every pair among the K levers that moved most")
    ap.add_argument("--only", default=None, help="screen only the levers whose name matches this pattern")
    ap.add_argument("--exclusive", action="store_true", help="the operator grants the screen sole control of the server's "
                    "settings (the protocol cannot test a value in the same write; without it the screen abstains)")
    a = ap.parse_args(argv)
    if redis is None:
        ap.error("the Python redis library is needed to read a live server: pip install redis")
    if (a.wire or a.screen) and not a.exclusive:
        ap.error("--wire and --screen write live settings over a protocol that cannot test a value in the same write: "
                 "the operator must grant sole control (--exclusive)")
    r = redis.Redis(host=a.host, port=a.port, socket_timeout=30)
    srv = info(r, "server")
    pid = int(srv.get("process_id"))
    cfg = dedupe(config_all(r))
    manual = {m for m in manual_names(a.binary) if norm(m) not in {norm(c) for c in cfg}}
    hidden = hidden_settings(r, a.binary, cfg)
    building = read_building(pid)
    body = read_body(r, pid, a.window)
    lines1 = read_lines(r, a.port)
    product = read_product(r)
    levers = []
    for name, value in sorted(cfg.items()):
        k = kind_of(name)
        if k in NEVER:
            live, why = None, "not written"
        else:
            live, why = live_test(r, name, value, a.exclusive)
        verdict, reason = judge(name, k, value, bool(live), body, cfg)
        levers.append({"lever": name, "kind": k, "value": value, "live": live, "live_answer": why,
                       "verdict": verdict, "reason": reason})
    for name, value in sorted(hidden.items()):
        k = kind_of(name)
        if k in NEVER:
            live, why = None, "not written"
        else:
            live, why = live_test(r, name, value, a.exclusive)
        verdict, reason = judge(name, k, value, bool(live), body, cfg)
        levers.append({"lever": name, "kind": k, "value": value, "live": live, "live_answer": why,
                       "verdict": verdict, "reason": reason + " (hidden: not in the server's own list)"})
    for name in sorted(manual):
        k = kind_of(name)
        verdict, reason = ("NO GAIN", NEVER[k] + ": never touched") if k in NEVER else \
                          ("NOT WIRED", "start-up only (named in the manual, not listed live)")
        levers.append({"lever": name, "kind": k, "value": None, "live": False, "live_answer": "manual only",
                       "verdict": verdict, "reason": reason})
    wired = []
    if a.wire:
        for x in levers:
            if x["verdict"] == "GAIN POSSIBLE" and x["live"]:
                x["wire"] = wire(r, pid, x["lever"], x["value"], min(a.window, 5.0))
                if x["wire"]["proven"]:
                    wired.append(x["lever"])
    screened = None
    if a.screen:
        win = min(a.window, 5.0)

        def write_(lever, value, expect=None):
            if expect is not None and str(config_all(r).get(lever)) != str(expect):   # a check: the protocol has no test
                return False
            try:
                r.execute_command("CONFIG", "SET", lever, value)
                return True
            except redis.exceptions.ResponseError:
                return False

        screened = screen(levers, lambda lv: config_all(r).get(lv), write_, lambda: gauges(read_body(r, pid, win)),
                          max(2, a.reps), max(0, a.pairs), a.only, atomic=False, exclusive=a.exclusive)
    a.out.mkdir(parents=True, exist_ok=True)
    summary = {
        "server": {k: str(v) for k, v in srv.items() if k in ("redis_version", "valkey_version", "server_name",
                                                              "dragonfly_version", "os", "process_id")},
        "levers": len(levers), "never_touched": sum(1 for x in levers if x["live"] is None),
        "tested_live": sum(1 for x in levers if x["live"] is True), "tested_startup": sum(1 for x in levers if x["live"] is False),
        "verdicts": {v: sum(1 for x in levers if x["verdict"] == v) for v in ("NO GAIN", "GAIN POSSIBLE", "NOT WIRED")},
        "hidden_settings_found": sorted(hidden), "building": building, "lines": lines1, "product": product,
        "gaps": gaps(body, lines1, building, levers, {**cfg, **hidden}),
        "body": body, "wired": wired, "screen": screened,
        "decision": (f"WIRE {', '.join(wired)}: a gain is possible and the wire is proven" if wired else
                     "NOTHING TO WIRE: no lever shows unused scope; every lever stays native and Omni does nothing"),
    }
    (a.out / "LEVER_AUDIT.json").write_text(json.dumps({"summary": summary, "levers": levers}, indent=1))
    lines = ["| Lever | What it trades | Value | Changes while running | Verdict | What the body shows |",
             "|---|---|---|---|---|---|"]
    order = {"GAIN POSSIBLE": 0, "NOT WIRED": 1, "NO GAIN": 2}
    for x in sorted(levers, key=lambda x: (order[x["verdict"]], x["kind"], x["lever"])):
        lv = {True: "yes", False: "no", None: "not written"}[x["live"]]
        lines.append(f"| `{x['lever']}` | {x['kind']} | {x['value']} | {lv} | {x['verdict']} | {x['reason']} |")
    (a.out / "LEVER_AUDIT.md").write_text("\n".join(lines) + "\n")
    print("AUDIT " + json.dumps({k: summary[k] for k in ("server", "levers", "never_touched", "tested_live",
                                                          "tested_startup", "verdicts")}))
    b = body
    print(f"BODY ops/s {b['ops_per_s']}, server cores busy {b['server_cores_busy']}, busiest thread "
          f"{b['busiest_thread']}, cores allowed {b['cores_allowed']}, spare {b['spare_cores']}, "
          f"mix {list(b['command_mix'].items())[:6]}")
    for x in levers:
        if x["verdict"] != "NO GAIN":
            print(f"  {x['verdict']:13s} {x['lever']}: {x['reason']}")
            if "wire" in x:
                print(f"    WIRE {json.dumps(x['wire'])}")
    print(f"HIDDEN {len(hidden)} settings read from inside the program file: {sorted(hidden)}")
    bl = building
    print(f"BUILDING start: {bl['start_command']}; room: {bl['room']}; system: {bl['operating_system']}; "
          f"engine parts: {len(bl['engine_parts'])} ({', '.join(bl['engine_parts'][:6])}); electricity: {bl['electricity_meter']}")
    print(f"LINES {lines1}")
    print(f"PRODUCT timing (microseconds) {dict(list(product.items())[:4])}")
    for g in summary["gaps"]:
        print(f"GAP {'YES' if g['seen'] else 'no ':3s} {g['gap']}: {g['evidence']}")
    if screened:
        fmt = lambda iv: "-" if not iv else f"{100 * (math.exp(iv[0]) - 1):+.1f}% [{100 * (math.exp(iv[1]) - 1):+.1f}, {100 * (math.exp(iv[2]) - 1):+.1f}]"  # noqa: E731
        print(f"SHAM work {fmt(screened['sham']['work'])} cost {fmt(screened['sham']['cost'])}")
        for x in screened["screened"]:
            if x["refused"]:
                print(f"SCREEN {x['lever']} -> {x['notch']}: refused by the server")
            else:
                print(f"SCREEN {x['lever']} -> {x['notch']}: work {fmt(x['work'])} cost {fmt(x['cost'])}"
                      f"{' MOVED' if x['moved'] else ''}{' BETTER' if x['better'] else ''}")
        for x in screened["pairs"]:
            if x["refused"]:
                print(f"PAIR {x['pair']}: refused")
            else:
                print(f"PAIR {x['pair']} at {x['notches']}: interaction work {fmt(x['work']['I'])} cost "
                      f"{fmt(x['cost']['I'])}: {x['together']}")
    print("DECISION " + summary["decision"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
