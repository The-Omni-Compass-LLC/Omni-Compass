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
  two layers     (omni-v28, eleventh stamp) every silo (the software a wire belongs to) is its own Omni: it names the one
                 wire of its own asking loudest (the largest force on its side; ties to the wire tried longest ago, then
                 the table's order). The top layer, one Omni over the whole body, moves every silo's wire at once as one
                 trial and judges the body's total: a step is kept only as part of a whole that pays. A whole the body
                 refuses is halved and each half tried again, down to one wire, so the wires that pay are kept together
                 and a wire that costs is found and refused on its own; one silo may lose where the whole gains. Kept
                 steps due their recheck are re-tested together the same way. One trial at a time in the body
  own clock      (twelfth stamp) each wire waits its own settling time before a phase's samples count, learned from its
                 trials: B and A2 each read in two halves; a body cost still moving between them doubles the wait of every
                 wire in the trial, halves that agree halve it, between 10 s and 600 s; a trial waits for its slowest wire.
                 A fast wire's trial shortens to its own speed, a slow one's lengthens until its reaction is inside the wait
  self-check     (fourteenth stamp) push without pull: when the body has been calm for alarm_s with a kept step toward more
                 capacity standing and no step giving capacity back tried in that time, the brain raises the alarm (an event
                 naming every kept spend) and brings each one's recheck forward to now, so each is stepped back and kept
                 only if it still pays; once a window
  reflex rule    a trial runs to its full measurement: A (as it stands), B (one step moved), A again, each phase after a
                 settling time; never ended by the calm it causes; only the wall or the engine's own time limit ends it
  body's cost    judged on the body's own arithmetic per piece of work: machines per unit of work served, energy per unit of
                 work, response time, failed share; each read as the reports read a row (the 95% interval of the change in
                 log cost, Welch's error and Student's t at its degrees of freedom, batch means against the ticks' own
                 correlation): GAIN, STEADY or LOSS; a GAIN must also pass Holm's correction across the body costs read
                 at once (one-sided, 2.5% for the family), so one cost among several cannot pass for a gain on noise; a
                 LOSS is read at full sensitivity, uncorrected
  keep           (seventeenth and eighteenth stamps, the founder's orders of 1 and 2 January 2027) the whole body is judged:
                 a step is kept when the mean change over every body cost (log scale, each reading counted once) is better
                 than the 0.5% floor and its own 95% upper bound is below zero, against the A before and the A after alike
                 (a load that drifts across the trial cannot pass for a gain); a GAIN somewhere survives Holm's correction;
                 failures never rise; no part's own response time or failed share reads LOSS beyond its cushion (5%); a
                 cost read in one phase and missing from another gives no verdict. One cost may be given up for the whole,
                 never failures, never a part past its cushion; where the brain cannot show the whole better, the wire
                 stays native
  locked         (eighteenth stamp) the rule's own numbers (center, cushions, release, the failure line, the floor, the
                 part cushion) are the engine's: a run that sets any of them to another value is refused
  load moved     a trial whose B ran at a load (work served) outside the span of its two A's, widened by 2%, is not
                 judged at all: the reaction cannot be told from the load's; the wire stays where it stood
  nothing        every kept step is re-tested after the recheck time (one step back toward native, A B A again); it stays
  permanent      only if it still pays by the same rule, else it is pulled back
  the wall       the body at its line: the trial in flight ends and its steps are undone, and the brake turns on across
                 the body: every give-back step walks one step back toward native each tick while the wall holds (the law's
                 brake, a ramp, not a reset). One part at its own line ends a trial only if a wire of the trial answers to
                 that part, and brakes only that part's give-backs (eleventh stamp: a burst in one application, which the
                 body's own load brings, never ends the whole body's trial; a part's own harm is still refused by its
                 cushion)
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
from omnicompass.student_t import coverage, t95  # noqa: E402  the engine's Student's t, a sealed twin

