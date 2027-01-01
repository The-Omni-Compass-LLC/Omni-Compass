#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The damped, lagging compass loop: proved bounded and inside the wall (class T, computer-assisted, interval arithmetic).

docs/ENGINE_PROOFS.md left open the loop with the default damping on a muscle that lags its lever: model M2 of
tools/compass_loop.py, the loop the engine's own records computed. The state is x = (e, y, w): e the reading's distance
from the band's centre, y the muscle's target less the centre (the load less the lever), w the law's velocity estimate
times the beat. One beat, with the engine's own law (omnicompass/compass_law.py):

    f  = A tanh((kp e + cd w) / A)       (A past the wall, e >= 0.45; the no-take-back rule never fires: lemma N)
    y' = y - b f + d                     |d| <= D, any sign, any order
    e' = (1 - a) e + a y'                a = 1 - exp(-1 / tau)   (the muscle's exact first-order step)
    w' = s w + (1 - s) (e' - e)          s = 0.5                 (the law's smoothing)

with the default damping cd = max(0, 2 sqrt(kp tau) - 1). For each gain set and response time the tool looks for a set
that one beat maps into itself for every push, starting from the centre, by two independent methods:

  ellipsoid   {x : |T x|^2 <= c}, T searched for, then checked box by box (mean value form, outward rounding)
  cells       no shape assumed: power-of-two cells closed under the one-beat image (outward-rounded interval arithmetic),
              re-checked on 2,000 cells by a second enclosure written in mpmath

Either closing proves the reading never goes further than that set reaches (e_max) from the centre, for ever; the
record compares e_max with R* (the undamped proof's radius) and with the wall.

  python3 tools/prove_compass_lag.py     write results/formal/COMPASS_LAG_PROOF.json and .md (about 10 minutes, 4 cores)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mpmath
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "results" / "formal"
GAINS = ({"kp": 1.0, "A": 1.0, "b": 0.4}, {"kp": 4.0, "A": 0.3, "b": 0.2})     # tools/compass_loop.py, the same sets
TAUS = (0.25, 1.0, 2.0, 4.0)
S = 0.5
WALL = 0.45
iv = mpmath.iv
mpmath.mp.prec = 120
iv.prec = 120
EPS = mpmath.mpf(2) ** -100


def lo(x):
    """The exact lower end of an interval, as a number (mpmath's .a is itself an interval)."""
    return mpmath.mp.make_mpf(x._mpi_[0])


def hi(x):
    return mpmath.mp.make_mpf(x._mpi_[1])


def tanh_iv(x):
    """tanh over an interval: it is increasing, so its range is [tanh(lower end), tanh(upper end)]; each end computed at
    120 bits (relative error far under 2^-110 for |tanh| <= 1) and moved outward by 2^-100."""
    l = mpmath.tanh(lo(x)) - EPS
    h = mpmath.tanh(hi(x)) + EPS
    return iv.mpf([max(l, mpmath.mpf(-1)), min(h, mpmath.mpf(1))])


def square_iv(t):
    sa, sb = iv.mpf(lo(t)) ** 2, iv.mpf(hi(t)) ** 2
    top = max(hi(sa), hi(sb))
    if lo(t) <= 0 <= hi(t):
        return iv.mpf([0, top])
    return iv.mpf([min(lo(sa), lo(sb)), top])


def hull(a, b):
    return iv.mpf([min(lo(a), lo(b)), max(hi(a), hi(b))])


def case_constants(kp, A, b, tau):
    a = 1.0 - math.exp(-1.0 / tau)
    cd = max(0.0, 2.0 * math.sqrt(kp * tau) - 1.0)
    D = 0.5 * b * A * math.tanh(kp * 0.3 / A)
    R = (A / kp) * math.atanh(D / (b * A))
    return a, cd, D, R


def linear_matrix(kp, b, a, cd):
    """The loop at the centre (tanh's slope 1), state (e, y, w)."""
    # f = kp e + cd w ; y' = y - b f ; e' = (1-a) e + a y' ; w' = s w + (1-s)(e' - e)
    M = np.zeros((3, 3))
    fy = np.array([kp, 0.0, cd])                # f as a row over (e, y, w)
    yrow = np.array([0.0, 1.0, 0.0]) - b * fy
    erow = (1 - a) * np.array([1.0, 0.0, 0.0]) + a * yrow
    wrow = S * np.array([0.0, 0.0, 1.0]) + (1 - S) * (erow - np.array([1.0, 0.0, 0.0]))
    M[0], M[1], M[2] = erow, yrow, wrow
    return M


def push_vector(a):
    """How one push d enters the state: y' gets d, e' gets a d, w' gets (1 - s) a d."""
    return np.array([a, 1.0, (1 - S) * a])


def linear_extent(P, M, B, D):
    """For the loop at the centre, an ellipsoid x^T P x <= c holds every push up to D once sqrt(c) (1 - lam) >= D |B|_P,
    lam = |M|_P (triangle inequality); the reading's extent on the smallest such c. Used only to choose P's shape."""
    try:
        Lc = np.linalg.cholesky(P)
    except np.linalg.LinAlgError:
        return 1e9
    lam = np.linalg.norm(Lc.T @ M @ np.linalg.inv(Lc.T), 2)
    if not lam < 1.0:
        return 1e9
    return D * np.linalg.norm(Lc.T @ B) * math.sqrt(np.linalg.inv(P)[0, 0]) / (1.0 - lam)


def P_of(th):
    L = np.array([[math.exp(th[0]), 0, 0], [th[1], math.exp(th[2]), 0], [th[3], th[4], math.exp(th[5])]])
    return L @ L.T


def nelder_mead(f, x0, iters, step):
    n = len(x0)
    pts = [np.array(x0, float)] + [np.array(x0, float) + step * np.eye(n)[i] for i in range(n)]
    vals = [f(p) for p in pts]
    for _ in range(iters):
        o = np.argsort(vals, kind="stable"); pts = [pts[i] for i in o]; vals = [vals[i] for i in o]
        cen = np.mean(pts[:-1], 0); xr = cen + (cen - pts[-1]); fr = f(xr)
        if fr < vals[0]:
            xe = cen + 2 * (cen - pts[-1]); fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = cen + 0.5 * (pts[-1] - cen); fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0] + 0.5 * (p - pts[0]) for p in pts]; vals = [f(p) for p in pts]
    i = int(np.argmin(vals))
    return pts[i], vals[i]


