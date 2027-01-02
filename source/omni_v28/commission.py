# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Unsealed V28 commissioning hardening candidate. Model/isolated trial logic:
validate declared steps, compare expected values, stop before new interventions,
attempt every independently owned restoration, and report unresolved ownership.
Pair-only observations remain grouped candidates, not individual runtime authority.
The legacy live CLI is inventory-only pending actual qualified evidence and
authority. No general CAS or guarantee of physical gain is implied.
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
        x = float(str(v).strip())
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


SCREEN_KINDS = ("threads", "batching", "pacing", "layout", "memory")   # protection, measuring and the NEVER kinds: never


class Foreign(RuntimeError):
    """A lever found at a value Omni did not write: someone else holds it; the screen stops and overwrites nothing."""


class RestorationUnverified(Foreign):
    """One or more settings may remain changed; never claim successful restoration."""
    def __init__(self, failures):
        self.failures = failures
        super().__init__(str(failures))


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
    if v is None:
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
    """Expected value is fixed; never rebase a refused write onto a fresh value."""
    if str(read(lever)) != str(expect):
        raise Foreign(lever)
    if stop and stop():
        raise Stopped(lever)
    try:
        ok = write(lever, value, expect)
    except BaseException as exc:
        raise RestorationUnverified({lever: "write outcome uncertain; inspect isolated rig"}) from exc
    now = str(read(lever))
    if not ok:
        if now != str(expect):
            raise RestorationUnverified({lever: "refused write with changed readback; no overwrite"})
        return False
    if now != str(value):
        raise RestorationUnverified({lever: "accepted write readback differs; no overwrite"})
    return True


def restore(read, write, owned, originals):
    """Try every independently owned setting; aggregate failures, never rebase."""
    failures = {}
    for lever, current in reversed(list(owned.items())):
        if str(current) == str(originals[lever]):
            continue
        try:
            if not set_lever(read, write, lever, current, originals[lever]):
                failures[lever] = "restore refused"
        except BaseException as exc:
            failures[lever] = f"{type(exc).__name__}: {exc}"
    if failures:
        raise RestorationUnverified(failures)


def admissible_notches(x):
    """Every explicit notch also passes bounds; no memory bypass."""
    current = num(x["value"])
    cap = num(x.get("envelope"))
    low, high = num(x.get("low")), num(x.get("high"))
    proposed = x["notches"] if "notches" in x else notches(x["value"], x["kind"], x.get("envelope"))
    out = []
    for raw in proposed:
        v = num(raw)
        if x["kind"] == "memory" and (v is None or current is None or cap is None or not 0 < current < v <= cap):
            continue
        if ("low" in x or "high" in x) and (v is None or current is None or low is None or high is None or not low <= current <= high or not low <= v <= high):
            continue
        if v is None and str(raw).lower() not in ("yes", "no", "true", "false"):
            continue
        if str(raw) != str(x["value"]) and raw not in out:
            out.append(raw)
    return out


def valid_measurement(g):
    return isinstance(g, dict) and all(num(g.get(k)) is not None and float(g[k]) > 0 for k in ("work", "cost"))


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
        if not valid_measurement(a1):
            missing += 1
            continue
        if not set_lever(read, write, lever, original, notch, stop):
            return {"lever": lever, "notch": notch, "refused": True}
        try:
            b = measure()
        finally:
            restore(read, write, {lever: notch}, {lever: original})
        if stop and stop():
            raise Stopped(lever)
        a2 = measure()
        if not all(valid_measurement(g) for g in (a1,b,a2)):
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
                    if cur[lever] != want and want != orig and stop and stop():
                        raise Stopped(lever)
                    if cur[lever] != want:
                        if not set_lever(read, write, lever, cur[lever], want, stop if want != orig else None):
                            return {"pair": [la, lb], "refused": True}
                        cur[lever] = want
                g = measure()
                if valid_measurement(g):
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
        restore(read, write, cur, {la: oa, lb: ob})
    out = {"pair": [la, lb], "notches": [na, nb], "refused": False, "missing": missing}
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


