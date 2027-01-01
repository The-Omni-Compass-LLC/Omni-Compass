#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The one self-wiring mechanism on NVIDIA Dynamo (open source, Apache-2.0), then native against Omni-Compass on top.

The same mechanism as the four caches (tools/cache_selfwire_v28.py): Omni is told nothing about Dynamo. It reads
Dynamo's own manual (the worker's --help) and Dynamo's own reports (the Prometheus pages of its frontend and workers) and
proves, step by step, which setting is the ceiling of Dynamo's cache and which reports show it:

  1. the ceiling    settings whose name mentions memory are tried first (the caches' rule), then every other setting
                    with a value in the manual's own order: each is set to a value a notch below a size one of Dynamo's
                    gauges shows, the workers restarted (Dynamo takes these settings at start), and the setting that
                    makes a gauge show exactly the value written is the ceiling, that gauge its live read
  2. memory used    probe prompts of a known length: the gauge that rises with them, under the ceiling, and falls after
  3. when full      overfilled: a cache drops its oldest entries (the first probe prompts come back with nothing
                    cached), a store refuses (requests fail); only a cache's ceiling is a safe lever
  4. the wire       one notch down and back, each read back from the gauge
  5. the brain      the cache test's own brain (tools/run_redis.py: the compass law, MemoryMax, the verdict), unchanged;
                    the ceiling is counted in Dynamo's own unit (blocks) where the caches count megabytes

Dynamo takes its cache size only at start, so the wire is a restart wire: the plug swaps each worker for a new one on the
new value (the new worker registered and answering before the old one stops, so the router always has workers), no sooner
than RESTART_DWELL_S after its last swap, and hands back the same way on the value read at attach. A new worker starts
with an empty cache: that cost is in every omni row.

On a machine with no card the worker is Dynamo's own engine model (dynamo.mocker: Dynamo's real frontend, router, KV
manager and scheduler, with NVIDIA's model of the card's timing); on a card the same tool runs the real engine
(DYNAMO_WORKER=dynamo.vllm and a real model), and the same five steps run on it.

  python3 tools/dynamo_selfwire_v28.py --discover-only --out DIR
  python3 tools/dynamo_selfwire_v28.py --workloads tuning --reps 3 --step-s 30 --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import tools.run_redis as R  # noqa: E402  (the cache test and its brain, unchanged)

PY = os.environ.get("DYNAMO_PYTHON", sys.executable)
WORKER = os.environ.get("DYNAMO_WORKER", "dynamo.mocker")
MODEL = os.environ.get("DYNAMO_MODEL", "Qwen/Qwen3-0.6B")
MODEL_NAME = "served"
N_WORKERS = int(os.environ.get("DYNAMO_WORKERS", "2"))
HTTP = int(os.environ.get("DYNAMO_HTTP_PORT", "8000"))
SYS0 = int(os.environ.get("DYNAMO_SYSTEM_PORT", "9090"))
KV_DIR = Path(os.environ.get("DYNAMO_KV_DIR", "/tmp/omni-dynamo-kv"))
LOG = Path(os.environ.get("DYNAMO_LOG", "/tmp/omni-dynamo.log"))
RIG_OWN = {"model-path", "model-name", "endpoint", "version", "extra-engine-args", "num-workers", "planner-profile-data",
           "response-replay-trace-path", "zmq-kv-events-ports", "zmq-replay-ports", "bootstrap-ports"}   # the deployment's identity
ENV = {"DYN_DISCOVERY_BACKEND": "file", "DYN_FILE_KV": str(KV_DIR), "DYN_REQUEST_PLANE": "tcp", "DYN_EVENT_PLANE": "zmq"}
RESTART_DWELL_S = 30.0
DOC_TOKENS = 1000          # one document's prompt, in words of the tokenizer's vocabulary
OUT_TOKENS = int(os.environ.get("DYNAMO_OUT_TOKENS", "64"))   # each answer's length: the work that holds KV blocks in flight
IDENTITY = {"worker_id", "router_id", "dp_rank", "dynamo_namespace", "dynamo_component", "dynamo_endpoint", "model",
            "routing_group", "worker_type", "instance", "source"}