def shape(M, B, D):
    """The ellipsoid's shape: start from the discrete Lyapunov solution, then search (Nelder-Mead, deterministic) for the
    P whose push-holding ellipsoid reaches least far in the reading. A candidate only: the proof is the interval check."""
    L0 = np.linalg.cholesky(lyapunov(M))
    th = np.array([math.log(L0[0, 0]), L0[1, 0], math.log(L0[1, 1]), L0[2, 0], L0[2, 1], math.log(L0[2, 2])])
    f = lambda t: linear_extent(P_of(t), M, B, D)
    th, _ = nelder_mead(f, th, 1500, 0.5)
    for _ in range(3):
        th, _ = nelder_mead(f, th, 1500, 0.1)
    return P_of(th)


def lyapunov(M, iters=20000):
    Q = np.eye(3); P = Q.copy(); Mk = np.eye(3)
    for _ in range(iters):
        Mk = Mk @ M
        term = Mk.T @ Q @ Mk
        P += term
        if np.max(np.abs(term)) < 1e-14:
            break
    return P


def iv_matvec(Mx, v):
    return [sum(Mx[i][j] * v[j] for j in range(len(v))) for i in range(len(Mx))]


def iv_matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(len(Y))) for j in range(len(Y[0]))] for i in range(len(X))]


def sumsq_upper(v):
    """A proven upper bound of the sum of squares over a box (separable: each coordinate at its own largest square)."""
    return hi(sum((square_iv(t) for t in v), iv.mpf(0)))


def sumsq_lower(v):
    return lo(sum((square_iv(t) for t in v), iv.mpf(0)))


