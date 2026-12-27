# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The allocators: each divides a shared budget of copies among services, the way a platform team's quota, a multi-tenant
scheduler or a market divides capacity.

allocate(needs, budget, lo, hi) -> [count per service]: needs[i] is the copies service i needs at its target (its work
over the target use), lo[i] and hi[i] its bounds; the counts sum to at most the budget. The shared utility, where one is
used, is U_i(u) = -(late penalty on use past the target) - (price of the copies): concave in u, so every method below
solves the same problem by its own route and their answers can be compared.
"""
from __future__ import annotations

import math

from .base import Method, clamp


def utility(u, need, price=0.02, late=1.0):
    """The service's utility at u copies: minus the squared share of its need left uncarried, minus the copies' price."""
    short = max(0.0, need - u) / max(1.0, need)
    return -late * short * short - price * u


def marginal(u, need, price=0.02, late=1.0):
    short = max(0.0, need - u) / max(1.0, need)
    return 2.0 * late * short / max(1.0, need) - price


class _Allocator(Method):
    KIND = "allocator"
    PARAMS = {}

    def allocate(self, needs, budget, lo, hi):  # pragma: no cover
        raise NotImplementedError

    @staticmethod
    def feasible(u, budget, lo, hi):
        """Clip to the bounds, then scale the part above the floors down to the budget if it is over."""
        u = [clamp(x, a, b) for x, a, b in zip(u, lo, hi)]
        over = sum(u) - budget
        if over > 1e-9:
            room = [x - a for x, a in zip(u, lo)]
            tot = sum(room)
            if tot > 0:
                u = [x - over * r / tot for x, r in zip(u, room)]
        return u


def _water_fill(needs, budget, lo, hi, price=0.02, late=1.0):
    """The exact optimum of the separable concave problem: each u_i where its marginal utility equals the shared price
    lambda (bisection on lambda), clipped to its bounds."""
    def u_at(lam):
        out = []
        for n, a, b in zip(needs, lo, hi):
            nn = max(1.0, n)
            # marginal(u) = 2 late (n - u) / nn^2 - price = lam  =>  u = n - (lam + price) nn^2 / (2 late)
            u = n - (lam + price) * nn * nn / (2.0 * late)
            out.append(clamp(u, a, b))
        return out
    if sum(u_at(0.0)) <= budget:
        return u_at(0.0)
    lo_l, hi_l = 0.0, 1.0
    while sum(u_at(hi_l)) > budget:
        hi_l *= 2.0
        if hi_l > 1e9:
            break
    for _ in range(100):
        mid = 0.5 * (lo_l + hi_l)
        if sum(u_at(mid)) > budget:
            lo_l = mid
        else:
            hi_l = mid
    return u_at(hi_l)


# ---------------------------------------------------------------------------------------------- mathematical programming
class LinearProgram(_Allocator):
    """Linear program: maximize the weighted copies carried, sum w_i min(u_i, need_i), under the budget and the bounds.
    With one budget row the optimum is exact by the greedy order of the weights (the fractional knapsack); weights are
    the services' priority (here equal, so the floors first, then the needs in full, smallest first)."""
    NAME, FAMILY, REF = "linear_program", "mathematical programming", "Dantzig (1963); Martello and Toth (1990), knapsack LP"

    def allocate(self, needs, budget, lo, hi, weights=None):
        w = weights or [1.0] * len(needs)
        u = list(lo)
        left = budget - sum(u)
        for i in sorted(range(len(needs)), key=lambda i: (-w[i], needs[i])):
            add = clamp(min(needs[i], hi[i]) - u[i], 0.0, max(0.0, left))
            u[i] += add
            left -= add
        return u


class QuadraticProgram(_Allocator):
    """Quadratic program: the counts closest (least squares) to the needs, under the budget and the bounds; exact by
    projection onto the capped simplex (bisection on the shift)."""
    NAME, FAMILY, REF = "quadratic_program", "mathematical programming", "Boyd and Vandenberghe (2004), sec. 4.4; Held, Wolfe and Crowder (1974)"

    def allocate(self, needs, budget, lo, hi):
        tgt = [clamp(n, a, b) for n, a, b in zip(needs, lo, hi)]
        if sum(tgt) <= budget:
            return tgt
        a_, b_ = 0.0, max(needs) + 1.0
        for _ in range(100):
            m = 0.5 * (a_ + b_)
            if sum(clamp(n - m, a, b) for n, a, b in zip(needs, lo, hi)) > budget:
                a_ = m
            else:
                b_ = m
        return [clamp(n - b_, a, b) for n, a, b in zip(needs, lo, hi)]