# the cache test, in Dynamo's unit: the ceiling in KV blocks (the brain reads "MB" as the knob's unit)
R.MB = 1
R.NATIVE, R.NATIVE_MB = "operator", 1024          # the operator's ceiling: 1,024 blocks over the workers
R.COVER_MB = (256, 8192)
R.STEP_MB, R.FAILUP_MB = 64, 2048
R.LINE_MS = float(os.environ.get("DYNAMO_LINE_MS", "2000"))   # the response line for a whole answer
R.RATE, R.WORKERS = float(os.environ.get("DYNAMO_RATE", "30")), 96
R.WORKLOADS = {"tuning": (DOC_TOKENS, 8, R.STEPS, True), "burst": (DOC_TOKENS, 8, R.BURST, False)}
WIRING = None
_procs = {"frontend": None, "workers": []}


# ------------------------------------------------------------------------------------------------------------- the rig
def _spawn(args, extra_env=None):
    env = dict(os.environ, **ENV, **(extra_env or {}))
    return subprocess.Popen([PY, "-m"] + args, env=env, stdout=open(LOG, "a"), stderr=subprocess.STDOUT, start_new_session=True)


_retired = [0]                 # CPU jiffies of rig processes already stopped (a swapped-out worker's CPU still counts)


def _group_jiffies(pgid):
    tot = 0
    for c in subprocess.run(["pgrep", "-g", str(pgid)], capture_output=True, text=True).stdout.split():
        try:
            f = open(f"/proc/{c}/stat").read().rsplit(")", 1)[1].split()
            tot += int(f[11]) + int(f[12]) + int(f[13]) + int(f[14])
        except (OSError, IndexError, ValueError):
            pass
    return tot


def _kill(p):
    if p is None:
        return
    _retired[0] += _group_jiffies(p.pid)
    try:
        os.killpg(p.pid, 15)
        p.wait(timeout=20)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        try:
            os.killpg(p.pid, 9)
        except ProcessLookupError:
            pass


def worker_args(settings):
    a = [WORKER, "--model-path", MODEL, "--model-name", MODEL_NAME]
    for k, v in (settings or {}).items():
        a += [f"--{k}", str(v)]
    return a


_next_port = [0]


def start_worker(i, settings):
    """A worker on a system port of its own (a swap runs the new worker beside the old one)."""
    port = SYS0 + _next_port[0] % 200; _next_port[0] += 1
    p = _spawn(worker_args(settings), {"DYN_SYSTEM_ENABLED": "true", "DYN_SYSTEM_PORT": str(port)})
    p.omni_port = port
    return p