def screen(levers, read, write, measure, reps, pairs_k, only=None, kinds=SCREEN_KINDS, stop=None):
    """Step 7 and 8 over the audited levers: every live lever of a kind it may touch, each notch; then the pairs. only:
    a pattern naming the levers to screen (a shorter run); None screens every lever it may touch. kinds: the kinds the
    plug allows (a Kubernetes plug names its own: capacity, pacing, size). stop: the master switch, read before every move.
    The pairs: the levers that moved most, then, while there is room under pairs_k, levers that moved nothing alone (the
    outside audit's finding 5: two levers may act only together), each at the notch that moved it most, else its first
    ("more") notch."""
    rows = []
    for x in levers:
        if not x.get("live") or x["kind"] not in kinds:
            continue
        if only and not re.search(only, x["lever"]):
            continue
        for notch in admissible_notches(x):
            rows.append(screen_lever(read, write, measure, x["lever"], x["value"], notch, reps, stop))
    # the sham: the machine's own noise, native against native, reported beside every lever (it decides nothing)
    sham = {"work": [], "cost": []}
    for _ in range(reps):
        a1, b, a2 = measure(), measure(), measure()
        if all(valid_measurement(g) for g in (a1,b,a2)):
            for g in sham:
                sham[g].append(math.log(b[g]) - (math.log(a1[g]) + math.log(a2[g])) / 2.0)

    def size(r_):
        return max(abs(r_["work"][0]) if r_.get("work") else 0.0, abs(r_["cost"][0]) if r_.get("cost") else 0.0)

    moved, still = {}, {}
    for r_ in rows:
        if r_.get("refused") or r_.get("missing"):
            continue
        box = moved if r_.get("moved") else still
        if r_["lever"] not in box or size(r_) > box[r_["lever"]][0]:
            box[r_["lever"]] = (size(r_), r_["notch"])
    for lv in moved:
        still.pop(lv, None)
    first = {}
    for r_ in rows:                                  # an unmoved lever goes into the pairs at its first notch
        if not r_.get("refused") and not r_.get("missing") and r_["lever"] not in moved:
            first.setdefault(r_["lever"], r_["notch"])
    orig = {x["lever"]: x["value"] for x in levers}
    top = sorted(moved, key=lambda k: -moved[k][0])[:pairs_k]
    top += [k for k in sorted(still) if k not in top][:max(0, pairs_k - len(top))]
    notch_of = {k: (moved[k][1] if k in moved else first[k]) for k in top}
    pair_rows = []
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            a, b = top[i], top[j]
            pair_rows.append(pair_test(read, write, measure, (a, orig[a], notch_of[a]), (b, orig[b], notch_of[b]), reps,
                                       stop))
    joint = [dict(pair=p["pair"], notches=p["notches"], status="requires_atomic_group_governor")
             for p in pair_rows if p.get("together") == "help each other" and not p.get("missing")
             and any(k not in moved for k in p["pair"])]
    return {"screened": rows, "sham": {g: interval_of(v) for g, v in sham.items()},
            "moved": sorted(moved), "pairs": pair_rows, "joint_candidates": joint,
            "joint_execution": "not_qualified", "eligible_pair_controls": len(moved | still),
            "pair_controls_tested": top}


def feed_window(path, seconds, cost="nodes", sleep=time.sleep):
    """The body over one window, from the governor's feed (a CSV the feed appends a row to every tick): the rows added
    while the window ran; the work their mean, the cost the sum of the cost column over the sum of the work (machines
    per unit of work by default; a measured column, e.g. resource_cpu_seconds or power_w, where the feed has one). Nothing
    is dropped (the outside audit's finding 4): a row that burned the cost doing no work counts its cost; a row with a
    reading missing, or a window with no rows or no work at all, gives no reading (None), and the trial has no verdict."""
    path = Path(path)
    n0 = 0
    if path.exists():
        with path.open() as f:
            n0 = sum(1 for _ in f)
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
