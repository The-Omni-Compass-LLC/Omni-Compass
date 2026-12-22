# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Machine-checked properties of the mechanism (class Formal): each rule below is written as the code writes it and handed
to the Z3 solver with the rule's opposite; "PROVED" means the solver showed no input of any size makes the opposite true,
"COUNTEREXAMPLE" means it found one, and prints it. Inputs are left free over every real value the code allows; Python's
rounding to a whole step is left free inside half a step either way, so a proof holds for any rounding; tanh is left free
but for what every tanh obeys (it lies strictly between -1 and 1, keeps the sign of its argument and never decreases).

  the compass law      omnicompass/compass_law.py CompassLaw.force, and its C++ twin cpp/src/compass_law.cpp
  the chip decision    omni_controller/gpu_compass.py GpuCompass.step (the clock ceiling and the power limit it decides),
                       and the C++ chip agent cpp/agent/src/agent.cpp, held equal to it by tests/test_cpp_gpu_agent.py
  the verdict          omnicompass/verdict.py Verdict.tick, and its C++ twin cpp/src/verdict.cpp

  python3 tools/formal_checks.py            print the table (needs the z3-solver package)
  python3 tools/formal_checks.py --json F   also write it as JSON
"""
from __future__ import annotations

import argparse
import json
import sys

try:
    import z3
except ImportError:                       # the checks need the solver; without it they say so and stop
    z3 = None


def tanh_free(s):
    """A free function standing for tanh, with what every tanh obeys."""
    T = z3.Function("tanh", z3.RealSort(), z3.RealSort())
    x, y = z3.Reals("tx ty")
    s.add(z3.ForAll([x], z3.And(T(x) > -1, T(x) < 1)))
    s.add(z3.ForAll([x], z3.And(z3.Implies(x > 0, T(x) > 0), z3.Implies(x < 0, T(x) < 0), z3.Implies(x == 0, T(x) == 0))))
    s.add(z3.ForAll([x, y], z3.Implies(x <= y, T(x) <= T(y))))
    return T


def prove(name, where, build):
    """build(solver) adds the code's rule and the property's opposite; unsat is a proof."""
    s = z3.Solver()
    s.set("timeout", 60000)
    build(s)
    r = s.check()
    if r == z3.unsat:
        return {"property": name, "where": where, "result": "PROVED"}
    if r == z3.sat:
        m = s.model()
        ex = {str(d): str(m[d]) for d in m.decls() if d.arity() == 0}
        return {"property": name, "where": where, "result": "COUNTEREXAMPLE", "example": ex}
    return {"property": name, "where": where, "result": "UNDECIDED (solver timeout)"}


# ---- the compass law (CompassLaw.force) ---------------------------------------------------------------------------------
def law(s, concrete=False):
    p, c, cush, v, kp, kd, A = z3.Reals("p center cushion v kp kd authority")
    # concrete: one function with every property tanh_free states (bounded inside (-1, 1), sign-keeping, never decreasing),
    # for the reachability checks, where an example is sought (with the free tanh the solver may search forever)
    T = (lambda x: z3.If(x > 0.5, 0.5, z3.If(x < -0.5, -0.5, x))) if concrete else tanh_free(s)
    s.add(c >= 0, c < 1, cush >= 0, cush <= 0.5, kp > 0, kd >= 0, A > 0)
    wall = 1 - cush
    s.add(c < wall)                                            # the center lies inside the compass
    raw = kp * (p - c) + kd * v
    f0 = A * T(raw / A)
    f1 = z3.If(z3.And(f0 < 0, v > 0, p > c), 0, f0)            # never take back while it climbs above the center
    F = z3.If(p >= wall, A, f1)                                # fail up: past the wall, full force up at once
    return dict(p=p, c=c, v=v, A=A, wall=wall, F=F, kp=kp, kd=kd)


def law_checks():
    out = []
    W = "omnicompass/compass_law.py force; cpp/src/compass_law.cpp"

    def bounded(s):
        L = law(s); s.add(z3.Or(L["F"] > L["A"], L["F"] < -L["A"]))
    out.append(prove("the force never exceeds its authority, either way", W, bounded))

    def failup(s):
        L = law(s); s.add(L["p"] >= L["wall"], L["F"] != L["A"])
    out.append(prove("past the wall the force is the full authority up, at once", W, failup))

    def no_takeback(s):
        L = law(s); s.add(L["v"] > 0, L["p"] > L["c"], L["F"] < 0)
    out.append(prove("never takes back while the reading climbs above the center", W, no_takeback))

    def guard_needed_only_by_hand(s):
        L = law(s); s.add(L["v"] > 0, L["p"] > L["c"], L["kp"] * (L["p"] - L["c"]) + L["kd"] * L["v"] <= 0)
    out.append(prove("with damping never negative (as every governor sets it), the pull is already up while it climbs above "
                     "the center: the take-back guard line acts only for a damping set negative by hand", W, guard_needed_only_by_hand))

    def no_pull_down_high(s):
        L = law(s); s.add(L["p"] >= L["c"], L["v"] >= 0, L["F"] < 0)
    out.append(prove("at or above the center and not falling, it never pulls down", W, no_pull_down_high))

    def no_push_up_calm(s):
        L = law(s); s.add(L["p"] < L["c"], L["v"] <= 0, L["F"] > 0)
    out.append(prove("below the center and not rising, it never pushes up", W, no_push_up_calm))
    return out


# ---- the chip decision (GpuCompass.step: the clock ceiling and the power limit) -----------------------------------------
def chip(s, clip_trial=False):
    R, I, B = z3.Real, z3.Int, z3.Bool
    top, c_lo, mc, prev, start, floor_w = (R(n) for n in ("top", "c_lo", "min_change_mhz", "ceiling_before", "start_w", "floor_w"))
    p, wall, n_clk, n_draw, head, F, up, down = (R(n) for n in ("position", "wall", "busy_clock", "busy_draw", "lid_headroom",
                                                               "force", "up_gain", "down_gain"))
    deepest = I("deepest_step")
    p_known, sat, at_limit, capped, trial, clk_known, draw_known, heat = (B(n) for n in (
        "position_read", "saturated", "at_limit", "operator_cap", "verdict_trial", "busy_clock_learned", "busy_draw_learned", "heat"))
    k1, k2, m = I("k_steady"), I("k_step"), I("lid_whole_watts")
    s.add(top > 0, mc > 0, c_lo >= 0, c_lo <= top, prev >= c_lo, prev <= top, start > 0, floor_w > 0, floor_w <= start,
          wall >= 0.95, wall <= 0.995, n_clk > 0, n_draw > 0, head >= 0, F >= -1, F <= 1, up > 0, down > 0, deepest >= 0)
    clip = lambda x, lo, hi: z3.If(x < lo, lo, z3.If(x > hi, hi, x))
    hi = lambda a, b: z3.If(a > b, a, b)
    lo_ = lambda a, b: z3.If(a < b, a, b)
    # round(n_clk / mc) and round(step / mc): any whole number within half a step
    s.add(2 * (n_clk / mc - k1) <= 1, 2 * (k1 - n_clk / mc) <= 1)
    stepraw = z3.If(F > 0, up, down) * F * top
    s.add(2 * (stepraw / mc - k2) <= 1, 2 * (k2 - stepraw / mc) <= 1)
    # math.ceil(n_draw * (1 + headroom))
    s.add(m - 1 < n_draw * (1 + head), n_draw * (1 + head) <= m)

    steady = z3.And(p_known, sat, at_limit, clk_known, capped)
    failup = z3.Or(z3.Not(p_known), p >= wall, sat)
    c_steady = clip(k1 * mc, c_lo, top)
    c_trial_raw = top - deepest * mc
    c_trial = clip(c_trial_raw, c_lo, top) if clip_trial else c_trial_raw
    c_floor = hi(z3.If(clk_known, hi(c_lo, lo_(top, n_clk)), top), top - deepest * mc)
    c_compass0 = clip(prev + k2 * mc, c_floor, top)
    c_compass = z3.If(z3.And(heat, c_compass0 < prev), prev, c_compass0)
    lid_compass = z3.If(draw_known, clip(m, floor_w, start), start)
    ceiling = z3.If(steady, c_steady, z3.If(failup, top, z3.If(trial, c_trial, c_compass)))
    lid = z3.If(steady, start, z3.If(failup, start, z3.If(trial, start, lid_compass)))
    branch = z3.If(steady, 0, z3.If(failup, 1, z3.If(trial, 2, 3)))
    return dict(top=top, c_lo=c_lo, prev=prev, start=start, floor_w=floor_w, n_clk=n_clk, clk_known=clk_known, heat=heat,
                deepest=deepest, mc=mc, steady=steady, failup=failup, ceiling=ceiling, lid=lid, branch=branch, c_floor=c_floor)


def chip_checks():
    out = []
    W = "omni_controller/gpu_compass.py step; cpp/agent/src/agent.cpp"

    def lid_never_above_start(s):
        C = chip(s); s.add(C["lid"] > C["start"])
    out.append(prove("the power limit is never set above the limit read at start", W, lid_never_above_start))

    def lid_floor(s):
        C = chip(s); s.add(C["lid"] < C["floor_w"])
    out.append(prove("the power limit is never set below the declared envelope's lowest watts", W, lid_floor))

    def failup(s):
        C = chip(s); s.add(z3.Not(C["steady"]), C["failup"], z3.Or(C["ceiling"] != C["top"], C["lid"] != C["start"]))
    out.append(prove("blind, past the wall or saturated: the ceiling goes to the top and the limit to the start", W, failup))

    def heat(s):
        C = chip(s); s.add(C["branch"] == 3, C["heat"], C["ceiling"] < C["prev"])
    out.append(prove("while the card reports heat, the compass never lowers the clock ceiling", W, heat))

    def speed_floor(s):
        C = chip(s); s.add(C["branch"] == 3, C["clk_known"],
                           C["ceiling"] < z3.If(C["n_clk"] < C["top"], z3.If(C["n_clk"] > C["c_lo"], C["n_clk"], C["c_lo"]), C["top"]))
    out.append(prove("the compass never sets the ceiling under the card's own busy clock (never slower than native)", W, speed_floor))

    def cover_except_trial(s):
        C = chip(s); s.add(C["branch"] != 2, z3.Or(C["ceiling"] < C["c_lo"], C["ceiling"] > C["top"]))
    out.append(prove("outside a verdict trial the ceiling stays inside its cover (the card's lowest clock to the top)", W, cover_except_trial))

    def cover_trial(s):
        C = chip(s); s.add(C["branch"] == 2, z3.Or(C["ceiling"] < C["c_lo"], C["ceiling"] > C["top"]))
    out.append(prove("a verdict trial's ceiling stays inside the cover too", W, cover_trial))

    def cover_trial_fixed(s):
        C = chip(s, clip_trial=True); s.add(C["branch"] == 2, z3.Or(C["ceiling"] < C["c_lo"], C["ceiling"] > C["top"]))
    out.append(prove("a verdict trial's ceiling stays inside the cover once the trial step is clipped to it (omni-v28 fix)",
                     "proposed: clip the trial ceiling to [c_lo, top]", cover_trial_fixed))
    return out


# ---- the verdict (Verdict.tick: whether a step is allowed, and whether a trial runs) --------------------------------------
def verdict_checks():
    out = []
    W = "omnicompass/verdict.py tick; cpp/src/verdict.cpp"
    LOSS, EVEN, GAIN = 0, 1, 2

    def allowed_never_loss(s):
        reading, mk, bound, tol, dmax = z3.Int("reading"), z3.Real("cost_step"), z3.Real("bound"), z3.Real("tolerance"), z3.Real("d_max")
        log1p = z3.Real("log_1_plus_tol")
        s.add(tol > 0, bound > 0, log1p > 0, z3.Or(reading == LOSS, reading == EVEN, reading == GAIN))
        within = mk <= bound * (1 + tol)
        allowed = z3.And(reading != LOSS, within, dmax <= log1p)
        s.add(allowed, reading == LOSS)
    out.append(prove("a step the interval reads as a LOSS is never allowed", W, allowed_never_loss))

    def allowed_within(s):
        reading, mk, bound, tol, dmax, log1p = (z3.Int("reading"), z3.Real("cost_step"), z3.Real("bound"), z3.Real("tolerance"),
                                                z3.Real("d_max"), z3.Real("log_1_plus_tol"))
        s.add(tol > 0, bound > 0)
        allowed = z3.And(reading != LOSS, mk <= bound * (1 + tol), dmax <= log1p)
        s.add(allowed, mk > bound * (1 + tol))
    out.append(prove("a step whose cost per piece of work is past the allowance is never allowed", W, allowed_within))

    def no_trial_unless_calm(s):
        calm, phase_none, phase_ref, phase_trial = z3.Bools("calm phase_none phase_ref phase_trial")
        too_long, start_ok = z3.Bools("trial_too_long may_start")
        s.add(z3.Or(z3.And(phase_none, z3.Not(phase_ref), z3.Not(phase_trial)), z3.And(phase_ref, z3.Not(phase_none), z3.Not(phase_trial)),
                    z3.And(phase_trial, z3.Not(phase_none), z3.Not(phase_ref))))
        abandon = z3.And(z3.Not(phase_none), z3.Or(z3.Not(calm), too_long))
        after_none = z3.Or(phase_none, abandon)
        starts = z3.And(after_none, calm, start_ok, phase_none)          # a new trial starts only from no phase, and only calm
        is_trial = z3.If(abandon, False, z3.Or(z3.And(phase_ref), z3.And(phase_trial), starts))
        s.add(z3.Not(calm), is_trial)
    out.append(prove("no trial step is held while the service is not calm", W, no_trial_unless_calm))
    return out


def reachable_checks():
    """A proof is worth something only if the situation it speaks of can happen: each branch and case the properties use
    must be reachable under the same rules (a contradiction in the rules would make every property 'proved')."""
    out = []

    def reach(name, build):
        s = z3.Solver(); s.set("timeout", 60000); build(s)
        out.append({"property": f"reachable: {name}", "where": "the same rules, nothing negated",
                    "result": (lambda r: "REACHABLE" if r == z3.sat else "UNREACHABLE (the proofs above would be empty)" if r == z3.unsat
                       else "UNDECIDED (solver timeout)")(s.check())})
    reach("the law past the wall", lambda s: (lambda L: s.add(L["p"] >= L["wall"]))(law(s, concrete=True)))
    reach("the law inside the compass, climbing above the center",
          lambda s: (lambda L: s.add(L["p"] < L["wall"], L["v"] > 0, L["p"] > L["c"]))(law(s, concrete=True)))
    for b, name in ((0, "the steady hold under an operator's cap"), (1, "fail up"), (2, "a verdict trial"), (3, "the compass")):
        reach(f"the chip decision's branch: {name}", lambda s, b=b: s.add(chip(s)["branch"] == b))
    reach("the compass under heat", lambda s: (lambda C: s.add(C["branch"] == 3, C["heat"]))(chip(s)))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", default="")
    a = ap.parse_args(argv)
    if z3 is None:
        print("the formal checks need the z3-solver package (pip install z3-solver); nothing checked")
        return 2
    rows = law_checks() + chip_checks() + verdict_checks() + reachable_checks()
    for r in rows:
        print(f"{r['result']:15s} {r['property']}  [{r['where']}]")
        if r["result"] == "COUNTEREXAMPLE":
            ex = r["example"]
            keys = [k for k in ("top", "c_lo", "min_change_mhz", "deepest_step", "verdict_trial", "position_read", "saturated") if k in ex]
            print("                 e.g. " + ", ".join(f"{k}={ex[k]}" for k in keys))
    if a.json:
        json.dump({"solver": z3.get_version_string(), "rows": rows}, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