def http_json(path, body=None, timeout=60):
    req = urllib.request.Request(f"http://127.0.0.1:{HTTP}{path}", data=None if body is None else json.dumps(body).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def wait_ready(i=None, timeout=90):
    """Ready when the frontend serves the model, the worker's own page answers and a request comes back."""
    t_end = time.time() + timeout
    while time.time() < t_end:
        if any(p.poll() is not None for p in _procs["workers"]) or (_procs["frontend"] and _procs["frontend"].poll() is not None):
            return False
        try:
            ok = any(m.get("id") == MODEL_NAME for m in http_json("/v1/models", timeout=5).get("data", []))
            ports = [p.omni_port for p in _procs["workers"]] if i is None else [_procs["workers"][i].omni_port]
            for port in ports:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics", timeout=5).read()
            if ok:
                http_json("/v1/completions", {"model": MODEL_NAME, "prompt": "w1 w2 w3", "max_tokens": 1}, timeout=30)
                return True
        except Exception:
            pass
        time.sleep(1.0)
    return False


def start_rig(settings=None, n=None):
    stop_rig()
    shutil.rmtree(KV_DIR, ignore_errors=True)                # a fresh registry: no card of an earlier worker lingers
    KV_DIR.mkdir(parents=True, exist_ok=True)
    # the operator's deployment, both arms alike: KV-aware routing, and Dynamo's own request migration, which moves a
    # request to another worker when its worker stops (a rolling update; Omni's swaps are rolling updates)
    _procs["frontend"] = _spawn(["dynamo.frontend", "--http-port", str(HTTP), "--router-mode", "kv", "--migration-limit", "3"])
    _procs["workers"] = [start_worker(i, settings) for i in range(n or N_WORKERS)]
    if not wait_ready():
        raise RuntimeError("Dynamo did not start with " + json.dumps(settings or {}))


def cards():
    """The workers' own cards in Dynamo's registry (each worker registers its model card, settings included)."""
    out = []
    for f in sorted((KV_DIR / "v1" / "mdc").glob("*")) if (KV_DIR / "v1" / "mdc").exists() else []:
        try:
            out.append(json.loads(f.read_text()).get("card_json", {}))
        except (OSError, ValueError):
            pass
    return out


def restart_workers(settings, timeout=90):
    """Each worker swapped: a new worker on the new setting is started beside it and must register and answer before
    the old one is stopped, so the router always has workers and no request is left without one. Returns False (the
    old workers kept) if a new worker will not start with the setting."""
    for i in range(len(_procs["workers"])):
        old, n_before = _procs["workers"][i], len(cards())
        new = start_worker(i, settings)
        _procs["workers"].append(new)
        t_end = time.time() + timeout
        ok = False
        while time.time() < t_end and new.poll() is None:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{new.omni_port}/metrics", timeout=5).read()
                if len(cards()) > n_before:
                    ok = True; break
            except Exception:
                pass
            time.sleep(1.0)
        _procs["workers"].pop()
        if not ok:
            _kill(new)
            return False
        _kill(old)                                        # SIGTERM: the worker deregisters and finishes what it holds
        _procs["workers"][i] = new
        t_end = time.time() + 30
        while time.time() < t_end and len(cards()) > n_before:
            time.sleep(0.5)
    return wait_ready(timeout=timeout)


def stop_rig():
    for p in _procs["workers"]:
        _kill(p)
    _kill(_procs["frontend"])
    _procs["frontend"], _procs["workers"] = None, []
    time.sleep(1.0)


def rig_pids():
    out = []
    for p in [_procs["frontend"]] + _procs["workers"]:
        if p is not None and p.poll() is None:
            out.append(p.pid)
    return out


# ----------------------------------------------------------------------------------------------------- Dynamo's reports
def scrape(url):
    """Every series on a Prometheus page, its identity labels dropped and equal series summed; with each name's type."""
    vals, types = {}, {}
    try:
        text = urllib.request.urlopen(url, timeout=10).read().decode()
    except Exception:
        return vals, types
    for line in text.splitlines():
        if line.startswith("# TYPE "):
            _, _, name, kind = line.split(None, 3)
            types[name] = kind.strip()
            continue
        if not line or line[0] == "#":
            continue
        m = re.match(r"([A-Za-z_:][\w:]*)(\{(.*)\})?\s+(\S+)", line)
        if not m or m.group(1).endswith("_bucket"):
            continue
        try:
            v = float(m.group(4))
        except ValueError:
            continue
        labels = [kv for kv in re.findall(r'(\w+)="([^"]*)"', m.group(3) or "") if kv[0] not in IDENTITY]
        key = m.group(1) + ("{" + ",".join(f"{a}={b}" for a, b in sorted(labels)) + "}" if labels else "")
        vals[key] = vals.get(key, 0.0) + v
        types.setdefault(key, types.get(m.group(1), ""))
    return vals, types


def report():
    """Dynamo's reports: its frontend's and workers' Prometheus pages, and the workers' own cards in its registry (each
    numeric setting a card carries, as a gauge holding the value every worker agrees on)."""
    vals, types = scrape(f"http://127.0.0.1:{HTTP}/metrics")
    for p in _procs["workers"]:
        v, t = scrape(f"http://127.0.0.1:{p.omni_port}/metrics")
        for k, x in v.items():
            vals[k] = vals.get(k, 0.0) + x
        types.update(t)
    per = {}

    def walk(o, path):
        if isinstance(o, dict):
            for k2, v2 in o.items():
                walk(v2, f"{path}.{k2}" if path else k2)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            per.setdefault("registry:" + path, []).append(float(o))
    for c in cards():
        walk({k: v for k, v in c.items() if k not in ("model_info", "tokenizer", "prompt_formatter", "gen_config")}, "")
    for k, xs in per.items():
        if len(set(xs)) == 1:
            vals[k] = xs[0]; types[k] = "gauge"
    return vals, types


def gauges():
    vals, types = report()
    return {k: v for k, v in vals.items() if types.get(k) == "gauge" or types.get(k.split("{")[0]) == "gauge"}


def manual():
    """Settings that take a value, from the worker's own manual, in the manual's order."""
    out = subprocess.run([PY, "-m", WORKER, "--help"], capture_output=True, text=True, timeout=120, env=dict(os.environ, **ENV))
    names = []
    for m in re.finditer(r"^\s+--([a-z0-9][a-z0-9-]*) ([A-Z][A-Z0-9_]*)", out.stdout, re.M):
        if m.group(1) not in names:
            names.append(m.group(1))
    return names


# ------------------------------------------------------------------------------------------------------ the application
def doc(i, n_words=DOC_TOKENS):
    return " ".join(f"w{(i * 7919 + j) % 4000}" for j in range(n_words))


def ask(prompt, max_tokens=4, timeout=120):
    """(latency ms, prompt tokens, cached tokens); raises on a failure."""
    t0 = time.perf_counter()
    d = http_json("/v1/completions", {"model": MODEL_NAME, "prompt": prompt, "max_tokens": max_tokens}, timeout=timeout)
    u = d.get("usage") or {}
    return (time.perf_counter() - t0) * 1000.0, int(u.get("prompt_tokens") or 0), int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)


