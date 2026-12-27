# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The controllers: each decides a service's count of copies from what the service shows, every tick.

obs: t (s), dt (s), u (copies now), y (use per copy, the share of its request), r (the target use), lo and hi (the count's
bounds); optional lat and slo (response time and its line, ms), price (a copy-hour). Every class is our own implementation
of the published method named in its REF. The plant model the model-based ones assume: use per copy y = d / u, d the work in
copies' worth at full use; a copy serving at use rho answers in base / (1 - rho) (one server's queue).
"""
from __future__ import annotations

import math

from .base import Method, clamp, demand, mean, need
from . import estimate as E


class _Controller(Method):
    KIND = "controller"

    def act(self, obs):  # pragma: no cover - every subclass defines it
        raise NotImplementedError

    def bound(self, obs, u):
        return clamp(u, obs["lo"], obs["hi"])


# --------------------------------------------------------------------------------------------------------- classical
class PID(_Controller):
    """PID on the logarithm of use, where the plant is linear: log y = log d - log u (static, gain -1). With the error
    e = log(y / r): u = u0 exp(kp e + I + kd D), I += ki e dt only while u is inside its bounds (conditional integration,
    no windup), D the derivative of e through a first-order filter of time constant kd / N. The pure-integral law with
    ki dt = 1 is Kubernetes' own HPA rule, u_next = u y / r."""
    NAME, FAMILY, REF = "pid", "classical control", "Astrom and Murray, Feedback Systems (2008), ch. 10-11"
    PARAMS = {"kp": (0.3, 0.0, 0.95), "ki": (0.01, 0.0, 0.05), "kd": (0.0, 0.0, 120.0), "n": (10.0, 1.0, 50.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.u0, self.i, self.d, self.e1 = None, 0.0, 0.0, None

    def act(self, obs):
        p, dt = self.p, obs["dt"]
        if self.u0 is None:
            self.u0 = max(1.0, obs["u"])
        e = math.log(max(obs["y"], 1e-3) / max(1e-6, obs["r"]))
        if self.e1 is not None and p["kd"] > 0.0:
            tf = p["kd"] / max(1e-6, p["n"])
            self.d = (tf * self.d + (e - self.e1)) / (tf + dt)
        self.e1 = e
        i_new = self.i + p["ki"] * e * dt
        u = self.u0 * math.exp(clamp(p["kp"] * e + i_new + p["kd"] * self.d, -20.0, 20.0))
        ub = self.bound(obs, u)
        if ub == u:
            self.i = i_new
        return ub


class P(PID):
    NAME = "p"
    PARAMS = {"kp": (0.8, 0.0, 0.95), "ki": (0.0, 0.0, 0.0), "kd": (0.0, 0.0, 0.0), "n": (10.0, 1.0, 50.0)}


class PI(PID):
    NAME = "pi"
    PARAMS = {"kp": (0.3, 0.0, 0.95), "ki": (0.01, 0.0, 0.05), "kd": (0.0, 0.0, 0.0), "n": (10.0, 1.0, 50.0)}


class PD(PID):
    NAME = "pd"
    PARAMS = {"kp": (0.6, 0.0, 0.95), "ki": (0.0, 0.0, 0.0), "kd": (5.0, 0.0, 120.0), "n": (10.0, 1.0, 50.0)}


class Cascade(_Controller):
    """Two loops: the outer one on response time against its line sets the inner loop's use target; the inner PI holds
    use there."""
    NAME, FAMILY, REF = "cascade", "classical control", "Astrom and Hagglund, Advanced PID Control (2006), ch. 9"
    PARAMS = {"ko": (0.3, 0.0, 2.0), "r_min": (0.3, 0.1, 0.9), "r_max": (0.9, 0.3, 0.99),
              "kp": (0.3, 0.0, 0.95), "ki": (0.01, 0.0, 0.05)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.inner = PID(kp=self.p["kp"], ki=self.p["ki"])
        self.rt = None

    def act(self, obs):
        p = self.p
        self.rt = obs["r"] if self.rt is None else self.rt
        if obs.get("lat") and obs.get("slo"):
            err = (obs["lat"] - 0.6 * obs["slo"]) / obs["slo"]      # aim the outer loop at 60% of the line
            self.rt = clamp(self.rt - p["ko"] * err * obs["dt"] / 60.0, p["r_min"], p["r_max"])
        return self.inner.act(dict(obs, r=self.rt))


class Feedforward(_Controller):
    """Feedforward from the measured work (the count that carries it at target) plus a PI trim on the remaining error."""
    NAME, FAMILY, REF = "feedforward", "classical control", "Astrom and Murray (2008), sec. 8.5 (feedforward design)"
    PARAMS = {"kf": (1.0, 0.0, 2.0), "kp": (0.3, 0.0, 3.0), "ki": (0.01, 0.0, 0.3)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.i = 0.0

    def act(self, obs):
        p = self.p
        e = (obs["y"] - obs["r"]) / max(1e-6, obs["r"])
        self.i = clamp(self.i + p["ki"] * e * obs["dt"], -1.0, 1.0)
        return self.bound(obs, p["kf"] * need(obs) * (1.0 + p["kp"] * e + self.i))


# ------------------------------------------------------------------------------------------------------ optimal control
def _lqr_gain(q, rho):
    """Scalar discrete Riccati for x+ = x - v + w (x: the copies short), cost q x^2 + rho v^2: P^2 - qP - q rho = 0."""
    pp = (q + math.sqrt(q * q + 4.0 * q * rho)) / 2.0
    return pp / (pp + rho)


class LQR(_Controller):
    """Linear-quadratic regulator on the shortfall x = (copies the work needs) - (copies there), v the move; the gain from
    the scalar discrete Riccati equation, exact."""
    NAME, FAMILY, REF = "lqr", "optimal control", "Kalman (1960); Anderson and Moore, Optimal Control (1990), ch. 2"
    PARAMS = {"q": (1.0, 0.01, 100.0), "rho": (2.0, 0.01, 100.0)}

    def act(self, obs):
        x = need(obs) - obs["u"]
        return self.bound(obs, obs["u"] + _lqr_gain(self.p["q"], self.p["rho"]) * x)


class LQG(_Controller):
    """LQR on the shortfall estimated by a Kalman filter on the work (level and trend), the separation principle."""
    NAME, FAMILY, REF = "lqg", "optimal control", "Athans (1971), the LQG problem; Anderson and Moore (1990), ch. 8"
    PARAMS = {"q": (1.0, 0.01, 100.0), "rho": (2.0, 0.01, 100.0), "lead_s": (60.0, 0.0, 600.0),
              "log_q_level": (-1.301, -4.0, 1.0), "r_meas": (1.0, 1e-3, 100.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.kf = E.Kalman(log_q_level=self.p["log_q_level"], r_meas=self.p["r_meas"])

    def act(self, obs):
        self.kf.update(obs["t"], demand(obs))
        x = need(obs, self.kf.forecast(self.p["lead_s"])) - obs["u"]
        return self.bound(obs, obs["u"] + _lqr_gain(self.p["q"], self.p["rho"]) * x)


def _latency(d, u, base, cap=0.95):
    rho = min(cap, d / max(1e-6, u))
    return base / (1.0 - rho), d / max(1e-6, u) > 1.0


class _MPCBase(_Controller):
    """Receding-horizon control by dynamic programming over whole counts: at each step of the horizon the count may move
    by at most `move` copies; the first move of the best plan is applied, and the plan is made again next tick."""
    PARAMS = {"horizon": (6.0, 1.0, 20.0), "step_s": (60.0, 5.0, 600.0), "move": (3.0, 1.0, 20.0),
              "w_move": (0.05, 0.0, 5.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.est = E.Holt()

    def stage(self, u, d, obs):  # pragma: no cover
        raise NotImplementedError

    def predict(self, obs, h):
        return max(0.0, self.est.forecast(h))

    def act(self, obs):
        self.est.update(obs["t"], demand(obs))
        n, m = int(self.p["horizon"]), int(self.p["move"])
        lo, hi = int(math.ceil(obs["lo"])), int(math.floor(obs["hi"]))
        u0 = int(round(clamp(obs["u"], lo, hi)))
        span = range(max(lo, u0 - n * m), min(hi, u0 + n * m) + 1)
        best = {u0: 0.0}
        first = {u0: u0}
        for k in range(1, n + 1):
            d = self.predict(obs, k * self.p["step_s"])
            nxt, nfirst = {}, {}
            for u in span:
                c_stage = self.stage(u, d, obs)
                for v, c in best.items():
                    if abs(u - v) > m:
                        continue
                    total = c + c_stage + self.p["w_move"] * (u - v) ** 2
                    if u not in nxt or total < nxt[u]:
                        nxt[u] = total
                        nfirst[u] = u if k == 1 else first[v]
            best, first = nxt, nfirst
        u_best = min(best, key=lambda u: (best[u], u))
        return float(first[u_best])


class MPC(_MPCBase):
    """Nonlinear model predictive control: tracks the use target over the horizon on the nonlinear plant y = d / u, a
    whole-count plan under the count's bounds and a move limit, the load predicted by Holt's method."""
    NAME, FAMILY, REF = "mpc", "optimal control", "Rawlings, Mayne and Diehl, Model Predictive Control (2017), ch. 1-2"
    PARAMS = dict(_MPCBase.PARAMS, w_track=(1.0, 0.01, 100.0))

    def stage(self, u, d, obs):
        return self.p["w_track"] * ((d / max(1.0, u) - obs["r"]) / obs["r"]) ** 2


class EconomicMPC(_MPCBase):
    """Economic MPC: the stage cost is money, the copies' price plus a price on every second over the response-time line
    (the one-server queue model), not a distance from a target."""
    NAME, FAMILY, REF = "economic_mpc", "optimal control", "Rawlings, Angeli and Bates (2012), Fundamentals of economic MPC"
    PARAMS = dict(_MPCBase.PARAMS, price=(1.0, 0.01, 100.0), late=(50.0, 0.0, 1000.0), base_ms=(50.0, 1.0, 1000.0))

    def stage(self, u, d, obs):
        lat, shed = _latency(d, u, self.p["base_ms"])
        slo = obs.get("slo") or 500.0
        over = max(0.0, lat - slo) / slo + (1.0 if shed else 0.0)
        return self.p["price"] * u + self.p["late"] * over


class TubeMPC(MPC):
    """Robust (tube) MPC: the nominal plan is made on the predicted load raised by the tube's width, z standard deviations
    of the prediction's own recent error, so the real path stays inside the constraint (constraint tightening)."""
    NAME, FAMILY, REF = "tube_mpc", "robust control", "Mayne, Seron and Rakovic (2005), Robust MPC of constrained systems"
    PARAMS = dict(MPC.PARAMS, z=(2.0, 0.0, 4.0))

    def __init__(self, **kw):
        super().__init__(**kw)
        self.errs, self.last = [], None

    def act(self, obs):
        d = demand(obs)
        if self.last is not None:
            self.errs = (self.errs + [d - self.last])[-60:]
        u = super().act(obs)
        self.last = self.est.forecast(obs["dt"])
        return u

    def predict(self, obs, h):
        sd = math.sqrt(mean([e * e for e in self.errs])) if self.errs else 0.0
        return max(0.0, self.est.forecast(h) + self.p["z"] * sd)


# ---------------------------------------------------------------------------------------------------- adaptive control
class MRAC(_Controller):
    """Model-reference adaptive control, MIT rule: the reference model takes the use to its target with time constant
    tau; the gain theta in u = theta d / r adapts by d(theta)/dt = gamma e_m y_m, e_m = y - y_m."""
    NAME, FAMILY, REF = "mrac", "adaptive control", "Astrom and Wittenmark, Adaptive Control (1995), ch. 5 (MIT rule)"
    PARAMS = {"gamma": (0.02, 0.0, 1.0), "tau_s": (120.0, 5.0, 1200.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.theta, self.ym = 1.0, None

    def act(self, obs):
        p, dt = self.p, obs["dt"]
        self.ym = obs["y"] if self.ym is None else self.ym + (obs["r"] - self.ym) * min(1.0, dt / p["tau_s"])
        em = obs["y"] - self.ym
        self.theta = clamp(self.theta + p["gamma"] * em * self.ym * dt, 0.2, 5.0)
        return self.bound(obs, self.theta * need(obs))


class SelfTuningRegulator(_Controller):
    """Indirect self-tuning regulator: the work is estimated online as d_k = a d_(k-1) + c by recursive least squares with
    forgetting, and the count is set by certainty equivalence to carry the predicted work at target."""
    NAME, FAMILY, REF = "self_tuning", "adaptive control", "Astrom and Wittenmark (1973), On self-tuning regulators"
    PARAMS = {"forget": (0.98, 0.8, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.th = [1.0, 0.0]
        self.P = [[100.0, 0.0], [0.0, 100.0]]
        self.d1 = None

    def act(self, obs):
        d = demand(obs)
        if self.d1 is not None:
            phi = [self.d1, 1.0]
            lam = self.p["forget"]
            pphi = [self.P[0][0] * phi[0] + self.P[0][1] * phi[1], self.P[1][0] * phi[0] + self.P[1][1] * phi[1]]
            den = lam + phi[0] * pphi[0] + phi[1] * pphi[1]
            k = [pphi[0] / den, pphi[1] / den]
            err = d - (self.th[0] * phi[0] + self.th[1] * phi[1])
            self.th = [self.th[0] + k[0] * err, self.th[1] + k[1] * err]
            self.P = [[(self.P[i][j] - k[i] * pphi[j]) / lam for j in range(2)] for i in range(2)]
        self.d1 = d
        d_next = max(0.0, self.th[0] * d + self.th[1])
        return self.bound(obs, need(obs, d_next))


# ------------------------------------------------------------------------------------------------------ robust control
class SlidingMode(_Controller):
    """Sliding-mode control on the surface s = e + lambda * integral(e), with a boundary layer phi (the saturated switching
    law in place of sign(s), so it does not chatter)."""
    NAME, FAMILY, REF = "sliding_mode", "robust control", "Utkin (1977), Variable structure systems with sliding modes"
    PARAMS = {"lam": (0.02, 0.0, 0.5), "k": (0.15, 0.0, 2.0), "phi": (0.1, 0.01, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.ie = 0.0

    def act(self, obs):
        p = self.p
        e = (obs["y"] - obs["r"]) / max(1e-6, obs["r"])
        self.ie = clamp(self.ie + e * obs["dt"], -1e4, 1e4)
        s = e + p["lam"] * self.ie
        return self.bound(obs, obs["u"] * (1.0 + p["k"] * clamp(s / p["phi"], -1.0, 1.0)))


# ------------------------------------------------------------------------------------------------- stability and safety
class Lyapunov(_Controller):
    """Lyapunov-based control: V = shortfall^2 must fall by the share kappa each tick; the smallest move that guarantees
    it is taken (V_next = (x - v)^2 <= (1 - kappa) x^2 gives v = x (1 - sqrt(1 - kappa)))."""
    NAME, FAMILY, REF = "lyapunov", "stability and safety", "Khalil, Nonlinear Systems (2002), ch. 4; Sontag (1989)"
    PARAMS = {"kappa": (0.5, 0.01, 0.99)}

    def act(self, obs):
        x = need(obs) - obs["u"]
        return self.bound(obs, obs["u"] + x * (1.0 - math.sqrt(1.0 - self.p["kappa"])))


class BarrierFilter(_Controller):
    """Control barrier function safety filter over a nominal proportional controller: with h = y_max - y, the count is
    raised just enough that h_next >= (1 - alpha) h, so use never crosses y_max faster than the barrier allows."""
    NAME, FAMILY, REF = "barrier", "stability and safety", "Ames et al. (2017), Control barrier function based QPs"
    PARAMS = {"y_max": (0.9, 0.5, 0.99), "alpha": (0.5, 0.01, 1.0), "kp": (1.0, 0.0, 3.0)}

    def act(self, obs):
        p = self.p
        u_nom = obs["u"] * (1.0 + p["kp"] * (obs["y"] - obs["r"]) / obs["r"])
        h = p["y_max"] - obs["y"]
        y_allow = p["y_max"] - (1.0 - p["alpha"]) * h
        u_safe = demand(obs) / max(1e-6, y_allow)
        return self.bound(obs, max(u_nom, u_safe))


# --------------------------------------------------------------------------------------------- hybrid and supervisory
class Switching(_Controller):
    """Switching control with hysteresis and dwell time: the fast ratio law above use r_hi, a slow PI below, never
    switching again inside the dwell time."""
    NAME, FAMILY, REF = "switching", "hybrid and supervisory", "Liberzon, Switching in Systems and Control (2003)"
    PARAMS = {"r_hi": (0.85, 0.5, 0.99), "r_lo": (0.6, 0.1, 0.9), "dwell_s": (120.0, 0.0, 1800.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.slow, self.mode, self.since = PI(), "slow", -1e18

    def act(self, obs):
        p = self.p
        want = "fast" if obs["y"] > p["r_hi"] else ("slow" if obs["y"] < p["r_lo"] else self.mode)
        if want != self.mode and obs["t"] - self.since >= p["dwell_s"]:
            self.mode, self.since = want, obs["t"]
        if self.mode == "fast":                       # the fast law: the ratio rule u y / r, one step
            return self.bound(obs, obs["u"] * obs["y"] / max(1e-6, obs["r"]))
        return self.slow.act(obs)


class Supervisory(_Controller):
    """Supervisory control (estimator-based): a bank of load models (growth rates per minute) each predicts the next
    reading; the model with the least recent squared error is put in charge, its certainty-equivalent count applied."""
    NAME, FAMILY, REF = "supervisory", "hybrid and supervisory", "Morse (1996), Supervisory control of families of controllers"
    PARAMS = {"window": (12.0, 2.0, 120.0)}
    RATES = (-0.2, -0.05, 0.0, 0.05, 0.2)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.err = {g: [] for g in self.RATES}
        self.d1 = None

    def act(self, obs):
        d, dt = demand(obs), obs["dt"]
        if self.d1 is not None:
            for g in self.RATES:
                self.err[g] = (self.err[g] + [(d - self.d1 * (1.0 + g * dt / 60.0)) ** 2])[-int(self.p["window"]):]
        self.d1 = d
        g = min(self.RATES, key=lambda x: (mean(self.err[x]), abs(x)))
        return self.bound(obs, need(obs, d * (1.0 + g * dt / 60.0)))


class EventTriggered(_Controller):
    """Event-triggered control: the proportional law acts only when the error since the last action exceeds sigma of
    the target, holding the count otherwise (fewer writes for the same regulation)."""
    NAME, FAMILY, REF = "event_triggered", "hybrid and supervisory", "Tabuada (2007), Event-triggered real-time scheduling"
    PARAMS = {"sigma": (0.15, 0.0, 1.0), "kp": (1.0, 0.0, 3.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.hold = None

    def act(self, obs):
        if self.hold is None or abs(obs["y"] - obs["r"]) > self.p["sigma"] * obs["r"]:
            self.hold = self.bound(obs, obs["u"] * (1.0 + self.p["kp"] * (obs["y"] - obs["r"]) / obs["r"]))
        return self.hold


# ------------------------------------------------------------------------------------------------ networks and queues
class AIMD(_Controller):
    """Congestion control's additive-increase / multiplicative-decrease, mirrored for capacity: on congestion (use past
    the target) the count is multiplied up by 1 / beta; otherwise it falls by alpha copies a minute."""
    NAME, FAMILY, REF = "aimd", "networks and queues", "Jacobson (1988), Congestion avoidance and control; Chiu and Jain (1989)"
    PARAMS = {"alpha": (1.0, 0.0, 10.0), "beta": (0.8, 0.3, 0.99)}

    def act(self, obs):
        if obs["y"] > obs["r"]:
            return self.bound(obs, obs["u"] / self.p["beta"])
        return self.bound(obs, obs["u"] - self.p["alpha"] * obs["dt"] / 60.0)


class AdmissionControl(_Controller):
    """Admission control: the share of arriving work admitted so the copies there answer within the line (the one-server
    queue model): admit = min(1, rho_max u / d), rho_max from base / (1 - rho_max) = slo. Returns the admitted share, not a
    count; the manager applies it to a rate limit where one is wired."""
    NAME, FAMILY, REF = "admission", "networks and queues", "Kleinrock, Queueing Systems (1975); Welsh and Culler (2003)"
    KIND = "limiter"
    PARAMS = {"base_ms": (50.0, 1.0, 1000.0)}

    def act(self, obs):
        slo = obs.get("slo") or 500.0
        rho_max = clamp(1.0 - self.p["base_ms"] / slo, 0.05, 0.99)
        d = demand(obs)
        return 1.0 if d <= 0 else clamp(rho_max * obs["u"] / d, 0.0, 1.0)


# --------------------------------------------------------------------------------------------- learning-based control
ACTIONS = (-2, -1, 0, 1, 2)


def _reward(obs, price=1.0, late=20.0):
    """The reward the learners share: minus the copies' price and minus a price on use over the line of full use."""
    return -(price * obs["u"] / max(1.0, obs["hi"])) - late * max(0.0, obs["y"] - 1.0) - 2.0 * max(0.0, obs["y"] - obs["r"]) ** 2


def _state(obs, bins=8):
    return min(bins - 1, int(obs["y"] / 1.25 * bins))


class QLearning(_Controller):
    """Tabular Q-learning: state the use bin, action a move of -2..+2 copies, epsilon-greedy, reward minus price minus
    lateness; Q(s,a) += alpha (r + gamma max Q(s',.) - Q(s,a))."""
    NAME, FAMILY, REF = "q_learning", "learning-based control", "Watkins and Dayan (1992), Q-learning"
    PARAMS = {"alpha": (0.2, 0.01, 1.0), "gamma": (0.9, 0.0, 0.999), "eps": (0.1, 0.0, 1.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.q = {}
        self.last = None

    def qv(self, s):
        return self.q.setdefault(s, [0.0] * len(ACTIONS))

    def act(self, obs):
        s = _state(obs)
        if self.last is not None:
            s0, a0 = self.last
            target = _reward(obs) + self.p["gamma"] * max(self.qv(s))
            self.qv(s0)[a0] += self.p["alpha"] * (target - self.qv(s0)[a0])
        qs = self.qv(s)
        a = self.rng.randrange(len(ACTIONS)) if self.rng.random() < self.p["eps"] else max(range(len(ACTIONS)), key=lambda i: (qs[i], -abs(ACTIONS[i])))
        self.last = (s, a)
        return self.bound(obs, obs["u"] + ACTIONS[a])


class SoftActorCritic(QLearning):
    """Soft actor-critic in its discrete-action, tabular form: a soft Q (the entropy-regularized Bellman backup with
    temperature tau) and the policy its Boltzmann distribution, sampled each tick."""
    NAME, FAMILY, REF = "sac", "learning-based control", "Haarnoja et al. (2018); Christodoulou (2019), SAC for discrete actions"
    PARAMS = {"alpha": (0.2, 0.01, 1.0), "gamma": (0.9, 0.0, 0.999), "tau": (0.2, 0.01, 5.0)}

    def _soft_v(self, qs):
        m = max(qs)
        return m + self.p["tau"] * math.log(sum(math.exp((q - m) / self.p["tau"]) for q in qs))

    def act(self, obs):
        s = _state(obs)
        if self.last is not None:
            s0, a0 = self.last
            target = _reward(obs) + self.p["gamma"] * self._soft_v(self.qv(s))
            self.qv(s0)[a0] += self.p["alpha"] * (target - self.qv(s0)[a0])
        qs = self.qv(s)
        m = max(qs)
        w = [math.exp((q - m) / self.p["tau"]) for q in qs]
        x, acc, a = self.rng.random() * sum(w), 0.0, len(w) - 1
        for i, wi in enumerate(w):
            acc += wi
            if x <= acc:
                a = i
                break
        self.last = (s, a)
        return self.bound(obs, obs["u"] + ACTIONS[a])


class PPO(_Controller):
    """Proximal policy optimization: a Gaussian policy on the relative move (mean linear in the use error and its trend,
    fixed spread), a linear value baseline, and the clipped surrogate objective optimized for a few epochs on each batch of
    ticks."""
    NAME, FAMILY, REF = "ppo", "learning-based control", "Schulman et al. (2017), Proximal policy optimization algorithms"
    PARAMS = {"lr": (0.003, 1e-4, 0.5), "clip": (0.2, 0.05, 0.5), "sigma": (0.1, 0.01, 1.0), "batch": (16.0, 4.0, 128.0),
              "gamma": (0.9, 0.0, 0.999), "epochs": (4.0, 1.0, 20.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.w = [0.0, 0.5, 0.0]          # mean = w . [1, e, de]: starts as a gentle proportional law
        self.v = [0.0, 0.0, 0.0]
        self.buf, self.e1, self.pending = [], 0.0, None

    def feats(self, obs):
        e = (obs["y"] - obs["r"]) / max(1e-6, obs["r"])
        f = [1.0, e, e - self.e1]
        self.e1 = e
        return f

    def logp(self, w, f, a):
        mu = sum(wi * fi for wi, fi in zip(w, f))
        return -((a - mu) ** 2) / (2.0 * self.p["sigma"] ** 2)

    def learn(self):
        p = self.p
        ret, out = 0.0, []
        for f, a, lp, r in reversed(self.buf):
            ret = r + p["gamma"] * ret
            out.append((f, a, lp, ret))
        out.reverse()
        advs = [r - sum(vi * fi for vi, fi in zip(self.v, f)) for f, _, _, r in out]
        am = mean(advs)
        asd = math.sqrt(mean([(a - am) ** 2 for a in advs])) or 1.0
        for _ in range(int(p["epochs"])):
            gw, gv = [0.0] * 3, [0.0] * 3
            for (f, a, lp_old, ret), adv0 in zip(out, advs):
                vhat = sum(vi * fi for vi, fi in zip(self.v, f))
                adv = (adv0 - am) / asd
                ratio = math.exp(clamp(self.logp(self.w, f, a) - lp_old, -20.0, 20.0))
                if (adv >= 0 and ratio < 1.0 + p["clip"]) or (adv < 0 and ratio > 1.0 - p["clip"]):
                    mu = sum(wi * fi for wi, fi in zip(self.w, f))
                    for i in range(3):
                        gw[i] += ratio * adv * (a - mu) / p["sigma"] ** 2 * f[i]
                for i in range(3):
                    gv[i] += (ret - vhat) * f[i]
            n = len(out)
            self.w = [clamp(self.w[i] + p["lr"] * gw[i] / n, -5.0, 5.0) for i in range(3)]
            self.v = [self.v[i] + p["lr"] * gv[i] / n for i in range(3)]
        self.buf = []

    def act(self, obs):
        f = self.feats(obs)
        if self.pending is not None:
            self.buf.append(self.pending + (_reward(obs),))
            if len(self.buf) >= int(self.p["batch"]):
                self.learn()
        mu = sum(wi * fi for wi, fi in zip(self.w, f))
        a = self.rng.gauss(mu, self.p["sigma"])
        self.pending = (f, a, self.logp(self.w, f, a))
        return self.bound(obs, obs["u"] * (1.0 + clamp(a, -0.5, 0.5)))


# ---------------------------------------------------------------------------------------------------- decision theory
class MDPValueIteration(_Controller):
    """Markov decision process solved by value iteration each tick on a small model: state the count, the next work drawn
    from three points around the Holt forecast, the stage cost price plus lateness; the policy's first action applied."""
    NAME, FAMILY, REF = "mdp", "decision theory", "Bellman (1957), Dynamic Programming; Puterman (1994), ch. 6"
    PARAMS = {"gamma": (0.9, 0.0, 0.99), "spread": (0.15, 0.0, 1.0), "late": (20.0, 0.0, 500.0), "iters": (30.0, 5.0, 200.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.est = E.Holt()

    def act(self, obs):
        self.est.update(obs["t"], demand(obs))
        p = self.p
        d = max(0.0, self.est.forecast(obs["dt"]))
        lo, hi = int(math.ceil(obs["lo"])), int(math.floor(obs["hi"]))
        u0 = int(round(clamp(obs["u"], lo, hi)))
        states = list(range(max(lo, u0 - 10), min(hi, u0 + 10) + 1))
        pts = [(d * (1.0 - p["spread"]), 0.25), (d, 0.5), (d * (1.0 + p["spread"]), 0.25)]

        def cost(u):
            return u / max(1.0, hi) + sum(w * (p["late"] * max(0.0, dd / u - 1.0) + 2.0 * max(0.0, dd / u - obs["r"]) ** 2) for dd, w in pts)
        cs = {u: cost(u) for u in states}
        V = {u: 0.0 for u in states}
        for _ in range(int(p["iters"])):
            V = {u: min(cs[v] + p["gamma"] * V[v] for v in states if abs(v - u) <= 2) for u in states}
        nxt = min((v for v in states if abs(v - u0) <= 2), key=lambda v: (cs[v] + p["gamma"] * V[v], v))
        return float(nxt)


class LinUCB(_Controller):
    """Contextual bandit, LinUCB: each move of -2..+2 copies is an arm with a linear model of the reward on the context
    [1, use error, its trend]; the arm with the highest upper confidence bound is played."""
    NAME, FAMILY, REF = "contextual_bandit", "decision theory", "Li, Chu, Langford and Schapire (2010), LinUCB"
    PARAMS = {"alpha_ucb": (0.5, 0.0, 5.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.A = [[[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)] for _ in ACTIONS]
        self.b = [[0.0] * 3 for _ in ACTIONS]
        self.last, self.e1 = None, 0.0

    def act(self, obs):
        from .base import solve
        e = (obs["y"] - obs["r"]) / max(1e-6, obs["r"])
        x = [1.0, e, e - self.e1]
        self.e1 = e
        if self.last is not None:
            a0, x0 = self.last
            r = _reward(obs)
            for i in range(3):
                self.b[a0][i] += r * x0[i]
                for j in range(3):
                    self.A[a0][i][j] += x0[i] * x0[j]
        best, ba = -1e18, 2
        for a in range(len(ACTIONS)):
            th = solve(self.A[a], self.b[a])
            ax = solve(self.A[a], x)
            ucb = sum(t * xi for t, xi in zip(th, x)) + self.p["alpha_ucb"] * math.sqrt(max(0.0, sum(xi * ai for xi, ai in zip(x, ax))))
            if ucb > best:
                best, ba = ucb, a
        self.last = (ba, x)
        return self.bound(obs, obs["u"] + ACTIONS[ba])


# ------------------------------------------------------------------------------------------------ stochastic programming
class StochasticProgram(_Controller):
    """Two-stage stochastic program by sample average approximation: the count is chosen now to minimize the average, over
    sampled next loads (the Holt forecast with its recent error spread), of the copies' price plus the lateness penalty."""
    NAME, FAMILY, REF = "stochastic_program", "stochastic optimization", "Shapiro, Dentcheva and Ruszczynski (2009), ch. 5 (SAA)"
    PARAMS = {"samples": (50.0, 5.0, 500.0), "late": (20.0, 0.0, 500.0)}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.est, self.errs, self.last = E.Holt(), [], None

    def act(self, obs):
        d = demand(obs)
        if self.last is not None:
            self.errs = (self.errs + [d - self.last])[-60:]
        self.est.update(obs["t"], d)
        f = max(0.0, self.est.forecast(obs["dt"]))
        self.last = f
        sd = math.sqrt(mean([e * e for e in self.errs])) if self.errs else 0.1 * f
        scen = [max(0.0, self.rng.gauss(f, sd)) for _ in range(int(self.p["samples"]))]
        lo, hi = int(math.ceil(obs["lo"])), int(math.floor(obs["hi"]))

        def cost(u):
            return u / max(1.0, hi) + mean([self.p["late"] * max(0.0, s / u - 1.0) + 2.0 * max(0.0, s / u - obs["r"]) ** 2 for s in scen])
        return float(min(range(lo, hi + 1), key=lambda u: (cost(u), u)))


# --------------------------------------------------------------------------------------- estimators as predictive scalers
class Predictive(_Controller):
    """A predictive scaler: the count that carries the estimator's forecast of the work, lead seconds ahead, at target, with
    a margin. Wraps any estimator (Kalman, extended and unscented Kalman, particle filter, moving-horizon, Holt-Winters,
    ARIMA, Gaussian process, neural)."""
    NAME = ""
    FAMILY = "state estimation"
    PARAMS = {"lead_s": (60.0, 0.0, 900.0), "margin": (0.05, 0.0, 0.5)}

    def __init__(self, estimator, **kw):
        super().__init__(**kw)
        self.est = estimator

    def act(self, obs):
        self.est.update(obs["t"], demand(obs))
        return self.bound(obs, need(obs, max(0.0, self.est.forecast(self.p["lead_s"]))) * (1.0 + self.p["margin"]))


def predictive(est_name, **est_params):
    """The predictive scaler on the named estimator (estimate.py)."""
    from . import REGISTRY
    return Predictive(REGISTRY[est_name][2](**est_params))


# ------------------------------------------------------------------------------------------------ fuzzy-logic control
class Fuzzy(_Controller):
    """Mamdani fuzzy control: the use error and its trend each read by three triangular sets (low, ok, high; falling,
    steady, rising); nine rules map them to a move (shrink fast, shrink, hold, grow, grow fast); min for and, max for or,
    the move by the centroid of the clipped output sets."""
    NAME, FAMILY, REF = "fuzzy", "fuzzy-logic control", "Mamdani and Assilian (1975); Lee (1990), Fuzzy logic in control systems"
    PARAMS = {"e_span": (0.3, 0.05, 1.0), "d_span": (0.1, 0.01, 1.0), "gain": (0.3, 0.0, 1.0)}
    OUT = {"nb": -1.0, "ns": -0.5, "z": 0.0, "ps": 0.5, "pb": 1.0}
    RULES = {("low", "falling"): "nb", ("low", "steady"): "ns", ("low", "rising"): "z",
             ("ok", "falling"): "ns", ("ok", "steady"): "z", ("ok", "rising"): "ps",
             ("high", "falling"): "z", ("high", "steady"): "ps", ("high", "rising"): "pb"}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.e1 = 0.0

    @staticmethod
    def tri3(x, span):
        """Membership in low / ok / high for x scaled by span (triangles meeting at -1, 0, 1)."""
        v = clamp(x / span, -1.0, 1.0)
        return {"low": max(0.0, -v), "ok": 1.0 - abs(v), "high": max(0.0, v)}

    def act(self, obs):
        e = (obs["y"] - obs["r"]) / max(1e-6, obs["r"])
        de = e - self.e1
        self.e1 = e
        me = self.tri3(e, self.p["e_span"])
        md = {k2: v for k2, v in zip(("falling", "steady", "rising"), self.tri3(de, self.p["d_span"]).values())}
        act = {}
        for (a, b), o in self.RULES.items():
            act[o] = max(act.get(o, 0.0), min(me[a], md[b]))
        # centroid of the clipped singleton outputs (the weighted mean of the rule outputs)
        w = sum(act.values())
        move = sum(self.OUT[o] * s for o, s in act.items()) / w if w > 0 else 0.0
        return self.bound(obs, obs["u"] * (1.0 + self.p["gain"] * move))
