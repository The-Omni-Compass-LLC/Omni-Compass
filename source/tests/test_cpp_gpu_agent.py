# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The C++ chip agent (cpp/agent, omni_gpu_agent) against the Python chip governor (omni_controller/gpu_compass.py) on the
same stand-in card (tests/standin_gpu/nvidia-smi), tick by tick: two copies of one card, the same load and the same response
times written to each, the Python governor stepping in this process and the C++ agent stepping beside it (--stdin-steps).
Every decision must be the same (the rule that made it, the clock ceiling, the power limit, the position, the force's
velocity, the balance point, the wall, the card's own busy clock and draw, the verdict's state and deepest step), every
verdict event the same, every write the card received the same, in the same order, and the restore the same.

Scenarios: the named ones (race while saturated, pacing at partial load, fail up past the line, an operator's cap with the
card saturated against it, heat, a stale probe, no probe at all, another writer, the tune-down dial with its paired trials)
and seeded random ones (load, response times, failed requests, heat and the dial drawn at random every tick).

Each scenario runs twice for the C++ agent: through the nvidia-smi program (--backend smi) and through NVIDIA's driver library
(--backend nvml), the library stood in for by tests/standin_gpu/fake_nvml.cpp, which answers from the same stand-in card in
NVML's own units. So the agent's NVML path, the one a real card uses, is held to the Python governor decision for decision.

Several cards: one C++ agent governing three cards from one process (--gpus 0,1,2) against three Python governors, one per
card, each card under its own load, every card's decisions and writes held equal (omni-v28 is multi-stack only).

