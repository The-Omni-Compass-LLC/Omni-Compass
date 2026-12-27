# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The tuners: each sets a manager's setting (or several) from the cost the stack showed, round after round, the way
SelfTune tunes a cluster manager. Settings are scaled to [0, 1] (the manager maps them onto its range).

ask() -> the setting(s) to run this round; tell(cost) -> the cost the stack showed at them (lower is better). A round is
one measurement window of the stack (minutes). Gradient tuners estimate the slope by two rounds at x + c and x - c.
"""
from __future__ import annotations

import math

from .base import Method, clamp


class _Tuner(Method):
    KIND = "tuner"
    PARAMS = {}

    def __init__(self, x0=0.5, dim=1, **kw):
        super().__init__(**kw)
        self.dim = dim
        self.x = [x0] * dim if not isinstance(x0, list) else list(x0)
        self.best = (math.inf, list(self.x))

    def note(self, x, cost):
        if cost < self.best[0]:
            self.best = (cost, list(x))

    def out(self, x):
        return [clamp(v, 0.0, 1.0) for v in x]


# ------------------------------------------------------------------------------------- gradient and stochastic tuners
class _TwoPoint(_Tuner):
    """Two-point finite differences along one random sign vector (simultaneous perturbation): round A at x + c d, round B
    at x - c d, slope estimate g = (f_A - f_B) / (2c) d; then step(g)."""
    PARAMS = {"c": (0.05, 0.001, 0.3)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.k, self.phase, self.d, self.fa = 0, 0, None, None

    def c_k(self):
        return self.p["c"]

    def ask(self):
        if self.phase == 0:
            self.d = [1.0 if self.rng.random() < 0.5 else -1.0 for _ in range(self.dim)]
            return self.out([xi + self.c_k() * di for xi, di in zip(self.x, self.d)])
        return self.out([xi - self.c_k() * di for xi, di in zip(self.x, self.d)])

    def tell(self, cost):
        x = self.ask()
        self.note(x, cost)
        if self.phase == 0:
            self.fa, self.phase = cost, 1
            return
        g = [(self.fa - cost) / (2.0 * self.c_k()) * di for di in self.d]
        self.k += 1
        self.x = self.out(self.step(g))
        self.phase = 0

    def step(self, g):  # pragma: no cover
        raise NotImplementedError


class SGD(_TwoPoint):
    NAME, FAMILY, REF = "sgd", "gradient optimization", "Robbins and Monro (1951); Bottou, Curtis and Nocedal (2018)"
    PARAMS = dict(_TwoPoint.PARAMS, lr=(0.05, 1e-4, 1.0))

    def step(self, g):
        return [xi - self.p["lr"] * gi for xi, gi in zip(self.x, g)]


class Momentum(_TwoPoint):
    NAME, FAMILY, REF = "momentum", "gradient optimization", "Polyak (1964), heavy-ball method"
    PARAMS = dict(_TwoPoint.PARAMS, lr=(0.05, 1e-4, 1.0), mu=(0.8, 0.0, 0.99))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.v = [0.0] * self.dim

    def step(self, g):
        self.v = [self.p["mu"] * vi - self.p["lr"] * gi for vi, gi in zip(self.v, g)]
        return [xi + vi for xi, vi in zip(self.x, self.v)]


class Adam(_TwoPoint):
    NAME, FAMILY, REF = "adam", "gradient optimization", "Kingma and Ba (2015), Adam: a method for stochastic optimization"
    PARAMS = dict(_TwoPoint.PARAMS, lr=(0.05, 1e-4, 1.0), b1=(0.9, 0.0, 0.999), b2=(0.999, 0.9, 0.99999),
                  eps=(1e-8, 1e-12, 1e-3))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.m, self.v = [0.0] * self.dim, [0.0] * self.dim

    def direction(self, g):
        p, t = self.p, self.k
        self.m = [p["b1"] * mi + (1 - p["b1"]) * gi for mi, gi in zip(self.m, g)]
        self.v = [p["b2"] * vi + (1 - p["b2"]) * gi * gi for vi, gi in zip(self.v, g)]
        mh = [mi / (1 - p["b1"] ** t) for mi in self.m]
        vh = [vi / (1 - p["b2"] ** t) for vi in self.v]
        return [a / (math.sqrt(b) + p["eps"]) for a, b in zip(mh, vh)]

    def step(self, g):
        return [xi - self.p["lr"] * di for xi, di in zip(self.x, self.direction(g))]


class AdamW(Adam):
    """Adam with decoupled weight decay, the decay pulling each setting toward its native value (x0), not toward zero."""
    NAME, REF = "adamw", "Loshchilov and Hutter (2019), Decoupled weight decay regularization"
    PARAMS = dict(Adam.PARAMS, wd=(0.01, 0.0, 0.5))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.home = list(self.x)

    def step(self, g):
        d = self.direction(g)
        return [xi - self.p["lr"] * (di + self.p["wd"] * (xi - hi)) for xi, di, hi in zip(self.x, d, self.home)]


class RMSProp(_TwoPoint):
    NAME, FAMILY, REF = "rmsprop", "gradient optimization", "Tieleman and Hinton (2012), Lecture 6.5, RMSProp"
    PARAMS = dict(_TwoPoint.PARAMS, lr=(0.02, 1e-4, 1.0), rho=(0.9, 0.0, 0.999), eps=(1e-8, 1e-12, 1e-3))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.s = [0.0] * self.dim

    def step(self, g):
        p = self.p
        self.s = [p["rho"] * si + (1 - p["rho"]) * gi * gi for si, gi in zip(self.s, g)]
        return [xi - p["lr"] * gi / (math.sqrt(si) + p["eps"]) for xi, gi, si in zip(self.x, g, self.s)]


class AdaGrad(_TwoPoint):
    NAME, FAMILY, REF = "adagrad", "gradient optimization", "Duchi, Hazan and Singer (2011), Adaptive subgradient methods"
    PARAMS = dict(_TwoPoint.PARAMS, lr=(0.1, 1e-4, 1.0), eps=(1e-8, 1e-12, 1e-3))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.s = [0.0] * self.dim

    def step(self, g):
        self.s = [si + gi * gi for si, gi in zip(self.s, g)]
        return [xi - self.p["lr"] * gi / (math.sqrt(si) + self.p["eps"]) for xi, gi, si in zip(self.x, g, self.s)]


class LBFGS(_TwoPoint):
    """Limited-memory BFGS: the two-loop recursion over the last m (step, slope change) pairs scales the slope estimate
    into a quasi-Newton step; a step that would leave [0, 1] is cut to the box."""
    NAME, FAMILY, REF = "lbfgs", "gradient optimization", "Liu and Nocedal (1989), On the limited memory BFGS method"
    PARAMS = dict(_TwoPoint.PARAMS, m=(5.0, 1.0, 20.0), lr=(0.5, 0.01, 1.0))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.mem, self.xg = [], None

    def step(self, g):
        if self.xg is not None:
            s = [a - b for a, b in zip(self.x, self.xg[0])]
            y = [a - b for a, b in zip(g, self.xg[1])]
            sy = sum(a * b for a, b in zip(s, y))
            if sy > 1e-10:
                self.mem = (self.mem + [(s, y, 1.0 / sy)])[-int(self.p["m"]):]
        self.xg = (list(self.x), list(g))
        q = list(g)
        al = []
        for s, y, r in reversed(self.mem):
            a = r * sum(si * qi for si, qi in zip(s, q))
            al.append(a)
            q = [qi - a * yi for qi, yi in zip(q, y)]
        if self.mem:
            s, y, _ = self.mem[-1]
            gam = sum(a * b for a, b in zip(s, y)) / max(1e-12, sum(b * b for b in y))
        else:
            gam = 0.05
        r_ = [gam * qi for qi in q]
        for (s, y, r), a in zip(self.mem, reversed(al)):
            b = r * sum(yi * ri for yi, ri in zip(y, r_))
            r_ = [ri + si * (a - b) for ri, si in zip(r_, s)]
        stepv = [clamp(self.p["lr"] * ri, -0.2, 0.2) for ri in r_]
        return [xi - si for xi, si in zip(self.x, stepv)]


class KieferWolfowitz(_TwoPoint):
    """Kiefer-Wolfowitz stochastic approximation: gains a_k = a / k and widths c_k = c / k^(1/3), the classic schedule
    that converges under noise."""
    NAME, FAMILY, REF = "kiefer_wolfowitz", "stochastic optimization", "Kiefer and Wolfowitz (1952), Stochastic estimation of the maximum"
    PARAMS = dict(_TwoPoint.PARAMS, a=(0.1, 1e-4, 2.0))

    def c_k(self):
        return self.p["c"] / (self.k + 1) ** (1.0 / 3.0)

    def step(self, g):
        return [xi - self.p["a"] / (self.k + 1) * gi for xi, gi in zip(self.x, g)]


class SPSA(_TwoPoint):
    """Simultaneous perturbation stochastic approximation with Spall's gain sequences a_k = a / (k + 1 + A)^0.602 and
    c_k = c / (k + 1)^0.101: every setting perturbed at once, two rounds a step whatever the number of settings."""
    NAME, FAMILY, REF = "spsa", "stochastic optimization", "Spall (1992; 1998), SPSA; gains from Spall (1998)"
    PARAMS = dict(_TwoPoint.PARAMS, a=(0.1, 1e-4, 2.0), A=(10.0, 0.0, 100.0))

    def c_k(self):
        return self.p["c"] / (self.k + 1) ** 0.101

    def step(self, g):
        ak = self.p["a"] / (self.k + 1 + self.p["A"]) ** 0.602
        return [xi - ak * gi for xi, gi in zip(self.x, g)]


class OnlineGradient(_TwoPoint):
    """Online convex optimization, projected online gradient descent with step eta / sqrt(t) (regret O(sqrt T))."""
    NAME, FAMILY, REF = "online_gradient", "online optimization", "Zinkevich (2003), Online convex programming"
    PARAMS = dict(_TwoPoint.PARAMS, eta=(0.1, 1e-4, 1.0))

    def step(self, g):
        return [xi - self.p["eta"] / math.sqrt(self.k) * gi for xi, gi in zip(self.x, g)]


class MirrorDescent(_TwoPoint):
    """Mirror descent with the entropy mirror map: each setting written as the mix x = q of its top and 1 - q of its
    bottom, (q, 1 - q) on the simplex updated by exponentiated gradient."""
    NAME, FAMILY, REF = "mirror_descent", "online optimization", "Nemirovski and Yudin (1983); Beck and Teboulle (2003)"
    PARAMS = dict(_TwoPoint.PARAMS, eta=(0.5, 1e-3, 5.0))

    def step(self, g):
        out = []
        for xi, gi in zip(self.x, g):
            q = clamp(xi, 1e-6, 1 - 1e-6)
            # the slope on the top's weight is g (x = q x 1 + (1 - q) x 0), on the bottom's 0
            wt, wb = q * math.exp(-self.p["eta"] * gi), 1 - q
            out.append(wt / (wt + wb))
        return out


# --------------------------------------------------------------------------------------------- bandits over a grid
class _Grid(_Tuner):
    PARAMS = {"k": (11.0, 3.0, 101.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        k = int(self.p["k"])
        self.grid = [i / (k - 1) for i in range(k)]
        self.i = None


class MultiplicativeWeights(_Grid):
    """Multiplicative weights (Hedge) over a grid of settings with bandit feedback (the EXP3 form): play i with probability
    (1 - gamma) w_i / sum w + gamma / k; the played weight multiplied by exp(-gamma loss / (k p_i))."""
    NAME, FAMILY, REF = "multiplicative_weights", "online optimization", "Littlestone and Warmuth (1994); Auer et al. (2002), EXP3"
    PARAMS = dict(_Grid.PARAMS, gamma=(0.1, 0.0, 1.0), scale=(1.0, 1e-3, 1e3))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.w = [1.0] * len(self.grid)

    def probs(self):
        s, k, g = sum(self.w), len(self.w), self.p["gamma"]
        return [(1 - g) * wi / s + g / k for wi in self.w]

    def ask(self):
        if self.i is None:
            pr, x, acc = self.probs(), self.rng.random(), 0.0
            self.i = len(pr) - 1
            for j, pj in enumerate(pr):
                acc += pj
                if x <= acc:
                    self.i = j
                    break
        return [self.grid[self.i]] * self.dim

    def tell(self, cost):
        i = self.i if self.i is not None else 0
        self.note([self.grid[i]], cost)
        pr = self.probs()
        loss = clamp(cost / self.p["scale"], 0.0, 1.0)
        self.w[i] *= math.exp(-self.p["gamma"] * loss / (len(self.w) * pr[i]))
        m = max(self.w)
        self.w = [wi / m for wi in self.w]
        self.i = None


class AntColony(_Grid):
    """Ant colony optimization over a grid of settings: each round one ant picks a setting with probability proportional
    to pheromone^a; pheromone evaporates by rho and the picked setting gains 1 / cost."""
    NAME, FAMILY, REF = "ant_colony", "evolutionary and swarm", "Dorigo, Maniezzo and Colorni (1996), Ant system"
    PARAMS = dict(_Grid.PARAMS, a=(1.0, 0.1, 5.0), rho=(0.1, 0.0, 1.0))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.tau = [1.0] * len(self.grid)

    def ask(self):
        if self.i is None:
            w = [t ** self.p["a"] for t in self.tau]
            x, acc = self.rng.random() * sum(w), 0.0
            self.i = len(w) - 1
            for j, wj in enumerate(w):
                acc += wj
                if x <= acc:
                    self.i = j
                    break
        return [self.grid[self.i]] * self.dim

    def tell(self, cost):
        i = self.i if self.i is not None else 0
        self.note([self.grid[i]], cost)
        self.tau = [(1 - self.p["rho"]) * t for t in self.tau]
        self.tau[i] += 1.0 / max(1e-9, cost)
        self.i = None


# --------------------------------------------------------------------------------------- evolutionary and swarm tuners
class _Population(_Tuner):
    """One candidate run a round; when every member has a cost, the next generation is made."""

    def __init__(self, **kw):
        super().__init__(**kw)
        n = int(self.p["pop"])
        self.pop = [list(self.x)] + [[self.rng.random() for _ in range(self.dim)] for _ in range(n - 1)]
        self.cost = [None] * n
        self.j = 0

    def ask(self):
        return self.out(self.pop[self.j])

    def tell(self, cost):
        self.note(self.pop[self.j], cost)
        self.cost[self.j] = cost
        self.j += 1
        if self.j == len(self.pop):
            self.generation()
            self.j = 0
        b = min(range(len(self.pop)), key=lambda i: self.cost[i] if self.cost[i] is not None else math.inf)
        self.x = list(self.pop[b]) if self.cost[b] is not None else self.x

    def generation(self):  # pragma: no cover
        raise NotImplementedError


class Genetic(_Population):
    """Genetic algorithm: tournament selection of two, blend crossover (BLX-0.5), Gaussian mutation, the best kept."""
    NAME, FAMILY, REF = "genetic", "evolutionary and swarm", "Holland (1975); Eshelman and Schaffer (1993), BLX-alpha"
    PARAMS = {"pop": (8.0, 4.0, 64.0), "mut": (0.1, 0.0, 0.5)}

    def generation(self):
        n = len(self.pop)
        best = min(range(n), key=lambda i: self.cost[i])

        def pick():
            a, b = self.rng.randrange(n), self.rng.randrange(n)
            return self.pop[a] if self.cost[a] <= self.cost[b] else self.pop[b]
        new = [list(self.pop[best])]
        while len(new) < n:
            p1, p2 = pick(), pick()
            child = []
            for a, b in zip(p1, p2):
                lo, hi = min(a, b), max(a, b)
                d = hi - lo
                child.append(clamp(self.rng.uniform(lo - 0.5 * d, hi + 0.5 * d) + self.rng.gauss(0.0, self.p["mut"]), 0.0, 1.0))
            new.append(child)
        self.pop, self.cost = new, [self.cost[best]] + [None] * (n - 1)
        self.j = 1 if self.cost[0] is not None else 0

    def tell(self, cost):
        super().tell(cost)
        if self.j == 0 and self.cost[0] is not None:
            self.j = 1


class DifferentialEvolution(_Population):
    """Differential evolution, rand/1/bin: for each member a trial v = a + F (b - c) crossed with it at rate CR; the
    trial replaces the member if its cost is no worse."""
    NAME, FAMILY, REF = "differential_evolution", "evolutionary and swarm", "Storn and Price (1997), Differential evolution"
    PARAMS = {"pop": (8.0, 4.0, 64.0), "F": (0.7, 0.1, 1.5), "CR": (0.9, 0.0, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.trial = None

    def ask(self):
        if self.cost[self.j] is None:
            return self.out(self.pop[self.j])
        if self.trial is None:
            n = len(self.pop)
            a, b, c = self.rng.sample([i for i in range(n) if i != self.j], 3) if n >= 4 else (0, 0, 0)
            r = self.rng.randrange(self.dim)
            self.trial = [clamp(self.pop[a][d] + self.p["F"] * (self.pop[b][d] - self.pop[c][d]), 0.0, 1.0)
                          if (self.rng.random() < self.p["CR"] or d == r) else self.pop[self.j][d] for d in range(self.dim)]
        return self.out(self.trial)

    def tell(self, cost):
        if self.cost[self.j] is None:
            self.note(self.pop[self.j], cost)
            self.cost[self.j] = cost
        else:
            self.note(self.trial, cost)
            if cost <= self.cost[self.j]:
                self.pop[self.j], self.cost[self.j] = self.trial, cost
            self.trial = None
        self.j = (self.j + 1) % len(self.pop)
        b = min(range(len(self.pop)), key=lambda i: self.cost[i] if self.cost[i] is not None else math.inf)
        if self.cost[b] is not None:
            self.x = list(self.pop[b])

    def generation(self):
        pass


class SepCMAES(_Tuner):
    """sep-CMA-ES: the (mu/mu_w, lambda) evolution strategy with a diagonal covariance (rank-mu update) and cumulative
    step-size adaptation; lambda candidates a generation, one a round."""
    NAME, FAMILY, REF = "cma_es", "evolutionary and swarm", "Hansen and Ostermeier (2001); Ros and Hansen (2008), sep-CMA-ES"
    PARAMS = {"lam": (6.0, 4.0, 32.0), "sigma": (0.2, 0.01, 0.5)}

    def __init__(self, **kw):
        super().__init__(**kw)
        n = self.dim
        self.lam = int(self.p["lam"])
        self.mu = self.lam // 2
        w = [math.log(self.mu + 0.5) - math.log(i + 1) for i in range(self.mu)]
        s = sum(w)
        self.w = [wi / s for wi in w]
        self.mueff = 1.0 / sum(wi * wi for wi in self.w)
        self.cs = (self.mueff + 2) / (n + self.mueff + 5)
        self.ds = 1 + 2 * max(0.0, math.sqrt((self.mueff - 1) / (n + 1)) - 1) + self.cs
        self.cmu = min(1.0, (n + 2) / 3 * self.mueff / ((n + 2) ** 2 + self.mueff))
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.sig, self.C, self.ps = self.p["sigma"], [1.0] * n, [0.0] * n
        self.gen, self.z = [], None

    def ask(self):
        if self.z is None:
            self.z = [self.rng.gauss(0.0, 1.0) for _ in range(self.dim)]
        return self.out([m + self.sig * math.sqrt(c) * zi for m, c, zi in zip(self.x, self.C, self.z)])

    def tell(self, cost):
        y = self.ask()
        self.note(y, cost)
        self.gen.append((cost, self.z))
        self.z = None
        if len(self.gen) < self.lam:
            return
        self.gen.sort(key=lambda a: a[0])
        n = self.dim
        zw = [sum(self.w[i] * self.gen[i][1][d] for i in range(self.mu)) for d in range(n)]
        self.x = self.out([m + self.sig * math.sqrt(c) * z for m, c, z in zip(self.x, self.C, zw)])
        self.ps = [(1 - self.cs) * p + math.sqrt(self.cs * (2 - self.cs) * self.mueff) * z for p, z in zip(self.ps, zw)]
        self.C = [(1 - self.cmu) * c + self.cmu * sum(self.w[i] * c * self.gen[i][1][d] ** 2 for i in range(self.mu))
                  for d, c in enumerate(self.C)]
        norm = math.sqrt(sum(p * p for p in self.ps))
        self.sig = clamp(self.sig * math.exp((self.cs / self.ds) * (norm / self.chi - 1)), 1e-4, 0.5)
        self.gen = []


class ParticleSwarm(_Tuner):
    """Particle swarm optimization: each particle's velocity pulled toward its own best (c1) and the swarm's best (c2),
    with inertia w; one particle evaluated a round."""
    NAME, FAMILY, REF = "particle_swarm", "evolutionary and swarm", "Kennedy and Eberhart (1995); Shi and Eberhart (1998), inertia"
    PARAMS = {"n": (6.0, 3.0, 40.0), "w": (0.7, 0.0, 1.0), "c1": (1.5, 0.0, 3.0), "c2": (1.5, 0.0, 3.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        n = int(self.p["n"])
        self.P = [list(self.x)] + [[self.rng.random() for _ in range(self.dim)] for _ in range(n - 1)]
        self.V = [[0.0] * self.dim for _ in range(n)]
        self.pb = [(math.inf, list(q)) for q in self.P]
        self.j = 0

    def ask(self):
        return self.out(self.P[self.j])

    def tell(self, cost):
        q = self.out(self.P[self.j])
        self.note(q, cost)
        if cost < self.pb[self.j][0]:
            self.pb[self.j] = (cost, q)
        gb = min(self.pb, key=lambda a: a[0])[1]
        p = self.p
        self.V[self.j] = [p["w"] * v + p["c1"] * self.rng.random() * (b - x) + p["c2"] * self.rng.random() * (g - x)
                          for v, x, b, g in zip(self.V[self.j], q, self.pb[self.j][1], gb)]
        self.P[self.j] = self.out([x + v for x, v in zip(q, self.V[self.j])])
        self.j = (self.j + 1) % len(self.P)
        self.x = list(gb)


class Annealing(_Tuner):
    """Simulated annealing: a neighbour proposed by a Gaussian step, accepted always if no worse and otherwise with
    probability exp(-(f' - f) / T); the temperature cooled geometrically."""
    NAME, FAMILY, REF = "annealing", "evolutionary and swarm", "Kirkpatrick, Gelatt and Vecchi (1983), Optimization by simulated annealing"
    PARAMS = {"t0": (0.1, 1e-4, 10.0), "cool": (0.95, 0.5, 0.9999), "step": (0.1, 0.005, 0.5)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.f, self.T, self.cand = None, self.p["t0"], None

    def ask(self):
        if self.f is None:
            return self.out(self.x)
        if self.cand is None:
            self.cand = self.out([xi + self.rng.gauss(0.0, self.p["step"]) for xi in self.x])
        return self.cand

    def tell(self, cost):
        if self.f is None:
            self.note(self.x, cost)
            self.f = cost
            return
        self.note(self.cand, cost)
        if cost <= self.f or self.rng.random() < math.exp(-(cost - self.f) / max(1e-12, self.T)):
            self.x, self.f = self.cand, cost
        self.cand = None
        self.T *= self.p["cool"]


# ---------------------------------------------------------------------------------------------------- Bayesian tuning
class BayesianOpt(_Tuner):
    """Bayesian optimization: a Gaussian-process model of the cost over the setting (squared-exponential kernel, noise),
    the next setting the one with the lowest lower confidence bound mu - kappa sigma on a grid. Our own small form; the
    open products MLOS and OPPerTune (MIT) are installed beside it as rivals of their own."""
    NAME, FAMILY, REF = "bayesian", "stochastic optimization", "Jones, Schonlau and Welch (1998); Srinivas et al. (2010), GP-UCB"
    PARAMS = {"ell": (0.2, 0.02, 1.0), "noise": (0.05, 1e-4, 1.0), "kappa": (2.0, 0.0, 5.0), "grid": (41.0, 11.0, 201.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.X, self.Y, self.nxt = [], [], list(self.x)

    def ask(self):
        return self.out(self.nxt)

    def tell(self, cost):
        from .base import solve
        x = self.out(self.nxt)
        self.note(x, cost)
        self.X.append(x[0])
        self.Y.append(cost)
        self.X, self.Y = self.X[-40:], self.Y[-40:]
        n = len(self.X)
        mu0 = sum(self.Y) / n
        s2 = max(1e-9, sum((y - mu0) ** 2 for y in self.Y) / n) if n > 1 else 1.0
        k = lambda a, b: s2 * math.exp(-0.5 * ((a - b) / self.p["ell"]) ** 2)
        K = [[k(a, b) + (self.p["noise"] * s2 if i == j else 0.0) for j, b in enumerate(self.X)] for i, a in enumerate(self.X)]
        alpha = solve(K, [y - mu0 for y in self.Y])
        g = int(self.p["grid"])
        best, bx = math.inf, 0.5
        for i in range(g):
            xq = i / (g - 1)
            kv = [k(xq, a) for a in self.X]
            m = mu0 + sum(a * b for a, b in zip(kv, alpha))
            v = max(1e-12, s2 - sum(a * b for a, b in zip(kv, solve(K, kv))))
            lcb = m - self.p["kappa"] * math.sqrt(v)
            if lcb < best:
                best, bx = lcb, xq
        self.nxt = [bx] * self.dim
        self.x = list(self.best[1])
