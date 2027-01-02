# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring, commissioning (nineteenth stamp): which of a system's levers move its body, and how they act together.

One mechanism for every system. A plug gives it three hands and nothing else: read a lever, write a lever (the system
may refuse), and measure the body for a window (the work done and its cost, both positive). The mechanism:

  screen   every lever of a kind it may touch, one notch each way (notches below), native, notch, native, repeated;
           a lever is kept only where its change clears the noise (the 95% interval of its repeats excludes zero); a
           sham (native, native, native) shows the machine's own noise beside every row and decides nothing
  pairs    among the levers that moved most, every pair set both, one, the other and neither, in the order
           00 10 01 11 11 01 10 00 (a steady drift cancels); the interaction Y11 - Y10 - Y01 + Y00 on the log scale,
           with its 95% interval, says whether the two help each other, get in each other's way or act apart
  one      a lever is written only if it still holds what Omni last left there; found otherwise, someone else holds
  writer   it: the mechanism stops and overwrites nothing (Foreign)
  back     every lever is handed back to its original value, read back equal, before the mechanism returns

Safety kinds are never screened (the plug names each lever's kind; only SCREEN_KINDS are touched); a memory setting
is only raised, never lowered and never from 0 ("no limit"). Limit, stated: a pair that does nothing unless both move
is not seen by the one-at-a-time screen, which keeps only levers that move alone (the pair test then runs among those).
It decides which levers are worth wiring; whether a step is kept in the running body stays the brain's verdict.

The plugs: tools/lever_audit_v28.py (any server speaking the Redis protocol), omni_v28/commission_kube.py (a field of
a Kubernetes object, written with a JSON patch that first tests the value it expects).
"""
from __future__ import annotations

import csv
import math
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omnicompass.student_t import t95  # noqa: E402


def num(v):
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


# a time value as a program takes it ("30s", "500ms", "2m", "1h"; the twenty-second stamp): its number and its unit, read
# as written (case kept: "1M" is a size, never a minute); a number with the same suffix steps like a number
DURATION = re.compile(r"^(\d+(?:\.\d+)?)(ms|s|m|h)$")


def magnitude(v):
    """(number, unit): a plain number with unit "", a time value with its own; (None, None) for anything else."""
    x = num(v)
    if x is not None:
        return x, ""
    d = DURATION.match(str(v).strip())
    return (float(d.group(1)), d.group(2)) if d else (None, None)


def _with_unit(x, unit):
    return (str(int(x)) if float(x).is_integer() else repr(x)) + unit


SCREEN_KINDS = ("threads", "batching", "pacing", "layout", "memory")   # protection, measuring and the NEVER kinds: never


class Foreign(RuntimeError):
    """A lever found at a value Omni did not write: someone else holds it; the screen stops and overwrites nothing."""


class HandBack(Foreign):
    """Omni's own value could not be handed back (the twenty-fifth stamp, shown by building the C++ twin): the system
    refused the write back to the lever's original and the lever still holds the value Omni wrote, named here. Never
    someone else's value; the mechanism stops and says so, and the operator hands it back. A Foreign: every caller that
    stops on someone else's lever stops on this too, and names it apart."""


class Stopped(RuntimeError):
    """The master switch went OFF: nothing new is tried, every lever already moved is handed back first."""


def notches(value, kind, envelope=None):
    """The neighbours of a setting's value, one step each way: a switch flipped; a small count one up and one down; a
    larger count or a fraction doubled and halved. A memory setting is only raised, never lowered (that evicts data), never
    from 0 (0 means no limit), and only inside an envelope the operator declared for it (the outside audit's finding 3:
    more memory for Omni alone is the unequal-allowance mistake); no envelope, no memory step. The server itself refuses
    a value out of its range; no bound is guessed."""
    s = str(value).strip().lower()
    if s in ("yes", "no"):
        return [] if kind == "memory" else ["no" if s == "yes" else "yes"]
    v = num(value)
    d = DURATION.match(str(value).strip()) if v is None and kind != "memory" else None
    if d:                                       # a time value: doubled and halved in its own unit, never below one of it
        t, unit = float(d.group(1)), d.group(2)
        if t <= 0.0:
            return []
        return [_with_unit(t * 2.0, unit)] + ([_with_unit(t / 2.0, unit)] if t >= 2.0 else [])
    if v is None or not math.isfinite(v):
        return []
    if kind == "memory":
        cap = num(envelope) if envelope is not None else None
        if v <= 0 or cap is None or cap <= v:
            return []
        t = min(v * 2.0, cap)
        return [str(int(t)) if float(t).is_integer() else repr(t)]
    if float(v).is_integer():
        n = int(v)
        if n < 8:
            return [str(n + 1)] + ([str(n - 1)] if n >= 1 else [])
        return [str(n * 2), str(n // 2)]
    return [repr(v * 2.0), repr(v / 2.0)]


def good(m):
    """A reading the mechanism may use: work and cost both present, finite and above zero; anything else is missing."""
    return bool(m) and all(isinstance(m.get(k), (int, float)) and math.isfinite(m[k]) and m[k] > 0.0
                           for k in ("work", "cost"))


def interval_of(xs):
    """(mean, low, high) of repeated effects on the log scale, Student's t at n - 1; None below two repeats."""
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    sd = (sum((x - m) ** 2 for x in xs) / (n - 1)) ** 0.5
    h = t95(n - 1) * sd / n ** 0.5
    return (m, m - h, m + h)


def clears(iv):
    return iv is not None and (iv[1] > 0.0 or iv[2] < 0.0)


def set_lever(read, write, lever, expect, value, stop=None):
    """Write one lever only if it still holds what Omni last left there (one writer); True if the server took it. The
    plug's write is given the value Omni expects, so a plug that can (Kubernetes) tests it at the source in the same
    write; a write refused because the lever moved underneath is someone else's lever (Foreign), never a retry. stop:
    given for a move (never for a hand-back), the master switch read at the moment of the write (the outside audit's
    second pass, finding 2)."""
    if str(read(lever)) != str(expect):
        raise Foreign(lever)
    if stop and stop():
        raise Stopped(lever)
    if not write(lever, value, expect):
        now = str(read(lever))
        if now not in (str(expect), str(value)):
            raise Foreign(lever)
        return False
    return str(read(lever)) == str(value)


def hand_back(read, write, lever, at, original):
    """Omni's value (at) back to the lever's original, proved by reading it back. Taken though reported refused: back.
    Refused, the lever still at Omni's value: HandBack, naming it. Anything else: someone else's value (Foreign)."""
    if set_lever(read, write, lever, at, original):
        return
    now = str(read(lever))
    if now == str(original):
        return
    if now == str(at):
        raise HandBack(f"{lever} (held at {at})")
    raise Foreign(lever)


def screen_lever(read, write, measure, lever, original, notch, reps, stop=None):
    """Native, the notch, native, reps times; the notch's change in work and cost against the mean of its two natives.
    A repeat with a reading missing is counted, and any missing reading leaves the lever without a verdict (the outside
    audit's finding 4: nothing is dropped). The master switch is read before every move; OFF, the notch is handed back
    first and then the screen stops (finding 2: stopping never blocks the hand-back)."""
    d = {"work": [], "cost": []}
    missing = 0
    for _ in range(reps):
        if stop and stop():
            raise Stopped(lever)
        a1 = measure()
        if not set_lever(read, write, lever, original, notch, stop):
            now = str(read(lever))
            if now == str(notch):                  # reported refused yet taken: handed back from the notch Omni wrote
                hand_back(read, write, lever, notch, original)
            elif now != str(original):             # neither: someone else's value, never written over
                raise Foreign(lever)
            return {"lever": lever, "notch": notch, "refused": True}
        try:
            b = measure()
        finally:
            hand_back(read, write, lever, notch, original)
        if stop and stop():
            raise Stopped(lever)
        a2 = measure()
        if not (good(a1) and good(b) and good(a2)):
            missing += 1
            continue
        for g in d:
            d[g].append(math.log(b[g]) - (math.log(a1[g]) + math.log(a2[g])) / 2.0)
    work, cost = interval_of(d["work"]), interval_of(d["cost"])
    ok = missing == 0
    return {"lever": lever, "notch": notch, "refused": False, "repeats": len(d["work"]), "missing": missing,
            "work": work, "cost": cost, "moved": ok and (clears(work) or clears(cost)),
            "better": ok and bool(work and cost and ((work[1] > 0.0 and cost[2] < math.log(1.02)) or
                                                     (cost[2] < 0.0 and work[1] > -math.log(1.02))))}


def pair_test(read, write, measure, a, b, reps, stop=None):
    """Both, one, the other, neither, in the order 00 10 01 11 11 01 10 00 (a fold-over: a steady drift cancels), reps
    times. On the log scale: each lever's own effect and the interaction Y11 - Y10 - Y01 + Y00 with its 95% interval."""
    (la, oa, na), (lb, ob, nb) = a, b
    order = ["00", "10", "01", "11", "11", "01", "10", "00"]
    cur = {la: oa, lb: ob}
    rows = {"work": {"A": [], "B": [], "I": []}, "cost": {"A": [], "B": [], "I": []}}
    missing = 0
    try:
        for _ in range(reps):
            y = {st: {"work": [], "cost": []} for st in ("00", "10", "01", "11")}
            for st in order:
                for lever, on, orig, notch in ((la, st[0], oa, na), (lb, st[1], ob, nb)):
                    want = notch if on == "1" else orig
                    if cur[lever] != want:
                        if not set_lever(read, write, lever, cur[lever], want, stop if want != orig else None):
                            # the twenty-fifth stamp, shown by building the C++ twin: a write reported refused yet taken is
                            # Omni's own and handed back below, as the screen of one lever hands it back
                            now = str(read(lever))
                            if now == str(want):
                                cur[lever] = want
                            elif now != str(cur[lever]):       # neither: someone else's value, never written over
                                raise Foreign(lever)
                            return {"pair": [la, lb], "refused": True}
                        cur[lever] = want
                g = measure()
                if good(g):
                    for k in ("work", "cost"):
                        y[st][k].append(math.log(g[k]))
                else:
                    missing += 1
            if any(not y[st]["work"] for st in y):
                continue
            for k in ("work", "cost"):
                m = {st: sum(y[st][k]) / len(y[st][k]) for st in y}
                rows[k]["A"].append((m["10"] + m["11"] - m["00"] - m["01"]) / 2.0)
                rows[k]["B"].append((m["01"] + m["11"] - m["00"] - m["10"]) / 2.0)
                rows[k]["I"].append(m["11"] - m["10"] - m["01"] + m["00"])
    finally:
        # every lever handed back on its own: one held by someone else never leaves the other moved (the outside
        # audit's second pass, finding 3); those that could not be handed back are named after all were tried
        held, back = [], False
        for lever, orig in ((la, oa), (lb, ob)):
            if cur[lever] != orig:
                try:
                    hand_back(read, write, lever, cur[lever], orig)
                    cur[lever] = orig
                except HandBack as e:
                    held.append(str(e))
                    back = True
                except Foreign:
                    held.append(lever)
        if held:
            raise (HandBack if back else Foreign)(",".join(held))
    out = {"pair": [la, lb], "notches": [na, nb], "from": [oa, ob], "refused": False, "missing": missing}
    for k in ("work", "cost"):
        out[k] = {e: interval_of(v) for e, v in rows[k].items()}
    if missing:
        out["together"] = "no verdict: a reading was missing"
        return out
    iw, ic = out["work"]["I"], out["cost"]["I"]
    helps = (iw and iw[1] > 0.0) or (ic and ic[2] < 0.0)
    hurts = (iw and iw[2] < 0.0) or (ic and ic[1] > 0.0)
    out["together"] = ("the runs disagree" if helps and hurts else "help each other" if helps else
                       "get in each other's way" if hurts else "act apart (no interaction beyond the noise)")
    return out


ENGINE_FILES = ("omni_v28/commission.py", "omni_v28/commission_kube.py", "omni_v28/commission_host.py",
                "omni_v28/guard.py", "tools/selfwire_v28.py", "tools/commission_v28.py")


def engine_sealed(root=None):
    """(the engine's digest, the commissioning files that differ from it): a run of an engine whose commissioning code
    is not the sealed one is refused, and every report names the engine that made it."""
    import hashlib
    import json
    root = Path(root) if root else Path(__file__).resolve().parents[1]
    fp = json.loads((root / "OMNI_V28.json").read_text())
    bad = [f for f in ENGINE_FILES
           if not (root / f).exists() or hashlib.sha256((root / f).read_bytes()).hexdigest() != fp["files"].get(f)]
    return fp.get("digest", ""), bad


def within(x, value):
    """A value inside what the operator declared for the lever: a memory setting only raised, and only up to its
    envelope (none declared: not at all); any lever with an envelope never above it, with a floor never below it."""
    (v, unit), base = magnitude(value), num(x.get("value"))
    if v is not None and not math.isfinite(v):
        return False                                   # an infinite or undefined value is never written
    if x.get("kind") == "memory":
        v = num(value)
        cap = num(x.get("envelope")) if x.get("envelope") is not None else None
        return v is not None and base is not None and cap is not None and base < v <= cap
    for bound, above in (("envelope", True), ("floor", False)):
        if x.get(bound) is not None:                   # held in the same unit only: a bound in another is no bound read
            b, bunit = magnitude(x[bound])
            if v is None or b is None or unit != bunit or (v > b if above else v < b):
                return False
    return True


def screen(levers, read, write, measure, reps, pairs_k, only=None, kinds=SCREEN_KINDS, stop=None, atomic=True,
           exclusive=False, deadline=None, clock=time.time):
    """Step 7 and 8 over the audited levers: every live lever of a kind it may touch, each notch; then the pairs. only:
    a pattern naming the levers to screen (a shorter run); None screens every lever it may touch. kinds: the kinds the
    plug allows (a Kubernetes plug names its own: capacity, pacing, size). stop: the master switch, read before every move.
    The pairs: the levers that moved most, then, while there is room under pairs_k, levers that moved nothing alone (the
    outside audit's finding 5: two levers may act only together), each at the notch that moved it most, else its first
    ("more") notch.
    atomic: whether the plug tests the expected value at the source in the same write (Kubernetes does; a Linux control
    group's files, a card's tool and the Redis protocol do not). A plug that does not is used only where the operator
    grants the mechanism sole control of those levers (exclusive); otherwise the mechanism abstains and writes nothing
    (the outside audit's second pass, finding 1: a check just before the write can still overwrite another writer).
    Every write is held to the lever's declared envelope at the point of writing, the trial values a plug names
    included (finding 4); a hand-back to the lever's own value is always allowed.
    deadline (the twenty-third stamp): the time after which no new try is started; each try already begun runs to its
    end and hands back, so commissioning is never cut off mid-try; the tries not started are named (untried)."""
    if not atomic and not exclusive:
        return {"refused": "this plug cannot test the value at the source in the same write; without sole control "
                           "granted by the operator (exclusive) the mechanism abstains and writes nothing",
                "screened": [], "sham": {}, "moved": [], "pairs": []}
    spec = {x["lever"]: x for x in levers}
    inner = write

    def write(lever, value, expect=None):              # noqa: F811  (the envelope, at the point of every write)
        x = spec.get(lever)
        if x is not None and str(value) != str(x["value"]) and not within(x, value):
            return False
        return inner(lever, value, expect)

    rows, untried = [], []

    def late():
        return deadline is not None and clock() > deadline

    for x in levers:
        if not x.get("live") or x["kind"] not in kinds:
            continue
        if only and not re.search(only, x["lever"]):
            continue
        for notch in (x.get("notches") or notches(x["value"], x["kind"], x.get("envelope"))):
            if str(notch) == str(x["value"]):           # a trial value the lever already holds: nothing to try
                rows.append({"lever": x["lever"], "notch": notch, "refused": True,
                             "why": "the lever already holds it: nothing to try"})
                continue
            if not within(x, notch):
                rows.append({"lever": x["lever"], "notch": notch, "refused": True,
                             "why": "outside the envelope declared for this lever"})
                continue
            if late():
                untried.append({"lever": x["lever"], "notch": notch})
                continue
            rows.append(screen_lever(read, write, measure, x["lever"], x["value"], notch, reps, stop))
    # the sham: the machine's own noise, native against native, reported beside every lever (it decides nothing)
    sham = {"work": [], "cost": []}
    for _ in range(0 if late() else reps):
        a1, b, a2 = measure(), measure(), measure()
        if good(a1) and good(b) and good(a2):
            for g in sham:
                sham[g].append(math.log(b[g]) - (math.log(a1[g]) + math.log(a2[g])) / 2.0)

    def size(r_):
        return max(abs(r_["work"][0]) if r_.get("work") else 0.0, abs(r_["cost"][0]) if r_.get("cost") else 0.0)

    moved, still = {}, {}
    for r_ in rows:
        if r_.get("refused"):
            continue
        box = moved if r_.get("moved") else still
        if r_["lever"] not in box or size(r_) > box[r_["lever"]][0]:
            box[r_["lever"]] = (size(r_), r_["notch"])
    for lv in moved:
        still.pop(lv, None)
    first = {}
    for r_ in rows:                                  # an unmoved lever goes into the pairs at its first notch
        if not r_.get("refused") and r_["lever"] not in moved:
            first.setdefault(r_["lever"], r_["notch"])
    orig = {x["lever"]: x["value"] for x in levers}
    top = sorted(moved, key=lambda k: -moved[k][0])[:pairs_k]
    top += [k for k in sorted(still) if k not in top][:max(0, pairs_k - len(top))]
    notch_of = {k: (moved[k][1] if k in moved else first[k]) for k in top}
    pair_rows = []
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            a, b = top[i], top[j]
            if late():
                untried.append({"pair": [a, b]})
                continue
            pair_rows.append(pair_test(read, write, measure, (a, orig[a], notch_of[a]), (b, orig[b], notch_of[b]), reps,
                                       stop))
    helping = [p for p in pair_rows if not p.get("refused") and p.get("together") == "help each other"]
    return {"screened": rows, "sham": {g: interval_of(v) for g, v in sham.items()},
            "moved": sorted(moved), "pairs": pair_rows, "together": [p["pair"] for p in helping], "untried": untried}


def feed_window(path, seconds, cost="nodes", sleep=time.sleep):
    """The body over one window, from the governor's feed (a CSV the feed appends a row to every tick): the rows added
    while the window ran; the work their mean, the cost the sum of the cost column over the sum of the work (machines
    per unit of work by default; a measured column, e.g. resource_cpu_seconds or power_w, where the feed has one). Nothing
    is dropped (the outside audit's finding 4): a row that burned the cost doing no work counts its cost; a row with a
    reading missing, or a window with no rows or no work at all, gives no reading (None), and the trial has no verdict."""
    path = Path(path)
    n0 = sum(1 for _ in path.open()) if path.exists() else 0
    sleep(seconds)
    with path.open() as f:
        rows = list(csv.DictReader(f))[max(0, n0 - 1):]
    if not rows:
        return None
    w = c = 0.0
    for r in rows:
        try:
            wk, ck = float(r["work"]), float(r[cost])
        except (KeyError, TypeError, ValueError):
            return None
        if not (math.isfinite(wk) and math.isfinite(ck)) or wk < 0.0 or ck < 0.0:
            return None
        w += wk
        c += ck
    if w <= 0.0 or c <= 0.0:
        return None
    return {"work": w / len(rows), "cost": c / w}
