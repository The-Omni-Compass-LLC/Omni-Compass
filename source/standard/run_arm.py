# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""One arm of the standard organism on one machine (docs/STANDARD_ORGANISM_PREREGISTRATION.md).

  native  Kubernetes with every manager that has work to do here: the HPA on each web service, the metrics server,
          the machine autoscaler (cluster-autoscaler, its KWOK provider), the size recommender (VPA, recommend only),
          the descheduler (its chart's default policy), KEDA on the queue and the functions, Kueue on the batch jobs
          (each when its binary is present; the run's manifest says which ran).
  omni    the same native, every manager left running, with Omni-Compass on top: the omni-v28 governor (omni_wire, C++,
          or tools/govern_v28.py), self-wiring (--managers auto), on the plant's gauges, through the v28 wires.

The cluster is a real control plane (kube-apiserver, etcd, scheduler, controller manager, kwokctl's binary runtime) with
KWOK nodes; the load is modelled by standard/plant.py (class S). Usage:
  python3 standard/run_arm.py --arm native|omni --copies N --sources DIR --traces TRACES.json --managers BIN --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KUBE_VERSION = "v1.37.4"
KWOK_TAG = "v0.8.0"
BOOTING = "OmniMachineStarting"   # a starting machine's Ready reason; standard/usage.py's BOOTING, the same word
VPA_TAG = "vertical-pod-autoscaler-1.8.1"
DESCHED_TAG = "v0.37.0"
KEDA_TAG = "v2.21.2"
KUEUE_TAG = "v0.21.2"
NODE_CPU, NODE_MEM = "8", "32Gi"
CA_PROFILE = ["--scan-interval=10s", "--scale-down-unneeded-time=2m", "--scale-down-delay-after-add=2m",
              "--skip-nodes-with-local-storage=false", "--enable-csi-node-aware-scheduling=false", "--skip-nodes-with-system-pods=false", "--kube-client-qps=50",
              "--kube-client-burst=100"]
CM_TUNING = ["kube-controller-manager=concurrent-horizontal-pod-autoscaler-syncs=20",
             "kube-controller-manager=kube-api-qps=100", "kube-controller-manager=kube-api-burst=200"]


def scheduler_native(kubeconfig):
    """Kubernetes' scheduler defaults, written out (kubernetes v1.37.4 pkg/scheduler/apis/config/v1/defaults.go and
    default_plugins.go): its client 50 queries a second, bursts of 100; 16 workers; nodes scored adaptively (0); back-off
    1 s doubling to 10 s; the multiPoint plugins' weights (TaintToleration 3, NodeAffinity 2, NodeResourcesFit 1,
    PodTopologySpread 2, InterPodAffinity 2, NodeResourcesBalancedAllocation 1, ImageLocality 1, DynamicResources 2); the
    fit plugin scoring LeastAllocated with CPU and memory weighed 1 each; hard pod affinity weighed 1. Topology spread keeps
    its System defaulting (no constraints written, so the setting under it stays native)."""
    weights = [("TaintToleration", 3), ("NodeAffinity", 2), ("NodeResourcesFit", 1), ("PodTopologySpread", 2),
               ("InterPodAffinity", 2), ("NodeResourcesBalancedAllocation", 1), ("ImageLocality", 1), ("DynamicResources", 2)]
    return {"apiVersion": "kubescheduler.config.k8s.io/v1", "kind": "KubeSchedulerConfiguration",
            "clientConnection": {"kubeconfig": str(kubeconfig), "qps": 50, "burst": 100},
            "parallelism": 16, "percentageOfNodesToScore": 0, "podInitialBackoffSeconds": 1, "podMaxBackoffSeconds": 10,
            "profiles": [{"schedulerName": "default-scheduler",
                          "plugins": {"multiPoint": {"enabled": [{"name": n, "weight": w} for n, w in weights]}},
                          "pluginConfig": [
                              {"name": "NodeResourcesFit", "args": {"scoringStrategy": {
                                  "type": "LeastAllocated", "resources": [{"name": "cpu", "weight": 1},
                                                                          {"name": "memory", "weight": 1}]}}},
                              {"name": "InterPodAffinity", "args": {"hardPodAffinityWeight": 1}}]}]}


def sh(cmd, **kw):
    print("+", " ".join(map(str, cmd)) if isinstance(cmd, list) else cmd, flush=True)
    return subprocess.run(cmd, check=True, **kw)


FETCH_CACHE = Path(os.environ.get("STD_FETCH_CACHE", str(Path.home() / ".cache" / "omni-fetch")))
FETCH_WAITS = (5, 10, 20, 40, 60, 60, 60, 60)        # GitHub's file servers answer 503 when busy: about 5 minutes in all


def fetch(url: str, dest: Path) -> Path:
    """A maker's file by its pinned URL, kept once for every arm on the machine (both arms read the same bytes), retried
    with waits when the server is busy (25 December: a 503, "Backend.max_conn reached", stopped an arm after 30 s)."""
    if dest.exists():
        return dest
    import hashlib
    kept = FETCH_CACHE / hashlib.sha256(url.encode()).hexdigest()
    if not kept.exists():
        FETCH_CACHE.mkdir(parents=True, exist_ok=True)
        for t in range(len(FETCH_WAITS) + 1):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
                tmp = kept.with_suffix(".part")
                tmp.write_bytes(data)
                tmp.replace(kept)
                break
            except Exception as e:  # noqa: BLE001
                print(f"fetch {url}: {e}", file=sys.stderr)
                if t == len(FETCH_WAITS):
                    raise
                time.sleep(FETCH_WAITS[t])
    dest.write_bytes(kept.read_bytes())
    return dest


class Group:
    """Several governors (one Omni per silo) signalled, waited for and stopped as one; the exit is the worst of theirs."""

    def __init__(self, procs):
        self.procs = procs

    def send_signal(self, sig):
        for p in self.procs:
            if p.poll() is None:
                p.send_signal(sig)

    def wait(self, timeout=None):
        end = time.time() + (timeout if timeout is not None else 10 ** 9)
        codes = [p.wait(timeout=max(0.1, end - time.time())) for p in self.procs]
        return max(codes, key=lambda c: abs(c or 0)) if codes else 0

    def kill(self):
        for p in self.procs:
            if p.poll() is None:
                p.kill()


class Static:
    """The static every process of the arm adds, in plain sight in both arms and never credited to Omni-Compass (the
    founder's order of 25 December: managers stacked on one another burn their own resources, and a saving on that is a
    saving on waste): each process's processor seconds over the measured day (its own and its waited children's, from
    /proc), by name, the managers, the plant and, in the Omni arm, the governor; and the API server's requests over the day
    (apiserver_request_total)."""

    def __init__(self, arm):
        self.arm, self.cpu, self.last, self.started = arm, {}, {}, False
        self.stop, self.api0 = threading.Event(), None
        self.tck = os.sysconf("SC_CLK_TCK")

    def _procs(self):
        out = list(self.arm.procs)
        mh = getattr(self.arm, "manager_host", None)
        if mh is not None:
            out += [(m.name, m.proc) for m in list(mh.managed.values()) if getattr(m, "proc", None) is not None]
        return out

    def sample(self):
        for name, p in self._procs():
            try:
                f = Path(f"/proc/{p.pid}/stat").read_text().rsplit(")", 1)[1].split()
                t = (int(f[11]) + int(f[12]) + int(f[13]) + int(f[14])) / self.tck
            except (OSError, IndexError, ValueError):
                continue
            key = (name, p.pid)
            prev = self.last.get(key, None if not self.started else 0.0)   # a process born in the day counts from 0
            if prev is not None:
                self.cpu[name] = self.cpu.get(name, 0.0) + max(0.0, t - prev)
            self.last[key] = t
        self.started = True

    def api_requests(self):
        r = subprocess.run([self.arm.kubectl, "get", "--raw", "/metrics"], env=self.arm.env, capture_output=True, text=True,
                           timeout=60)
        if r.returncode != 0:
            return None
        return sum(float(x.rsplit(" ", 1)[1]) for x in r.stdout.splitlines()
                   if x.startswith("apiserver_request_total{"))

    def run(self, t0):
        time.sleep(max(0.0, t0 - time.time()))
        self.api0 = self.api_requests()
        self.sample()
        while not self.stop.wait(15):
            self.sample()

    def finish(self):
        self.stop.set()
        self.sample()
        api1 = self.api_requests()
        doc = {"processor_s": {k: round(v, 1) for k, v in sorted(self.cpu.items(), key=lambda kv: -kv[1])},
               "processor_s_total": round(sum(self.cpu.values()), 1),
               "processor_s_managers": round(sum(v for k, v in self.cpu.items() if k not in ("omni", "plant")
                                                 and not k.startswith(("valkey-", "coredns-watch"))), 1),
               "processor_s_omni": round(self.cpu.get("omni", 0.0), 1),
               "api_requests": None if self.api0 is None or api1 is None else round(api1 - self.api0)}
        (self.arm.out / "static.json").write_text(json.dumps(doc, indent=1) + "\n")
        top = ", ".join(f"{k} {v:.0f}" for k, v in list(doc["processor_s"].items())[:6])
        print(f"static: processor seconds over the day {doc['processor_s_total']:.0f} (managers {doc['processor_s_managers']:.0f}, "
              f"Omni {doc['processor_s_omni']:.0f}; {top}); API server requests {doc['api_requests']}", flush=True)
        return doc


class Arm:
    def __init__(self, a):
        self.a = a
        self.out = Path(a.out).resolve(); self.out.mkdir(parents=True, exist_ok=True)
        self.work = self.out / "work"; self.work.mkdir(exist_ok=True)
        self.montecarlo = None
        if getattr(a, "mc_base", None) is not None:
            # the benchmark's Monte Carlo (standard/montecarlo.py): run mc_run's day drawn by the jump generator from the
            # recorded day; the plant and KWOK's usage formula both read the drawn day, the same in both arms
            import montecarlo  # standard/montecarlo.py
            day = montecarlo.draw_day(json.loads(Path(a.traces).read_text()), a.mc_base, a.mc_run)
            p = self.work / "TRACES_MONTECARLO.json"; p.write_text(json.dumps(day, indent=1) + "\n")
            a.traces = str(p)
            r = day["montecarlo"]
            self.montecarlo = {"base": r["base"], "run": r["run"], "seed": r["seed"], "bursts": len(r["bursts"]),
                               "digest": r["digest"], "file": "work/TRACES_MONTECARLO.json"}
            print(f"montecarlo: day {r['run']} of base {r['base']}, seed {r['seed']}, digest {r['digest'][:16]}", flush=True)
        self.bin = Path(a.managers).resolve()
        self.kwokctl = shutil.which(a.kwokctl) or a.kwokctl
        self.name = f"std-{a.arm}"
        self.env = dict(os.environ, KWOK_WORKDIR=str(self.out / "kwok"), KWOK_KUBE_VERSION=KUBE_VERSION)
        self.kubeconfig = self.out / "kubeconfig"
        self.env["KUBECONFIG"] = str(self.kubeconfig)
        self.procs = []
        self.ran = {}
        self.port_off = 0 if a.arm == "native" else 1    # each arm's managers on their own ports
        if a.bodies:
            # every other software the v28 wires reach (standard/bodies_local.py): the commands KWOK's Exec objects run
            # are on the PATH KWOK starts with
            sys.path.insert(0, str(HERE))
            import bodies_local  # standard/bodies_local.py
            self.env["PATH"] = f"{bodies_local.exec_tools(self)}:{self.env.get('PATH', '')}"

    @property
    def kubectl(self):
        own = self.out / "kwok" / "clusters" / self.name / "bin" / "kubectl"
        if own.exists():                 # kwokctl downloads one only when the machine has none of its own
            return str(own)
        return shutil.which("kubectl") or str(own)

    def k(self, *args, **kw):
        return sh([self.kubectl, *args], env=self.env, **kw)

    def k_quiet(self, *args):
        return subprocess.run([self.kubectl, *args], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode

    def spawn_v28(self, gov_state):
        """omni-v28 on top. --omni-managers auto (the default): one governor wired to every running manager it finds (one
        brain over the group); a list: one governor on those managers only, every other manager native (a silo at a time);
        with --omni-split, one governor per manager in the list, each with its own state, arming and hand-back, all reading
        the same body (one Omni per silo). Every governor is armed with this run's own key and a token of its own (a
        token is taken once)."""
        sys.path.insert(0, str(ROOT))
        from omni_v28 import guard as G  # noqa: E402
        arm = self.out / "arm"
        arm.mkdir(exist_ok=True)
        keyf = arm / "key"
        keyf.write_text(os.urandom(32).hex())
        os.chmod(keyf, 0o400)
        want = [m.strip() for m in self.a.omni_managers.split(",") if m.strip()] or ["auto"]
        groups = [[m] for m in want] if self.a.omni_split and want != ["auto"] else [want]
        env = dict(self.env, OMNI_MASTER_OFF=str(self.out / "switch" / "OFF"),
                   OMNI_REGISTRY=str(self.out / "switch" / "running"))
        procs = []
        for i, grp in enumerate(groups):
            name = "omni" if len(groups) == 1 else "omni-" + grp[0]
            state = gov_state if len(groups) == 1 else gov_state / grp[0]
            if self.a.omni_engine == "cpp":
                ctl = [self.a.omni_wire or str(self.bin / "omni_wire"), "--wires", str(ROOT / "v28" / "wires_v28.csv"),
                       "--mode", "govern"]
            else:
                ctl = [sys.executable, str(ROOT / "tools" / "govern_v28.py"), "--mode", "auto"]
            ctl += ["--managers", ",".join(grp), "--feed", str(self.out), "--state", str(state), "--kubectl", self.kubectl,
                    "--rediscover-s", "300"]
            tokf = arm / f"token-{i}"
            tokf.write_text(G.issue(keyf.read_text().encode(), "standard-organism", int(time.time()) + 20 * 3600,
                                    os.urandom(8).hex()))
            ctl += ["--arm-key", str(keyf), "--arm-token-file", str(tokf), "--cluster", "standard-organism"]
            procs.append(self.spawn(name, ctl, env=env))
        gov_state.mkdir(parents=True, exist_ok=True)
        (gov_state / "omni_layout.json").write_text(json.dumps({"engine": self.a.omni_engine, "groups": groups}, indent=1) + "\n")
        print(f"omni: {len(groups)} governor(s): " + "; ".join(",".join(g) for g in groups), flush=True)
        return procs[0] if len(procs) == 1 else Group(procs)

    def spawn_v26(self, gov_state):
        """Version 26 on top, as it ran on Azure and on GitHub's machines: its replica governor from the saved copy
        (versions/v26, OMNI_V26.json), on every autoscaler in the body (the copies' targets) and on the machines, reading
        the plant's one response time; the same line (500 ms), law, dial and closure as the organ inside version 28. It
        moves only what version 26 moved; every other manager stays native. SIGTERM at the day's end hands every setting
        back, as version 28's does."""
        import shlex
        v26 = ROOT.parent / "versions" / "v26"
        gov_state.mkdir(parents=True, exist_ok=True)
        hpas = json.loads(subprocess.run([self.kubectl, "get", "hpa", "-A", "-o", "json"], capture_output=True, text=True,
                                         env=self.env, check=True).stdout).get("items", [])
        sensed = sorted({f"{h['metadata']['namespace']}/{((h.get('spec') or {}).get('scaleTargetRef') or {}).get('name', h['metadata']['name'])}"
                         for h in hpas if ((h.get("spec") or {}).get("scaleTargetRef") or {}).get("kind", "Deployment") == "Deployment"})
        kwok = subprocess.run([self.kubectl, "get", "nodes", "-l", "type=kwok", "-o", "name"], capture_output=True, text=True,
                              env=self.env).stdout.split()
        sel = "type=kwok" if kwok else "!node-role.kubernetes.io/control-plane"
        lever = f"{shlex.quote(sys.executable)} {shlex.quote(str(ROOT / 'standard' / 'node_lever.py'))}"
        ctl = [sys.executable, str(v26 / "omni_controller" / "controller.py"), "--kubectl", self.kubectl, "--mode", "nodepool",
               "--active-nodes-only", "--interval", "60", "--floor-interval", "5", "--reflex-window-s", "15",
               "--min-nodes", "2", "--max-node-step", "1", "--node-scale-cmd", lever + " {n}",
               "--node-restore-cmd", lever + " 1000000", "--sensed", ",".join(sensed),
               "--latency-file", str(self.out / "latency.csv"), "--slo-ms", "500", "--law", "compass", "--dial", self.a.omni_dial,
               "--closure", str(ROOT / "tuning" / "GLOBAL_LEAGUE_PREREGISTRATION.json"),
               "--audit", str(gov_state / "audit.jsonl"), "--kill-file", str(gov_state / "kill")]
        env = dict(self.env, PYTHONPATH=str(v26), KUBECTL=self.kubectl, WORKER_SEL=sel,
                   OMNI_MASTER_OFF=str(self.out / "switch" / "OFF"), OMNI_REGISTRY=str(self.out / "switch" / "running"))
        (gov_state / "v26.json").write_text(json.dumps({"engine": "omni-v26", "dial": self.a.omni_dial, "sensed": len(sensed), "selector": sel,
                                                         "command": ctl}, indent=1) + "\n")
        print(f"omni: version 26 on top (versions/v26), {len(sensed)} autoscalers and the machines", flush=True)
        return self.spawn("omni", ctl, env=env)

    def spawn(self, name, cmd, env=None, deploy=None, config=None, wrap=None):
        """deploy (namespace, Deployment, container): the manager held by the manager host (standard/manager_host.py), its
        flags and environment in that Deployment, config (file, ConfigMap, key) its configuration file, restarted when the
        Deployment's pod template changes, as the kubelet does; wrap(cmd) the command that runs it (a network of its own)."""
        if deploy is not None:
            if getattr(self, "manager_host", None) is None:
                import manager_host  # standard/manager_host.py
                self.manager_host = manager_host.Host(self, ROOT)
            return self.manager_host.add(name, cmd, env or self.env, *deploy, config=config, wrap=wrap)
        if wrap is not None:
            cmd = wrap(cmd)
        log = open(self.out / f"{name}.log", "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env or self.env, cwd=str(ROOT))
        self.procs.append((name, p))
        print(f"started {name} (pid {p.pid})", flush=True)
        return p

    # ---- the cluster ----
    def cluster(self):
        src = self.work / "kwok-stages"; src.mkdir(exist_ok=True)
        base = f"https://raw.githubusercontent.com/kubernetes-sigs/kwok/{KWOK_TAG}/kustomize/stage"
        for n, d in (("pod-ready", "pod/fast"), ("pod-complete", "pod/fast"), ("pod-delete", "pod/fast"),
                     ("node-initialize", "node/fast"), ("node-heartbeat-with-lease", "node/heartbeat-with-lease")):
            fetch(f"{base}/{d}/{n}.yaml", src / f"{n}.yaml")
        sh([sys.executable, str(HERE / "usage.py"), "stages", "--kwok-src", str(src), "--out", str(self.work / "kwok-config.yaml"),
            "--boot-s", str(self.a.boot_s)])
        if self.a.boot_s > 0:
            self.ran["machine start"] = (f"each new machine starts for {self.a.boot_s:g} s before it is Ready, as a cloud's does "
                                         "(KWOK stages node-boot and node-initialize; the same in both arms)")
        cmd = [self.kwokctl, "create", "cluster", "--name", self.name, "--runtime", "binary", "--enable-metrics-server",
               "--enable-crds=Metric,ClusterResourceUsage,ResourceUsage" + (",Exec" if self.a.bodies else ""), "--config", str(self.work / "kwok-config.yaml"),
               "--kubeconfig", str(self.kubeconfig), "--wait", "5m"]
        for x in CM_TUNING:
            cmd += ["--extra-args", x]
        sh(cmd, env=self.env)
        mr = fetch(f"https://raw.githubusercontent.com/kubernetes-sigs/kwok/{KWOK_TAG}/kustomize/metrics/resource/metrics-resource.yaml",
                   self.work / "metrics-resource.yaml")
        self.k("apply", "-f", str(mr))
        # the organism holds about 180 services a copy; kwokctl's default service range holds 254. A second range for the
        # services, through Kubernetes' own ServiceCIDR object (GA since 1.33), the same in both arms
        sc = self.work / "service-cidr.json"
        sc.write_text(json.dumps({"apiVersion": "networking.k8s.io/v1", "kind": "ServiceCIDR", "metadata": {"name": "organism"},
                                  "spec": {"cidrs": ["10.96.0.0/12"]}}))
        self.k("apply", "-f", str(sc))
        self.control_plane()

    def control_plane(self):
        """Kubernetes' own scheduler and controller manager under the manager host (standard/manager_host.py), as a
        self-run cluster's kubelet runs them from their manifests: kwokctl starts them; the arm stops them and starts each
        again with the same binary and the same flags, held as a Deployment in kube-system (its flags its container's
        args), so a flag the governor writes restarts it on the new flags, and its hand-back on the old ones. The scheduler
        reads a configuration file (a ConfigMap, kube-system/kube-scheduler-config) holding Kubernetes' defaults written
        out; before it starts, the scheduler itself writes the configuration it would run from that file and from no file
        at all (--write-config-to), and the arm stops unless the two are identical."""
        import yaml
        cdir = self.out / "kwok" / "clusters" / self.name
        comps = {}
        for d in yaml.safe_load_all((cdir / "kwok.yaml").read_text()):
            if d and d.get("kind") == "KwokctlConfiguration":
                comps = {c["name"]: c for c in d.get("components", [])}
        for name in ("kube-scheduler", "kube-controller-manager"):
            pid = int((cdir / "pids" / f"{name}.pid").read_text().strip())
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            for _ in range(100):
                if not Path(f"/proc/{pid}").exists():
                    break
                time.sleep(0.1)
        sch = comps["kube-scheduler"]
        kcfg = next(a.split("=", 1)[1] for a in sch["args"] if a.startswith("--kubeconfig="))
        native = scheduler_native(kcfg)
        f = self.work / "kube-scheduler-config.json"; f.write_text(json.dumps(native, indent=1) + "\n")
        base = self.work / "kube-scheduler-none.json"
        base.write_text(json.dumps({"apiVersion": "kubescheduler.config.k8s.io/v1", "kind": "KubeSchedulerConfiguration",
                                    "clientConnection": {"kubeconfig": kcfg}}))
        outs = []
        for cf in (base, f):
            o = self.work / (cf.stem + "-as-run.yaml")
            subprocess.run([sch["binary"], f"--config={cf}", f"--write-config-to={o}"], env=self.env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            outs.append(o.read_text())
        self.scheduler_file_check = {"identical to Kubernetes' defaults": outs[0] == outs[1],
                                     "file": f.name, "as run": [base.stem + "-as-run.yaml", f.stem + "-as-run.yaml"]}
        if outs[0] != outs[1]:
            raise SystemExit("control plane: the scheduler's configuration file differs from Kubernetes' defaults")
        args = [a for a in sch["args"] if not a.startswith("--kubeconfig=")] + [f"--config={f}"]
        self.spawn("kube-scheduler", [sch["binary"], *args], deploy=("kube-system", "kube-scheduler", "kube-scheduler"),
                   config=(f, "kube-scheduler-config", "config"))      # a key with no dot: the wire's path reads it whole
        kcm = comps["kube-controller-manager"]
        self.spawn("kube-controller-manager", [kcm["binary"], *kcm["args"]],
                   deploy=("kube-system", "kube-controller-manager", "kube-controller-manager"))
        self.ran["control plane"] = (f"kube-scheduler and kube-controller-manager {KUBE_VERSION} under the manager host (the "
                                     "scheduler on Kubernetes' defaults written out, proven identical)")

    # ---- the native managers ----
    def ca(self, max_nodes):
        tmpl = {"apiVersion": "v1", "kind": "List", "items": [{
            "apiVersion": "v1", "kind": "Node",
            "metadata": {"name": "std8", "labels": {"type": "kwok", "kwok-nodegroup": "std8", "kubernetes.io/os": "linux",
                                                    "kubernetes.io/arch": "amd64", "node.kubernetes.io/instance-type": "std8"},
                         "annotations": {"cluster-autoscaler.kwok.nodegroup/min-count": str(self.a.min_nodes),
                                         "cluster-autoscaler.kwok.nodegroup/max-count": str(max_nodes),
                                         "cluster-autoscaler.kwok.nodegroup/desired-count": str(self.a.min_nodes),
                                         "node.alpha.kubernetes.io/ttl": "0"}},
            "spec": {},   # no NoSchedule mark: every node of this cluster is a work machine (a NoSchedule mark reads as a control plane)
            "status": {"allocatable": {"cpu": NODE_CPU, "memory": NODE_MEM, "pods": "110"},
                       "capacity": {"cpu": NODE_CPU, "memory": NODE_MEM, "pods": "110"},
                       "nodeInfo": {"architecture": "amd64", "operatingSystem": "linux"}}}]}
        if self.a.boot_s > 0:
            # a machine born starting, as a kubelet registers one: Ready False at once (so nothing is placed on it before the
            # node controller marks it not-ready), Ready after the boot time (standard/usage.py, node-initialize)
            node = tmpl["items"][0]
            node["status"]["conditions"] = [{"type": "Ready", "status": "False", "reason": BOOTING,
                                             "message": "the machine is starting"}]
            # and the starting mark, lifted by the plant once Ready (preregistration 6x); the autoscaler is told below that it
            # is a startup mark, so it still plans on this template
            node["spec"]["taints"] = [{"key": "omni.io/starting", "effect": "NoSchedule"}]
        cfg = ("apiVersion: v1alpha1\nreadNodesFrom: configmap\nnodegroups:\n  fromNodeLabelKey: kwok-nodegroup\n"
               "nodes:\n  skipTaint: true\nconfigmap:\n  name: kwok-provider-templates\nkwok:\n  install: false\n")
        cms = [{"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "kwok-provider-config", "namespace": "kube-system"},
                "data": {"config": cfg}},
               {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "kwok-provider-templates", "namespace": "kube-system"},
                "data": {"templates": json.dumps(tmpl)}}]
        p = self.work / "ca-config.json"; p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": cms}))
        self.k("apply", "-f", str(p))
        env = dict(self.env, POD_NAMESPACE="kube-system", KWOK_PROVIDER_MODE="local")
        self.spawn("cluster-autoscaler", [str(self.bin / "cluster-autoscaler"), f"--kubeconfig={self.kubeconfig}",
                                          "--cloud-provider=kwok", "--namespace=kube-system", f"--max-nodes-total={max_nodes}",
                                          "--v=2", f"--address=127.0.0.1:{18085 + self.port_off}", *CA_PROFILE,
                                          *(["--startup-taint=omni.io/starting"] if self.a.boot_s > 0 else [])], env=env,
                   deploy=("kube-system", "cluster-autoscaler", "cluster-autoscaler"))
        self.ran["cluster-autoscaler"] = "cluster-autoscaler-1.37.0 (kwok provider)"

    def vpa(self, objs_path: Path):
        exe = self.bin / "vpa-recommender"
        if not exe.exists():
            return
        crd = fetch(f"https://raw.githubusercontent.com/kubernetes/autoscaler/{VPA_TAG}/vertical-pod-autoscaler/deploy/vpa-v1-crd-gen.yaml",
                    self.work / "vpa-crd.yaml")
        self.k("apply", "--server-side", "-f", str(crd))
        self.k("wait", "--for=condition=Established", "crd/verticalpodautoscalers.autoscaling.k8s.io", "--timeout=60s")
        self.k("apply", "--server-side", "-f", str(objs_path))
        self.spawn("vpa-recommender", [str(exe), f"--kubeconfig={self.kubeconfig}", "--v=1",
                                        "--leader-elect=true", "--leader-elect-resource-namespace=kube-system",
                                        f"--address=127.0.0.1:{18942 + self.port_off}"],
                   deploy=("kube-system", "vpa-recommender", "recommender"))
        self.ran["vpa-recommender"] = f"{VPA_TAG} (recommend only, updateMode Off)"
        upd, adm = self.bin / "vpa-updater", self.bin / "vpa-admission-controller"
        if self.a.vpa_apply and upd.exists() and adm.exists():
            # the admission controller: the webhook that sets a recreated pod's requests, served here beside the API server
            import webhook_local  # standard/webhook_local.py
            cd = self.work / "vpa-certs"; webhook_local.certs(cd)
            port = 19543 + self.port_off
            self.spawn("vpa-admission-controller", [str(adm), f"--kubeconfig={self.kubeconfig}", "--v=1",
                                                    f"--port={port}", "--register-webhook=true", "--register-by-url=true",
                                                    "--webhook-address=https://127.0.0.1", f"--webhook-port={port}",
                                                    f"--client-ca-file={cd / 'ca.crt'}", f"--tls-cert-file={cd / 'tls.crt'}",
                                                    f"--tls-private-key={cd / 'tls.key'}",
                                                    f"--address=127.0.0.1:{18944 + self.port_off}"])
            self.spawn("vpa-updater", [str(upd), f"--kubeconfig={self.kubeconfig}", "--v=1",
                                       "--leader-elect=true", "--leader-elect-resource-namespace=kube-system",
                                       f"--address=127.0.0.1:{18943 + self.port_off}"],
                       deploy=("kube-system", "vpa-updater", "updater"))
            self.ran["vpa-recommender"] = (f"{VPA_TAG} (recommender, updater and admission controller: applies in place or "
                                           "by recreation; memory only where the HPA scales by CPU, CPU and memory elsewhere)")

    def descheduler(self):
        exe = self.bin / "descheduler"
        if not exe.exists():
            return
        import yaml
        vals = yaml.safe_load(fetch(f"https://raw.githubusercontent.com/kubernetes-sigs/descheduler/{DESCHED_TAG}/charts/descheduler/values.yaml",
                                    self.work / "descheduler-values.yaml").read_text())
        pol = {"apiVersion": "descheduler/v1alpha2", "kind": "DeschedulerPolicy"}
        pol.update({k: v for k, v in vals["deschedulerPolicy"].items() if v is not None})
        p = self.work / "descheduler-policy.yaml"; p.write_text(yaml.safe_dump(pol))
        self.spawn("descheduler", [str(exe), f"--kubeconfig={self.kubeconfig}", f"--policy-config-file={p}",
                                   "--descheduling-interval=2m", "--v=1",
                                   "--leader-elect=true", "--leader-elect-resource-namespace=kube-system",
                                   f"--secure-port={20258 + self.port_off}"])
        self.ran["descheduler"] = f"{DESCHED_TAG} (its chart's default policy, every 2 minutes)"

    # ---- the organism ----
    def organism(self):
        objs = self.work / "organism.yaml"
        sh([sys.executable, str(HERE / "render.py"), "--sources", self.a.sources, "--copies", str(self.a.copies),
            "--out", str(objs), "--manifest", str(self.out / "organism.json")] + (["--company"] if self.a.company else []))
        man = json.loads((self.out / "organism.json").read_text())
        # namespaces first, then everything (server-side, in parts the API server takes comfortably)
        import yaml
        docs = list(yaml.safe_load_all(objs.read_text()))
        ns = [d for d in docs if d and d["kind"] == "Namespace"]
        rest = [d for d in docs if d and d["kind"] != "Namespace"]
        (self.work / "ns.yaml").write_text("---\n".join(yaml.safe_dump(d) for d in ns))
        self.k("apply", "--server-side", "-f", str(self.work / "ns.yaml"))
        part = 1500
        for i in range(0, len(rest), part):
            f = self.work / f"objs-{i // part:03d}.yaml"
            f.write_text("---\n".join(yaml.safe_dump(d) for d in rest[i:i + part]))
            for t in range(4):
                r = subprocess.run([self.kubectl, "apply", "--server-side", "--force-conflicts", "-f", str(f)], env=self.env,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
                if r.returncode == 0:
                    break
                print(f"apply part {i // part}: {r.stderr[-400:]}", file=sys.stderr); time.sleep(5)
        if not self.a.vpa_apply:
            vpas = [{"apiVersion": "autoscaling.k8s.io/v1", "kind": "VerticalPodAutoscaler",
                     "metadata": {"name": d["metadata"]["name"], "namespace": d["metadata"]["namespace"]},
                     "spec": {"targetRef": {"apiVersion": "apps/v1", "kind": "Deployment", "name": d["metadata"]["name"]},
                              "updatePolicy": {"updateMode": "Off"}}}
                    for d in rest if d["kind"] == "HorizontalPodAutoscaler"]
        else:
            # VPA applies (the founder's order of 25 December: every manager applies what it decides), one owner a
            # resource: where the HPA scales a service by its CPU, VPA sets memory only (the documented way to run the two
            # together); every other workload, VPA sets CPU and memory. InPlaceOrRecreate: resized in place where the
            # node allows it, else the pod is recreated with the new requests by VPA's admission controller
            hpa_on = {(d["metadata"]["namespace"], d["spec"]["scaleTargetRef"]["name"]) for d in rest
                      if d["kind"] == "HorizontalPodAutoscaler"}
            vpas = []
            for d in rest:
                if d["kind"] not in ("Deployment", "StatefulSet"):
                    continue
                key = (d["metadata"]["namespace"], d["metadata"]["name"])
                # the together stack (--vpa-full, preregistration 6p): VPA sets CPU and memory on every workload, the HPA's
                # services too, as many companies run the two: both act on the same service's CPU
                res = ["memory"] if key in hpa_on and not self.a.vpa_full else ["cpu", "memory"]
                vpas.append({"apiVersion": "autoscaling.k8s.io/v1", "kind": "VerticalPodAutoscaler",
                             "metadata": {"name": d["metadata"]["name"], "namespace": d["metadata"]["namespace"]},
                             "spec": {"targetRef": {"apiVersion": "apps/v1", "kind": d["kind"], "name": d["metadata"]["name"]},
                                      "updatePolicy": {"updateMode": "InPlaceOrRecreate"},
                                      "resourcePolicy": {"containerPolicies": [{"containerName": "*",
                                                                                 "controlledResources": res}]}}})
        vp = self.work / "vpa-objects.yaml"; vp.write_text("---\n".join(yaml.safe_dump(d) for d in vpas))
        return man, vp

    def keda_objects(self):
        """ScaledObjects for the queue consumers and the functions (only if KEDA runs)."""
        import yaml
        objs = []
        for c in range(1, self.a.copies + 1):
            objs.append(("omb", c, "consumers", "500", 1, 10))
            for f in ("aes", "auth", "fibonacci"):
                objs.append(("functions", c, f, "10", 0, 20))
        docs = [{"apiVersion": "keda.sh/v1alpha1", "kind": "ScaledObject",
                 "metadata": {"name": name, "namespace": f"{layer}-{c:03d}"},
                 # the pod scaler's behaviour written out at the Kubernetes API's own defaults (autoscaling/v2: scale-up no
                 # wait, 100% or 4 pods a 15 s, the larger; scale-down a 300 s wait, 100% a 15 s), so native's behaviour is
                 # unchanged and the settings inside its lists are there to read and move
                 "spec": {"scaleTargetRef": {"name": name}, "minReplicaCount": lo, "maxReplicaCount": hi, "pollingInterval": 15,
                          "advanced": {"horizontalPodAutoscalerConfig": {"behavior": {
                              "scaleUp": {"stabilizationWindowSeconds": 0, "selectPolicy": "Max",
                                          "policies": [{"type": "Percent", "value": 100, "periodSeconds": 15},
                                                       {"type": "Pods", "value": 4, "periodSeconds": 15}]},
                              "scaleDown": {"stabilizationWindowSeconds": 300,
                                            "policies": [{"type": "Percent", "value": 100, "periodSeconds": 15}]}}}},
                          "triggers": [{"type": "metrics-api", "metadata": {
                              "url": f"http://127.0.0.1:{self.a.plant_port}/v?svc={layer}-{c:03d}/{name}",
                              "valueLocation": "value", "targetValue": tv}}]}}
                for layer, c, name, tv, lo, hi in objs]
        p = self.work / "keda-objects.yaml"; p.write_text("---\n".join(yaml.safe_dump(d) for d in docs))
        return p

    def run(self):
        t_start = time.time()
        self.cluster()
        max_nodes = self.a.max_nodes or max(20, self.a.copies * 12)
        if self.a.node_manager == "karpenter":
            import karpenter_local  # standard/karpenter_local.py
            karpenter_local.start(self, max_nodes, self.a.karpenter_src, NODE_CPU, int(NODE_MEM.rstrip("Gi")))
        else:
            self.ca(max_nodes)
        man, vpa_objs = self.organism()
        self.vpa(vpa_objs)
        if not self.a.no_descheduler:   # the 9-best stack leaves it out: Karpenter packs the machines (docs/ORGANISM_V28_MAP.md)
            self.descheduler()
        if (self.bin / "keda-operator").exists() and (self.bin / "keda-adapter").exists() and self.a.keda:
            import keda_local  # standard/keda_local.py
            keda_local.start(self)
            for t in range(20):        # the ScaledObject CRD may take a moment to be served
                if self.k_quiet("apply", "--server-side", "-f", str(self.keda_objects())) == 0:
                    break
                time.sleep(3)
        kueue_on = (self.bin / "kueue").exists() and self.a.kueue
        if kueue_on and self.a.kueue_ray and self.a.kuberay and self.a.kuberay_src:
            sys.path.insert(0, str(HERE))
            import more_managers_local as mm0  # standard/more_managers_local.py
            mm0.kuberay_crds(self, self.a.kuberay_src)   # served before Kueue starts, so Kueue sets up its Ray integration
        if kueue_on:
            import kueue_local  # standard/kueue_local.py
            kueue_local.start(self)
        t0 = time.time() + self.a.warmup_s
        sh([sys.executable, str(HERE / "usage.py"), "usage", "--traces", self.a.traces, "--t0", f"{t0:.1f}",
            "--out", str(self.work / "usage.yaml")])
        self.k("apply", "-f", str(self.work / "usage.yaml"))
        batch_scheduler = ""
        if self.a.schedplug and (self.bin / "kube-scheduler-plugins").exists():
            sys.path.insert(0, str(HERE))
            import schedplug_local  # standard/schedplug_local.py
            batch_scheduler = schedplug_local.start(self, self.a.schedplug_src)
        more = {"volcano": ("vc-scheduler", self.a.volcano_src), "kuberay": ("kuberay-operator", self.a.kuberay_src),
                "lws": ("lws-manager", self.a.lws_src), "jobset": ("jobset-manager", self.a.jobset_src),
                "knative": ("knative-autoscaler", self.a.knative_src),
                "cpa": ("cluster-proportional-autoscaler", "no source needed"),
                "koordinator": ("koord-manager", self.a.koordinator_src),
                "argo": ("argo-workflow-controller", self.a.argo_src)}
        want = {k: v for k, v in more.items() if getattr(self.a, k) and (self.bin / v[0]).exists() and v[1]}
        if want:
            sys.path.insert(0, str(HERE))
            import more_managers_local as mm  # standard/more_managers_local.py
            if "volcano" in want:
                mm.start_volcano(self, want["volcano"][1])
            if "kuberay" in want:
                mm.start_kuberay(self, want["kuberay"][1], volcano="volcano" in want,
                                 kueue=kueue_on and self.a.kueue_ray and "volcano" not in want)
            if "lws" in want:
                mm.start_lws(self, want["lws"][1])
            if "jobset" in want:
                mm.start_jobset(self, want["jobset"][1])
            if "knative" in want:
                mm.start_knative(self, want["knative"][1])
            if "cpa" in want:
                mm.start_cpa(self)
            if "koordinator" in want:
                mm.start_koordinator(self, want["koordinator"][1])
            if "argo" in want:
                mm.start_argo(self, want["argo"][1])
        if self.a.bodies:
            import bodies_local  # standard/bodies_local.py
            self.ran["bodies"] = bodies_local.start(self, fetch)
            print(f"bodies: {', '.join(self.ran['bodies'])}", flush=True)
        plant_cmd = [sys.executable, str(HERE / "plant.py"), "--traces", self.a.traces, "--out", str(self.out),
                     "--t0", f"{t0:.1f}", "--copies", str(self.a.copies), "--kubectl", self.kubectl,
                     "--port", str(self.a.plant_port), "--batch"] + (["--kueue"] if kueue_on else []) + \
                    (["--scheduler", batch_scheduler] if batch_scheduler else [])
        plant = self.spawn("plant", plant_cmd)
        if self.a.methods:
            # the rival methods (standard/methods_local.py, preregistration 6s): a share of the HPA's services handed to the
            # published methods, the same plan in both arms; their parameters in omni-methods/method-params, which
            # Omni-Compass governs on top in the omni arm
            plan = self.a.methods
            if plan in ("mc", "default", "selftune"):
                # mc: our Adam tunes the targets; selftune: Microsoft's SelfTune does (installed from its source)
                plan = json.dumps({"share": 0.5, "seed": self.a.mc_base or 1, "controllers": "all",
                                   "tuner": "selftune" if plan == "selftune" else "adam",
                                   "allocator": "utility_max", "round_s": 300, "tick_s": 15})
            elif Path(plan).exists():
                plan = Path(plan).read_text()
            (self.work / "methods_plan.json").write_text(plan)
            self.spawn("methods", [sys.executable, str(HERE / "methods_local.py"), "--kubectl", self.kubectl,
                                   "--port", str(self.a.plant_port + 7), "--out", str(self.out),
                                   "--plan", str(self.work / "methods_plan.json"), "--ticks", str(self.out / "ticks.csv")])
            self.ran["methods"] = "the rival methods (standard/methods): " + plan
        # who owns what (standard/owners.py; the founder's question of 25 December), read inside the warm-up, 150 s before
        # bin 0 and before Omni-Compass starts, the same in both arms: a workload whose copies two managers set stops the arm
        # here, never a whole day measured on a native that fights itself
        time.sleep(max(0.0, t0 - time.time() - self.a.omni_lead_s - 30))
        import owners
        try:
            self.owners = owners.read(self.kubectl, self.env, str(self.work / "descheduler-policy.yaml"))
        except Exception as e:  # noqa: BLE001  (a reading that fails is written down, never mistaken for no fight)
            self.owners = {"error": str(e)}
        (self.out / "owners.json").write_text(json.dumps(self.owners, indent=1) + "\n")
        two = (self.owners.get("copies") or {}).get("two_setters") or []
        print(f"owners: {(self.owners.get('copies') or {}).get('by_owner', self.owners.get('error'))}, two setters {len(two)}, "
              f"overlaps {len(self.owners.get('overlaps') or [])}", flush=True)
        if two and not self.a.vpa_full:
            plant.terminate()
            raise RuntimeError(f"two managers set the same copies: {two[:5]}")
        # the together stack (--vpa-full, preregistration 6p): the HPA and VPA on the same service's CPU is the overlap asked
        # for; it is written in owners.json and the run goes on, the same in both arms
        omni = None
        if self.a.arm == "omni":
            # Omni-Compass on top: the omni-v28 governor (docs/OMNI_V28.md), self-wiring (--managers auto: it reads the
            # cluster and wires every running manager with a v28 wire built and live-tested, and the scaled services),
            # reading the plant's gauges (the feed: this run's ticks.csv and apps.csv), deciding with the v28 brain at its
            # factory settings, writing through the wires, under its own master switch; at the end of the day SIGTERM:
            # it hands every written setting back and reads them again to prove it
            time.sleep(max(0.0, t0 - time.time() - self.a.omni_lead_s))
            gov_state = self.out / "gov"
            if self.a.omni_engine == "v26":
                omni = self.spawn_v26(gov_state)
            else:
                omni = self.spawn_v28(gov_state)
        print(f"bin 0 at {time.strftime('%H:%M:%S', time.localtime(t0))}", flush=True)
        static = Static(self)
        threading.Thread(target=static.run, args=(t0,), daemon=True).start()
        plant.wait()
        try:
            self.static = static.finish()                 # the day's static, before the governor's hand-back adds its own
        except Exception as e:  # noqa: BLE001  (a meter that fails is written down, never read as no static)
            self.static = {"error": str(e)}
        if omni is not None:
            omni.send_signal(signal.SIGTERM)          # the end of the measured day: every written setting handed back
            # the hand-back is given the time it takes: the organs' own stop may take up to 15 minutes (omni_wire waits
            # 900 s for them), then every setting is read again; a governor cut off sooner leaves no hand-back and no
            # summary (26 December, run 51927023877 C: killed at 180 s)
            t_stop = time.time()
            try:
                code = omni.wait(timeout=1200)
                print(f"omni ended: exit {code} after {time.time() - t_stop:.0f} s of hand-back", flush=True)
            except subprocess.TimeoutExpired:
                omni.kill()
                print(f"omni killed: no end after {time.time() - t_stop:.0f} s of hand-back", flush=True)
        self.collect(man, t0, t_start)

    def stuck_workloads(self):
        """Every Deployment and StatefulSet that wants a copy and has none ready at the end of the day, with the reason its
        pods give (preregistration 6x): an application that never served is named in the log, never read as a result."""
        out = []
        try:
            for kind in ("deployments", "statefulsets"):
                r = subprocess.run([self.kubectl, "get", kind, "-A", "-o", "json"], env=self.env, capture_output=True,
                                   text=True, timeout=300)
                for o in json.loads(r.stdout or "{}").get("items", []):
                    want = int((o.get("spec") or {}).get("replicas") or 0)
                    ready = int((o.get("status") or {}).get("readyReplicas") or 0)
                    if want > 0 and ready == 0:
                        md = o["metadata"]
                        out.append({"ns": md["namespace"], "kind": o["kind"], "name": md["name"], "wants": want})
            if out:
                r = subprocess.run([self.kubectl, "get", "pods", "-A", "-o", "json"], env=self.env, capture_output=True,
                                   text=True, timeout=300)
                pods = json.loads(r.stdout or "{}").get("items", [])
                ev = subprocess.run([self.kubectl, "get", "events", "-A", "-o", "json"], env=self.env, capture_output=True,
                                    text=True, timeout=300)
                events = json.loads(ev.stdout or "{}").get("items", [])
                for w in out:
                    why = ""
                    for p in pods:
                        if p["metadata"]["namespace"] == w["ns"] and p["metadata"]["name"].startswith(w["name"] + "-"):
                            for c in (p.get("status") or {}).get("conditions") or []:
                                if c.get("status") != "True" and c.get("reason"):
                                    why = f"{c.get('type')} {c.get('reason')}: {c.get('message', '')}"
                                    break
                        if why:
                            break
                    if not why:   # no pod at all: the controller's own complaint (a refused pod, a quota)
                        for e in events:
                            io = e.get("involvedObject") or {}
                            if io.get("namespace") == w["ns"] and (io.get("name") or "").startswith(w["name"]) \
                                    and e.get("type") == "Warning":
                                why = f"{e.get('reason')}: {e.get('message', '')}"
                    w["why"] = why[:300]
        except Exception as e:  # noqa: BLE001  (a check that fails to run is written down, never read as none stuck)
            print(f"stuck check failed to run: {e}", flush=True)
            return None
        print(f"stuck at the end of the day: {len(out)} workload(s) with no ready copy", flush=True)
        for w in out:
            print(f"  stuck {w['ns']}/{w['kind']}/{w['name']} (wants {w['wants']}): {w.get('why', '')}", flush=True)
        return out

    def collect(self, man, t0, t_start):
        if self.a.bodies:
            import bodies_local  # standard/bodies_local.py
            try:
                self.ran["corefiles"] = bodies_local.check_corefiles(self)
            except Exception as e:  # noqa: BLE001  (a check that fails is written down, never a passed one)
                self.ran["corefiles"] = f"CoreDNS check failed to run: {e}"
            print(self.ran["corefiles"], flush=True)
        try:
            for what in ("nodes", "hpa -A", "pods -A"):
                with open(self.out / f"final_{what.split()[0]}.txt", "w") as f:
                    subprocess.run([self.kubectl, "get", *what.split(), "--no-headers"], env=self.env, stdout=f,
                                   stderr=subprocess.DEVNULL, timeout=300)
        except Exception as e:  # noqa: BLE001
            print(f"collect: {e}", file=sys.stderr)
        stuck = self.stuck_workloads()
        (self.out / "RUN.json").write_text(json.dumps({
            "arm": self.a.arm, "copies": self.a.copies, "t0": t0, "warmup_s": self.a.warmup_s, "kube": KUBE_VERSION,
            "step_s": float(os.environ.get("STD_STEP_S", "108")),
            "kwok": KWOK_TAG, "managers_ran": self.ran, "organism": man, "wall_s": round(time.time() - t_start, 1),
            "omni_interval": self.a.omni_interval or "factory beat", "owners": getattr(self, "owners", None),
            "scheduler_file": getattr(self, "scheduler_file_check", None), "montecarlo": self.montecarlo,
            "static": getattr(self, "static", None), "stuck": stuck}, indent=1))

    def stop(self):
        if getattr(self, "manager_host", None) is not None:
            self.manager_host.stop()     # no restarts while the stack stops; its record written
        for name, p in reversed(self.procs):
            if p.poll() is None:
                p.send_signal(signal.SIGTERM)
        time.sleep(3)
        for name, p in self.procs:
            if p.poll() is None:
                p.kill()
        logs = self.out / "kwok" / "clusters" / self.name / "logs"
        if logs.exists():
            shutil.copytree(logs, self.out / "control-plane-logs", dirs_exist_ok=True)
        subprocess.run([self.kwokctl, "delete", "cluster", "--name", self.name], env=self.env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--arm", choices=["native", "omni"], required=True)
    ap.add_argument("--bodies", action="store_true", help="every other software the v28 wires reach, the same in both arms "
                    "(standard/bodies_local.py: CoreDNS, Cilium, Valkey, the node agent, the data, mesh and storage "
                    "operators' objects, llm-d, vLLM, the Power Manager)")
    ap.add_argument("--copies", type=int, required=True)
    ap.add_argument("--sources", required=True)
    ap.add_argument("--traces", required=True)
    ap.add_argument("--mc-base", type=int, default=None, help="the benchmark's Monte Carlo: the jump generator's base seed "
                    "(standard/montecarlo.py); absent: the recorded day")
    ap.add_argument("--mc-run", type=int, default=0, help="with --mc-base: the run k whose drawn day both arms meet")
    ap.add_argument("--managers", required=True, help="directory with the managers' binaries")
    ap.add_argument("--out", required=True)
    ap.add_argument("--kwokctl", default="kwokctl")
    ap.add_argument("--min-nodes", type=int, default=2)
    ap.add_argument("--max-nodes", type=int, default=0)
    ap.add_argument("--warmup-s", type=float, default=480.0)
    ap.add_argument("--omni-lead-s", type=float, default=120.0, help="Omni-Compass starts this long before bin 0")
    ap.add_argument("--omni-interval", default="", help=argparse.SUPPRESS)   # the earlier controller's beat; unused by v28
    ap.add_argument("--omni-managers", default="auto",
                    help="the managers omni-v28 sits on: auto (every running manager, one brain over the group) or a list "
                         "(hpa-controller,karpenter,...): those only, every other manager native")
    ap.add_argument("--omni-split", action="store_true",
                    help="with a list: one omni-v28 governor per manager (one Omni per silo), all reading the same body")
    ap.add_argument("--omni-dial", choices=["max", "save"], default="max",
                    help="with --omni-engine v26: max (the most work, faster; never a machine given back below the cluster's "
                         "own) or save (machines given back where the response time allows); omni-v28's organs carry their own")
    ap.add_argument("--omni-engine", choices=["cpp", "python", "v26"], default="cpp", help="the v28 governor: C++ (omni_wire) or "
                    "its Python twin (tools/govern_v28.py)")
    ap.add_argument("--omni-wire", default="", help="the C++ governor (default: omni_wire beside the managers)")
    ap.add_argument("--plant-port", type=int, default=8090)
    ap.add_argument("--boot-s", type=float, default=0.0,
                    help="seconds each new machine starts before it is Ready, as a cloud's does (0: at once); both arms")
    ap.add_argument("--node-manager", choices=["ca", "karpenter"], default="ca",
                    help="the native machine manager: the cluster autoscaler (default) or Karpenter")
    ap.add_argument("--karpenter-src", default="", help="Karpenter's release source tree (for its CRDs)")
    ap.add_argument("--keda", action="store_true")
    ap.add_argument("--kueue", action="store_true")
    ap.add_argument("--kueue-ray", action="store_true", help="Kueue queues the Ray clusters too (the 9-best stack: Volcano out)")
    ap.add_argument("--no-descheduler", action="store_true", help="leave the descheduler out (the 9-best stack: Karpenter packs)")
    ap.add_argument("--vpa-apply", action="store_true", help="VPA applies its recommendations (updater and admission "
                    "controller; memory only where the HPA scales by CPU)")
    ap.add_argument("--methods", default="", help="the rival methods as native managers (standard/methods_local.py): a plan "
                    "as JSON, a file holding one, or 'mc' (half the HPA's services, every controller drawn by the run's seed, "
                    "Adam tuning their target, utility maximization dividing each team's ceiling)")
    ap.add_argument("--company", action="store_true", help="the company layers in the organism: priority classes, disruption "
                    "budgets, team quotas and limit ranges (render.py --company; preregistration 6q)")
    ap.add_argument("--vpa-full", action="store_true", help="with --vpa-apply: VPA sets CPU and memory on the HPA's services "
                    "too (the together stack: two managers on the same service's CPU, as many companies run them)")
    ap.add_argument("--schedplug", action="store_true", help="the batch layer scheduled by scheduler-plugins (Capacity "
                    "Scheduling, an ElasticQuota per batch namespace)")
    ap.add_argument("--schedplug-src", default="", help="scheduler-plugins' release source tree (its manifests)")
    for m, what in (("volcano", "Volcano (the Ray clusters gang-scheduled, a Queue a copy)"),
                    ("kuberay", "KubeRay (a RayCluster a copy)"), ("lws", "LeaderWorkerSet (one a copy)"),
                    ("jobset", "JobSet (one a copy)"), ("knative", "Knative Serving's autoscaler (its config-autoscaler)"),
                    ("cpa", "the cluster-proportional-autoscaler (sizing a DNS-like Deployment)"),
                    ("koordinator", "Koordinator's manager (its SLO controller and slo-controller-config)"),
                    ("argo", "Argo Workflows (its controller; a CronWorkflow a copy)")):
        ap.add_argument(f"--{m}", action="store_true", help=what)
        ap.add_argument(f"--{m}-src", default="", help=f"{m}'s release source tree (its CRDs)")
    a = ap.parse_args(argv)
    if a.omni_dial != "max" and a.omni_engine != "v26":
        ap.error("--omni-dial save is for --omni-engine v26; omni-v28's organs carry their own dial")
    sys.path.insert(0, str(HERE))
    arm = Arm(a)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))     # a stopped run still tears its cluster down
    try:
        arm.run()
    finally:
        arm.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
