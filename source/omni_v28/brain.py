# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 brain: one body, one brain; the compass law and the verdict's trials choose every wire's direction.

This is the piece that was missing from the wires (tools/wire_v28.py moves a setting the way an operator says). Here the
brain says which way, from what the body shows, under the rules of docs/OMNI_V4_PLAN.md section 1:

  one body       every wire of the organism in one brain, one tick for all of them (the plant's gauge tick, 5 s)
  the law        each part's position in its band, read as the engine reads it (omni_controller/controller.py, the compass
                 law): the response time between the bare service time (a tenth of the line) and the line; a pod waiting,
                 a failed share at the line, or a response time at the line reads as past the wall. The force is the
                 engine's own CompassLaw (omnicompass/compass_law.py), unchanged, at the cluster's settings (centre 0.3,
                 damping 60 s, the push x3, the smoothing 0.3 a minute)
  no forcing     a spend (a wire moved toward more capacity) is tried only where the wire's own part pushes up (force > 0);
                 a give-back (toward less capacity) only where its part pulls down and the whole body is calm (the body's
                 force below the release line, -0.2, and the body below the centre)
  one trial      one new trial at a time in the body, granted to the wire asking loudest (the largest force on its side);
                 ties go to the wire tried longest ago, then to the table's order
  reflex rule    a trial runs to its full measurement: A (as it stands), B (one step moved), A again, each phase after a
                 settling time; never ended by the calm it causes; only the wall or the engine's own time limit ends it
  body's cost    judged on the body's own arithmetic per piece of work: machines per unit of work served, energy per unit of
                 work, response time, failed share; each read as the reports read a row (the 95% interval of the change in
                 log cost, Welch's error, batch means against the ticks' own correlation): GAIN, STEADY or LOSS
  keep           a step is kept only if it shows a GAIN somewhere and no LOSS anywhere, against the A before and the A
                 after alike (a load that drifts across the trial cannot pass for a gain), every body cost's estimated
                 change within +0.5% and its 95% upper bound within +2% (the 2% verdict), and no part's own response time
                 or failed share reads LOSS beyond its cushion (5%): nothing is made worse to make something else better,
                 and where the brain cannot show an improvement the wire stays native
  load moved     a trial whose B ran at a load (work served) outside the span of its two A's, widened by 2%, is not
                 judged at all: the reaction cannot be told from the load's; the wire stays where it stood
  nothing        every kept step is re-tested after the recheck time (one step back toward native, A B A again); it stays
  permanent      only if it still pays by the same rule, else it is pulled back
  the wall       any part at its line: the trial in flight ends and its step is undone, and the brake turns on across the
                 body: every give-back step walks one step back toward native each tick while the wall holds (the law's
                 brake, a ramp, not a reset)

The brain only decides. It knows each wire by its id, its part and how many steps it has each way; the executor
(tools/govern_v28.py, cpp/v28/omni_wire.cpp --mode govern) turns a depth into a value, writes it under the master switch
and hands everything back at the end. The C++ twin is cpp/v28/brain.hpp; tools/brain_v28_parity.py proves they decide the
same, tick for tick. Every float here is summed left to right in plain loops so the two twins agree to the last bit.

  python3 -m omni_v28.brain --config CONFIG.json < SENSES.jsonl > DECISIONS.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omnicompass.compass_law import Band, CompassLaw  # noqa: E402  the engine's law, unchanged

Z95 = 1.96
BODY = "body"
PARAMS = {
    "slo_ms": 500.0,        # the line (the plant's SLO)
    "center": 0.3,          # the cluster's balance point (omni-v27, the max dial)
    "cushion": 0.05,        # the compass's cushions: the wall at 0.95
    "tau_s": 60.0,          # the damping (the time a service takes to follow a lever)
    "tick_s": 5.0,          # one tick, the plant's gauge
    "release": -0.2,        # the body is calm enough to give back below this force (omni-v27's COMPASS_RELEASE)
    "fail_line": 0.01,      # a failed share at or past 1% reads as past the wall
    "settle_s": 120.0,      # each phase's settling time before its samples count
    "batch_ticks": 6,       # ticks per batch mean (30 s)
    "batches": 6,           # batch means per phase (3 minutes of samples)
    "limit": 3.0,           # a phase longer than settle + limit x its sample time is abandoned (the engine's time limit)
    "tol": 0.005,           # every body cost's estimated change at most +0.5% (the house floor)
    "allow": 0.02,          # and its 95% upper bound at most +2% (the 2% verdict): no cost shown to be worse past it
    "part_cushion": 0.05,   # a part's own LOSS beyond 5% refuses the step
    "recheck_s": 1800.0,    # a kept step is re-tested, and a refused one may be asked again, after this
}