def burst(prompts, concurrency, sample=None, max_tokens=4):
    """Send prompts with a fixed concurrency; sample() is called while they run; returns (ok, failed, samples)."""
    it = iter(prompts); lock = threading.Lock(); ok = [0]; failed = [0]; samples = []

    def run():
        while True:
            with lock:
                p = next(it, None)
            if p is None:
                return
            try:
                ask(p, max_tokens)
                with lock:
                    ok[0] += 1
            except Exception:
                with lock:
                    failed[0] += 1
    ts = [threading.Thread(target=run, daemon=True) for _ in range(concurrency)]
    for t in ts:
        t.start()
    while any(t.is_alive() for t in ts):
        if sample:
            samples.append(sample())
        time.sleep(0.2)
    return ok[0], failed[0], samples


# ----------------------------------------------------------------------------------------------------------- discovery
def discover():
    w = {"server_says": {"engine": WORKER, "model": MODEL, "workers": N_WORKERS}, "knob": None, "knob_native": None,
         "limit_report": None, "used_report": None, "evict_report": None, "behaviour": None, "wire_proven": False,
         "per_worker": None, "steps": []}
    names = [n for n in manual() if n not in RIG_OWN]
    order = [n for n in names if "memory" in n] + [n for n in names if "memory" not in n]   # the caches' rule first
    w["candidates"] = order
    start_rig({})
    first = gauges()
    sizes = {f: v for f, v in first.items() if v >= 2 * R.STEP_MB and float(v).is_integer()}
    w["size_gauges"] = sorted(sizes)
    # 1. the ceiling
    for k in order:
        found = None
        for f, v in sorted(sizes.items(), key=lambda kv: kv[1]):
            target = int(v - R.STEP_MB)
            if not restart_workers({k: target}, timeout=60):
                w["steps"].append({"step": "ceiling", "setting": k, "wrote": target, "result": "the worker would not start with it"})
                # a setting that takes a fraction, not a count: tried once at one half, to see whether any gauge moves
                if restart_workers({k: 0.5}, timeout=60):
                    now = gauges()
                    moved = [x for x in sizes if x in now and now[x] != first[x]]
                    w["steps"].append({"step": "ceiling", "setting": k, "wrote": 0.5, "size_gauges_that_moved": moved})
                else:
                    w["steps"].append({"step": "ceiling", "setting": k, "wrote": 0.5, "result": "the worker would not start with it"})
                restart_workers({})
                break                                          # the next setting
            now = gauges()
            follows = [g for g in now if g in first and now[g] == target and first[g] != target]
            w["steps"].append({"step": "ceiling", "setting": k, "wrote": target, "gauge_tried": f, "gauges_that_show_it": follows})
            if follows:
                found = (follows[0], int(first[follows[0]]))
                break
        if found:
            g, native = found
            restart_workers({})
            back = gauges().get(g)
            w["steps"][-1]["handed_back"] = back == native
            if back == native:
                w["knob"], w["limit_report"], w["knob_native"] = k, g, native
                w["per_worker"] = 1                          # every worker on the value: the gauge reads the setting itself
                break
    if not w["knob"]:
        w["behaviour"] = "no cache ceiling proven: Omni leaves Dynamo's cache native"
        stop_rig(); return w
    k, g = w["knob"], w["limit_report"]
    # the operator's ceiling, through the setting found, for the fill
    tight = R.NATIVE_MB
    restart_workers({k: tight // N_WORKERS})
    # 2. memory used: probe prompts of a known length, the gauge sampled while they run
    g0 = gauges()
    probe = [doc(10_000 + i) + f" p{i}" for i in range(24)]
    ok, failed, samples = burst(probe, 8, gauges)
    peak = {f: max(s.get(f, 0.0) for s in samples) for f in g0} if samples else {}
    g1 = gauges()
    grew = [f for f in peak if peak[f] - g0.get(f, 0.0) >= 0.5 * (DOC_TOKENS / 16) and peak[f] <= tight and f != g]
    fell = [f for f in grew if g1.get(f, 0.0) - g0.get(f, 0.0) <= 0.5 * (peak[f] - g0.get(f, 0.0))]
    w["steps"].append({"step": "used", "probe_prompts": len(probe), "gauges_that_rose": sorted(grew), "fell_after": sorted(fell)})
    if not fell:
        w["behaviour"] = "no memory-used gauge proven: Omni leaves Dynamo's cache native"
        stop_rig(); return w
    # 3. full: overfill the operator's ceiling; a cache drops its oldest entries, a store refuses
    first_docs = [doc(20_000 + i) for i in range(4)]
    for p in first_docs:
        ask(p + " a")
    fill = [doc(30_000 + i) + " f" for i in range(int(3 * tight / (DOC_TOKENS / 16)) + 8)]
    ok, failed, samples = burst(fill, 24, gauges)
    held = {f: max(s.get(f, 0.0) for s in samples) for f in fell} if samples else {}
    gone = sum(1 for p in first_docs if ask(p + " b")[2] < DOC_TOKENS // 2)
    bounded = [f for f in fell if held.get(f, 0.0) <= 1.3 * tight and held.get(f, 0.0) - g0.get(f, 0.0) > 0.25 * tight]
    w["steps"].append({"step": "full", "ceiling": tight, "fill_prompts": len(fill), "answered": ok, "failed": failed,
                       "first_prompts_gone": gone, "used_gauges_held_near_ceiling": sorted(bounded),
                       "held": {f: round(held.get(f, 0.0), 1) for f in fell}})
    if failed > 0.5 * len(fill):
        w["behaviour"] = "store: refuses work when full; Omni leaves its ceiling native"; stop_rig(); return w
    if gone == 0:
        w["behaviour"] = "never dropped an entry in the probe: not proven a cache; Omni leaves Dynamo's cache native"; stop_rig(); return w
    pick = bounded or fell
    w["used_report"] = min(pick, key=lambda f: abs(tight - held.get(f, 0.0)))
    w["behaviour"] = "cache: drops its oldest entries when full; the ceiling is a safe lever"
    # 4. the wire: down one notch and back, each read back
    per = tight // N_WORKERS; down_v = per - R.STEP_MB // N_WORKERS
    restart_workers({k: down_v}); down = gauges().get(g)
    restart_workers({k: per}); back = gauges().get(g)
    w["steps"].append({"step": "wire", "workers": N_WORKERS, "each_from": per, "each_down": down, "each_back": back})
    w["wire_proven"] = bool(down == down_v and back == per)
    stop_rig()
    return w


# ------------------------------------------------------------------------------------- the plug, the app, the sampler
class App(R.App):
    """The application: prompts at the offered rate, drawn (Zipf) from the documents of the moment, each a document and
    a short question; a hit is a prompt Dynamo answered mostly from its cache (half its tokens or more cached)."""

    def __init__(self, r, value_bytes, base_keys, steps, step_s, seed, rec_path):
        super().__init__(None, 1, base_keys, steps, step_s, seed, rec_path)
        self.q = 0

    def one(self, key):
        try:
            self.q += 1
            lat, n_tok, cached = ask(doc(int(key.split(":")[1]) + 1000 * int(key.split(":")[0][1:])) + f" q{self.q}",
                                     max_tokens=OUT_TOKENS, timeout=R.LINE_MS * 50 / 1000.0 + 10)
            hit = 1 if n_tok and cached >= n_tok // 2 else 0
            with self.lock:
                self.records.append((time.time(), lat, hit)); self.recent.append((time.time(), lat))
                if hit:
                    self.hits += 1
                else:
                    self.misses += 1
        except Exception:
            with self.lock:
                self.failed += 1
        finally:
            self.sem.release()


class Plug:
    """The plug on the setting discovery proved: read once at attach, written by swapping each worker for one on the new
    value (the new one serving before the old one stops; never sooner than RESTART_DWELL_S after the last swap), read
    back from the gauge discovery proved, handed back the same way."""

    def __init__(self, r=None):
        self.snapshot = self.last_written = None; self.last_restart = -1e9; self.writes = 0

    def _get(self):
        v = gauges().get(WIRING["limit_report"])
        if v is None:                                           # the workers disagree (a swap under way): the last value holds
            return self.last_written
        return int(v) * N_WORKERS                               # the gauge reads one worker's setting; the ceiling is all of them

    def attach(self):
        self.snapshot = self._get(); self.last_written = self.snapshot
        return self.snapshot

    def lever(self):
        return self._get()

    def write(self, total):
        if time.monotonic() - self.last_restart < RESTART_DWELL_S:
            return self.last_written                            # the restart wire's dwell: the target waits
        restart_workers({WIRING["knob"]: max(1, int(total) // N_WORKERS)})
        self.last_restart = time.monotonic(); back = self._get(); self.last_written = back
        return back

    def restore(self):
        try:
            restart_workers({WIRING["knob"]: self.snapshot // N_WORKERS})
            return self._get() == self.snapshot
        except Exception:
            return False

    def evicted(self):
        return 0                                                # Dynamo reports no eviction count here; the misses show it

    def used_mb(self):
        return gauges().get(WIRING["used_report"], 0.0)


class Sampler(threading.Thread):
    def __init__(self, r=None):
        super().__init__(daemon=True)
        self.stop_flag, self.rows, self.cpu_s = threading.Event(), [], 0.0

    def run(self):
        c0 = time.thread_time()
        while not self.stop_flag.is_set():
            try:
                g = gauges()
                lim = g.get(WIRING["limit_report"])
                if lim is None and self.rows:                   # mid-swap the workers disagree: the last value holds
                    lim = self.rows[-1][0] / N_WORKERS
                self.rows.append(((lim or 0.0) * N_WORKERS, g.get(WIRING["used_report"], 0.0), 0))
            except Exception:
                pass
            self.cpu_s = time.thread_time() - c0
            time.sleep(R.DT)


def rig_cpu_jiffies():
    """Every rig process's CPU so far: the live ones from /proc, the stopped ones as they stood when stopped."""
    return _retired[0] + sum(_group_jiffies(pid) for pid in rig_pids())


def run_arm(arm, wl_dir: Path, rep, value_bytes, base_keys, steps, step_s, line_ms, seed, objective=R.DEFAULT_OBJECTIVE):
    """A fresh Dynamo every arm at the operator's ceiling (through the setting discovery proved), the notch-1 documents
    asked once (the warm-up, both arms alike), then the application at the offered rate; the same record as the caches."""
    import resource
    d = wl_dir / f"rep-{rep}" / arm; d.mkdir(parents=True, exist_ok=True)
    start_rig({WIRING["knob"]: R.NATIVE_MB // N_WORKERS})
    for k in range(base_keys):
        ask(doc(k + 1000 * base_keys) + " warm", max_tokens=OUT_TOKENS)
    app = App(None, value_bytes, base_keys, steps, step_s, seed, d / "requests.log")
    sampler = Sampler(); sampler.start()
    omni = None
    if arm == "omni":
        omni = R.Omni(Plug(), app, d / "audit.jsonl", line_ms, objective); omni.start()
    tck = os.sysconf("SC_CLK_TCK"); srv0 = rig_cpu_jiffies(); own0 = resource.getrusage(resource.RUSAGE_SELF)
    busy0, steal0 = R.host_cpu_split(); brain0 = omni.cpu_s if omni else 0.0; samp0 = sampler.cpu_s
    cpu0 = R.cpu_times(); t0 = time.time()
    app.start(); app.join()
    t1 = time.time(); cpu1 = R.cpu_times()
    srv1 = rig_cpu_jiffies(); own1 = resource.getrusage(resource.RUSAGE_SELF); busy1, steal1 = R.host_cpu_split()
    apart = R.cpu_apart((srv1 - srv0) / tck, (own1.ru_utime + own1.ru_stime) - (own0.ru_utime + own0.ru_stime),
                        (omni.cpu_s - brain0) if omni else 0.0, sampler.cpu_s - samp0, (busy1 - busy0) / tck, (steal1 - steal0) / tck)
    if omni:
        omni.stop_flag.set(); omni.join(timeout=300)
    sampler.stop_flag.set(); sampler.join(timeout=5)
    seconds = t1 - t0
    lat = sorted(l for _, l, _ in app.records); n = len(lat)

    def q(p):
        return lat[min(n - 1, int(p * n))] if n else float("nan")
    inside = sum(1 for x in lat if x <= line_ms)
    rows = sampler.rows or [(R.NATIVE_MB, 0.0, 0)]
    total = cpu1[0] - cpu0[0]; idle = cpu1[1] - cpu0[1]; cpu_s = (total - idle) / tck
    g = {"arm": arm, "rep": rep, "seconds": round(seconds, 1), "requests": n, "hits": app.hits, "misses": app.misses,
         "work_inside_line_rps": inside / seconds, "rps": n / seconds, "hit_rate": app.hits / max(1, app.hits + app.misses),
         "p95_ms": q(0.95), "p99_ms": q(0.99), "mean_ms": (sum(lat) / n) if n else float("nan"), "failed": app.failed,
         "maxmemory_mb_mean": sum(x[0] for x in rows) / len(rows), "used_mb_mean": sum(x[1] for x in rows) / len(rows),
         "evictions": 0, "cpu_busy_share": (total - idle) / max(1, total), "cpu_seconds": cpu_s,
         "cpu_s_per_1k_inside": 1000.0 * cpu_s / max(1, inside), "writes": (omni.writes if omni else 0), **apart,
         "handed_back": (omni.handed_back if omni else True), "foreign_writer": (omni.foreign if omni else False),
         "failups": (omni.failups if omni else 0), "verdict": (omni.govern_record() if omni else None)}
    (d / "arm.json").write_text(json.dumps(g, indent=1))
    stop_rig()
    print(f"   {arm} rep {rep}: {n} requests, hit rate {g['hit_rate']:.1%}, inside the line {g['work_inside_line_rps']:.1f}/s, "
          f"p95 {g['p95_ms']:.1f} ms, ceiling {g['maxmemory_mb_mean']:.0f} blocks, used {g['used_mb_mean']:.0f} blocks, "
          f"failed {app.failed}, CPU {cpu_s:.1f} s, handed back {g['handed_back']}", flush=True)
    return g


R.run_arm = run_arm


def dynamo_version():
    out = subprocess.run([PY, "-c", "import importlib.metadata as m; print(m.version('ai-dynamo'))"], capture_output=True, text=True)
    return out.stdout.strip() or "?"


def run_workload(name, out: Path, reps, step_s, line_ms, objective=R.DEFAULT_OBJECTIVE):
    """The cache test's workload loop (tools/run_redis.py run_workload), with Dynamo's version where Redis's stood."""
    value_bytes, base_keys, steps, tuning = R.WORKLOADS[name]
    wl_dir = out / f"redis-{name}"; wl_dir.mkdir(parents=True, exist_ok=True)
    ver = dynamo_version()
    print(f"== {name}: documents of {value_bytes} words, {base_keys} documents x notch, steps {steps}, {step_s} s a notch, "
          f"NVIDIA Dynamo {ver} ({WORKER}), the verdict's objective {objective}", flush=True)
    rec = {"workload": name, "tuning": tuning, "doc_words": value_bytes, "base_docs": base_keys, "steps": steps, "step_s": step_s,
           "line_ms": line_ms, "rate_rps": R.RATE, "native_blocks": R.NATIVE_MB, "cover_blocks": list(R.COVER_MB),
           "objective": objective, "dial": R.DIAL, "native": R.NATIVE, "dynamo_version": ver, "engine": R.engine(), "reps": []}
    for rep in range(1, reps + 1):
        order = ("native", "omni") if rep % 2 else ("omni", "native")
        r = {}
        for arm in order:
            r[arm] = run_arm(arm, wl_dir, rep, value_bytes, base_keys, steps, step_s, line_ms, seed=1000 + rep, objective=objective)
        rec["reps"].append(r)
        (wl_dir / f"{name}.json").write_text(json.dumps(rec, indent=1))
    rec["paired"] = {k: R.paired(rec["reps"], k, dr) for k, _, dr in R.GAUGES}
    (wl_dir / f"{name}.json").write_text(json.dumps(rec, indent=1))
    return rec


def write_wiring(out: Path, w):
    (out / "WIRING.json").write_text(json.dumps(w, indent=1))
    from tools.legal import stamp
    L = ["# NVIDIA Dynamo: how Omni-Compass wired itself", "", f"Engine: `{WORKER}`, model `{MODEL}`.", "",
         "| Step | What was proven |", "|---|---|",
         f"| the ceiling | `{w['knob']}`, read through the gauge `{w['limit_report']}` |",
         f"| memory used | `{w['used_report']}` |", f"| when full | {w['behaviour']} |",
         f"| the wire | {'proven: down one notch and back, each read back' if w['wire_proven'] else 'not proven'} |", "",
         "Every step and its evidence: `WIRING.json`."]
    (out / "WIRING.md").write_text("\n".join(stamp(L)) + "\n")


def main(argv=None):
    global WIRING
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--discover-only", action="store_true")
    ap.add_argument("--workloads", default="tuning")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--step-s", type=float, default=30.0)
    ap.add_argument("--out", default="dynamo-out")
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    try:
        WIRING = discover()
        write_wiring(out, WIRING)
        print("WIRING " + json.dumps({k: WIRING[k] for k in ("server_says", "knob", "knob_native", "limit_report", "used_report",
                                                             "behaviour", "wire_proven")}), flush=True)
        if a.discover_only or not WIRING["wire_proven"]:
            return 0 if WIRING["wire_proven"] else 2
        recs = []
        for name in a.workloads.split(","):
            rec = run_workload(name, out, a.reps, a.step_s, R.LINE_MS, R.DEFAULT_OBJECTIVE)
            rec.update({"server": "nvidia-dynamo", "engine": WORKER, "model": MODEL, "answer_tokens": OUT_TOKENS, "wiring": {k: WIRING[k] for k in
                        ("knob", "limit_report", "used_report", "behaviour")}, "unit": "KV blocks", "restart_dwell_s": RESTART_DWELL_S})
            (out / f"redis-{name}" / f"{name}.json").write_text(json.dumps(rec, indent=1))
            recs.append(rec)
        return 0
    finally:
        stop_rig()


if __name__ == "__main__":
    sys.exit(main())