class Case:
    """One gain set and one response time. The ellipsoid is E(c) = {x : |T x|^2 <= c}, T upper triangular (exact binary
    numbers); the check runs in z = T x, where E(c) is the ball of radius sqrt(c)."""

    def __init__(self, kp, A, b, tau, T=None):
        self.kp, self.A, self.b, self.tau = kp, A, b, tau
        self.a, self.cd, self.D, self.R = case_constants(kp, A, b, tau)
        self.M = linear_matrix(kp, b, self.a, self.cd)
        self.B = push_vector(self.a)
        self.rho = max(abs(np.linalg.eigvals(self.M)))
        if T is None:
            P = shape(self.M, self.B, self.D)
            P = (P + P.T) / 2
            T = np.linalg.cholesky(P / P[0, 0]).T
        self.Tn = np.triu(np.array(T, float))
        self.T = [[iv.mpf(float(self.Tn[i][j])) for j in range(3)] for i in range(3)]
        # T^-1 enclosed by back substitution in interval arithmetic
        Ti = [[iv.mpf(0)] * 3 for _ in range(3)]
        for j in range(3):
            for i in (2, 1, 0):
                rhs = iv.mpf(1 if i == j else 0) - sum(self.T[i][k] * Ti[k][j] for k in range(i + 1, 3))
                Ti[i][j] = rhs / self.T[i][i]
        self.Ti = Ti
        self.rownorm_e = hi(iv.sqrt(iv.mpf(sumsq_upper(Ti[0]))))
        self.normTB = hi(iv.sqrt(iv.mpf(sumsq_upper(iv_matvec(self.T, [iv.mpf(float(x)) for x in self.B])))))

    def invertible(self):
        return all(self.Tn[i][i] > 0 for i in range(3))

    # --- the map
    def step(self, e, y, w):
        """One beat over a box and every push |d| <= D, with the engine's every rule (used where a box reaches the wall)."""
        kp, A, b, a, cd = self.kp, self.A, self.b, self.a, self.cd
        f = A * tanh_iv((kp * e + cd * w) / A)
        if hi(e) >= WALL:                                 # fail up: past the wall, full force up at once
            f = hull(f, iv.mpf(A))
        # never take back while it climbs above the centre: that rule needs f < 0 with e > 0 and w > 0; there
        # raw = kp e + cd w > 0 (kp > 0, cd >= 0), so f > 0 and the rule never fires on this law (lemma N)
        d = iv.mpf([-self.D, self.D])
        y2 = y - b * f + d
        return [(1 - a) * e + a * y2, y2, S * w + (1 - S) * a * (y2 - e)]

    def g_and_jacobian(self, e, y, w):
        """G (one beat without the push; inside the wall) and its Jacobian, enclosed over points or a box."""
        kp, A, b, a, cd = self.kp, self.A, self.b, self.a, self.cd
        t = tanh_iv((kp * e + cd * w) / A)
        sech2 = 1 - square_iv(t)
        fe, fw = kp * sech2, cd * sech2
        y2 = y - b * A * t
        G = [(1 - a) * e + a * y2, y2, S * w + (1 - S) * a * (y2 - e)]
        J = [[(1 - a) - a * b * fe, iv.mpf(a), -a * b * fw],
             [-b * fe, iv.mpf(1), -b * fw],
             [(1 - S) * a * (-b * fe - 1), iv.mpf((1 - S) * a), S - (1 - S) * a * b * fw]]
        return G, J

    def image_radius_upper(self, Z):
        """A proven upper bound of |T F(x, d)| over x = T^-1 z, z in the box Z, and every push |d| <= D.
        Inside the wall F(x, d) = G(x) + B d and, by the mean value theorem row by row,
        G(x) = G(m) + J(m)(x - m) + r with r in (J(X) - J(m))(X - m). The first part, as a function of z, is affine inside
        a norm, so convex: its largest value on Z is at a vertex. r and B d are bounded apart (the triangle inequality)."""
        mz = [iv.mpf((lo(zb) + hi(zb)) / 2) for zb in Z]
        X = iv_matvec(self.Ti, Z)
        if hi(X[0]) >= WALL:
            img = iv_matvec(self.T, self.step(*X))
            return hi(iv.sqrt(iv.mpf(sumsq_upper(img))))
        mx = iv_matvec(self.Ti, mz)
        Gm, Jm = self.g_and_jacobian(*mx)
        _, JX = self.g_and_jacobian(*X)
        g = iv_matvec(self.T, Gm)
        K = iv_matmul(iv_matmul(self.T, Jm), self.Ti)
        t1 = mpmath.mpf(0)
        for s0 in (0, 1):
            for s1 in (0, 1):
                for s2 in (0, 1):
                    v = (Z[0].a, Z[0].b)[s0], (Z[1].a, Z[1].b)[s1], (Z[2].a, Z[2].b)[s2]
                    dz = [v[j] - mz[j] for j in range(3)]
                    u = [g[i] + sum(K[i][j] * dz[j] for j in range(3)) for i in range(3)]
                    t1 = max(t1, sumsq_upper(u))
        r = iv_matvec(self.T, [sum((JX[i][j] - Jm[i][j]) * (X[j] - mx[j]) for j in range(3)) for i in range(3)])
        t2 = sumsq_upper(r)
        return hi(iv.sqrt(iv.mpf(t1)) + iv.sqrt(iv.mpf(t2)) + iv.mpf(self.D) * iv.mpf(self.normTB))

    def sampled_ok(self, c, n=40000, seed=3):
        """Not a proof: a quick look for a point of E(c) that one beat carries out, to skip a c the proof cannot pass."""
        rng = np.random.default_rng(seed)
        Z = rng.normal(size=(n, 3)); Z /= np.linalg.norm(Z, axis=1)[:, None]
        Z *= math.sqrt(c) * rng.uniform(0.8, 1.0, size=(n, 1)) ** (1 / 3)
        X = np.linalg.solve(self.Tn, Z.T).T
        e, y, w = X[:, 0], X[:, 1], X[:, 2]
        f = self.A * np.tanh((self.kp * e + self.cd * w) / self.A)
        f = np.where(e >= WALL, self.A, f)
        for d in (-self.D, self.D):
            y2 = y - self.b * f + d
            X2 = np.stack([(1 - self.a) * e + self.a * y2, y2, S * w + (1 - S) * self.a * (y2 - e)], 1)
            if (np.sum((X2 @ self.Tn.T) ** 2, 1) > c).any():
                return False
        return True

    def verify(self, c, grid=8, depth=12, budget=300000):
        c = mpmath.mpf(c)
        rootc = lo(iv.sqrt(iv.mpf(c)))
        half = float(hi(iv.sqrt(iv.mpf(c)))) * 1.0001
        edges = [-half + 2 * half * i / grid for i in range(grid)] + [half]
        stack = [([iv.mpf([edges[i], edges[i + 1]]), iv.mpf([edges[j], edges[j + 1]]), iv.mpf([edges[k], edges[k + 1]])], 0)
                 for i in range(grid) for j in range(grid) for k in range(grid)]
        checked, deepest = 0, 0
        while stack:
            Z, dep = stack.pop()
            checked += 1
            deepest = max(deepest, dep)
            if checked > budget:
                return False, checked, deepest, "budget"
            if sumsq_lower(Z) > c:
                continue                                    # the box lies wholly outside E(c)
            if self.image_radius_upper(Z) <= rootc:
                continue                                    # every point of the box lands inside E(c)
            if dep >= depth:
                return False, checked, deepest, [[float(lo(t)), float(hi(t))] for t in Z]
            n = max(range(3), key=lambda i: hi(Z[i]) - lo(Z[i]))
            mid = (lo(Z[n]) + hi(Z[n])) / 2                 # both halves share this one number, so they cover the box
            for part in ([lo(Z[n]), mid], [mid, hi(Z[n])]):
                nz = list(Z); nz[n] = iv.mpf(part); stack.append((nz, dep + 1))
        return True, checked, deepest, None

    def e_max(self, c):
        """A proven upper bound of |e| on E(c): sqrt(c) times the length of the first row of T^-1 (Cauchy-Schwarz)."""
        return float(hi(iv.sqrt(iv.mpf(c)) * iv.mpf(self.rownorm_e))) * (1 + 2 ** -50)

    def c_for(self, e):
        return (e / float(self.rownorm_e)) ** 2