# ---------------------------------------------------------------------------------------------------------------------
# the arithmetic, in plain loops (both twins sum left to right)
def _mean(xs):
    s = 0.0
    for x in xs:
        s += x
    return s / len(xs)


def log_stats(xs):
    """(mean, variance, n) of the logs of the positive values; variance infinite below two; None if empty."""
    ls = [math.log(x) for x in xs if x is not None and x > 0.0]
    n = len(ls)
    if n == 0:
        return None
    m = _mean(ls)
    if n < 2:
        return m, math.inf, n
    s = 0.0
    for x in ls:
        s += (x - m) * (x - m)
    return m, s / (n - 1), n


def interval(ref, got):
    """(d, lo, hi): the change in mean log cost from ref to got and its 95% interval; None if either side is empty."""
    a, b = log_stats(ref), log_stats(got)
    if a is None or b is None:
        return None
    d = b[0] - a[0]
    if math.isinf(a[1]) or math.isinf(b[1]):
        return d, -math.inf, math.inf
    se = math.sqrt(a[1] / a[2] + b[1] / b[2])
    return d, d - Z95 * se, d + Z95 * se


def batch_mean(ticks):
    """One batch: each cost's mean over the ticks that read it."""
    keys = sorted({k for c in ticks for k in c})
    out = {}
    for k in keys:
        xs = [c[k] for c in ticks if k in c]
        out[k] = _mean(xs)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# the output, written the same way by both twins
def _num(x):
    if isinstance(x, bool):
        return "1" if x else "0"
    if isinstance(x, int):
        return str(x)
    if x is None or math.isnan(x) or math.isinf(x):
        return "null"
    return "%.6f" % x