Usage: python tests/test_cpp_gpu_agent.py OMNI_GPU_AGENT [random_scenarios]"""
import json, math, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from omni_controller.gpu_compass import GpuCompass, parser
SMI = str(ROOT / "tests" / "standin_gpu" / "nvidia-smi")
BASE = {"limit": {"0": 150.0}, "default": 150.0, "min": 100.0, "max": 150.0, "draw_w": 220.0, "util": 100, "temp": 60,
        "clock_top": 1695.0, "busy_clock": 900.0}
TIMING = {"t_requested", "t_readback", "delay_s", "time"}
_NVML = {}


def fake_nvml():
    """The directory holding the stand-in libnvidia-ml.so.1, built once from tests/standin_gpu/fake_nvml.cpp."""
    if "dir" not in _NVML:
        d = Path(tempfile.mkdtemp())
        cxx = shutil.which("g++") or shutil.which("clang++")
        subprocess.run([cxx, "-std=c++20", "-O2", "-shared", "-fPIC", str(ROOT / "tests" / "standin_gpu" / "fake_nvml.cpp"),
                        "-o", str(d / "libnvidia-ml.so.1")], check=True)
        _NVML["dir"] = str(d)
    return _NVML["dir"]


class Pair:
    """One card twice: the Python governor on copy P, the C++ agent on copy C."""

    def __init__(self, exe, state, dial="max", extra=(), latency=True, backend="smi"):
        self.d = Path(tempfile.mkdtemp())
        self.sp, self.sc = self.d / "p.json", self.d / "c.json"
        self.lp, self.lc = self.d / "p.csv", self.d / "c.csv"
        for s in (self.sp, self.sc):
            s.write_text(json.dumps(state))
        lat = ["--latency-file", str(self.lp), "--slo-ms", "800"] if latency else []
        common = ["--gpus", "0", "--smi", SMI, "--interval", "1", "--dial", dial, "--floor-w", "105", "--learn-samples", "5",
                  *extra]
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        self.py = GpuCompass(parser().parse_args(["--mode", "cap", *common, "--audit", str(self.d / "p.jsonl"),
                                                  "--kill-file", str(self.d / "kill-p"), *lat]))
        latc = ["--latency-file", str(self.lc), "--slo-ms", "800"] if latency else []
        env = {**os.environ, "STANDIN_SMI_STATE": str(self.sc), "OMNI_MASTER_OFF": str(self.d / "switch" / "OFF"),
               "OMNI_REGISTRY": str(self.d / "running")}
        if backend == "nvml":
            env.update(LD_LIBRARY_PATH=fake_nvml(), FAKE_NVML_SMI=SMI)
        self.cpp = subprocess.Popen([exe, "--mode", "auto", "--backend", backend, *common, "--audit", str(self.d / "c.jsonl"),
                                     "--kill-file", str(self.d / "kill-c"), *latc, "--stdin-steps"],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        self.ticks = 0

    def set(self, **kw):
        for s in (self.sp, self.sc):
            st = json.loads(s.read_text())
            for k, v in kw.items():
                if v is None:
                    st.pop(k, None)
                elif k == "limit":
                    st["limit"]["0"] = v
                else:
                    st[k] = v
            s.write_text(json.dumps(st))

    def latency(self, rows, age=0.0, service=False):
        head = "elapsed_seconds,latency_ms,ok" + (",service_ms" if service else "") + "\n"
        text = head + "".join(",".join(str(x) for x in r) + "\n" for r in rows)
        t = time.time() - age
        for f in (self.lp, self.lc):
            f.write_text(text)
            os.utime(f, (t, t))

    def step(self):
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        self.py.step()
        self.cpp.stdin.write("\n"); self.cpp.stdin.flush()
        line = self.cpp.stdout.readline()
        assert line.strip() == "step", f"the C++ agent did not answer the step: {line!r}"
        self.ticks += 1

    def finish(self, what):
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        ok_py = self.py.restore()
        self.cpp.stdin.close()
        rc = self.cpp.wait(timeout=60)
        want_rc = 5 if self.py.foreign else 0 if ok_py else 3
        assert rc == want_rc, f"{what}: C++ exit {rc}, the Python governor's would be {want_rc}"
        p, c = records(self.d / "p.jsonl"), records(self.d / "c.jsonl")
        compare(p, c, what)
        wp = (self.d / "p.json.writes").read_text() if (self.d / "p.json.writes").exists() else ""
        wc = (self.d / "c.json.writes").read_text() if (self.d / "c.json.writes").exists() else ""
        assert wp == wc, f"{what}: the card received different writes\nPython:\n{wp}\nC++:\n{wc}"
        decided = [r["decision"]["0"]["decided_by"] for r in p if "decision" in r]
        return {"ticks": self.ticks, "writes": len(wp.splitlines()), "rules": sorted(set(decided))}


def records(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in TIMING}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def same(a, b):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


KINDS = ("decision", "verdict", "would_write", "would_clock_write", "write", "clock_write", "actuator", "foreign_writer",
         "restored", "fatal", "error", "refused")


def compare(p, c, what):
    """Every record of the kinds that carry a decision or a write, in order, the same in both audits (timing aside)."""
    def keep(rs):
        out = []
        for r in rs:
            if "snapshot" in r:               # the start record is compared below, field by field
                continue
            k = next((k for k in KINDS if k in r), None)
            if k:
                out.append((k, strip({kk: vv for kk, vv in r.items() if kk not in ("time",)})))
        return out
    kp, kc = keep(p), keep(c)
    assert len(kp) == len(kc), f"{what}: {len(kp)} records from Python, {len(kc)} from C++"
    for i, ((k1, r1), (k2, r2)) in enumerate(zip(kp, kc)):
        assert k1 == k2 and same(r1, r2), f"{what}: record {i} differs\nPython: {json.dumps(r1)}\nC++:    {json.dumps(r2)}"
    snap_p = next(r for r in p if "snapshot" in r); snap_c = next(r for r in c if "snapshot" in r)
    for k in ("snapshot", "law", "verdict", "covers", "mode"):
        assert same(snap_p[k], snap_c[k]), f"{what}: start record {k} differs: {snap_p[k]} vs {snap_c[k]}"


def calm(ms, n=60, fail_every=0, service=None):
    return [(round(i * 0.2, 1), ms, 0 if fail_every and i % fail_every == fail_every - 1 else 1,
             *([service[i % len(service)]] if service else [])) for i in range(n)]


def named(exe, backend="smi"):
    out = {}
    # the governor's own test sequence: race while saturated, pace at partial load, fail up past the line
    x = Pair(exe, BASE, backend=backend)
    for _ in range(10):
        x.latency(calm(100.0)); x.step()
    x.set(util=70)
    for _ in range(40):
        x.latency(calm(100.0)); x.step()
    for _ in range(3):
        x.latency(calm(900.0)); x.step()
    out["race, pace, fail up"] = x.finish("race, pace, fail up")
    # an operator's cap under the card's factory limit, the card saturated against it: the steady hold
    x = Pair(exe, {**BASE, "default": 300.0, "max": 300.0, "draw_w": 600.0}, backend=backend)
    for _ in range(25):
        x.latency(calm(100.0)); x.step()
    out["operator's cap, saturated"] = x.finish("operator's cap, saturated")
    # heat: never tighten. The save dial's steps allowed on a steady cost per request (the card's own busy level learned
    # first), then a burst sends the ceiling to the top, then the card reports a heat slowdown as the compass would bring
    # the ceiling back down: it holds where it is until the heat clears
    x = Pair(exe, BASE, dial="save", extra=("--verdict-samples", "10", "--verdict-every", "12"), backend=backend)
    t, rows = 0.0, []
    for i in range(150):
        x.set(util=100 if i < 10 or 100 <= i < 103 else 60,          # the burst lands between two of the verdict's trials
              reasons="0x0000000000000040" if 100 <= i < 125 else None)
        for _ in range(8):
            t = round(t + 0.25, 2)
            rows.append((t, 80.0, 1, 20.0))        # the bare service time: the compass pulls the ceiling down
        rows = rows[-400:]
        x.latency(rows, service=True); x.step()
    out["heat"] = x.finish("heat")
    # a probe that stopped writing (stale), then fresh again: blind, fail up
    x = Pair(exe, {**BASE, "util": 70}, backend=backend)
    for i in range(30):
        x.latency(calm(100.0), age=60.0 if 10 <= i < 15 else 0.0); x.step()
    out["stale probe"] = x.finish("stale probe")
    # no probe at all: the position reads calm
    x = Pair(exe, BASE, latency=False, backend=backend)
    for i in range(40):
        if i == 10:
            x.set(util=60)
        x.step()
    out["no probe"] = x.finish("no probe")
    # another writer changes the power limit: observe only from then on
    x = Pair(exe, {**BASE, "util": 70}, backend=backend)
    for i in range(20):
        if i == 12:
            x.set(limit=140.0)
        x.latency(calm(100.0)); x.step()
    out["another writer"] = x.finish("another writer")
    # the tune-down dial: paired trials of the card's own time per request, steps allowed and refused
    x = Pair(exe, {**BASE, "util": 60}, dial="save", extra=("--verdict-samples", "10", "--verdict-every", "2"), backend=backend)
    rng = random.Random(7)
    t = 0.0
    rows = []
    for i in range(120):
        for _ in range(8):
            t = round(t + 0.25, 2)
            svc = round(20.0 * (1.0 + (0.5 if (i // 20) % 2 else 0.0)) * rng.uniform(0.98, 1.02), 3)
            rows.append((t, 120.0, 1, svc))
        rows = rows[-400:]
        x.latency(rows, service=True); x.step()
    out["tune-down dial, trials"] = x.finish("tune-down dial, trials")
    return out


def fuzz(exe, seed):
    rng = random.Random(seed)
    dial = rng.choice(["max", "save"])
    st = {**BASE, "util": rng.choice([40, 70, 100]), "draw_w": rng.choice([140.0, 220.0, 600.0]),
          "default": rng.choice([150.0, 300.0]), "busy_clock": rng.choice([900.0, 1200.0, 1695.0])}
    st["max"] = max(st["max"], st["default"])
    backend = "nvml" if seed % 2 == 0 else "smi"
    x = Pair(exe, st, dial=dial, extra=("--verdict-samples", "8", "--verdict-every", "3", "--learn-samples", str(rng.choice([3, 5, 15]))),
             backend=backend)
    t, rows = 0.0, []
    learn = rng.randint(0, 20)                   # saturated first, for a while, so the card's own busy level is learned
    if learn:
        x.set(util=100)
    for i in range(rng.randint(40, 120)):
        if i == learn:
            x.set(util=rng.choice([40, 70, 100]))
        if i > learn and rng.random() < 0.15:
            x.set(util=rng.choice([20, 45, 60, 80, 92, 97, 100]))
        if rng.random() < 0.05:
            x.set(reasons=rng.choice(["0x0000000000000040", "0x0000000000000008", None]))
        mean = rng.choice([90.0, 200.0, 400.0, 700.0, 790.0, 850.0])
        for _ in range(rng.randint(3, 10)):
            t = round(t + 0.2, 2)
            rows.append((t, round(mean * rng.uniform(0.8, 1.2), 3), 0 if rng.random() < 0.01 else 1,
                         round(20.0 * rng.uniform(0.95, 1.1), 3)))
        rows = rows[-300:]
        x.latency(rows, age=60.0 if rng.random() < 0.03 else 0.0, service=True)
        x.step()
    return x.finish(f"random scenario {seed} (dial {dial}, {backend})")


class MultiPair:
    """Several cards: one Python governor per card (as the eight-card runs start them, all reading one probe) against one C++
    agent governing every card from one process (--gpus 0,1,2), each card under its own load."""

    def __init__(self, exe, state, cards, backend="smi", extra=()):
        self.d = Path(tempfile.mkdtemp())
        self.cards = cards
        self.sp, self.sc, self.lp, self.lc = self.d / "p.json", self.d / "c.json", self.d / "p.csv", self.d / "c.csv"
        for s_ in (self.sp, self.sc):
            s_.write_text(json.dumps(state))
        common = ["--smi", SMI, "--interval", "1", "--floor-w", "105", "--learn-samples", "5", *extra]
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        self.py = [GpuCompass(parser().parse_args(["--mode", "cap", "--gpus", str(g), *common, "--audit", str(self.d / f"p-{g}.jsonl"),
                                                   "--kill-file", str(self.d / "kill-p"), "--latency-file", str(self.lp),
                                                   "--slo-ms", "800"])) for g in cards]
        env = {**os.environ, "STANDIN_SMI_STATE": str(self.sc), "OMNI_MASTER_OFF": str(self.d / "switch" / "OFF"),
               "OMNI_REGISTRY": str(self.d / "running")}
        if backend == "nvml":
            env.update(LD_LIBRARY_PATH=fake_nvml(), FAKE_NVML_SMI=SMI)
        self.cpp = subprocess.Popen([exe, "--mode", "auto", "--backend", backend, "--gpus", ",".join(map(str, cards)), *common,
                                     "--audit", str(self.d / "c.jsonl"), "--kill-file", str(self.d / "kill-c"),
                                     "--latency-file", str(self.lc), "--slo-ms", "800", "--stdin-steps"],
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        self.ticks = 0

    set = Pair.set

    def latency(self, rows, age=0.0):
        Pair.latency(self, rows, age)

    def step(self):
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        for g in self.py:
            g.step()
        self.cpp.stdin.write("\n"); self.cpp.stdin.flush()
        assert self.cpp.stdout.readline().strip() == "step", "the C++ agent did not answer the step"
        self.ticks += 1

    def finish(self, what):
        os.environ["STANDIN_SMI_STATE"] = str(self.sp)
        oks = [g.restore() for g in self.py]
        self.cpp.stdin.close()
        rc = self.cpp.wait(timeout=60)
        want = 5 if any(g.foreign for g in self.py) else 0 if all(oks) else 3
        assert rc == want, f"{what}: C++ exit {rc}, the Python governors' would be {want}"
        rules = set()
        for g in self.cards:
            p_, c_ = records(self.d / f"p-{g}.jsonl"), records(self.d / f"c-{g}.jsonl")
            compare(p_, c_, f"{what}, card {g}")
            rules |= {r["decision"][str(g)]["decided_by"] for r in p_ if "decision" in r}
        wp = (self.d / "p.json.writes").read_text() if (self.d / "p.json.writes").exists() else ""
        wc = (self.d / "c.json.writes").read_text() if (self.d / "c.json.writes").exists() else ""
        assert wp == wc, f"{what}: the cards received different writes\nPython:\n{wp}\nC++:\n{wc}"
        return {"ticks": self.ticks, "cards": len(self.cards), "writes": len(wp.splitlines()), "rules": sorted(rules)}


def multi_card(exe, backend="smi", n=3):
    """n cards, each its own load: one saturated, one busy, one at partial load; then the loads trade places, one card
    reports heat, and the response times cross the line."""
    cards = list(range(n))
    st = {**BASE, "limit": {str(g): 150.0 for g in cards}, "util_by_gpu": {str(g): [100, 70, 40][g % 3] for g in cards},
          "draw_w_by_gpu": {str(g): [220.0, 180.0, 600.0][g % 3] for g in cards}}
    x = MultiPair(exe, st, cards, backend=backend)
    for i in range(45):
        if i == 15:
            x.set(util_by_gpu={str(g): [40, 100, 70][g % 3] for g in cards})
        if i == 25:
            x.set(reasons="0x0000000000000040")
        if i == 32:
            x.set(reasons=None)
        x.latency(calm(900.0 if 38 <= i < 41 else 100.0))
        x.step()
    return x.finish(f"{n} cards in one process ({backend})")


# the rule each named scenario is there to reach: a scenario that stops reaching it fails, so the test cannot quietly stop
# covering a rule
MUST = {"race, pace, fail up": {"race", "compass", "fail_up"}, "operator's cap, saturated": {"steady_under_limit"},
        "heat": {"thermal_hold"}, "stale probe": {"blind_fail_up"}, "no probe": {"compass"}, "another writer": {"compass"},
        "tune-down dial, trials": {"verdict_trial"}}


def main(exe, n_random=12):
    out = {}
    for backend in ("smi", "nvml"):
        got = named(exe, backend)
        for name, want in MUST.items():
            assert want <= set(got[name]["rules"]), f"{name} ({backend}): reached {got[name]['rules']}, not {sorted(want)}"
        for name, r in got.items():
            print(f"C++ agent ({backend}) = Python governor, {name}: {r['ticks']} decisions, {r['writes']} writes, "
                  f"rules {', '.join(r['rules'])}")
            out[f"{name} ({backend})"] = r
    for backend in ("smi", "nvml"):
        r = multi_card(exe, backend, 3)
        print(f"C++ agent, {r['cards']} cards in one process ({backend}) = {r['cards']} Python governors: {r['ticks']} decisions a "
              f"card, {r['writes']} writes, rules {', '.join(r['rules'])}")
    rules, ticks = set(), 0
    for seed in range(1, n_random + 1):
        r = fuzz(exe, seed)
        rules |= set(r["rules"]); ticks += r["ticks"]
    print(f"C++ agent = Python governor on {n_random} random scenarios: {ticks} decisions, every one the same; "
          f"rules seen {', '.join(sorted(rules))}")
    return out


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12)
