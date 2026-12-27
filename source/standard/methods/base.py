# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""What every rival method shares: its parameters with their ranges, a seeded random source, and small numeric helpers."""
from __future__ import annotations

import math
import random


class Method:
    NAME = ""
    FAMILY = ""
    KIND = ""
    REF = ""            # the published method this implements
    PARAMS = {}         # name -> (default, low, high): the method's own settings, the muscles Omni-Compass may govern

    def __init__(self, seed=28, **params):
        self.p = {k: v[0] for k, v in self.PARAMS.items()}
        for k, v in params.items():
            if k not in self.PARAMS:
                raise KeyError(f"{self.NAME}: no parameter {k}")
            self.p[k] = v
        self.rng = random.Random(seed)


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def solve(a, b):
    """Gaussian elimination with partial pivoting: x with a x = b (a square, small)."""
    n = len(b)
    m = [list(map(float, a[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[piv][c]) < 1e-12:
            m[piv][c] = 1e-12
        m[c], m[piv] = m[piv], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    return [m[i][n] / m[i][i] for i in range(n)]


def cholesky(a):
    """Lower-triangular l with l l^T = a (a symmetric positive definite, small); a tiny jitter keeps it defined."""
    n = len(a)
    lo = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = a[i][j] - sum(lo[i][k] * lo[j][k] for k in range(j))
            if i == j:
                lo[i][j] = math.sqrt(max(s, 1e-12))
            else:
                lo[i][j] = s / lo[j][j]
    return lo


def demand(obs):
    """The work the service carries, in copies' worth at full use: use per copy times copies."""
    return max(0.0, obs["y"]) * max(1.0, obs["u"])


def need(obs, d=None):
    """The count that would carry the demand at the target use."""
    d = demand(obs) if d is None else d
    return d / max(1e-6, obs["r"])