# ------------------------------------------------------------------------------------------------ the cell certificate
def nx_lo(x):
    return np.nextafter(x, -np.inf)


def nx_hi(x):
    return np.nextafter(x, np.inf)


def float_down(x):
    f = float(x)
    return f if mpmath.mpf(f) <= x else float(np.nextafter(f, -np.inf))


def float_up(x):
    f = float(x)
    return f if mpmath.mpf(f) >= x else float(np.nextafter(f, np.inf))


class Cells:
    """A shape-free certificate. State space cut into cells [i h_e, (i+1) h_e] x [j h_y, (j+1) h_y] x [k h_w, (k+1) h_w],
    each h a power of two (so every cell edge is an exact binary number). Starting from the cell holding the centre, every
    cell's image under one beat, over the whole cell and every push |d| <= D, is enclosed in a box with outward rounding,
    and every cell that box touches is added; this runs until no new cell appears. The union S is then invariant: every
    state in S goes, for every push, to a state in S, because every cell of S was mapped and everything its image touches
    is in S. So the loop, started at the centre, never leaves S, and |e| never exceeds S's furthest cell edge.

    Enclosures: the force A tanh(raw / A) is increasing in raw = kp e + cd w (kp > 0, cd >= 0), so over a cell it lies
    between its values at the cell's lowest and highest raw, both lattice points; those values are computed once with
    mpmath at 120 bits and rounded outward to double precision. Every other operation (+, -, x) is IEEE-754 double
    precision, correct to half a unit, and each result is moved one unit outward (nextafter): an outward-rounded interval
    arithmetic. The constant 1 - a is carried as an interval."""

    def __init__(self, cs, n=20, span=4.0):
        self.cs = cs
        M, B = cs.M, cs.B
        x, tot = B.copy(), np.zeros(3)
        for _ in range(6000):
            tot += np.abs(x); x = M @ x
        self.ext = cs.D * tot                                  # how far each part of the state reaches, linear loop
        self.h = [2.0 ** math.floor(math.log2(self.ext[i] / n)) for i in range(3)]
        self.N = [int(math.ceil(span * self.ext[i] / self.h[i])) for i in range(3)]
        he, hw, Ne, Nw = self.h[0], self.h[2], self.N[0], self.N[2]
        A = mpmath.mpf(cs.A)
        lo_tab = np.empty((2 * Ne + 1, 2 * Nw + 1)); hi_tab = np.empty_like(lo_tab)
        for ii in range(-Ne, Ne + 1):
            for kk in range(-Nw, Nw + 1):
                raw = mpmath.mpf(cs.kp) * mpmath.mpf(ii * he) + mpmath.mpf(cs.cd) * mpmath.mpf(kk * hw)
                v = A * mpmath.tanh(raw / A)
                lo_tab[ii + Ne, kk + Nw] = float_down(max(v - EPS, -A))
                hi_tab[ii + Ne, kk + Nw] = float_up(min(v + EPS, A))
        self.lo_tab, self.hi_tab = lo_tab, hi_tab
        one_minus_a = 1 - mpmath.mpf(cs.a)
        self.om = (float_down(one_minus_a), float_up(one_minus_a))

    def image(self, I, J, K):
        """Index ranges of the cells each cell's image touches (outward-rounded interval arithmetic)."""
        cs = self.cs
        he, hy, hw = self.h
        Ne, Nw = self.N[0], self.N[2]
        e_lo, e_hi = I * he, (I + 1) * he
        y_lo, y_hi = J * hy, (J + 1) * hy
        w_lo, w_hi = K * hw, (K + 1) * hw
        f_lo = self.lo_tab[I + Ne, K + Nw]
        f_hi = self.hi_tab[I + 1 + Ne, K + 1 + Nw]
        f_hi = np.where(e_hi >= WALL, cs.A, f_hi)              # fail up past the wall: full force up
        bf_lo, bf_hi = nx_lo(cs.b * f_lo), nx_hi(cs.b * f_hi)
        y2_lo = nx_lo(nx_lo(y_lo - bf_hi) - cs.D)
        y2_hi = nx_hi(nx_hi(y_hi - bf_lo) + cs.D)
        om_lo, om_hi = self.om
        oe_lo = np.minimum(nx_lo(om_lo * e_lo), nx_lo(om_hi * e_lo))
        oe_hi = np.maximum(nx_hi(om_lo * e_hi), nx_hi(om_hi * e_hi))
        e2_lo = nx_lo(oe_lo + nx_lo(cs.a * y2_lo))
        e2_hi = nx_hi(oe_hi + nx_hi(cs.a * y2_hi))
        ha = 0.5 * cs.a
        d_lo, d_hi = nx_lo(y2_lo - e_hi), nx_hi(y2_hi - e_lo)
        w2_lo = nx_lo(0.5 * w_lo + nx_lo(ha * d_lo))
        w2_hi = nx_hi(0.5 * w_hi + nx_hi(ha * d_hi))
        return (np.floor(e2_lo / he).astype(np.int64), np.floor(e2_hi / he).astype(np.int64),
                np.floor(y2_lo / hy).astype(np.int64), np.floor(y2_hi / hy).astype(np.int64),
                np.floor(w2_lo / hw).astype(np.int64), np.floor(w2_hi / hw).astype(np.int64))

    def close(self, max_cells=20_000_000):
        Ne, Ny, Nw = self.N
        S = np.zeros((2 * Ne, 2 * Ny, 2 * Nw), dtype=bool)
        done = np.zeros_like(S)
        S[Ne, Ny, Nw] = True                                   # the cell [0, h_e] x [0, h_y] x [0, h_w] holds the centre
        rounds = 0
        while True:
            new = S & ~done
            idx = np.nonzero(new)
            if idx[0].size == 0:
                break
            rounds += 1
            done |= new
            I, J, K = idx[0] - Ne, idx[1] - Ny, idx[2] - Nw
            if (I + 1 >= Ne).any() or (I < -Ne).any() or (K + 1 >= Nw).any() or (K < -Nw).any():
                return None, "the set reached the edge of the grid"
            e0, e1, y0, y1, w0, w1 = self.image(I, J, K)
            if (e0 < -Ne).any() or (e1 >= Ne).any() or (y0 < -Ny).any() or (y1 >= Ny).any() or (w0 < -Nw).any() or (w1 >= Nw).any():
                return None, "the set reached the edge of the grid"
            # every image box marked at once: +1 / -1 at its eight corners, then running sums along the three axes
            # (a cell is covered when its sum is positive)
            diff = np.zeros((2 * Ne + 1, 2 * Ny + 1, 2 * Nw + 1), dtype=np.int32)
            a0, a1, b0, b1, c0, c1 = e0 + Ne, e1 + Ne + 1, y0 + Ny, y1 + Ny + 1, w0 + Nw, w1 + Nw + 1
            for ea, sa in ((a0, 1), (a1, -1)):
                for eb, sb in ((b0, 1), (b1, -1)):
                    for ec, sc in ((c0, 1), (c1, -1)):
                        np.add.at(diff, (ea, eb, ec), sa * sb * sc)
            np.cumsum(diff, axis=0, out=diff); np.cumsum(diff, axis=1, out=diff); np.cumsum(diff, axis=2, out=diff)
            S |= diff[:-1, :-1, :-1] > 0
            del diff
            if S.sum() > max_cells:
                return None, "too many cells"
        self.rounds = rounds
        return S, None

    def e_extent(self, S):
        Ne = self.N[0]
        ii = np.nonzero(S.any(axis=(1, 2)))[0] - Ne
        return max((ii.max() + 1) * self.h[0], -ii.min() * self.h[0])

    def mp_check(self, S, n=2000, seed=5):
        """A second, independent enclosure (mpmath interval arithmetic, the map written out again) on n cells of S, the
        furthest ones first: each image must lie inside S."""
        Ne, Ny, Nw = self.N
        cells = np.argwhere(S)
        far = np.argsort(-np.abs(cells[:, 0] - Ne + 0.5))[: n // 2]
        rng = np.random.default_rng(seed)
        pick = np.concatenate([far, rng.choice(len(cells), size=min(n - len(far), len(cells)), replace=False)])
        he, hy, hw = self.h
        for c in cells[pick]:
            i, j, k = int(c[0]) - Ne, int(c[1]) - Ny, int(c[2]) - Nw
            box = [iv.mpf([i * he, (i + 1) * he]), iv.mpf([j * hy, (j + 1) * hy]), iv.mpf([k * hw, (k + 1) * hw])]
            img = self.cs.step(*box)
            rng_idx = [(int(mpmath.floor(lo(t) / h)), int(mpmath.floor(hi(t) / h))) for t, h in zip(img, self.h)]
            (a0, a1), (b0, b1), (c0, c1) = rng_idx
            if a0 < -Ne or a1 >= Ne or b0 < -Ny or b1 >= Ny or c0 < -Nw or c1 >= Nw:
                return False
            if not S[a0 + Ne:a1 + Ne + 1, b0 + Ny:b1 + Ny + 1, c0 + Nw:c1 + Nw + 1].all():
                return False
        return True


def prove_ellipsoid(cs):
    e_lin = linear_extent(cs.Tn.T @ cs.Tn, cs.M, cs.B, cs.D)
    out = {"linear_extent_of_shape": round(float(e_lin), 6), "T": cs.Tn.tolist(), "tries": []}
    if not cs.rho < 1.0 or not cs.invertible():
        out.update(certified=False, why="the linear loop at the centre is not contractive, or T is singular")
        return out
    e = max(cs.R, e_lin)
    while True:
        c = cs.c_for(e)
        if cs.e_max(c) >= WALL:
            break
        if cs.sampled_ok(c):
            ok, checked, deepest, where = cs.verify(c)
            out["tries"].append({"c": c, "e_max": cs.e_max(c), "certified": ok, "boxes": checked, "depth": deepest,
                                 "failed_at": where})
            if ok:
                out.update(certified=True, c=c, e_max=cs.e_max(c), boxes=checked)
                return out
        else:
            out["tries"].append({"c": c, "e_max": cs.e_max(c), "certified": False, "sampled_counterexample": True})
        e *= 1.05
    out.update(certified=False, why="no ellipsoid of this shape is held inside the wall (the force saturates)")
    return out


def prove_cells(cs, n):
    C = Cells(cs, n=n)
    S, why = C.close(max_cells=80_000_000)
    out = {"cells_per_reach": n, "cell_size": C.h, "grid_half_cells": C.N}
    if S is None:
        out.update(certified=False, why=why)
        return out
    e = C.e_extent(S)
    cross = C.mp_check(S)
    packed = np.packbits(S)
    out.update(certified=bool(e < WALL and cross), cells=int(S.sum()), rounds=C.rounds, e_max=float(e),
               second_enclosure_agrees_on_2000_cells=bool(cross),
               set_sha256=hashlib.sha256(packed.tobytes()).hexdigest())
    if e >= WALL:
        out["why"] = "the invariant set reaches the wall"
    return out


def prove(args):
    kp, A, b, tau, n = args
    t0 = time.time()
    cs = Case(kp, A, b, tau)
    ell = prove_ellipsoid(cs)
    cel = prove_cells(cs, n)
    best = min((m for m in (ell, cel) if m.get("certified")), key=lambda m: m["e_max"], default=None)
    out = {"kp": kp, "A": A, "b": b, "tau_beats": tau, "damping_cd": round(cs.cd, 6), "follow_a": round(cs.a, 6),
           "push_D": round(cs.D, 6), "R_star": round(cs.R, 6), "linear_spectral_radius": round(float(cs.rho), 6),
           "ellipsoid": ell, "cells": cel, "certified": best is not None}
    if best is not None:
        out.update(e_max=round(best["e_max"], 6), e_max_over_R_star=round(best["e_max"] / cs.R, 4),
                   wall_margin=round(WALL - best["e_max"], 6), by="ellipsoid" if best is ell else "cells")
    out["elapsed_s"] = round(time.time() - t0, 1)
    return out


def page(rows):
    from tools.legal import stamp
    proved = sum(1 for r in rows if r.get("certified"))
    L = ["# The damped, lagging compass loop: proved bounded, inside the wall", "",
         "Class T: a computer-assisted proof with rigorous interval arithmetic, written by `tools/prove_compass_lag.py`. It "
         "closes the item `docs/ENGINE_PROOFS.md` left open: the loop with the engine's default damping on a muscle that "
         "reacts late. The model is M2 of `tools/compass_loop.py`, the loop the engine's own records computed, with the "
         "engine's own law (`omnicompass/compass_law.py`, `CompassLaw.force`): the pull kp e, the damping kd v on the "
         "law's smoothed velocity estimate, the smooth cap A tanh, fail up past the wall, no take-back while the reading "
         "climbs above the centre. The muscle follows its lever with response time tau (an exact first-order step). Each "
         "beat the load takes a push d of any size up to D, any sign, in any order.", "",
         "**The claim, for each proved row.** From the centre, for every sequence of pushes with |d| <= D, the reading never "
         "goes further than e_max from the centre, for ever. It never reaches the wall (0.45 from the centre). The state "
         "(reading, muscle target, velocity estimate) stays inside a set that one beat provably maps into itself.", "",
         "**How it is proved.** Two independent methods; a row is proved if either closes, and the smaller bound is shown.", "",
         "- *Ellipsoid.* A set {x : |T x|^2 <= c}, its shape searched for and then checked: the set is cut into boxes, and for "
         "each box the one-beat image over the whole box and every push is enclosed (mean value form, tanh enclosed by its "
         "monotonicity at 120 bits, outward rounding); every box must land inside. Boxes are split until they do.",
         "- *Cells.* No shape assumed. The state space is cut into small cells with power-of-two sizes; starting from the "
         "cell holding the centre, each cell's image over the whole cell and every push is enclosed in a box (outward-rounded "
         "interval arithmetic: tanh at the cell's corners at 120 bits, every other step in double precision moved one unit "
         "outward), and every cell it touches is added, until nothing new appears. Every cell of the set has been mapped and "
         "everything it reaches is in the set, so the set holds the loop for ever. A second enclosure, the map written again "
         "in mpmath interval arithmetic, re-checks 2,000 cells (the furthest first).", "",
         "**Lemma N (no take-back never fires on this law).** The rule needs f < 0 with e > 0 and v > 0; there "
         "raw = kp e + kd v > 0 (kp > 0, kd >= 0), so f > 0. The rule cannot change any beat of this loop.", "",
         f"## Result: {proved} of {len(rows)} proved", "",
         "| kp | A | b | tau (beats) | Damping cd | Push D | R* | Proved | By | e_max | e_max / R* | Margin to the wall | Ellipsoid | Cells |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        el, ce = r["ellipsoid"], r["cells"]
        fmt = lambda m: (f"{m['e_max']:.4f}" if m.get("certified") else "not closed")
        L.append(f"| {r['kp']:g} | {r['A']:g} | {r['b']:g} | {r['tau_beats']:g} | {r['damping_cd']:.4f} | {r['push_D']:.5f} | "
                 f"{r['R_star']:.5f} | {'**yes**' if r.get('certified') else 'no'} | {r.get('by', '')} | "
                 f"{r.get('e_max', '')} | {r.get('e_max_over_R_star', '')} | {r.get('wall_margin', '')} | {fmt(el)} | {fmt(ce)} |")
    L += ["", "R* = (A / kp) artanh(D / (b A)) is the steady offset a constant push holds the loop at, and the ball the "
          "undamped proof keeps (L3); e_max / R* above 1 is room the proof allows for the lag and the damping's estimate "
          "(the runs in `results/model_gate/COMPASS_LOOP.md` stay within 1.105 R* with the default damping). The bounds are "
          "what the two methods can certify, not the worst case itself.", "",
          "## What this does not claim", "",
          "- It is a theorem about model M2 with the constants shown (double-precision values, as the engine computes them), "
          "in exact real arithmetic. It is not a measurement of any machine (class P or L).",
          "- It covers these 8 cases: the two gain sets and four response times of `tools/compass_loop.py`, default damping.",
          "- A real muscle may not be first order, and its delay may differ from the tau the damping was set for; those "
          "cases are not covered here.", "",
          "Every ellipsoid (T, c, every c tried, box counts) and every cell set (cell sizes, count, a SHA-256 of the set) is "
          "in `COMPASS_LAG_PROOF.json`; `python3 tools/prove_compass_lag.py` rebuilds it (about 10 minutes on 4 cores)."]
    return "\n".join(stamp(L)) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(g["kp"], g["A"], g["b"], t, 40) for g in GAINS for t in TAUS]
    part = OUT / "COMPASS_LAG_PROOF.partial.jsonl"
    done = {}
    if part.exists():                                   # cases already proved by an earlier, interrupted run
        for line in part.read_text().splitlines():
            r = json.loads(line); done[(r["kp"], r["A"], r["b"], r["tau_beats"])] = r
    todo = [j for j in jobs if j[:4] not in done]
    with ProcessPoolExecutor(4) as ex, part.open("a") as fh:
        for r in ex.map(prove, todo):
            done[(r["kp"], r["A"], r["b"], r["tau_beats"])] = r
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(json.dumps({k: r.get(k) for k in ("kp", "tau_beats", "certified", "by", "e_max", "e_max_over_R_star", "elapsed_s")}), flush=True)
    rows = [done[j[:4]] for j in jobs]
    part.unlink()
    (OUT / "COMPASS_LAG_PROOF.json").write_text(json.dumps({
        "class": "T, computer-assisted (rigorous interval arithmetic); a theorem about model M2 with the stated constants",
        "model": "tools/compass_loop.py M2 with omnicompass/compass_law.py CompassLaw.force, default damping",
        "wall_from_centre": WALL, "rows": rows}, indent=1) + "\n")
    (OUT / "COMPASS_LAG_PROOF.md").write_text(page(rows))
    for r in rows:
        print(json.dumps({k: r.get(k) for k in ("kp", "tau_beats", "damping_cd", "certified", "by", "e_max", "e_max_over_R_star",
                                                "wall_margin", "elapsed_s")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
