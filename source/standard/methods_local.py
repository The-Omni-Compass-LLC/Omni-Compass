# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The rival methods as a native manager of the standard organism (docs/ORGANISM_GAP_REGISTER.md, sections D and H).

The same in both arms. At start it takes over the copies of a share of the services the Kubernetes pod scaler (HPA) runs:
each such service's HPA is removed and one rival method (standard/methods) decides its copies instead, every 15 s (the
HPA's own sync period), from the same reading the HPA uses: the service's CPU use per copy over its request, read from the
metrics API. Optionally a tuner tunes the controlled services' use target round by round from the stack's cost (the way
SelfTune tunes a manager's setting), and an allocator divides each team's ceiling of copies among its services.

Every method's own parameters live in the ConfigMap omni-methods/method-params, one JSON document a method (data.<method>),
written with their defaults at start and read again every tick: that ConfigMap is the methods' native setting, and it is
what Omni-Compass governs on top (the wires V28-0529 to V28-0725, v28/wires_v28.csv; discovery finds the ConfigMap). The
tuner's targets live under their own key (data.targets), not a muscle.

  python3 standard/methods_local.py --kubectl K --port P --out DIR --plan PLAN.json [--ticks TICKS.csv]

PLAN: {"share": 1.0, "seed": 1, "controllers": ["pid", ...] or "all", "tuner": "adam" or "", "allocator": "" or a name,
       "round_s": 300, "tick_s": 15}
Class S (a real control plane and real managers on KWOK machines, the load modelled by standard/plant.py).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import methods as RM  # noqa: E402  standard/methods
from methods.control import Predictive  # noqa: E402

NS, CM = "omni-methods", "method-params"
ESTIMATORS = sorted(n for n, (_f, k, _c) in RM.REGISTRY.items() if k == "estimator")
CONTROLLERS = sorted(n for n, (_f, k, _c) in RM.REGISTRY.items() if k == "controller") + [f"predictive:{e}" for e in ESTIMATORS]
TARGET_LO, TARGET_HI = 0.3, 0.8          # the tuner's range for the use target (the HPA's own target is 0.5)


def cores(q) -> float:
    """A Kubernetes CPU quantity in cores: 250m, 0.5, 12345678n, 1500u."""
    q = str(q).strip()
    for suf, f in (("n", 1e-9), ("u", 1e-6), ("m", 1e-3)):
        if q.endswith(suf):
            return float(q[:-1]) * f
    return float(q) if q else 0.0


def deploy_of(pod_name: str) -> str:
    """A Deployment's pod is named <deployment>-<template hash>-<suffix>."""
    parts = pod_name.rsplit("-", 2)
    return parts[0] if len(parts) == 3 else pod_name


def method_key(name: str) -> str:
    return "predictive" if name.startswith("predictive:") else name


def make(name: str, seed: int):
    if name.startswith("predictive:"):
        est = RM.REGISTRY[name.split(":", 1)[1]][2](seed=seed)
        return Predictive(est, seed=seed)
    return RM.make(name, seed=seed)


def defaults_doc(names) -> dict:
    """The ConfigMap's data: each method's parameters at their defaults (the predictive scaler's and each estimator's)."""
    out = {}
    for n in names:
        if n.startswith("predictive:"):
            out["predictive"] = json.dumps({k: v[0] for k, v in Predictive.PARAMS.items()}, sort_keys=True)
            n = n.split(":", 1)[1]
        out[n] = json.dumps({k: v[0] for k, v in RM.REGISTRY[n][2].PARAMS.items()}, sort_keys=True)
    return out


def apply_params(obj, doc: dict):
    """Set a method's parameters from its JSON document, each clamped to its own range; unknown keys are ignored."""
    for k, v in doc.items():
        if k in obj.PARAMS:
            lo, hi = obj.PARAMS[k][1], obj.PARAMS[k][2]
            try:
                obj.p[k] = min(hi, max(lo, float(v)))
            except (TypeError, ValueError):
                pass


def _import_selftune():
    """SelfTune's own logging opens selftune.log in the folder it is imported from and writes every call to it: imported
    from the temporary folder, its file handler closed and its log held to warnings, so nothing lands in the checkout."""
    import logging  # noqa: PLC0415
    import os  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    here = os.getcwd()
    os.chdir(tempfile.gettempdir())
    try:
        from selftune_core import SelfTune  # noqa: PLC0415  the installed package (rehearsal.sh pins its commit)
    finally:
        os.chdir(here)
    log = logging.getLogger("selftune_core.backends.bluefin.bluefin")
    for h in list(log.handlers):
        if isinstance(h, logging.FileHandler):
            log.removeHandler(h)
            h.close()
    log.setLevel(logging.WARNING)
    return SelfTune


class SelfTuneTuner:
    """Microsoft's SelfTune (github.com/microsoft/SelfTune, MIT; Karthikeyan et al., NSDI 2023), installed from its source
    and named as itself, never vendored here: its Bluefin algorithm with one-point feedback (the paper's choice where the
    reward changes with time) tuning the controlled services' use target. Its own eta (learning rate) and delta
    (exploration radius) are read from data.selftune in the ConfigMap like every method's. It maximizes a reward; the
    reward is minus the stack's cost."""
    NAME, PARAMS = "selftune", {"eta": (0.01, 0.0001, 0.5), "delta": (0.1, 0.01, 0.5)}

    def __init__(self, seed=1, x0=0.4):
        SelfTune = _import_selftune()
        self.p = {k: v[0] for k, v in self.PARAMS.items()}
        self.st = SelfTune(algorithm="bluefin", parameters=({"type": "continuous", "name": "x", "initial_value": x0,
                                                            "lb": 0.0, "ub": 1.0},),
                           algorithm_args=dict(feedback="onepoint", eta=self.p["eta"], delta=self.p["delta"],
                                               random_seed=seed))
        self.x = None
        self.best = (math.inf, [x0])

    def ask(self):
        if self.x is None:
            self.st.backend.eta, self.st.backend.delta = self.p["eta"], self.p["delta"]
            self.x = float(self.st.predict()["x"])
        return [self.x]

    def tell(self, cost):
        x = self.ask()[0]
        if cost < self.best[0]:
            self.best = (cost, [x])
        self.st.set_reward(-float(cost))
        self.x = None


class Manager:
    def __init__(self, api, plan: dict, out: Path, ticks: Path | None):
        self.api, self.plan, self.out, self.ticks = api, plan, out, ticks
        self.rng = random.Random(int(plan.get("seed", 1)))
        self.originals = {}
        self.svcs = {}            # (ns, deployment) -> {"method", "ctl", "lo", "hi", "r"}
        self.events = open(out / "methods_events.jsonl", "a")
        tn = plan.get("tuner") or ""
        self.tuner = (SelfTuneTuner(seed=int(plan.get("seed", 1))) if tn == "selftune"
                      else RM.make(tn, seed=int(plan.get("seed", 1))) if tn else None)
        self.alloc = RM.make(plan["allocator"], seed=int(plan.get("seed", 1))) if plan.get("allocator") else None
        self.r = 0.5              # the use target every controlled service starts at: the HPA's own (50%)
        self.round_t0, self.writes = None, 0

    def log(self, **e):
        self.events.write(json.dumps(e, sort_keys=True) + "\n")
        self.events.flush()

    # ---------------------------------------------------------------------------------------------- taking over services
    def active_hpas(self):
        """Actual HPA objects, including unlabelled and KEDA-generated HPAs."""
        by_target = {}
        for h in self.api.get("/apis/autoscaling/v2/horizontalpodautoscalers")["items"]:
            ref = h["spec"]["scaleTargetRef"]
            if ref["kind"] == "Deployment":
                key = (h["metadata"]["namespace"], ref["name"])
                by_target.setdefault(key, []).append(h)
        return by_target

    def restore(self):
        """Stop method writes first. Never create a second HPA on the same target."""
        self.svcs.clear()
        live = self.active_hpas()
        for key, h in list(self.originals.items()):
            if key not in live:
                md = h["metadata"]
                clean = {k: md[k] for k in ("name", "namespace", "labels", "annotations") if k in md}
                try:
                    self.api.post(f"/apis/autoscaling/v2/namespaces/{key[0]}/horizontalpodautoscalers",
                                  {"apiVersion": "autoscaling/v2", "kind": "HorizontalPodAutoscaler",
                                   "metadata": clean, "spec": h["spec"]})
                except Exception as exc:
                    self.log(kind="error", what="restore hpa", svc="/".join(key), error=str(exc)[:200])
        live = self.active_hpas()
        failed = ["/".join(k) for k, h in self.originals.items()
                  if len(live.get(k, [])) != 1 or live[k][0]["spec"] != h["spec"]]
        self.log(kind="restore", attempted=len(self.originals), unconfirmed=failed)
        if failed:
            raise RuntimeError(f"HPA restoration unconfirmed: {failed[:5]}")
        self.originals.clear()

    def take_over(self, wait_s=0):
        try:
            self._commission(wait_s)
        except Exception:
            if self.originals:
                self.restore()
            raise

    def _commission(self, wait_s):
        hpas = self.api.get("/apis/autoscaling/v2/horizontalpodautoscalers?labelSelector=omni.io%2Forganism%3Dstandard")["items"]
        hpas = sorted(hpas, key=lambda h: (h["metadata"]["namespace"], h["metadata"]["name"]))
        hpas = [h for h in hpas if h["spec"]["scaleTargetRef"]["kind"] == "Deployment"]
        share = float(self.plan.get("share", 1.0))
        chosen = [h for h in hpas if self.rng.random() < share]
        pool = self.plan.get("controllers") or "all"
        pool = CONTROLLERS if pool == "all" else list(pool)
        for i, h in enumerate(chosen):
            ns, name = h["metadata"]["namespace"], h["spec"]["scaleTargetRef"]["name"]
            m = pool[self.rng.randrange(len(pool))] if len(pool) > 1 else pool[0]
            self.svcs[(ns, name)] = {"method": m, "ctl": make(m, seed=int(self.plan.get("seed", 1)) * 100003 + i),
                                     "lo": float(h["spec"].get("minReplicas", 1)), "hi": float(h["spec"]["maxReplicas"])}
        if len(self.svcs) != len(chosen) or (share > 0 and not chosen):
            raise RuntimeError("empty or duplicate method assignment")
        deadline = time.monotonic() + wait_s
        while True:
            try:
                dep, use = self.read()
            except Exception:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(2)
                continue
            missing = sorted("/".join(k) for k in self.svcs if k not in dep or k not in use)
            if not missing or time.monotonic() >= deadline:
                break
            time.sleep(2)
        if missing:
            self.log(kind="uncommissioned", missing=missing)
            raise RuntimeError(f"{len(missing)} missing deployments or CPU readings, HPAs retained")
        live = self.active_hpas()
        for h in chosen:
            key = (h["metadata"]["namespace"], h["spec"]["scaleTargetRef"]["name"])
            candidates = live.get(key, [])
            if (len(candidates) != 1 or h["metadata"].get("ownerReferences")
                    or candidates[0]["metadata"]["name"] != h["metadata"]["name"]
                    or candidates[0]["metadata"].get("uid") != h["metadata"].get("uid")):
                raise RuntimeError(f"ambiguous HPA ownership for {key}")
        used = sorted({s["method"] for s in self.svcs.values()})
        data = defaults_doc(used)
        if self.tuner is not None and self.plan.get("tuner") == "selftune":
            data["selftune"] = json.dumps({k: v[0] for k, v in SelfTuneTuner.PARAMS.items()}, sort_keys=True)
        elif self.tuner is not None:
            data[self.plan["tuner"]] = json.dumps({k: v[0] for k, v in type(self.tuner).PARAMS.items()}, sort_keys=True)
        if self.alloc is not None:
            data[self.plan["allocator"]] = json.dumps({k: v[0] for k, v in type(self.alloc).PARAMS.items()}, sort_keys=True)
        data["targets"] = json.dumps({"r": self.r}, sort_keys=True)
        try:
            self.api.post("/api/v1/namespaces", {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": NS}})
        except Exception:  # noqa: BLE001  it may exist
            pass
        try:
            self.api.post(f"/api/v1/namespaces/{NS}/configmaps", {
                "apiVersion": "v1", "kind": "ConfigMap",
                "metadata": {"name": CM, "namespace": NS, "labels": {"omni.io/manager": "rival-methods"}}, "data": data})
        except Exception:  # noqa: BLE001  an existing ConfigMap keeps what it holds (a restart reads it, never resets it)
            pass
        cm = self.api.get(f"/api/v1/namespaces/{NS}/configmaps/{CM}")
        if not data.keys() <= cm.get("data", {}).keys():
            raise RuntimeError("missing rival method parameters")
        for ns, name in self.svcs:
            hpa = live[(ns, name)][0]
            self.originals[(ns, name)] = hpa
            try:
                self.api.delete(f"/apis/autoscaling/v2/namespaces/{ns}/horizontalpodautoscalers/{hpa['metadata']['name']}")
            except Exception as e:  # noqa: BLE001
                self.log(kind="error", what="delete hpa", ns=ns, name=name, error=str(e)[:200])
                raise
        if self.svcs.keys() & self.active_hpas().keys():
            raise RuntimeError("HPA still active after handoff")
        (self.out / "methods_plan.tmp").write_text(json.dumps({
            "plan": self.plan, "services": {f"{ns}/{n}": s["method"] for (ns, n), s in sorted(self.svcs.items())},
            "methods_used": used, "count": len(self.svcs)}, indent=1, sort_keys=True))
        (self.out / "methods_plan.tmp").replace(self.out / "methods_plan.json")
        print(f"rival methods: {len(self.svcs)} services taken over from the HPA, {len(used)} methods", flush=True)

    # ------------------------------------------------------------------------------------------------- one tick
    def params(self):
        try:
            data = self.api.get(f"/api/v1/namespaces/{NS}/configmaps/{CM}").get("data") or {}
        except Exception:  # noqa: BLE001
            return
        docs = {}
        for k, v in data.items():
            try:
                docs[k] = json.loads(v)
            except ValueError:
                continue
        for s in self.svcs.values():
            m = s["method"]
            if m.startswith("predictive:"):
                apply_params(s["ctl"], docs.get("predictive", {}))
                apply_params(s["ctl"].est, docs.get(m.split(":", 1)[1], {}))
            else:
                apply_params(s["ctl"], docs.get(m, {}))
        if self.tuner is not None:
            apply_params(self.tuner, docs.get(self.plan["tuner"], {}))
        if self.alloc is not None:
            apply_params(self.alloc, docs.get(self.plan["allocator"], {}))
        self.r = min(TARGET_HI, max(TARGET_LO, float(docs.get("targets", {}).get("r", self.r))))

    def read(self):
        deps = self.api.get("/apis/apps/v1/deployments?labelSelector=omni.io%2Forganism%3Dstandard")["items"]
        dep = {(d["metadata"]["namespace"], d["metadata"]["name"]): d for d in deps}
        use = {}
        for pm in self.api.get("/apis/metrics.k8s.io/v1beta1/pods").get("items", []):
            key = (pm["metadata"]["namespace"], deploy_of(pm["metadata"]["name"]))
            containers = pm.get("containers") or []
            if key in self.svcs and containers and all("cpu" in x.get("usage", {}) for x in containers):
                c = sum(cores(x["usage"]["cpu"]) for x in containers)
                if not math.isfinite(c) or c < 0:
                    continue
                n, tot = use.get(key, (0, 0.0))
                use[key] = (n + 1, tot + c)
        return dep, use

    def tick(self, t, dt, plant_time=None):
        self.params()
        dep, use = self.read()
        conflicts = self.svcs.keys() & self.active_hpas().keys()
        if conflicts:
            raise RuntimeError(f"HPA reclaimed method targets: {sorted(conflicts)[:5]}")
        self.log(kind="coverage", t=round(t, 1), assigned=len(self.svcs),
                 observed=len(self.svcs.keys() & dep.keys() & use.keys()))
        if self.svcs.keys() - dep.keys():
            raise RuntimeError("method target disappeared")
        if self.svcs and not (self.svcs.keys() & dep.keys() & use.keys()):
            raise RuntimeError("no method targets with live CPU readings")
        for key, s in self.svcs.items():
            d = dep.get(key)
            if d is None or key not in use:
                continue
            req = sum(cores(c.get("resources", {}).get("requests", {}).get("cpu", "0"))
                      for c in d["spec"]["template"]["spec"]["containers"]) or 0.1
            n, tot = use[key]
            u = float(d["spec"].get("replicas") or 1)
            y = tot / (n * req) if n else 0.0
            obs = {"t": t, "dt": dt, "u": u, "y": y, "r": self.r, "lo": s["lo"], "hi": s["hi"], "slo": 500.0}
            try:
                want = s["ctl"].act(obs)
            except Exception as e:  # noqa: BLE001  a method that fails holds the count; never the service's end
                self.log(kind="error", what="act", svc=f"{key[0]}/{key[1]}", method=s["method"], error=str(e)[:200])
                continue
            nxt = int(min(s["hi"], max(s["lo"], round(want))))
            if nxt != int(u):
                try:
                    self.api.patch(f"/apis/apps/v1/namespaces/{key[0]}/deployments/{key[1]}/scale", {"spec": {"replicas": nxt}})
                    self.writes += 1
                    self.log(kind="scale", t=round(t, 1), svc=f"{key[0]}/{key[1]}", method=s["method"], y=round(y, 4),
                             frm=int(u), to=nxt)
                except Exception as e:  # noqa: BLE001
                    self.log(kind="error", what="scale", svc=f"{key[0]}/{key[1]}", error=str(e)[:200])
        clock = t if plant_time is None else plant_time
        if clock >= 0:
            self.rounds(clock, dep)

    # ------------------------------------------------------------------------------------- the tuner and the allocator
    def cost(self, t0, t1):
        """The stack's cost over a round from the plant's own record: the bill an hour per unit of CPU used, raised by the
        share of time the response time is past its line and by the failed share (the same arithmetic in both arms)."""
        if self.ticks is None or not self.ticks.exists():
            return None
        with self.ticks.open() as stream:
            rows = [r for r in csv.DictReader(stream) if t0 <= float(r["t"]) < t1]
        if not rows:
            return None
        price = sum(float(r["price_h"]) for r in rows) / len(rows)
        used = sum(float(r["use_m"]) for r in rows) / len(rows) or 1.0
        late = sum(1 for r in rows if float(r["p95_ms"]) > 500.0) / len(rows)
        fail = sum(float(r["fail"]) for r in rows) / len(rows)
        return price / used * 1000.0 * (1.0 + 2.0 * late + 20.0 * fail)

    def rounds(self, t, dep):
        rs = float(self.plan.get("round_s", 300))
        if self.round_t0 is None:
            self.round_t0 = t
            return
        if t - self.round_t0 < rs:
            return
        t0, self.round_t0 = self.round_t0, t
        if self.tuner is not None:
            c = self.cost(t0, t)
            if c is None or not math.isfinite(c):
                self.log(kind="no_cost", start=t0, end=t)
            else:
                self.tuner.tell(c)
                x = self.tuner.ask()[0]
                self.r = TARGET_LO + (TARGET_HI - TARGET_LO) * x
                try:
                    self.api.patch(f"/api/v1/namespaces/{NS}/configmaps/{CM}", {"data": {"targets": json.dumps({"r": round(self.r, 4)}, sort_keys=True)}})
                except Exception as exc:
                    self.log(kind="error", what="tune", error=str(exc)[:200])
                    raise
                self.log(kind="tune", t=round(t, 1), tuner=self.plan["tuner"], cost=round(c, 6), r=round(self.r, 4))
        if self.alloc is not None:
            teams = {}
            for key, s in self.svcs.items():
                d = dep.get(key)
                if d is not None:
                    teams.setdefault(key[0], []).append((key, s, float(d["spec"].get("replicas") or 1)))
            for ns, members in sorted(teams.items()):
                needs = [u for _, _, u in members]
                lo = [s["lo"] for _, s, _ in members]
                hi_cap = [s.get("hi0", s["hi"]) for _, s, _ in members]
                budget = 0.8 * sum(hi_cap)                       # the team's ceiling: four fifths of its services' own
                share = self.alloc.allocate(needs, budget, lo, hi_cap)
                for (key, s, _), v in zip(members, share):
                    s.setdefault("hi0", s["hi"])
                    s["hi"] = max(s["lo"], min(s["hi0"], math.ceil(v)))
            self.log(kind="allocate", t=round(t, 1), allocator=self.plan["allocator"], teams=len(teams))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--port", type=int, default=8095)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--ticks", default="")
    ap.add_argument("--t0", type=float, help="plant clock origin for cost windows")
    ap.add_argument("--until-s", type=float, default=0.0)
    a = ap.parse_args(argv)
    import plant  # noqa: PLC0415  standard/plant.py: the API through kubectl proxy
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(Path(a.plan).read_text())
    api = plant.Api(a.kubectl, a.port)
    mgr = Manager(api, plan, out, Path(a.ticks) if a.ticks else None)
    mgr.take_over(wait_s=90)
    tick_s = float(plan.get("tick_s", 15))
    t0 = time.time()
    while not a.until_s or time.time() - t0 < a.until_s:
        t = time.time() - t0
        try:
            # Cost rows use plant time, including negative warm-up time.
            mgr.tick(t, tick_s, plant_time=time.time() - a.t0 if a.t0 is not None else t)
        except Exception as e:
            mgr.log(kind="error", what="tick", error=str(e)[:200])
            mgr.restore()
            raise
        time.sleep(max(0.0, tick_s - (time.time() - t0 - t)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