def dump(v):
    if isinstance(v, dict):
        return "{" + ",".join(json.dumps(k) + ":" + dump(x) for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(dump(x) for x in v) + "]"
    if isinstance(v, str):
        return json.dumps(v)
    return _num(v)


# ---------------------------------------------------------------------------------------------------------------------
class Brain:
    def __init__(self, muscles, params=None):
        self.P = dict(PARAMS)
        self.P.update(params or {})
        self.ms = muscles                       # [{"id", "part", "max_more", "max_less"}], the table's order
        n = len(muscles)
        self.depth = [0] * n                    # the kept step: + toward more capacity, - toward less, 0 native
        self.judged = [0.0] * n                 # when the kept step was last judged
        self.last_trial = [-math.inf] * n
        self.refused = {}                       # (muscle, depth) -> time before which that step is not asked again
        self.laws = {}
        self.trial = None
        pace = self.P["tick_s"] / 60.0
        self.smooth = 0.3 if pace == 1.0 else 0.3 ** pace
        kd = max(0.0, 2.0 * math.sqrt(1.0 * self.P["tau_s"] / 60.0) - 1.0) * 60.0
        self.kd = kd * 3.0

    def law(self, part):
        if part not in self.laws:
            self.laws[part] = CompassLaw(Band(0.0, 1.0, center=self.P["center"], cushion=self.P["cushion"]),
                                         dt=self.P["tick_s"], tau=self.P["tau_s"], kp=1.0, kd=self.kd,
                                         smooth=self.smooth)
        return self.laws[part]

    def position(self, p95, fail, pending, pods=0):
        slo = self.P["slo_ms"]
        bare = slo / 10.0
        pos = max(0.0, (p95 - bare) / (slo - bare))
        # the pods waiting, as the engine's Kubernetes governor reads them (omni_controller/controller.py, its queue
        # ratio): their share of the pods there, at most 2; a reading that does not count its pods (0) reads one waiting
        # pod as the whole body waiting
        pos = max(pos, min(2.0, pending / max(1, pods)))
        if fail >= self.P["fail_line"] or p95 >= slo:
            pos = 1.0
        return pos

    # -----------------------------------------------------------------------------------------------------------------
    def judge(self, pairs):
        """pairs: the two comparisons of one trial, (reference, moved): the A before and the A after, each against B.
        A cost reads GAIN only if it is better against both, LOSS if it is worse against either (the house's own rule:
        the same sign every time, every interval clear of zero; a load that drifts across the trial lifts one A and
        not the other, so it cannot pass for a gain). keep: a GAIN somewhere, no LOSS, every body change within the
        allowance (its estimate within +0.5%, its 95% upper bound within the 2% verdict), no part LOSS beyond its
        cushion."""
        tau = math.log(1.0 + self.P["tol"])
        cap = math.log(1.0 + self.P["allow"])
        cush = math.log(1.0 + self.P["part_cushion"])
        sets = [{k for b in side for k in b} for pair in pairs for side in pair]
        keys = sorted(set.intersection(*sets))
        body, harm = {}, []
        gain, ok = False, True
        for k in keys:
            if k.startswith("~"):
                continue
            ivs = [interval([b.get(k) for b in ref], [b.get(k) for b in got]) for ref, got in pairs]
            if any(iv is None for iv in ivs):
                continue
            if ":" in k:
                if any(iv[1] > cush for iv in ivs):
                    harm.append(k)
                    ok = False
                continue
            loss = any(iv[1] > 0.0 for iv in ivs)
            reading = "LOSS" if loss else ("GAIN" if all(iv[2] < 0.0 for iv in ivs) else "STEADY")
            body[k] = [reading] + [x for iv in ivs for x in (iv[1], iv[2])]
            if reading == "LOSS" or max(iv[0] for iv in ivs) > tau or max(iv[2] for iv in ivs) > cap:
                ok = False
            if reading == "GAIN":
                gain = True
        return ok and gain, body, harm

    # -----------------------------------------------------------------------------------------------------------------
    def tick(self, s):
        P = self.P
        t = float(s["t"])
        out_writes = {}                         # muscle -> depth, in the order first written
        events = []

        def write(i, d):
            out_writes[i] = d

        body_pos = self.position(float(s["p95"]), float(s["fail"]), int(s["pending"]), int(s.get("pods", 0)))
        F_body = self.law(BODY).force(body_pos)
        wall_line = 1.0 - P["cushion"]
        wall = body_pos >= wall_line
        F = {}
        cost = {}
        work = float(s["work"])
        if work > 0.0:
            cost["~work"] = work
            cost["machines"] = float(s["nodes"]) / work
            cost["energy"] = float(s["power_w"]) / work
        if float(s["p95"]) > 0.0:
            cost["speed"] = float(s["p95"])
        cost["failed"] = float(s["fail"]) + 0.001
        parts = s.get("parts") or {}
        for name in sorted(parts):
            q = parts[name]
            p95 = float(q["p95"])
            if not p95 > 0.0:
                continue
            pp = self.position(p95, float(q["fail"]), 0)
            F[name] = self.law(name).force(pp)
            if pp >= wall_line:
                wall = True
            cost["speed:" + name] = p95
            cost["failed:" + name] = float(q["fail"]) + 0.001
        body_law = self.laws[BODY]
        calm = (not wall) and F_body < P["release"] and body_law.p < P["center"]
        had_trial = self.trial is not None

        if wall:
            tr = self.trial
            if tr is not None:
                i = tr["i"]
                if tr["phase"] == "B":
                    write(i, tr["d0"])
                if tr["side"] != "recheck":
                    self.refused[(i, tr["d1"])] = t + P["recheck_s"]
                self.last_trial[i] = t
                events.append({"kind": "wall", "muscle": self.ms[i]["id"], "from": tr["d0"], "to": tr["d1"]})
                self.trial = None
            for i in range(len(self.ms)):
                if self.depth[i] < 0:
                    self.refused[(i, self.depth[i])] = t + P["recheck_s"]
                    self.depth[i] += 1
                    self.judged[i] = t
                    write(i, self.depth[i])
                    events.append({"kind": "brake", "muscle": self.ms[i]["id"], "to": self.depth[i]})
        elif self.trial is not None:
            self._run_trial(t, cost, write, events)
        if not wall and not had_trial and self.trial is None:
            self._grant(t, F, F_body, calm, events)

        return {"t": t, "p": body_law.p, "F": F_body, "wall": wall,
                "trial": self.ms[self.trial["i"]]["id"] if self.trial is not None else None,
                "writes": [[self.ms[i]["id"], d] for i, d in out_writes.items()], "events": events}

    def _run_trial(self, t, cost, write, events):
        P = self.P
        tr = self.trial
        i = tr["i"]
        span = P["settle_s"] + P["limit"] * P["batches"] * P["batch_ticks"] * P["tick_s"]
        if t - tr["t0"] > span:
            if tr["phase"] == "B":
                write(i, tr["d0"])
            self.last_trial[i] = t
            events.append({"kind": "abandon", "muscle": self.ms[i]["id"], "from": tr["d0"], "to": tr["d1"]})
            self.trial = None
            return
        if t < tr["t0"] + P["settle_s"]:
            return
        tr["batch"].append(cost)
        if len(tr["batch"]) < P["batch_ticks"]:
            return
        tr[tr["phase"]].append(batch_mean(tr["batch"]))
        tr["batch"] = []
        if len(tr[tr["phase"]]) < P["batches"]:
            return
        if tr["phase"] == "A1":
            tr["phase"], tr["t0"] = "B", t
            write(i, tr["d1"])
            return
        if tr["phase"] == "B":
            tr["phase"], tr["t0"] = "A2", t
            write(i, tr["d0"])
            return
        m = self.ms[i]["id"]
        if not self.balanced(tr):
            # the load moved under the trial: B ran at a load outside the two A's (widened by the 2% verdict), so the
            # reaction cannot be told from the load's; the step is not judged, the wire stays where it stood
            self.last_trial[i] = t
            events.append({"kind": "load moved", "muscle": m, "from": tr["d0"], "to": tr["d1"]})
            self.trial = None
            return
        if tr["side"] == "recheck":
            # the kept step (A, before and after) against one step back (B): still paying?
            stays, body, harm = self.judge([(tr["B"], tr["A1"]), (tr["B"], tr["A2"])])
            if stays:
                self.judged[i] = t
                events.append({"kind": "step stays", "muscle": m, "from": tr["d0"], "to": tr["d1"], "body": body,
                               "harm": harm})
            else:
                self.refused[(i, tr["d0"])] = t + P["recheck_s"]
                self.depth[i] = tr["d1"]
                self.judged[i] = t
                write(i, tr["d1"])
                events.append({"kind": "pulled back", "muscle": m, "from": tr["d0"], "to": tr["d1"], "body": body,
                               "harm": harm})
        else:
            keep, body, harm = self.judge([(tr["A1"], tr["B"]), (tr["A2"], tr["B"])])
            if keep:
                self.depth[i] = tr["d1"]
                self.judged[i] = t
                write(i, tr["d1"])
                events.append({"kind": "keep", "muscle": m, "from": tr["d0"], "to": tr["d1"], "body": body,
                               "harm": harm})
            else:
                self.refused[(i, tr["d1"])] = t + P["recheck_s"]
                events.append({"kind": "refuse", "muscle": m, "from": tr["d0"], "to": tr["d1"], "body": body,
                               "harm": harm})
        self.last_trial[i] = t
        self.trial = None

    def balanced(self, tr):
        """B's mean work inside the span of the two A's, widened by the allowance on each side; False if a phase read
        no work at all."""
        w = []
        for ph in ("A1", "B", "A2"):
            xs = [b["~work"] for b in tr[ph] if "~work" in b]
            if not xs:
                return False
            w.append(_mean(xs))
        lo = min(w[0], w[2]) * (1.0 - self.P["allow"])
        hi = max(w[0], w[2]) * (1.0 + self.P["allow"])
        return lo <= w[1] <= hi

    def _grant(self, t, F, F_body, calm, events):
        P = self.P
        pick = None
        best_j = None
        for i in range(len(self.ms)):                        # a kept step due its recheck comes first, oldest first
            d = self.depth[i]
            if d == 0 or t - self.judged[i] < P["recheck_s"]:
                continue
            if d > 0 and not calm:                           # stepping a spend back gives capacity back: calm only
                continue
            if best_j is None or self.judged[i] < best_j:
                pick, best_j = (i, "recheck", d - (1 if d > 0 else -1)), self.judged[i]
        if pick is None:
            best_u = best_l = None
            for i in range(len(self.ms)):
                mu = self.ms[i]
                f = F_body if mu["part"] == BODY else F.get(mu["part"], F_body)
                d = self.depth[i]
                cand = None
                if f > 0.0 and d >= 0 and d < mu["max_more"] and self.refused.get((i, d + 1), -math.inf) <= t:
                    cand = (f, "spend", d + 1)
                elif calm and f < 0.0 and d <= 0 and -d < mu["max_less"] and self.refused.get((i, d - 1), -math.inf) <= t:
                    cand = (-f, "give-back", d - 1)
                if cand is None:
                    continue
                if best_u is None or cand[0] > best_u or (cand[0] == best_u and self.last_trial[i] < best_l):
                    best_u, best_l = cand[0], self.last_trial[i]
                    pick = (i, cand[1], cand[2])
        if pick is None:
            return
        i, side, d1 = pick
        self.trial = {"i": i, "side": side, "d0": self.depth[i], "d1": d1, "phase": "A1", "t0": t, "batch": [],
                      "A1": [], "B": [], "A2": []}
        events.append({"kind": "trial", "muscle": self.ms[i]["id"], "side": side, "from": self.depth[i], "to": d1})


def main(argv=None):
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted(argv):
        print(N.NOTICE)
        return 0
    ap = argparse.ArgumentParser(description="the omni-v28 brain: senses in, decisions out (one JSON line each)")
    ap.add_argument("--config", required=True, help='{"params": {...}, "muscles": [{"id", "part", "max_more", "max_less"}]}')
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.config).read_text())
    brain = Brain(cfg["muscles"], cfg.get("params"))
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if line:
            out.write(dump(brain.tick(json.loads(line))) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
