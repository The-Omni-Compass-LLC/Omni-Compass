# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The estimators and forecasters: each reads the load z at time t and forecasts it h seconds ahead.

update(t, z); forecast(h). Used alone as a predictive scaler (control.Predictive) or inside a model-based controller.
"""
from __future__ import annotations

import math

from .base import Method, cholesky, mean, solve


class _Estimator(Method):
    KIND = "estimator"

    def __init__(self, **kw):
        super().__init__(**kw)
        self.t, self.dt = None, 5.0

    def _tick(self, t):
        if self.t is not None and t > self.t:
            self.dt = t - self.t
        self.t = t


# ------------------------------------------------------------------------------------------------------ state estimation
class Kalman(_Estimator):
    """Kalman filter on a local linear trend: state (level, trend per second), x+ = F x + w, z = level + v. The process
    noises are set by their base-10 logarithms (log_q_level, log_q_trend), the scale they are tuned on."""
    NAME, FAMILY, REF = "kalman", "state estimation", "Kalman (1960); Harvey, Forecasting, Structural Time Series (1989)"
    PARAMS = {"log_q_level": (-1.301, -6.0, 1.0), "log_q_trend": (-6.0, -10.0, -2.0), "r_meas": (1.0, 1e-4, 100.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.x = None
        self.P = [[100.0, 0.0], [0.0, 1.0]]

    def update(self, t, z):
        self._tick(t)
        if self.x is None:
            self.x = [z, 0.0]
            return
        p, dt = self.p, self.dt
        ql, qt = 10.0 ** p["log_q_level"], 10.0 ** p["log_q_trend"]
        x = [self.x[0] + dt * self.x[1], self.x[1]]                       # predict
        P = self.P
        Pp = [[P[0][0] + dt * (P[1][0] + P[0][1]) + dt * dt * P[1][1] + ql * dt, P[0][1] + dt * P[1][1]],
              [P[1][0] + dt * P[1][1], P[1][1] + qt * dt]]
        s = Pp[0][0] + p["r_meas"]                                       # update
        k = [Pp[0][0] / s, Pp[1][0] / s]
        y = z - x[0]
        self.x = [x[0] + k[0] * y, x[1] + k[1] * y]
        self.P = [[(1 - k[0]) * Pp[0][0], (1 - k[0]) * Pp[0][1]], [Pp[1][0] - k[1] * Pp[0][0], Pp[1][1] - k[1] * Pp[0][1]]]

    def forecast(self, h):
        return 0.0 if self.x is None else self.x[0] + h * self.x[1]


class ExtendedKalman(_Estimator):
    """Extended Kalman filter on the log of the load (a positive, multiplicative process): state (log level, log trend),
    measurement z = exp(log level) + v, linearized at the prediction (H = [exp(x0), 0])."""
    NAME, FAMILY, REF = "ekf", "state estimation", "Jazwinski, Stochastic Processes and Filtering Theory (1970), ch. 8"
    PARAMS = {"log_q_level": (-3.0, -7.0, 0.0), "log_q_trend": (-8.0, -12.0, -3.0), "r_rel": (0.05, 1e-4, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.x, self.P = None, [[1.0, 0.0], [0.0, 1e-4]]

    def update(self, t, z):
        self._tick(t)
        z = max(z, 1e-6)
        if self.x is None:
            self.x = [math.log(z), 0.0]
            return
        p, dt = self.p, self.dt
        x = [self.x[0] + dt * self.x[1], self.x[1]]
        P = self.P
        Pp = [[P[0][0] + dt * (P[1][0] + P[0][1]) + dt * dt * P[1][1] + 10.0 ** p["log_q_level"] * dt, P[0][1] + dt * P[1][1]],
              [P[1][0] + dt * P[1][1], P[1][1] + 10.0 ** p["log_q_trend"] * dt]]
        hx = math.exp(x[0])
        r = (p["r_rel"] * max(hx, 1e-6)) ** 2
        s = hx * Pp[0][0] * hx + r
        k = [Pp[0][0] * hx / s, Pp[1][0] * hx / s]
        y = z - hx
        self.x = [x[0] + k[0] * y, x[1] + k[1] * y]
        self.P = [[Pp[0][0] - k[0] * hx * Pp[0][0], Pp[0][1] - k[0] * hx * Pp[0][1]],
                  [Pp[1][0] - k[1] * hx * Pp[0][0], Pp[1][1] - k[1] * hx * Pp[0][1]]]

    def forecast(self, h):
        return 0.0 if self.x is None else math.exp(self.x[0] + h * self.x[1])


class UnscentedKalman(_Estimator):
    """Unscented Kalman filter on the same log-level model: five sigma points (n = 2, alpha 1, beta 2, kappa 1) through
    the nonlinear measurement, no linearization."""
    NAME, FAMILY, REF = "ukf", "state estimation", "Julier and Uhlmann (1997), A new extension of the Kalman filter"
    PARAMS = {"log_q_level": (-3.0, -7.0, 0.0), "log_q_trend": (-8.0, -12.0, -3.0), "r_rel": (0.05, 1e-4, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.x, self.P = None, [[1.0, 0.0], [0.0, 1e-4]]

    def update(self, t, z):
        self._tick(t)
        z = max(z, 1e-6)
        if self.x is None:
            self.x = [math.log(z), 0.0]
            return
        p, dt = self.p, self.dt
        x = [self.x[0] + dt * self.x[1], self.x[1]]
        P = self.P
        Pp = [[P[0][0] + dt * (P[1][0] + P[0][1]) + dt * dt * P[1][1] + 10.0 ** p["log_q_level"] * dt, P[0][1] + dt * P[1][1]],
              [P[1][0] + dt * P[1][1], P[1][1] + 10.0 ** p["log_q_trend"] * dt]]
        n, lam = 2, 1.0                                  # alpha 1, kappa 1: lambda = alpha^2 (n + kappa) - n
        L = cholesky([[(n + lam) * Pp[i][j] for j in range(2)] for i in range(2)])
        pts = [x] + [[x[0] + L[0][i] * s, x[1] + L[1][i] * s] for i in range(2) for s in (1.0, -1.0)]
        pts = [pts[0], pts[1], pts[3], pts[2], pts[4]]
        wm = [lam / (n + lam)] + [1.0 / (2 * (n + lam))] * 4
        wc = [wm[0] + 2.0] + wm[1:]                       # beta 2
        zs = [math.exp(q[0]) for q in pts]
        zm = sum(w * zz for w, zz in zip(wm, zs))
        r = (p["r_rel"] * max(zm, 1e-6)) ** 2
        szz = sum(w * (zz - zm) ** 2 for w, zz in zip(wc, zs)) + r
        sxz = [sum(w * (q[i] - x[i]) * (zz - zm) for w, q, zz in zip(wc, pts, zs)) for i in range(2)]
        k = [sxz[0] / szz, sxz[1] / szz]
        self.x = [x[0] + k[0] * (z - zm), x[1] + k[1] * (z - zm)]
        self.P = [[Pp[i][j] - k[i] * szz * k[j] for j in range(2)] for i in range(2)]

    def forecast(self, h):
        """The predictive mean of the load, E[exp(x)] = exp(m + v / 2) with m and v the predicted log level's mean and
        variance h seconds on: the unscented update matches z to that mean, so the median exp(m) would read low by v / 2."""
        if self.x is None:
            return 0.0
        P = self.P
        v = P[0][0] + 2.0 * h * P[0][1] + h * h * P[1][1] + 10.0 ** self.p["log_q_level"] * h
        return math.exp(self.x[0] + h * self.x[1] + 0.5 * v)


class ParticleFilter(_Estimator):
    """Bootstrap particle filter on the log-level random walk with drift: N particles, Gaussian likelihood on the relative
    error, systematic resampling when the effective sample size falls below half."""
    NAME, FAMILY, REF = "particle_filter", "state estimation", "Gordon, Salmond and Smith (1993), Novel approach to nonlinear/non-Gaussian estimation"
    PARAMS = {"n": (200.0, 20.0, 2000.0), "q_level": (0.02, 1e-4, 1.0), "r_rel": (0.05, 1e-3, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.x, self.w, self.g = None, None, 0.0

    def update(self, t, z):
        self._tick(t)
        z = max(z, 1e-6)
        n = int(self.p["n"])
        if self.x is None:
            self.x = [math.log(z) + self.rng.gauss(0.0, 0.1) for _ in range(n)]
            self.w = [1.0 / n] * n
            self.z1 = z
            return
        sd = self.p["q_level"] * math.sqrt(self.dt / 5.0)
        self.x = [xi + self.g * self.dt + self.rng.gauss(0.0, sd) for xi in self.x]
        r = self.p["r_rel"]
        lw = [-0.5 * ((z - math.exp(xi)) / (r * z)) ** 2 for xi in self.x]
        m = max(lw)
        w = [wi * math.exp(l - m) for wi, l in zip(self.w, lw)]
        s = sum(w) or 1.0
        self.w = [wi / s for wi in w]
        if 1.0 / sum(wi * wi for wi in self.w) < n / 2:          # systematic resampling
            u0, c, j, out = self.rng.random() / n, self.w[0], 0, []
            for i in range(n):
                u = u0 + i / n
                while u > c and j < n - 1:
                    j += 1
                    c += self.w[j]
                out.append(self.x[j])
            self.x, self.w = out, [1.0 / n] * n
        self.g = 0.9 * self.g + 0.1 * (math.log(z) - math.log(self.z1)) / self.dt
        self.z1 = z

    def forecast(self, h):
        if self.x is None:
            return 0.0
        return sum(wi * math.exp(xi + self.g * h) for wi, xi in zip(self.w, self.x))


class MovingHorizon(_Estimator):
    """Moving-horizon estimation: the level and trend that best fit the last W readings by least squares (with a weight
    rho on the arrival cost that ties the fit to the previous estimate), the level kept non-negative."""
    NAME, FAMILY, REF = "mhe", "state estimation", "Rao, Rawlings and Mayne (2003), Constrained state estimation (MHE)"
    PARAMS = {"window": (24.0, 4.0, 240.0), "rho": (0.1, 0.0, 10.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.hist, self.est = [], None

    def update(self, t, z):
        self._tick(t)
        self.hist = (self.hist + [(t, z)])[-int(self.p["window"]):]
        if len(self.hist) < 2:
            self.est = (z, 0.0, t)
            return
        t0 = self.hist[-1][0]
        a = [[0.0, 0.0], [0.0, 0.0]]
        b = [0.0, 0.0]
        for tt, zz in self.hist:
            phi = [1.0, tt - t0]
            for i in range(2):
                b[i] += phi[i] * zz
                for j in range(2):
                    a[i][j] += phi[i] * phi[j]
        if self.est is not None:                                  # arrival cost toward the last estimate
            lvl = self.est[0] + self.est[1] * (t0 - self.est[2])
            a[0][0] += self.p["rho"]
            b[0] += self.p["rho"] * lvl
            a[1][1] += self.p["rho"]
            b[1] += self.p["rho"] * self.est[1]
        lv, tr = solve(a, b)
        self.est = (max(0.0, lv), tr, t0)

    def forecast(self, h):
        return 0.0 if self.est is None else max(0.0, self.est[0] + self.est[1] * h)


# ------------------------------------------------------------------------------------------------------------ forecasting
class Holt(_Estimator):
    """Holt's linear exponential smoothing (level and trend), the forecaster the model-based controllers use."""
    NAME, FAMILY, REF = "holt", "forecasting", "Holt (1957), Forecasting seasonals and trends by exponentially weighted averages"
    PARAMS = {"alpha": (0.3, 0.01, 1.0), "beta": (0.05, 0.0, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.l, self.b = None, 0.0

    def update(self, t, z):
        self._tick(t)
        if self.l is None:
            self.l = z
            return
        a, bb = self.p["alpha"], self.p["beta"]
        l0 = self.l
        self.l = a * z + (1 - a) * (self.l + self.b)
        self.b = bb * (self.l - l0) + (1 - bb) * self.b

    def forecast(self, h):
        return 0.0 if self.l is None else self.l + self.b * h / max(1e-6, self.dt)


class HoltWinters(_Estimator):
    """Holt-Winters additive seasonal smoothing: level, trend and a season of m readings."""
    NAME, FAMILY, REF = "holt_winters", "forecasting", "Winters (1960), Forecasting sales by exponentially weighted moving averages"
    PARAMS = {"alpha": (0.3, 0.01, 1.0), "beta": (0.02, 0.0, 1.0), "gamma": (0.1, 0.0, 1.0), "m": (24.0, 2.0, 2016.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.l, self.b, self.s, self.k = None, 0.0, None, 0

    def update(self, t, z):
        self._tick(t)
        m = int(self.p["m"])
        if self.l is None:
            self.l, self.s = z, [0.0] * m
            return
        a, bb, g = self.p["alpha"], self.p["beta"], self.p["gamma"]
        i = self.k % m
        l0 = self.l
        self.l = a * (z - self.s[i]) + (1 - a) * (self.l + self.b)
        self.b = bb * (self.l - l0) + (1 - bb) * self.b
        self.s[i] = g * (z - self.l) + (1 - g) * self.s[i]
        self.k += 1

    def forecast(self, h):
        if self.l is None:
            return 0.0
        steps = max(1, int(round(h / max(1e-6, self.dt))))
        return self.l + self.b * steps + self.s[(self.k + steps - 1) % int(self.p["m"])]


class ARIMA(_Estimator):
    """ARIMA(p, 1, 0): an autoregression of order p on the first differences, fitted by least squares on the last W
    readings, forecast by iterating the recursion and summing the differences back."""
    NAME, FAMILY, REF = "arima", "forecasting", "Box and Jenkins, Time Series Analysis (1970), ch. 4 and 6"
    PARAMS = {"order": (2.0, 1.0, 6.0), "window": (60.0, 12.0, 600.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.z, self.phi = [], []

    def update(self, t, z):
        self._tick(t)
        self.z = (self.z + [z])[-int(self.p["window"]):]
        p = int(self.p["order"])
        d = [self.z[i + 1] - self.z[i] for i in range(len(self.z) - 1)]
        if len(d) <= p + 2:
            self.phi = [0.0] * p
            return
        a = [[1e-6 if i == j else 0.0 for j in range(p)] for i in range(p)]
        b = [0.0] * p
        for k in range(p, len(d)):
            x = [d[k - 1 - j] for j in range(p)]
            for i in range(p):
                b[i] += x[i] * d[k]
                for j in range(p):
                    a[i][j] += x[i] * x[j]
        self.phi = solve(a, b)

    def forecast(self, h):
        if not self.z:
            return 0.0
        p = len(self.phi)
        d = [self.z[i + 1] - self.z[i] for i in range(len(self.z) - 1)][-p:] if p else []
        d = [0.0] * (p - len(d)) + d
        level = self.z[-1]
        for _ in range(max(1, int(round(h / max(1e-6, self.dt))))):
            nxt = sum(self.phi[j] * d[-1 - j] for j in range(p)) if p else 0.0
            level += nxt
            d = d[1:] + [nxt] if p else d
        return level


class GaussianProcess(_Estimator):
    """Gaussian-process regression of the load on time over the last W readings: squared-exponential kernel (length ell,
    variance s2) plus noise n2 on a constant mean; the posterior mean at t + h."""
    NAME, FAMILY, REF = "gaussian_process", "forecasting", "Rasmussen and Williams, Gaussian Processes for ML (2006), ch. 2"
    PARAMS = {"window": (24.0, 4.0, 60.0), "ell_s": (300.0, 10.0, 7200.0), "noise": (0.1, 1e-4, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.h = []

    def update(self, t, z):
        self._tick(t)
        self.h = (self.h + [(t, z)])[-int(self.p["window"]):]

    def forecast(self, h):
        if not self.h:
            return 0.0
        ts = [a for a, _ in self.h]
        zs = [b for _, b in self.h]
        mu = mean(zs)
        s2 = max(1e-9, mean([(z - mu) ** 2 for z in zs]) or 1e-9)
        ell = self.p["ell_s"]
        n = len(ts)
        K = [[s2 * math.exp(-0.5 * ((ts[i] - ts[j]) / ell) ** 2) + (self.p["noise"] * s2 if i == j else 0.0) for j in range(n)] for i in range(n)]
        alpha = solve(K, [z - mu for z in zs])
        tq = ts[-1] + h
        k = [s2 * math.exp(-0.5 * ((tq - ti) / ell) ** 2) for ti in ts]
        return mu + sum(ki * ai for ki, ai in zip(k, alpha))


class NeuralForecast(_Estimator):
    """A small neural forecaster: a one-hidden-layer network (k inputs, 8 tanh units) on the last k readings scaled by
    their mean, trained online by stochastic gradient descent on each new reading; multi-step forecasts by iterating."""
    NAME, FAMILY, REF = "neural_forecast", "forecasting", "Zhang, Patuwo and Hu (1998), Forecasting with artificial neural networks"
    PARAMS = {"lags": (6.0, 2.0, 24.0), "hidden": (8.0, 2.0, 32.0), "lr": (0.02, 1e-4, 0.5)}

    def __init__(self, **kw):
        super().__init__(**kw)
        k, m = int(self.p["lags"]), int(self.p["hidden"])
        self.W1 = [[self.rng.gauss(0.0, 0.3) for _ in range(k)] for _ in range(m)]
        self.b1 = [0.0] * m
        self.W2 = [self.rng.gauss(0.0, 0.3) for _ in range(m)]
        self.b2 = 0.0
        self.z = []

    def _net(self, x):
        hid = [math.tanh(sum(w * xi for w, xi in zip(row, x)) + b) for row, b in zip(self.W1, self.b1)]
        return sum(w * hh for w, hh in zip(self.W2, hid)) + self.b2, hid

    def update(self, t, z):
        self._tick(t)
        k = int(self.p["lags"])
        if len(self.z) >= k:
            sc = mean(self.z[-k:]) or 1.0
            x = [v / sc - 1.0 for v in self.z[-k:]]
            y = z / sc - 1.0
            out, hid = self._net(x)
            g = out - y
            lr = self.p["lr"]
            for j in range(len(hid)):
                gh = g * self.W2[j] * (1.0 - hid[j] ** 2)
                self.W2[j] -= lr * g * hid[j]
                self.b1[j] -= lr * gh
                for i in range(k):
                    self.W1[j][i] -= lr * gh * x[i]
            self.b2 -= lr * g
        self.z = (self.z + [z])[-max(k, 1) * 4:]

    def forecast(self, h):
        k = int(self.p["lags"])
        if len(self.z) < k:
            return self.z[-1] if self.z else 0.0
        hist = list(self.z[-k:])
        for _ in range(max(1, int(round(h / max(1e-6, self.dt))))):
            sc = mean(hist[-k:]) or 1.0
            out, _ = self._net([v / sc - 1.0 for v in hist[-k:]])
            hist.append(max(0.0, sc * (1.0 + out)))
        return hist[-1]