Z95 = 1.96
HOLM_ALPHA = 0.025      # the family's one-sided error for the gains read at once (fifteenth stamp, the referee audit's finding F2)
BODY = "body"
# the guard's own limit, known to the brain (the twenty-second stamp): at most this share of the muscles away from native
# at once, never less than one (omni_v28/guard.py OFF_NATIVE_SHARE, cpp/v28/guard.hpp Limits: the same). The guard
# refuses a write past it and trips after three refusals; the brain never asks for one
OFF_SHARE = 0.5
PARAMS = {
    "slo_ms": 500.0,        # the line (the plant's SLO)
    "center": 0.5,          # the balance point: the band's middle, the compass law's own (eleventh stamp; 0.3 before)
    "cushion": 0.05,        # the compass's cushions: the wall at 0.95
    "tau_s": 60.0,          # the damping (the time a service takes to follow a lever)
    "tick_s": 5.0,          # one tick, the plant's gauge
    "release": -0.2,        # the body is calm enough to give back below this force (omni-v27's COMPASS_RELEASE)
    "fail_line": 0.01,      # a failed share at or past 1% reads as past the wall
    "settle_s": 120.0,      # each phase's settling time before its samples count: every wire's first, before its own clock
    "settle_floor_s": 10.0,  # a wire's own settling time never below two ticks
    "settle_cap_s": 600.0,  # nor above ten minutes (a pod scaler's five-minute give-back window, with room)
    "batch_ticks": 6,       # ticks per batch mean (30 s)
    "batches": 6,           # batch means per phase (3 minutes of samples)
    "limit": 3.0,           # a phase longer than settle + limit x its sample time is abandoned (the engine's time limit)
    "tol": 0.005,           # every body cost's estimated change at most +0.5% (the house floor)
    "allow": 0.02,          # and its 95% upper bound at most +2% (the 2% verdict): no cost shown to be worse past it
    "part_cushion": 0.05,   # a part's own LOSS beyond 5% refuses the step
    "recheck_s": 1800.0,    # a kept step is re-tested, and a refused one may be asked again, after this
    "alarm_s": 900.0,       # calm this long with kept spends and nothing given back: the push-without-pull alarm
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


SAME = 1e-9   # two costs whose logs differ by one constant in every batch, to this much, are one reading (eighteenth stamp)


def log_series(pairs, k):
    """A cost's log in every batch of every phase of a trial, in one fixed order (None where it was not read)."""
    return [math.log(b[k]) if b.get(k) is not None and b[k] > 0.0 else None
            for pair in pairs for side in pair for b in side]


def same_reading(s, t):
    """True if two costs move in exact proportion: read in the same batches, their logs one constant apart in all of
    them (energy that is machines times a fixed power, for one). Counting both would count one reading twice."""
    lo = hi = None
    for x, y in zip(s, t):
        if (x is None) != (y is None):
            return False
        if x is None:
            continue
        d = x - y
        if lo is None:
            lo = hi = d
        else:
            if d < lo:
                lo = d
            if d > hi:
                hi = d
    return lo is not None and hi - lo <= SAME


def welch(ref, got):
    """(d, se2, df): the change in mean log cost from ref to got, its squared standard error and the Welch-Satterthwaite
    degrees of freedom (at least one); None if either side is empty; se2 infinite where a side has one sample."""
    a, b = log_stats(ref), log_stats(got)
    if a is None or b is None:
        return None
    d = b[0] - a[0]
    if math.isinf(a[1]) or math.isinf(b[1]):
        return d, math.inf, 1
    va, vb = a[1] / a[2], b[1] / b[2]
    se2 = va + vb
    if se2 <= 0.0:
        return d, 0.0, 1
    return d, se2, max(1, int(math.floor(se2 * se2 / (va * va / (a[2] - 1) + vb * vb / (b[2] - 1)))))


def interval(ref, got, z=None):
    """(d, lo, hi): the change in mean log cost from ref to got and its 95% interval; None if either side is empty. The
    verdict's interval uses Student's t; z given (the clock's drift check) uses that fixed width instead."""
    w = welch(ref, got)
    if w is None:
        return None
    d, se2, df = w
    if math.isinf(se2):
        return d, -math.inf, math.inf
    if se2 <= 0.0:
        return d, d, d
    # Student's t at the Welch-Satterthwaite degrees of freedom (fifteenth stamp): the samples are a few batch means a
    # phase, where 1.96 would read the interval too narrow
    q = t95(df) if z is None else z
    se = math.sqrt(se2)
    return d, d - q * se, d + q * se


def lower_p(ref, got):
    """The one-sided p-value that got's mean log cost is below ref's (Welch, Student's t): small when got is clearly
    cheaper; 1 where nothing can be read."""
    w = welch(ref, got)
    if w is None or math.isinf(w[1]):
        return 1.0
    d, se2, df = w
    if se2 <= 0.0:
        return 0.0 if d < 0.0 else 1.0
    t = d / math.sqrt(se2)
    tail = (1.0 - coverage(abs(t), float(df))) / 2.0
    return tail if t < 0.0 else 1.0 - tail


def holm(ps, alpha=HOLM_ALPHA):
    """Holm's step-down over the family {name: p}: the names whose hypothesis is rejected, smallest p first (ties by
    name), each against alpha / (the number not yet rejected), stopping at the first that fails."""
    out = set()
    order = sorted(ps.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(order)
    for j, (k, p) in enumerate(order):
        if not p <= alpha / (m - j):
            break
        out.add(k)
    return out


def per_work(k):
    """A cost counted per unit of work (machines, energy, a measured resource)."""
    return k in ("machines", "energy") or k.startswith("resource_")


def batch_mean(ticks):
    """One batch: each cost's mean over the ticks that read it; a cost per unit of work is the batch's total over the
    batch's total work (nineteenth stamp: the sum of the resource over the sum of the work, as a bill is read, never the
    mean of each tick's own ratio, which weighs a slow tick as much as a busy one)."""
    keys = sorted({k for c in ticks for k in c})
    out = {}
    for k in keys:
        if per_work(k):
            n = 0.0
            w = 0.0
            for c in ticks:
                if k in c and "~work" in c:
                    n += c[k] * c["~work"]
                    w += c["~work"]
            if w > 0.0:
                out[k] = n / w
                continue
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
# the rule's own numbers (eighteenth stamp, the founder's order of 2 January 2027: the purpose and the limits are locked in
# the engine; a run may set its line and its clock, never what counts as better or how much worse is allowed)
LOCKED = ("center", "cushion", "release", "fail_line", "tol", "allow", "part_cushion")


def locked_params(params):
    """The run's settings over the engine's; a locked number set to anything but the engine's own is refused (the
    governor then never starts and everything stays native)."""
    out = dict(PARAMS)
    for k, v in (params or {}).items():
        if k in LOCKED and float(v) != float(PARAMS[k]):
            raise ValueError(f"locked in the engine (eighteenth stamp): {k} is {PARAMS[k]}, {v} refused")
        out[k] = v
    return out


class Brain:
    def __init__(self, muscles, params=None):
        self.P = locked_params(params)
        self.ms = muscles                       # [{"id", "part", "silo", "max_more", "max_less"}], the table's order
        n = len(muscles)
        self.depth = [0] * n                    # the kept step: + toward more capacity, - toward less, 0 native
        self.judged = [0.0] * n                 # when the kept step was last judged
        self.last_trial = [-math.inf] * n
        self.settle = [float(self.P["settle_s"])] * n  # each wire's own settling time, learned from its trials
        self.refused = {}                       # (muscle, depth) -> time before which that step is not asked again
        self.laws = {}
        self.trial = None
        self.queue = []                         # the halves of refused wholes, tried next, first half first
        self.calm_since = None                  # when the body's present calm began
        self.last_give = -math.inf              # when a step giving capacity back was last tried
        self.alarmed = -math.inf                # when the push-without-pull alarm was last raised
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
        not the other, so it cannot pass for a gain).
        keep (seventeenth stamp, the founder's order of 1 January 2027: the whole system is judged, and one cost may be
        given up for the good of the whole; eighteenth stamp, 2 January 2027: the whole's own confidence, nothing
        silent, failures never rising, nothing counted twice): every cost read in one phase is read in every phase (a
        cost missing anywhere gives no verdict and the wire stays where it stood); a cost that moves in exact proportion
        to one already counted (its log one constant apart in every batch) is the same reading twice and counts once; the whole body better, its mean change over
        the costs counted (log scale: the geometric mean of the cost ratios) past the 0.5% floor and its own 95% upper
        bound below zero, against both references (the bound's error the mean of the costs' errors and its degrees of
        freedom the fewest among them, valid whatever the costs' correlation); a GAIN somewhere that Holm's correction
        keeps; failures never rising, the body's or any part's (any rise in the estimate refuses the step); no part LOSS
        beyond its cushion. A cost that worsens stays inside the body's band: the wall ends any trial that reaches it."""
        tau = math.log(1.0 + self.P["tol"])
        cush = math.log(1.0 + self.P["part_cushion"])
        sets = [{k for b in side for k in b} for pair in pairs for side in pair]
        union, inter = set.union(*sets), set.intersection(*sets)
        keys = sorted(inter)
        body, harm, ps, est, se, dfs, counted, copy_of = {}, [], {}, {}, {}, {}, [], {}
        gain, ok = False, True
        for k in sorted(union - inter):
            if not k.startswith("~"):
                harm.append("missing " + k)         # read in one phase, missing in another: no verdict
                ok = False
        for k in keys:
            if k.startswith("~"):
                continue
            ws = [welch([b.get(k) for b in ref], [b.get(k) for b in got]) for ref, got in pairs]
            ivs = [interval([b.get(k) for b in ref], [b.get(k) for b in got]) for ref, got in pairs]
            if any(iv is None for iv in ivs):
                harm.append("missing " + k)
                ok = False
                continue
            if ":" in k:
                if any(iv[1] > cush for iv in ivs) or (k.startswith("failed:") and any(iv[0] > 0.0 for iv in ivs)):
                    harm.append(k)
                    ok = False
                continue
            loss = any(iv[1] > 0.0 for iv in ivs)
            reading = "LOSS" if loss else ("GAIN" if all(iv[2] < 0.0 for iv in ivs) else "STEADY")
            body[k] = [reading] + [x for iv in ivs for x in (iv[1], iv[2])]
            if k == "failed" and any(iv[0] > 0.0 for iv in ivs):
                harm.append("failed rose")              # failures never rise, by any amount
                ok = False
            series = log_series(pairs, k)
            twin = next((j for j, c in counted if same_reading(series, c)), None)
            if twin is not None:
                copy_of[k] = twin                       # the same reading twice (e.g. energy copying machines): once
                continue
            counted.append((k, series))
            # better against both references: the larger of the two p-values (fifteenth stamp, the referee audit's finding F2)
            ps[k] = max(lower_p([b2.get(k) for b2 in ref], [b2.get(k) for b2 in got]) for ref, got in pairs)
            est[k] = [iv[0] for iv in ivs]
            se[k] = [math.sqrt(w[1]) for w in ws]
            dfs[k] = [w[2] for w in ws]
        # the whole body: the mean change over the costs counted, and its own 95% upper bound, against each reference
        whole, upper = [], []
        n = len(est)
        for j in range(len(pairs)):
            if n == 0:
                break
            m = 0.0
            e = 0.0
            df = None
            for k in est:
                m += est[k][j]
                e += se[k][j]
                df = dfs[k][j] if df is None else min(df, dfs[k][j])
            m = m / n
            e = e / n
            whole.append(m)
            upper.append(math.inf if math.isinf(e) else m + t95(df) * e)
        better = bool(whole) and all(w < -tau for w in whole) and all(u < 0.0 for u in upper)
        if not better:
            ok = False
        if whole:
            body["~whole"] = ["GAIN" if better else "STEADY"] + whole + upper
        # a GAIN stands only where Holm's correction across every body cost counted here also rejects "no better"
        passed = holm(ps)
        for k, r in body.items():
            if k.startswith("~"):
                continue
            if r[0] == "GAIN":
                if copy_of.get(k, k) in passed:         # a copy stands or falls with the cost it copies
                    gain = True
                else:
                    r[0] = "STEADY"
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
        wall = body_pos >= wall_line            # the body at its line
        walled = set()                          # the parts at their own line
        F = {}
        cost = {}
        work = float(s["work"])
        if work > 0.0:
            cost["~work"] = work
            cost["machines"] = float(s["nodes"]) / work
            cost["energy"] = float(s["power_w"]) / work
            # Optional measured resource totals for a window (seventeenth stamp, both twins): each becomes a body cost
            # per unit of work, "resource_<name>"; omitted on sensor streams that do not carry them.
            for name, value in sorted((s.get("resource_costs") or {}).items()):
                v = float(value)
                if name.isidentifier() and math.isfinite(v) and v > 0.0:
                    cost["resource_" + name] = v / work
        # the work offered, where the feed measures it apart from the work done (nineteenth stamp): the load the body
        # was given, so a step that gets more of it done is judged, never set aside as a load that moved
        ov = s.get("offered_work")
        if isinstance(ov, (int, float)) and not isinstance(ov, bool) and math.isfinite(float(ov)) and float(ov) > 0.0:
            cost["~offered"] = float(ov)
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
                walled.add(name)
            cost["speed:" + name] = p95
            cost["failed:" + name] = float(q["fail"]) + 0.001
        body_law = self.laws[BODY]
        calm = (not wall) and F_body < P["release"] and body_law.p < P["center"]
        had_trial = self.trial is not None

        def hit(i):
            return wall or self.ms[i]["part"] in walled

        if self.trial is not None and any(hit(m[0]) for m in self.trial["m"]):
            self._end(t, write, events, "wall")
        if wall:
            self.queue = []
        if wall or walled:
            for i in range(len(self.ms)):
                if self.depth[i] < 0 and hit(i):
                    self.refused[(i, self.depth[i])] = t + P["recheck_s"]
                    self.depth[i] += 1
                    self.judged[i] = t
                    write(i, self.depth[i])
                    events.append({"kind": "brake", "muscle": self.ms[i]["id"], "to": self.depth[i]})
        self._self_check(t, calm, events)
        if self.trial is not None:
            self._run_trial(t, cost, write, events)
        if not wall and not had_trial and self.trial is None:
            self._grant(t, F, F_body, calm, walled, events)

        return {"t": t, "p": body_law.p, "F": F_body, "wall": wall,
                "trial": self.ms[self.trial["m"][0][0]]["id"] if self.trial is not None else None,
                "writes": [[self.ms[i]["id"], d] for i, d in out_writes.items()], "events": events}

    def _self_check(self, t, calm, events):
        """Push without pull: calm held for alarm_s, a kept spend standing and no give-back tried in that time raise the
        alarm once a window, and every kept spend's recheck is brought forward to now."""
        P = self.P
        if not calm:
            self.calm_since = None
            return
        if self.calm_since is None:
            self.calm_since = t
        spent = [i for i in range(len(self.ms)) if self.depth[i] > 0]
        if (spent and t - self.calm_since >= P["alarm_s"] and t - self.last_give >= P["alarm_s"]
                and t - self.alarmed >= P["alarm_s"]):
            for i in spent:
                self.judged[i] = -math.inf
            self.alarmed = t
            events.append({"kind": "alarm", "what": "push without pull", "muscles": [self.ms[i]["id"] for i in spent]})

    def _ev(self, kind, tr, side=False):
        m = tr["m"]
        e = {"kind": kind, "muscle": self.ms[m[0][0]]["id"], "muscles": [self.ms[x[0]]["id"] for x in m]}
        if side:
            e["side"] = tr["side"]
        e["from"] = m[0][1]
        e["to"] = m[0][2]
        return e

    def _end(self, t, write, events, kind):
        """The trial ends unjudged: its steps undone if they stand, every wire's turn spent; at the wall, each moved
        step (not a recheck's) is refused until its recheck time."""
        tr = self.trial
        if tr["phase"] == "B":
            for m in tr["m"]:
                write(m[0], m[1])
        for m in tr["m"]:
            if kind == "wall" and m[3] != "recheck":
                self.refused[(m[0], m[2])] = t + self.P["recheck_s"]
            self.last_trial[m[0]] = t
        events.append(self._ev(kind, tr))
        self.trial = None

    def _run_trial(self, t, cost, write, events):
        P = self.P
        tr = self.trial
        span = tr["settle"] + P["limit"] * P["batches"] * P["batch_ticks"] * P["tick_s"]
        if t - tr["t0"] > span:
            self._end(t, write, events, "abandon")
            return
        if t < tr["t0"] + tr["settle"]:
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
            for m in tr["m"]:
                write(m[0], m[2])
            return
        if tr["phase"] == "B":
            tr["phase"], tr["t0"] = "A2", t
            for m in tr["m"]:
                write(m[0], m[1])
            return
        if not self.balanced(tr):
            # the load moved under the trial: B ran at a load outside the two A's (widened by the 2% verdict), so the
            # reaction cannot be told from the load's; the steps are not judged, the wires stay where they stood
            self._end(t, write, events, "load moved")
            return
        mem = tr["m"]
        if tr["side"] == "recheck":
            # the kept steps (A, before and after) against one step back each (B): still paying, together?
            stays, body, harm = self.judge([(tr["B"], tr["A1"]), (tr["B"], tr["A2"])])
            if stays:
                for m in mem:
                    self.judged[m[0]] = t
                kind = "step stays"
            elif len(mem) == 1:
                i, d0, d1 = mem[0][0], mem[0][1], mem[0][2]
                self.refused[(i, d0)] = t + P["recheck_s"]
                self.depth[i] = d1
                self.judged[i] = t
                write(i, d1)
                kind = "pulled back"
            else:
                kind = "split"
        else:
            keep, body, harm = self.judge([(tr["A1"], tr["B"]), (tr["A2"], tr["B"])])
            if keep:
                for m in mem:
                    self.depth[m[0]] = m[2]
                    self.judged[m[0]] = t
                    write(m[0], m[2])
                kind = "keep"
            elif len(mem) == 1:
                self.refused[(mem[0][0], mem[0][2])] = t + P["recheck_s"]
                kind = "refuse"
            else:
                kind = "split"
        if kind == "split":
            # the whole did not pay: each half is tried again on its own, the first half first, before anything new
            h = (len(mem) + 1) // 2
            self.queue = [mem[:h], mem[h:]] + self.queue
        self._clock(tr)
        e = self._ev(kind, tr)
        e["body"] = body
        e["harm"] = harm
        events.append(e)
        for m in mem:
            self.last_trial[m[0]] = t
        self.trial = None

    def _clock(self, tr):
        """Each wire's own clock. B and A2 are each read in two halves; a body cost that still moved between the halves
        (its 95% interval clear of zero) means the reaction outlasted the settling time, and every wire of the trial waits
        twice as long next time; a trial whose halves agree everywhere lets each of its wires wait half as long. Never
        below the floor, never above the cap. A fast wire's trial shortens to its own speed; a slow one's lengthens until
        its reaction is inside the wait, so the measurement reads the reaction, not its start."""
        P = self.P
        moving = False
        for ph in ("B", "A2"):
            xs = tr[ph]
            h = len(xs) // 2
            for k in sorted({k for b in xs for k in b}):
                if k.startswith("~") or ":" in k:
                    continue
                # the drift check errs toward "still moving" (a longer wait is the safe side): the fixed 1.96, not t
                iv = interval([b.get(k) for b in xs[:h]], [b.get(k) for b in xs[h:]], z=Z95)
                if iv is not None and (iv[1] > 0.0 or iv[2] < 0.0):
                    moving = True
        st = tr["settle"]
        for m in tr["m"]:
            i = m[0]
            if moving:
                self.settle[i] = max(self.settle[i], min(float(P["settle_cap_s"]), 2.0 * st))
            else:
                self.settle[i] = min(self.settle[i], max(float(P["settle_floor_s"]), 0.5 * st))

    def balanced(self, tr):
        """B's mean load inside the span of the two A's, widened by the allowance on each side; False if a phase read
        none. The load is the work offered where every batch of the trial measured it (nineteenth stamp), else the work
        done: with the work done alone, a step that finished more than the allowance more work read as a load that
        moved and was never judged."""
        phases = [tr[ph] for ph in ("A1", "B", "A2")]
        key = "~offered" if all(xs and all("~offered" in b for b in xs) for xs in phases) else "~work"
        w = []
        for ph in ("A1", "B", "A2"):
            xs = [b[key] for b in tr[ph] if key in b]
            if not xs:
                return False
            w.append(_mean(xs))
        lo = min(w[0], w[2]) * (1.0 - self.P["allow"])
        hi = max(w[0], w[2]) * (1.0 + self.P["allow"])
        return lo <= w[1] <= hi

    def _force(self, i, F, F_body):
        part = self.ms[i]["part"]
        return F_body if part == BODY else F.get(part, F_body)

    def _grant(self, t, F, F_body, calm, walled, events):
        P = self.P

        def still(m):
            # a queued step is tried only while it still stands where it was proposed and its side is still asked for
            i, d0, d1, side = m
            if self.depth[i] != d0 or self.ms[i]["part"] in walled:
                return False
            if side == "recheck":
                return not (d0 > 0 and not calm)
            if self.refused.get((i, d1), -math.inf) > t:
                return False
            f = self._force(i, F, F_body)
            return f > 0.0 if side == "spend" else (calm and f < 0.0)

        cap = max(1, int(len(self.ms) * OFF_SHARE))          # the guard's limit on muscles away from native
        away = [sum(1 for d in self.depth if d != 0)]

        def room(i, d1):
            # a step that takes a native muscle away from native fits only while the count stays within the limit
            if self.depth[i] != 0 or d1 == 0:
                return True
            if away[0] >= cap:
                return False
            away[0] += 1
            return True

        mem = []
        while self.queue and not mem:                        # the halves of a whole the body refused come first
            mem = [m for m in self.queue.pop(0) if still(m) and room(m[0], m[2])]
        if not mem:                                          # then every kept step due its recheck, together
            for i in range(len(self.ms)):
                d = self.depth[i]
                if d == 0 or t - self.judged[i] < P["recheck_s"] or self.ms[i]["part"] in walled:
                    continue
                if d > 0 and not calm:                       # stepping a spend back gives capacity back: calm only
                    continue
                mem.append([i, d, d - (1 if d > 0 else -1), "recheck"])
        if not mem:                                          # then each silo's own loudest wire, all at once
            best = {}
            for i in range(len(self.ms)):
                mu = self.ms[i]
                if mu["part"] in walled:
                    continue
                f = self._force(i, F, F_body)
                d = self.depth[i]
                cand = None
                if f > 0.0 and d >= 0 and d < mu["max_more"] and self.refused.get((i, d + 1), -math.inf) <= t:
                    cand = (f, "spend", d + 1)
                elif calm and f < 0.0 and d <= 0 and -d < mu["max_less"] and self.refused.get((i, d - 1), -math.inf) <= t:
                    cand = (-f, "give-back", d - 1)
                if cand is None:
                    continue
                silo = mu.get("silo") or mu["id"]
                b = best.get(silo)
                if b is None or cand[0] > b[0] or (cand[0] == b[0] and self.last_trial[i] < b[1]):
                    best[silo] = (cand[0], self.last_trial[i], i, cand[1], cand[2])
            # loudest first (then the one tried longest ago, then the table's order) while the guard's limit has room
            picks = [b for b in sorted(best.values(), key=lambda b: (-b[0], b[1], b[2])) if room(b[2], b[4])]
            mem = sorted([b[2], self.depth[b[2]], b[4], b[3]] for b in picks)
        if not mem:
            return
        sides = {m[3] for m in mem}
        side = mem[0][3] if len(sides) == 1 else "mixed"
        if any(m[3] == "give-back" or (m[3] == "recheck" and m[1] > 0) for m in mem):
            self.last_give = t                  # a step giving capacity back is tried
        st = float(max(self.settle[m[0]] for m in mem))    # the slowest wire's own wait: every reaction inside it
        self.trial = {"m": mem, "side": side, "phase": "A1", "t0": t, "settle": st, "batch": [], "A1": [], "B": [],
                      "A2": []}
        e = self._ev("trial", self.trial, side=True)
        e["settle"] = st
        events.append(e)


def main(argv=None):
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted(argv):
        print(N.NOTICE)
        return 0
    ap = argparse.ArgumentParser(description="the omni-v28 brain: senses in, decisions out (one JSON line each)")
    ap.add_argument("--config", required=True, help='{"params": {...}, "muscles": [{"id", "part", "silo", "max_more", "max_less"}]}')
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.config).read_text())
    try:
        brain = Brain(cfg["muscles"], cfg.get("params"))
    except ValueError as e:                     # a locked number of the rule set to another value: refused
        print(e, file=sys.stderr)
        return 2
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if line:
            out.write(dump(brain.tick(json.loads(line))) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
