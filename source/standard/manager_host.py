# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The manager host: each manager of the stack held as a Deployment (and its configuration file as a ConfigMap), and
its process restarted when that Deployment's pod template changes, as the kubelet restarts a pod.

In a cluster a manager is a Deployment: its start-up flags are its container's args, its environment its container's
env, its configuration file a ConfigMap mounted into the pod; a change to the pod template rolls the pod, and the
manager starts again on the new flags, environment and file. On the KWOK stack the managers run as processes beside
the API server (KWOK's pods run no programs), so this module plays the kubelet's part for them:

* it writes the manager's Deployment with the process's own arguments and the environment variables the stack sets, and
  its configuration file into a ConfigMap, the key named in v28/wire_objects_v28.csv; one replica, as in a cluster, a
  KWOK pod that asks for nothing (the manager's process runs here, so it takes no machine's room from the workload) and
  shows the manager running to whoever reads the cluster (26 December: the DNS autoscaler, which holds no lease, was
  seen only through its Deployment's ready replica, and a record of none hid it from self-wiring);
* every two seconds it reads the managers' Deployments; when one's pod template changed (its args, its env, or an
  annotation the governor sets after it writes a configuration file), it writes the file again from the ConfigMap and
  restarts the process with the new arguments and environment (SIGTERM, ten seconds, then SIGKILL);
* a manager that exits on its own is started again after a back-off of 10 s, doubling to 300 s, as the kubelet does
  (restartPolicy Always).

Every restart is written to manager_host.json with its time, its manager and its cause. Both arms run the same host, so a
manager restarted by a governor's write costs the omni arm the manager's downtime, judged as any other cost."""

from __future__ import annotations

import json
import subprocess
import threading
import time

LABEL = "omni-compass.io/manager-host"
POLL_S = 2.0
STOP_S = 10.0


class Managed:
    def __init__(self, name, cmd, env, base_env, ns, deploy, container, config, wrap):
        self.name, self.binary, self.args = name, cmd[0], list(cmd[1:])
        self.env, self.base_env = dict(env), dict(base_env)
        self.ns, self.deploy, self.container = ns, deploy, container
        self.config = config            # (path, configmap name, key) or None; the ConfigMap in the manager's namespace
        self.wrap = wrap or (lambda c: c)
        self.template = None            # the pod template the running process was started from
        self.proc = None
        self.backoff = 10.0
        self.next_start = 0.0

    def own_env(self):
        """The environment variables the stack sets for this manager (its Deployment's env), in a stable order."""
        return [{"name": k, "value": v} for k, v in sorted(self.env.items()) if self.base_env.get(k) != v]


class Host:
    def __init__(self, arm, cwd):
        self.arm, self.cwd = arm, str(cwd)
        self.managed: dict[str, Managed] = {}
        self.events = []
        self.lock = threading.Lock()
        self.stopping = threading.Event()
        self.thread = None

    # ---- objects ----
    def _apply(self, objs):
        p = self.arm.work / "manager-host-objects.json"
        p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": objs}))
        for t in range(10):
            if self.arm.k_quiet("apply", "-f", str(p)) == 0:
                return
            time.sleep(2)
        raise RuntimeError(f"manager host: could not write {[o['metadata']['name'] for o in objs]}")

    def objects(self, m: Managed):
        objs = [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": m.ns}}]
        c = {"name": m.container, "image": f"manager-host/{m.name}", "args": m.args}
        own = m.own_env()
        if own:
            c["env"] = own
        if m.config:
            path, cm, key = m.config
            objs.append({"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": cm, "namespace": m.ns},
                         "data": {key: path.read_text()}})
            c["volumeMounts"] = [{"name": "config", "mountPath": str(path.parent)}]
        tmpl = {"metadata": {"labels": {"app": m.deploy}},
                "spec": {"containers": [c], "nodeSelector": {"type": "kwok"},
                         "tolerations": [{"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}]}}
        if m.config:
            tmpl["spec"]["volumes"] = [{"name": "config", "configMap": {"name": m.config[1]}}]
        objs.append({"apiVersion": "apps/v1", "kind": "Deployment",
                     "metadata": {"name": m.deploy, "namespace": m.ns, "labels": {LABEL: "true"},
                                  "annotations": {LABEL: "the manager's process runs beside the API server; the host "
                                                         "restarts it on a change to this pod template, as the kubelet does"}},
                     "spec": {"replicas": 1, "selector": {"matchLabels": {"app": m.deploy}}, "template": tmpl}})
        return objs

    # ---- processes ----
    def _start(self, m: Managed, why: str):
        cmd = m.wrap([m.binary, *m.args])
        env = dict(m.base_env, **m.env)
        log = open(self.arm.out / f"{m.name}.log", "a" if m.proc is not None else "w")
        m.proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=self.cwd)
        for i, (n, _) in enumerate(self.arm.procs):
            if n == m.name:
                self.arm.procs[i] = (n, m.proc)
                break
        else:
            self.arm.procs.append((m.name, m.proc))
        self.events.append({"t": round(time.time(), 1), "manager": m.name, "pid": m.proc.pid, "why": why})
        print(f"started {m.name} (pid {m.proc.pid}; {why})", flush=True)

    def _stop(self, m: Managed):
        p = m.proc
        if p is None or p.poll() is not None:
            return
        p.terminate()
        try:
            p.wait(STOP_S)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()

    def add(self, name, cmd, env, ns, deploy, container, config=None, wrap=None):
        m = Managed(name, cmd, env, self.arm.env, ns, deploy, container, config, wrap)
        self._apply(self.objects(m))
        m.template = self._read().get((ns, deploy))
        with self.lock:
            self.managed[f"{ns}/{deploy}"] = m
            self._start(m, "started with the stack")
        if self.thread is None:
            self.thread = threading.Thread(target=self._loop, daemon=True)
            self.thread.start()
        return m.proc

    # ---- the kubelet's part ----
    def _read(self):
        r = subprocess.run([self.arm.kubectl, "get", "deployments.apps", "-A", "-l", f"{LABEL}=true", "-o", "json"],
                           env=self.arm.env, capture_output=True, text=True)
        if r.returncode != 0:
            return {}
        out = {}
        for d in json.loads(r.stdout).get("items", []):
            out[(d["metadata"]["namespace"], d["metadata"]["name"])] = d["spec"]["template"]
        return out

    def _config_now(self, m: Managed):
        path, cm, key = m.config
        r = subprocess.run([self.arm.kubectl, "get", "configmap", cm, "-n", m.ns, "-o", "json"], env=self.arm.env,
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None
        return (json.loads(r.stdout).get("data") or {}).get(key)

    def _apply_template(self, m: Managed, tmpl):
        cs = tmpl.get("spec", {}).get("containers", [])
        c = next((x for x in cs if x.get("name") == m.container), cs[0] if cs else {})
        m.args = list(c.get("args") or [])
        own = {e["name"]: e.get("value", "") for e in (c.get("env") or []) if "name" in e}
        m.env = {k: v for k, v in m.base_env.items()}
        m.env.update(own)
        if m.config:
            text = self._config_now(m)
            if text is not None:
                m.config[0].write_text(text)

    def _loop(self):
        while not self.stopping.wait(POLL_S):
            now = self._read()
            if not now:
                continue
            with self.lock:
                for m in self.managed.values():
                    if self.stopping.is_set():
                        return
                    t = now.get((m.ns, m.deploy))
                    if t is not None and json.dumps(t, sort_keys=True) != json.dumps(m.template, sort_keys=True):
                        old = m.template
                        m.template = t
                        self._stop(m)
                        self._apply_template(m, t)
                        m.backoff, m.next_start = 10.0, 0.0
                        self._start(m, "pod template changed: " + _what_changed(old, t, m.container))
                        continue
                    if m.proc is not None and m.proc.poll() is not None:
                        rc = m.proc.returncode
                        if m.next_start == 0.0:
                            m.next_start = time.time() + m.backoff
                            self.events.append({"t": round(time.time(), 1), "manager": m.name, "exited": rc,
                                                "restart_in_s": m.backoff})
                        elif time.time() >= m.next_start:
                            m.backoff = min(m.backoff * 2, 300.0)
                            m.next_start = 0.0
                            self._start(m, f"exited ({rc}); started again after its back-off")

    def stop(self):
        self.stopping.set()
        if self.thread is not None:
            self.thread.join(STOP_S + 5)
        (self.arm.out / "manager_host.json").write_text(json.dumps({
            "managers": {k: {"name": m.name, "container": m.container,
                             "config": None if not m.config else {"configmap": m.config[1], "key": m.config[2]}}
                         for k, m in self.managed.items()},
            "events": self.events,
            "restarts_on_template": sum(1 for e in self.events if str(e.get("why", "")).startswith("pod template")),
            "exits": sum(1 for e in self.events if "exited" in e)}, indent=1))


def _what_changed(old, new, container):
    def c(t):
        cs = (t or {}).get("spec", {}).get("containers", [])
        return next((x for x in cs if x.get("name") == container), cs[0] if cs else {})
    a, b = c(old), c(new)
    parts = []
    if a.get("args") != b.get("args"):
        parts.append("args")
    if a.get("env") != b.get("env"):
        parts.append("env")
    if (old or {}).get("metadata", {}).get("annotations") != new.get("metadata", {}).get("annotations"):
        parts.append("annotations")
    return ", ".join(parts) or "template"
