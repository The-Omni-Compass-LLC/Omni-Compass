# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The rival methods (standard/methods): every one runs, stays inside its bounds and does its job on a modelled service.

Controllers: on a service whose work follows a day's swing with noise, each keeps the use per copy in a working band
better than leaving the count where it started, and never leaves its bounds. Estimators: each forecasts a trending,
noisy load with an error no worse than twice the naive last-value forecast. Tuners: each brings a setting near the bottom
of a noisy bowl. Allocators: each stays inside the budget and the bounds and carries at least what an equal split carries.
"""
from __future__ import annotations

import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "standard"))
import methods as M  # noqa: E402
from methods import allocate as A, control as C  # noqa: E402

DT = 30.0


def work_at(t, rng, base=20.0):
    """The work in copies' worth at full use: a day's swing (period 2 h here) plus 5% noise."""
    return max(0.5, base * (1.0 + 0.6 * math.sin(2 * math.pi * t / 7200.0)) * (1.0 + rng.gauss(0.0, 0.05)))


def run_controller(ctl, steps=480, seed=1, r=0.6, lo=2.0, hi=80.0):
    rng = random.Random(seed)
    u = 30.0
    devs, us, ys = [], [], []
    for k in range(steps):
        t = k * DT
        d = work_at(t, rng)
        y = d / u
        obs = {"t": t, "dt": DT, "u": u, "y": y, "r": r, "lo": lo, "hi": hi,
               "lat": 50.0 / (1.0 - min(0.95, y)), "slo": 500.0}
        u_new = ctl.act(obs)
        us.append(u_new)
        ys.append(y)
        if k >= 60:
            devs.append(abs(y - r))
        u = max(lo, min(hi, round(u_new)))
    return sum(devs) / len(devs), us, ys


def fixed_count_dev(steps=480, seed=1, r=0.6):
    rng = random.Random(seed)
    devs = [abs(work_at(k * DT, rng) / 30.0 - r) for k in range(steps) if k >= 60]
    return sum(devs) / len(devs)


TRACKERS = ["p", "pi", "pd", "pid", "cascade", "feedforward", "lqr", "lqg", "mpc", "tube_mpc", "mrac", "self_tuning",
            "sliding_mode", "lyapunov", "barrier", "switching", "supervisory", "event_triggered", "fuzzy"]
COST_SEEKERS = ["aimd", "economic_mpc", "stochastic_program", "mdp", "q_learning", "sac", "ppo", "contextual_bandit"]


class Controllers(unittest.TestCase):
    def test_trackers_hold_use_better_than_a_fixed_count(self):
        base = fixed_count_dev()
        for name in TRACKERS:
            with self.subTest(name=name):
                dev, us, _ = run_controller(M.make(name))
                self.assertTrue(all(2.0 <= x <= 80.0 for x in us), name)
                self.assertLess(dev, base, f"{name}: mean |use - target| {dev:.3f} vs fixed {base:.3f}")

    def test_cost_seekers_stay_in_bounds_and_keep_the_service_alive(self):
        for name in COST_SEEKERS:
            with self.subTest(name=name):
                _, us, ys = run_controller(M.make(name))
                self.assertTrue(all(2.0 <= x <= 80.0 for x in us), name)
                late = sum(1 for y in ys[60:] if y > 1.0) / len(ys[60:])
                self.assertLess(late, 0.25, f"{name}: share of ticks past full use {late:.2f}")

    def test_every_estimator_as_a_predictive_scaler(self):
        base = fixed_count_dev()
        for name in ["kalman", "ekf", "ukf", "particle_filter", "mhe", "holt", "holt_winters", "arima",
                     "gaussian_process", "neural_forecast"]:
            with self.subTest(name=name):
                dev, us, _ = run_controller(C.predictive(name))
                self.assertTrue(all(2.0 <= x <= 80.0 for x in us), name)
                self.assertLess(dev, base, f"{name}: {dev:.3f} vs fixed {base:.3f}")

    def test_admission_admits_less_when_short(self):
        ctl = M.make("admission")
        full = ctl.act({"t": 0, "dt": DT, "u": 10, "y": 0.5, "r": 0.6, "lo": 1, "hi": 50, "slo": 500})
        short = ctl.act({"t": 0, "dt": DT, "u": 10, "y": 2.0, "r": 0.6, "lo": 1, "hi": 50, "slo": 500})
        self.assertEqual(full, 1.0)
        self.assertLess(short, 0.5)


class Estimators(unittest.TestCase):
    def test_forecasts_no_worse_than_twice_naive(self):
        for name in ["kalman", "ekf", "ukf", "particle_filter", "mhe", "holt", "holt_winters", "arima",
                     "gaussian_process", "neural_forecast"]:
            with self.subTest(name=name):
                est = M.make(name)
                rng = random.Random(3)
                err, naive, last = [], [], None
                for k in range(300):
                    t = k * DT
                    z = 50.0 + 0.02 * t + 5.0 * math.sin(2 * math.pi * t / 3600.0) + rng.gauss(0.0, 1.0)
                    if k > 50:
                        err.append(abs(est.forecast(DT) - z))
                        naive.append(abs(last - z))
                    est.update(t, z)
                    last = z
                e, nv = sum(err) / len(err), sum(naive) / len(naive)
                self.assertTrue(math.isfinite(e), name)
                self.assertLess(e, 2.0 * nv, f"{name}: {e:.2f} vs naive {nv:.2f}")


def bowl(x, rng, center=0.7):
    return sum((xi - center) ** 2 for xi in x) + rng.gauss(0.0, 0.002)


class Tuners(unittest.TestCase):
    def test_every_tuner_finds_the_bowl(self):
        names = [n for n, (f, k, c) in M.REGISTRY.items() if k == "tuner"]
        self.assertGreaterEqual(len(names), 19)
        for name in names:
            with self.subTest(name=name):
                tn = M.make(name, seed=5)
                rng = random.Random(9)
                for _ in range(400):
                    x = tn.ask()
                    self.assertTrue(all(0.0 <= v <= 1.0 for v in x), name)
                    tn.tell(bowl(x, rng))
                self.assertLess(abs(tn.best[1][0] - 0.7), 0.15, f"{name}: best {tn.best[1][0]:.3f}")


class Allocators(unittest.TestCase):
    def test_budget_bounds_and_no_worse_than_equal_split(self):
        needs = [30.0, 5.0, 12.0, 2.0, 20.0]
        lo, hi = [1.0] * 5, [40.0] * 5
        budget = 50.0
        eq = [budget / 5] * 5
        u_eq = sum(A.utility(x, n) for x, n in zip(eq, needs))
        names = [n for n, (f, k, c) in M.REGISTRY.items() if k == "allocator"]
        self.assertGreaterEqual(len(names), 18)
        for name in names:
            with self.subTest(name=name):
                out = M.make(name).allocate(needs, budget, lo, hi)
                self.assertEqual(len(out), 5)
                if name != "load_balancing":                 # traffic weights, not counts
                    self.assertLessEqual(sum(out), budget + 1e-6, name)
                    self.assertTrue(all(a - 1e-6 <= x <= b + 1e-6 for x, a, b in zip(out, lo, hi)), name)
                    if name not in ("linear_program", "quadratic_program", "max_weight", "backpressure"):   # their own objectives
                        u = sum(A.utility(x, n) for x, n in zip(out, needs))
                        self.assertGreaterEqual(u, u_eq - 1e-6, f"{name}: {u:.4f} vs equal split {u_eq:.4f}")

    def test_the_exact_solvers_agree(self):
        needs = [30.0, 5.0, 12.0, 2.0, 20.0]
        lo, hi, budget = [1.0] * 5, [40.0] * 5, 50.0
        ref = A.UtilityMax().allocate(needs, budget, lo, hi)
        for name in ("admm", "dual_decomposition", "primal_dual", "nonlinear_program", "resource_pricing"):
            with self.subTest(name=name):
                out = M.make(name).allocate(needs, budget, lo, hi)
                self.assertLess(max(abs(a - b) for a, b in zip(out, ref)), 1.5, f"{name}: {out} vs {ref}")


class Registry(unittest.TestCase):
    def test_every_method_names_its_paper_and_its_parameters_have_ranges(self):
        self.assertGreaterEqual(len(M.REGISTRY), 70)
        self.assertGreaterEqual(len(M.FAMILIES), 20)
        for name, (fam, kind, cls) in M.REGISTRY.items():
            with self.subTest(name=name):
                self.assertTrue(cls.REF, name)
                self.assertIn(kind, ("controller", "estimator", "tuner", "allocator", "limiter"))
                for k, (d, lo, hi) in cls.PARAMS.items():
                    self.assertLessEqual(lo, d, f"{name}.{k}")
                    self.assertLessEqual(d, hi, f"{name}.{k}")


if __name__ == "__main__":
    unittest.main()