def _scaled_project(y, scale, budget, lo, hi):
    """The projection of y onto {lo <= u <= hi, sum u <= budget} in the metric sum (u - y)^2 / scale: u_i = y_i - m
    scale_i clipped, m >= 0 found by bisection."""
    def at(m):
        return [clamp(a - m * s, l, h) for a, s, l, h in zip(y, scale, lo, hi)]
    if sum(at(0.0)) <= budget:
        return at(0.0)
    lo_m, hi_m = 0.0, 1.0
    while sum(at(hi_m)) > budget and hi_m < 1e12:
        hi_m *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo_m + hi_m)
        if sum(at(mid)) > budget:
            lo_m = mid
        else:
            hi_m = mid
    return at(hi_m)


class NonlinearProgram(_Allocator):
    """Nonlinear program: maximize the shared concave utility by scaled projected gradient ascent (each service's step
    scaled by the inverse of its curvature, the projection made in the same metric, so the iteration is exact at its
    fixed point)."""
    NAME, FAMILY, REF = "nonlinear_program", "mathematical programming", "Bertsekas, Nonlinear Programming (1999), sec. 2.3 (scaled gradient projection)"
    PARAMS = {"iters": (300.0, 10.0, 5000.0), "lr": (0.5, 0.01, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        scale = [max(1.0, n) ** 2 / 2.0 for n in needs]          # 1 / curvature of each utility below its need
        u = self.feasible([min(n, b) for n, b in zip(needs, hi)], budget, lo, hi)
        for _ in range(int(self.p["iters"])):
            y = [x + self.p["lr"] * s * marginal(x, n) for x, s, n in zip(u, scale, needs)]
            u = _scaled_project(y, scale, budget, lo, hi)
        return u


class IntegerProgram(_Allocator):
    """Mixed-integer program over whole copies: for a separable concave utility the greedy that gives each next copy to
    the largest marginal gain is exact (Fox 1966); the floors are placed first."""
    NAME, FAMILY, REF = "integer_program", "mathematical programming", "Fox (1966), Discrete optimization via marginal analysis"

    def allocate(self, needs, budget, lo, hi):
        u = [int(math.ceil(a)) for a in lo]
        left = int(math.floor(budget)) - sum(u)
        while left > 0:
            gains = [(utility(x + 1, n) - utility(x, n), -i) for i, (x, n) in enumerate(zip(u, needs)) if x + 1 <= hi[i]]
            if not gains:
                break
            g, mi = max(gains)
            if g <= 0:
                break
            u[-mi] += 1
            left -= 1
        return [float(x) for x in u]


# --------------------------------------------------------------------------------------------- distributed optimization
class DualDecomposition(_Allocator):
    """Dual decomposition: a price lambda on the budget, each service solving its own problem at that price, lambda moved
    by a subgradient step on the budget's excess."""
    NAME, FAMILY, REF = "dual_decomposition", "distributed optimization", "Everett (1963); Palomar and Chiang (2006)"
    PARAMS = {"iters": (300.0, 10.0, 5000.0), "step": (0.002, 1e-6, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        lam = 0.0
        for _ in range(int(self.p["iters"])):
            u = _water_fill_at(needs, lo, hi, lam)
            lam = max(0.0, lam + self.p["step"] * (sum(u) - budget) / max(1.0, budget))
        return self.feasible(_water_fill_at(needs, lo, hi, lam), budget, lo, hi)


def _water_fill_at(needs, lo, hi, lam, price=0.02, late=1.0):
    return [clamp(n - (lam + price) * max(1.0, n) ** 2 / (2.0 * late), a, b) for n, a, b in zip(needs, lo, hi)]


class PrimalDual(_Allocator):
    """Primal-dual (Arrow-Hurwicz) gradient method: the counts ascend the Lagrangian (scaled by each one's curvature),
    the price descends it, together; the answer is the average of the second half of the iterates."""
    NAME, FAMILY, REF = "primal_dual", "distributed optimization", "Arrow, Hurwicz and Uzawa (1958), Studies in Linear and Nonlinear Programming"
    PARAMS = {"iters": (4000.0, 10.0, 40000.0), "a": (0.2, 0.001, 1.0), "b": (0.02, 1e-6, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        scale = [max(1.0, n) ** 2 / 2.0 for n in needs]          # each service's step over its curvature
        u = [clamp(min(n, budget / max(1, len(needs))), a, b) for n, a, b in zip(needs, lo, hi)]
        lam, avg = 0.0, [0.0] * len(u)
        iters = int(self.p["iters"])
        for k in range(iters):
            u = [clamp(x + self.p["a"] * s * (marginal(x, n) - lam), a, b) for x, s, n, a, b in zip(u, scale, needs, lo, hi)]
            lam = max(0.0, lam + self.p["b"] * (sum(u) - budget) / max(1.0, budget))
            if k >= iters // 2:                                   # the ergodic average of the second half
                avg = [p_ + x for p_, x in zip(avg, u)]
        n2 = iters - iters // 2
        return self.feasible([x / n2 for x in avg], budget, lo, hi)


class ADMM(_Allocator):
    """ADMM on the sharing problem: each service's own utility, a shared constraint sum u <= budget; the x-, z- and
    scaled dual updates of Boyd et al., section 7.3."""
    NAME, FAMILY, REF = "admm", "distributed optimization", "Boyd, Parikh, Chu, Peleato and Eckstein (2011), sec. 7.3"
    PARAMS = {"rho": (0.05, 1e-4, 10.0), "iters": (300.0, 10.0, 5000.0)}

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        x = [clamp(nd, a, b) for nd, a, b in zip(needs, lo, hi)]
        z = list(x)
        w = 0.0
        rho = self.p["rho"]
        for _ in range(int(self.p["iters"])):
            xbar_z = sum(z) / n
            xbar = sum(x) / n
            # x-update: each service maximizes U_i(x) - rho/2 (x - x_i + xbar - zbar + w)^2, solved by a few Newton steps
            nx = []
            for xi, nd, a, b in zip(x, needs, lo, hi):
                v = xi - xbar + xbar_z - w
                u = xi
                for _ in range(20):
                    g = marginal(u, nd) - rho * (u - v)
                    hdiag = (-2.0 / max(1.0, nd) ** 2 if u < nd else 0.0) - rho
                    u = clamp(u - g / hdiag, a, b)
                nx.append(u)
            x = nx
            xbar = sum(x) / n
            zbar = min(xbar + w, budget / n)                 # z-update: the average projected onto the budget
            z = [xi - xbar + zbar for xi in x]
            w = w + xbar - zbar
        return self.feasible(x, budget, lo, hi)


# --------------------------------------------------------------------------------------------- economic allocation
class UtilityMax(_Allocator):
    """Network utility maximization: the exact water-filling optimum of the shared concave utility."""
    NAME, FAMILY, REF = "utility_max", "economic allocation", "Kelly, Maulloo and Tan (1998), Rate control for communication networks"

    def allocate(self, needs, budget, lo, hi):
        return _water_fill(needs, budget, lo, hi)


class ResourcePricing(_Allocator):
    """Resource pricing by tatonnement: the price rises with excess demand and falls with excess supply; each service
    buys where its marginal utility meets the price."""
    NAME, FAMILY, REF = "resource_pricing", "economic allocation", "Walras (1874); Arrow and Hurwicz (1958), tatonnement stability"
    PARAMS = {"iters": (500.0, 10.0, 10000.0), "k": (0.01, 1e-6, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        p = 0.0
        for _ in range(int(self.p["iters"])):
            excess = sum(_water_fill_at(needs, lo, hi, p)) - budget
            p = max(0.0, p * (1.0 + self.p["k"] * excess / max(1.0, budget)) + self.p["k"] * 1e-3 * excess / max(1.0, budget))
        return self.feasible(_water_fill_at(needs, lo, hi, p), budget, lo, hi)


class Auction(_Allocator):
    """A multi-unit auction with uniform pricing: every service bids its marginal utility for each next copy, the budget's
    copies go to the highest bids, and every winner pays the highest losing bid (the Vickrey-style clearing price)."""
    NAME, FAMILY, REF = "auction", "economic allocation", "Vickrey (1961); Krishna, Auction Theory (2009), ch. 12"

    def allocate(self, needs, budget, lo, hi):
        u = [int(math.ceil(a)) for a in lo]
        bids = []
        for i, (n, b) in enumerate(zip(needs, hi)):
            for k in range(u[i], int(math.floor(b))):
                bids.append((utility(k + 1, n) - utility(k, n), -i, k))
        bids.sort(reverse=True)
        left = int(math.floor(budget)) - sum(u)
        self.price = 0.0
        for j, (bid, mi, _k) in enumerate(bids):
            if left <= 0 or bid <= 0:
                self.price = max(0.0, bid)
                break
            u[-mi] += 1
            left -= 1
        return [float(x) for x in u]


# --------------------------------------------------------------------------------------------- distributed control
class DecentralizedMPC(_Allocator):
    """Decentralized MPC: each service plans its own count over the horizon with no word from the others (each asks for
    its predicted need, rounded up), and the platform's budget is applied after, pro rata above the floors."""
    NAME, FAMILY, REF = "decentralized_mpc", "distributed control", "Scattolini (2009), Architectures for distributed and hierarchical MPC"
    PARAMS = {"margin": (0.1, 0.0, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        return self.feasible([math.ceil(n * (1.0 + self.p["margin"])) for n in needs], budget, lo, hi)


class DistributedMPC(_Allocator):
    """Distributed (cooperative) MPC: the services exchange their plans; each re-plans against the others' last plans and
    a shared price on the budget, iterated to agreement (Jacobi iterations with a convex combination)."""
    NAME, FAMILY, REF = "distributed_mpc", "distributed control", "Stewart, Venkat, Rawlings, Wright and Pannocchia (2010), Cooperative distributed MPC"
    PARAMS = {"iters": (50.0, 5.0, 1000.0), "mix": (0.5, 0.05, 1.0), "margin": (0.1, 0.0, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        want = [n * (1.0 + self.p["margin"]) for n in needs]
        u = [clamp(w, a, b) for w, a, b in zip(want, lo, hi)]
        for _ in range(int(self.p["iters"])):
            others = sum(u)
            best = []
            for i, (w, a, b) in enumerate(zip(want, lo, hi)):
                room = budget - (others - u[i])
                best.append(clamp(min(w, room), a, b))
            u = [(1 - self.p["mix"]) * x + self.p["mix"] * y for x, y in zip(u, best)]
            if sum(u) > budget:
                u = UtilityMax().allocate(want, budget, lo, hi) if self.p["mix"] >= 1.0 else self.feasible(u, budget, lo, hi)
        return self.feasible(u, budget, lo, hi)


class Consensus(_Allocator):
    """Consensus control: services move copies toward equal use (the shortfall share), each step a neighbour-averaging
    update on a ring, the total held at the budget."""
    NAME, FAMILY, REF = "consensus", "self-organizing", "Olfati-Saber, Fax and Murray (2007), Consensus and cooperation"
    PARAMS = {"eps": (0.3, 0.01, 0.5), "iters": (200.0, 10.0, 5000.0)}

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        tot = min(budget, sum(needs))
        u = [tot / n] * n
        for _ in range(int(self.p["iters"])):
            s = [needs[i] / max(1e-6, u[i]) for i in range(n)]          # use relative to the target
            du = [0.0] * n
            for i in range(n):
                for j in ((i - 1) % n, (i + 1) % n):
                    flow = self.p["eps"] * (s[i] - s[j]) * min(u[i], u[j]) / 2.0
                    du[i] += flow
            u = [max(1e-6, x + d) for x, d in zip(u, du)]
        return self.feasible(u, budget, lo, hi)


class Gossip(_Allocator):
    """Randomized gossip: at each step two random services average their use, moving copies between them so their use
    matches; converges to equal use with the total kept."""
    NAME, FAMILY, REF = "gossip", "self-organizing", "Boyd, Ghosh, Prabhakar and Shah (2006), Randomized gossip algorithms"
    PARAMS = {"steps": (500.0, 10.0, 20000.0)}

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        tot = min(budget, sum(needs))
        u = [tot / n] * n
        for _ in range(int(self.p["steps"])):
            i, j = self.rng.randrange(n), self.rng.randrange(n)
            if i == j:
                continue
            pair = u[i] + u[j]
            ni, nj = max(1e-6, needs[i]), max(1e-6, needs[j])
            u[i], u[j] = pair * ni / (ni + nj), pair * nj / (ni + nj)
        return self.feasible(u, budget, lo, hi)


# ------------------------------------------------------------------------------------------------ networks and queues
class MaxWeight(_Allocator):
    """Max-weight allocation: each next copy goes to the service with the largest backlog times service rate left
    uncovered (needs stand for the backlog), the throughput-optimal policy for queues."""
    NAME, FAMILY, REF = "max_weight", "networks and queues", "Tassiulas and Ephremides (1992), Stability properties of constrained queueing systems"

    def allocate(self, needs, budget, lo, hi):
        u = [int(math.ceil(a)) for a in lo]
        left = int(math.floor(budget)) - sum(u)
        while left > 0:
            cand = [(needs[i] - u[i], -i) for i in range(len(u)) if u[i] + 1 <= hi[i]]
            if not cand:
                break
            w, mi = max(cand)
            if w <= 0:
                break
            u[-mi] += 1
            left -= 1
        return [float(x) for x in u]


class Backpressure(_Allocator):
    """Backpressure along a chain of services (the order given): copies go where the backlog difference to the next stage
    is largest, so upstream does not flood a stage that cannot drain."""
    NAME, FAMILY, REF = "backpressure", "networks and queues", "Tassiulas and Ephremides (1992); Neely, Stochastic Network Optimization (2010)"

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        u = [int(math.ceil(a)) for a in lo]
        left = int(math.floor(budget)) - sum(u)
        while left > 0:
            back = [(needs[i] - u[i]) - ((needs[i + 1] - u[i + 1]) if i + 1 < n else 0.0) for i in range(n)]
            cand = [(back[i], needs[i] - u[i], -i) for i in range(n) if u[i] + 1 <= hi[i] and needs[i] - u[i] > 0]
            if not cand:
                break
            _, _, mi = max(cand)
            u[-mi] += 1
            left -= 1
        return [float(x) for x in u]


class LoadBalance(_Allocator):
    """Load balancing by the power of two choices: each unit of work picks two copies at random and joins the less loaded;
    returns each service's share of work as counts of copies' worth (the traffic weights a mesh would set)."""
    NAME, FAMILY, REF = "load_balancing", "networks and queues", "Mitzenmacher (2001), The power of two choices in randomized load balancing"
    PARAMS = {"units": (1000.0, 10.0, 100000.0)}

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        cap = [max(1e-6, c) for c in self.feasible(list(needs), budget, lo, hi)]
        load = [0.0] * n
        for _ in range(int(self.p["units"])):
            i, j = self.rng.randrange(n), self.rng.randrange(n)
            k = i if load[i] / cap[i] <= load[j] / cap[j] else j
            load[k] += 1.0
        tot = sum(load) or 1.0
        work = sum(needs)
        return [l / tot * work for l in load]


# ------------------------------------------------------------------------------------------- multi-agent learning
class MultiAgentQ(_Allocator):
    """Multi-agent reinforcement learning: one independent Q-learner per service choosing its next count's move, all sharing
    the platform's reward (the sum of utilities), over a fixed number of practice rounds on the needs given."""
    NAME, FAMILY, REF = "multi_agent_rl", "learning-based control", "Tan (1993), Multi-agent RL: independent vs. cooperative agents"
    PARAMS = {"rounds": (300.0, 10.0, 5000.0), "alpha": (0.2, 0.01, 1.0), "eps": (0.2, 0.0, 1.0)}

    def allocate(self, needs, budget, lo, hi):
        n = len(needs)
        moves = (-1, 0, 1)
        Q = [[0.0] * 3 for _ in range(n)]
        u = self.feasible([b / n * 0 + budget / n for b in needs], budget, lo, hi)
        def total(v):
            return sum(utility(x, nd) for x, nd in zip(v, needs))
        best = (total(u), list(u))
        for _ in range(int(self.p["rounds"])):
            acts = [self.rng.randrange(3) if self.rng.random() < self.p["eps"] else max(range(3), key=lambda a: Q[i][a]) for i in range(n)]
            nu = self.feasible([x + moves[a] * max(1.0, 0.05 * budget / n) for x, a in zip(u, acts)], budget, lo, hi)
            r = total(nu) - total(u)
            for i in range(n):
                Q[i][acts[i]] += self.p["alpha"] * (r - Q[i][acts[i]])
            u = nu
            if total(u) > best[0]:
                best = (total(u), list(u))
        return best[1]                                   # the best joint allocation the agents reached in practice
