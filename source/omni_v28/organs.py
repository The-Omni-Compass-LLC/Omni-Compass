# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The organs: the engine's proven governors, run unchanged inside the omni-v28 governor.

A knob the v28 wires table gives to one of them (its column engine_wire_today) is that governor's, never the ladder
brain's, and the governor runs it with the code and the wiring its real receipts ran on:

  k8s   omni_controller/controller.py (the receipts on Azure, results/live/V26_AKS_WORK_METER and the kind campaigns):
        the compass law (--law compass), the max dial, the closure law (tuning/GLOBAL_LEAGUE_PREREGISTRATION.json), nodepool
        mode with the machine lever (standard/node_lever.py, scripts/kind_nodepool.sh's rule) on top of the cluster's own
        machine autoscaler, the services it senses, the plant's response line, and the processor conveyed where the API
        serves pods/resize (scripts/kind_bench.sh's own rule). One decision a minute: the pace receipts read every beat from
        15 to 120 s above the 10 s factory beat (results/pace/V25_PACE_*_VS_FACTORY, V26_A8_*_60_VS_FACTORY), and the
        Kubernetes campaign at 60 s (omni-v21) above the same at 10 s (omni-v25, docs/K8S_REGRESSION_2026-11-11.md)
  chip  omni_controller/gpu_compass.py (the receipts on rented cards, results/gpu/V21_*, V23_*): one governor a card, cap
        mode, the rig's own two-second decision (scripts/gpu_paired.sh); started only where nvidia-smi answers

One master switch, one hand-back: every organ registers with omnicompass.master itself, hands every setting back on
SIGTERM, and is proved back by its own --restore-only; the governor stops its organs whenever it hands back, and starts
them again when it governs again. In watch the Kubernetes organ runs in observe (it decides, never writes); the chip
organ in watch.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORGAN_OF = {"replicas": "k8s", "chip": "chip"}
# the twenty-fourth stamp: an autoscaler self-wiring proved and the operator signed to the organ (tools/wire_v28.py
# organ_rows) takes the organ with every muscle but the copies left native, and the signed floor and ceiling of copies it
# takes over leave the ladder brain (tools/selfwire_v28.py ORGAN_HPA_TYPE, ORGAN_FIELDS: the same)
ORGAN_GROUP = "sensed organ"
ORGAN_HPA_TYPE = "sensed horizontalpodautoscalers.autoscaling"
ORGAN_FIELDS = ("spec.minReplicas", "spec.maxReplicas")
NATIVE_BUT_COPIES = "machines,cpu,clock,gpu,rollout,batch,rightsize,coldstart,contain,cooling"   # controller.MUSCLES less replicas
K8S_BEAT_S = 60.0       # a decision a minute (the pace receipts above)
CHIP_BEAT_S = 2.0       # scripts/gpu_paired.sh: INTERVAL=2
SLO_MS = 500.0          # the plant's line (standard/plant.py SLO_MS), the rigs' SLO_MS
STOP_WAIT_S = 900.0     # an organ handing back a thousand autoscalers takes minutes (run 51947525400 C: 991 writes, 200 s)


def organ_of(wire):
    """The organ the wires table gives a knob to, or None: the ladder brain's."""
    m = re.match(r"yes \(omni-v27 (\w+) wire\)", wire.get("engine_wire_today", "") or "")
    return ORGAN_OF.get(m.group(1)) if m else None


def split(wires):
    """(the ladder brain's wires, {organ: its wires}). Where an autoscaler was signed to the Kubernetes organ, the signed
    floor and ceiling of copies it takes over are the organ's on that autoscaler: one field, one writer, object by object
    (tools/wire_v28.py organ_holds; the twenty-fifth stamp). The same wire stays the brain's on every other autoscaler."""
    brain, organs = [], {}
    for w in wires:
        o = organ_of(w)
        if o:
            organs.setdefault(o, []).append(w)
        else:
            brain.append(w)
    return brain, organs


def covered(w):
    """A sensed wire the signed organ takes over: an autoscaler's floor or ceiling of copies."""
    return w.get("group") == "sensed setting" and w.get("object") == ORGAN_HPA_TYPE and w.get("field") in ORGAN_FIELDS


class Organ:
    name = ""

    def __init__(self, state, wires, env=None):
        self.dir = Path(state) / f"organ_{self.name}"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.wires = wires
        self.env = dict(os.environ if env is None else env)
        self.procs = []
        self.base = None

    def _note(self, rec):
        with open(self.dir / "organ.jsonl", "a") as f:
            f.write(json.dumps({"time": time.time(), **rec}) + "\n")

    def commands(self, writing):          # [(argv, restore_argv or None)], one per governor; [] when nothing is here
        raise NotImplementedError

    def running(self):
        return any(p.poll() is None for p in self.procs)

    def start(self, writing):
        if self.running():
            return
        cmds = self.commands(writing)
        self.procs, self.restores = [], [r for _, r in cmds]
        log = open(self.dir / "organ.log", "a")
        for argv, _ in cmds:
            self.procs.append(subprocess.Popen(argv, cwd=ROOT, env=self.env, stdout=log, stderr=subprocess.STDOUT,
                                               start_new_session=True))
        self._note({"start": "write" if writing else "watch", "governors": len(cmds),
                    "pids": [p.pid for p in self.procs], "argv": [c for c, _ in cmds]})

    def stop(self, why):
        """Every governor of the organ stopped (SIGTERM: it hands every setting back), then its own --restore-only run
        once more to prove the settings are back. Returns the record, or None if the organ was not running."""
        if not self.procs:
            return None
        rcs = []
        for p in self.procs:
            if p.poll() is None:
                p.send_signal(signal.SIGTERM)
        for p in self.procs:
            try:
                p.wait(timeout=STOP_WAIT_S)   # a governor handing back every one of a thousand autoscalers takes minutes
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            rcs.append(p.returncode)
        proof = []
        for r in self.restores:
            if r is None:
                continue
            done = subprocess.run(r, cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=600)
            proof.append(done.returncode)
        rec = {"stop": why, "exit": rcs, "restore_only_exit": proof}
        self._note(rec)
        self.procs = []
        return rec


class KubeOrgan(Organ):
    name = "k8s"

    def __init__(self, state, wires, kubectl, feed, beat_s=K8S_BEAT_S, slo_ms=SLO_MS, worker_sel="", env=None):
        super().__init__(state, wires, env)
        self.kubectl, self.feed, self.beat_s, self.slo_ms, self.worker_sel = kubectl, Path(feed), beat_s, slo_ms, worker_sel
        # the autoscalers the operator signed to this organ (the twenty-fourth stamp); none: the wires table's services
        self.granted = sorted({w["organ_hpa"] for w in wires if w.get("organ_hpa")})

    def _get(self, *args):
        out = subprocess.run([self.kubectl, *args], capture_output=True, text=True, env=self.env, timeout=300)
        if out.returncode != 0:
            raise RuntimeError(f"kubectl {' '.join(args)}: {out.stderr.strip()[:300]}")
        return out.stdout

    def sensed(self):
        """The services whose autoscaler the wires table gives this organ, as they stand in the cluster (ns/deployment):
        a body "boutique-NNN/adservice" is the HPA adservice in every copy's namespace boutique-001, boutique-002, ...
        Signed autoscalers (the twenty-fourth stamp): exactly those named, each as the Deployment it scales."""
        if self.granted:
            out = set()
            for h in json.loads(self._get("get", "hpa", "-A", "-o", "json")).get("items", []):
                ns, name = h["metadata"]["namespace"], h["metadata"]["name"]
                ref = ((h.get("spec") or {}).get("scaleTargetRef") or {})
                if f"{ns}/{name}" in self.granted and ref.get("kind", "Deployment") == "Deployment" and ref.get("name"):
                    out.add(f"{ns}/{ref['name']}")
            return sorted(out)
        pats = []
        for w in self.wires:
            body = w.get("body", "")
            if "-NNN/" in body:
                app, svc = body.split("-NNN/", 1)
                pats.append((re.compile("^" + re.escape(app) + r"-\d+$"), svc))
            elif "/" in body:
                ns, svc = body.split("/", 1)
                pats.append((re.compile("^" + re.escape(ns) + "$"), svc))
        out = set()
        for h in json.loads(self._get("get", "hpa", "-A", "-o", "json")).get("items", []):
            ns, name = h["metadata"]["namespace"], h["metadata"]["name"]
            ref = ((h.get("spec") or {}).get("scaleTargetRef") or {})
            if ref.get("kind", "Deployment") == "Deployment" and any(p.match(ns) and svc == name for p, svc in pats):
                out.add(f"{ns}/{ref.get('name', name)}")
        return sorted(out)

    def selector(self):
        if self.worker_sel:
            return self.worker_sel
        kwok = self._get("get", "nodes", "-l", "type=kwok", "-o", "name").split()
        return "type=kwok" if kwok else "!node-role.kubernetes.io/control-plane"

    def resize_served(self):
        """The conveyance's lever (a pod's CPU limit resized in place) only where the API serves pods/resize and every
        worker's kubelet can take it (the API server refuses a resize on a node whose kubelet version it cannot read as
        v1.27 or later: "Pod running on node without support for resize"). Unread: off, as the rig's own preflight."""
        try:
            if not any(r.get("name") == "pods/resize" for r in json.loads(self._get("get", "--raw", "/api/v1"))["resources"]):
                return False
            sel = self.env.get("WORKER_SEL") or self.selector()
            for n in json.loads(self._get("get", "nodes", "-l", sel, "-o", "json")).get("items", []):
                v = ((n.get("status") or {}).get("nodeInfo") or {}).get("kubeletVersion", "")
                m = re.match(r"^v1\.(\d+)\.", v)
                if not m or int(m.group(1)) < 27:
                    self._note({"conveyance": f"off: node {n['metadata']['name']} reports kubelet {v or 'none'}"})
                    return False
            return True
        except Exception:  # noqa: BLE001
            return False

    def commands(self, writing):
        if self.granted:
            return self._granted_commands(writing)
        if self.base is None:
            sensed = self.sensed()
            if not sensed:
                self._note({"idle": "no autoscaler the wires table gives this organ is in the cluster"})
                return []
            self.env.update(KUBECTL=self.kubectl, WORKER_SEL=self.selector())
            py = sys.executable
            lever = f"{shlex.quote(py)} {shlex.quote(str(ROOT / 'standard' / 'node_lever.py'))}"
            self.base = [py, "-m", "omni_controller.controller", "--kubectl", self.kubectl, "--active-nodes-only",
                         "--interval", f"{self.beat_s:g}", "--floor-interval", "5", "--reflex-window-s", "15",
                         "--min-nodes", "2", "--max-node-step", "1",
                         "--node-scale-cmd", lever + " {n}", "--node-restore-cmd", lever + " 1000000",
                         "--sensed", ",".join(sensed), "--latency-file", str(self.feed / "latency.csv"),
                         "--app-latency-file", str(self.feed / "apps.csv"),
                         # the save dial (eleventh stamp): machines given back after their own trial where the
                         # response time allows, woken on a breach; the copies never fewer than the operator's target
                         # gives. The max dial (until the tenth stamp) never gave a machine back below the cluster's own
                         "--slo-ms", f"{self.slo_ms:g}", "--law", "compass", "--dial", "save",
                         "--closure", str(ROOT / "tuning" / "GLOBAL_LEAGUE_PREREGISTRATION.json"),
                         "--audit", str(self.dir / "audit.jsonl"), "--kill-file", str(self.dir / "kill")]
            if self.resize_served():
                self.base += ["--cap-deployments", ",".join(sensed)]
            (self.dir / "sensed.txt").write_text("\n".join(sensed) + "\n")
        mode = "nodepool" if writing else "observe"
        return [(self.base + ["--mode", mode], self.base + ["--mode", "nodepool", "--restore-only"])]

    def _granted_commands(self, writing):
        """The organ on the autoscalers the operator signed, and on nothing else: the engine's own governor law (the
        Governor of omnicompass/adapter.py over the six-state core: its demand from the states I_U and E sets each
        autoscaler's processor target, its pod reflex the floor of copies), every other muscle left native (no machine
        lever, no pod resized, no clock, power, rollout or batch written), in target mode; observe while watching. An
        autoscaler that scales anything but a Deployment is not taken."""
        if self.base is None:
            sensed = self.sensed()
            if not sensed:
                self._note({"idle": "none of the signed autoscalers is in the cluster as signed"})
                return []
            self.env.update(KUBECTL=self.kubectl)
            self.base = [sys.executable, "-m", "omni_controller.controller", "--kubectl", self.kubectl, "--active-nodes-only",
                         "--interval", f"{self.beat_s:g}", "--floor-interval", "5", "--reflex-window-s", "15",
                         "--sensed", ",".join(sensed), "--latency-file", str(self.feed / "latency.csv"),
                         "--app-latency-file", str(self.feed / "apps.csv"), "--slo-ms", f"{self.slo_ms:g}",
                         "--law", "governor", "--native", NATIVE_BUT_COPIES,
                         "--audit", str(self.dir / "audit.jsonl"), "--kill-file", str(self.dir / "kill")]
            (self.dir / "sensed.txt").write_text("\n".join(sensed) + "\n")
            self._note({"granted": self.granted, "taken": sensed, "native": NATIVE_BUT_COPIES})
        mode = "target" if writing else "observe"
        return [(self.base + ["--mode", mode], self.base + ["--mode", "target", "--restore-only"])]


class ChipOrgan(Organ):
    name = "chip"

    def __init__(self, state, wires, feed, smi="nvidia-smi", beat_s=CHIP_BEAT_S, slo_ms=SLO_MS, env=None):
        super().__init__(state, wires, env)
        self.feed, self.smi, self.beat_s, self.slo_ms = Path(feed), smi, beat_s, slo_ms

    def cards(self):
        if not shutil.which(self.smi):
            return []
        out = subprocess.run([self.smi, "--query-gpu=index", "--format=csv,noheader"], capture_output=True, text=True,
                             timeout=60)
        return [c.strip() for c in out.stdout.split() if c.strip().isdigit()] if out.returncode == 0 else []

    def commands(self, writing):
        cards = self.cards()
        if not cards:
            self._note({"idle": "no card answers nvidia-smi here"})
            return []
        py, cmds = sys.executable, []
        for g in cards:
            base = [py, "-m", "omni_controller.gpu_compass", "--gpus", g, "--smi", self.smi, "--interval", f"{self.beat_s:g}",
                    "--latency-file", str(self.feed / "latency.csv"), "--slo-ms", f"{self.slo_ms:g}", "--dial", "max",
                    "--audit", str(self.dir / f"audit-{g}.jsonl"), "--kill-file", str(self.dir / "kill")]
            # gpu_compass hands back on exit, the kill file or SIGTERM and reads the card back itself (exit 3: not back),
            # so its exit is the proof; its master record carries the watchdog's way back
            cmds.append((base + ["--mode", "cap" if writing else "watch"], None))
        return cmds


def build(state, organ_wires, kubectl, feed, env=None):
    out = []
    if organ_wires.get("k8s"):
        out.append(KubeOrgan(state, organ_wires["k8s"], kubectl, feed, env=env))
    if organ_wires.get("chip"):
        out.append(ChipOrgan(state, organ_wires["chip"], feed, env=env))
    return out


def run(argv=None):
    """The organs' supervisor, the C++ governor's way to them (cpp/v28/omni_wire.cpp --mode govern runs it as its child):
    the organs of the managers named start in one mode, and on SIGTERM or SIGINT every one is stopped and proved back.
    Exit 0: every organ back (or none here); 3: an organ's own way back did not read back."""
    import argparse
    ap = argparse.ArgumentParser(description="the organs' supervisor (omni_v28/organs.py)")
    ap.add_argument("cmd", choices=["run", "plan"])
    ap.add_argument("--state", required=True)
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--feed", required=True)
    ap.add_argument("--managers", required=True, help="the managers the governor wires, comma separated")
    ap.add_argument("--mode", choices=["write", "watch"], default="watch")
    ap.add_argument("--sensed", default="", help="the self-wiring directory whose signed organ grant the organs take")
    ap.add_argument("--arm-key", default="", help="the operator's arming key (the grant is verified with it again here)")
    ap.add_argument("--cluster", default="omni")
    a = ap.parse_args(argv)
    sys.path.insert(0, str(ROOT / "tools"))
    import wire_v28 as W  # noqa: E402
    if a.sensed:                            # the signed organ grant, verified here again (the C++ governor's child)
        W.SENSED = Path(a.sensed)
        W.set_sensed_signed(a.arm_key or None, a.cluster)
    _, organ_wires = split(W.wires_for(set(m for m in a.managers.split(",") if m)))
    if a.cmd == "plan":                     # what the governor hands to the organs, read only
        print(json.dumps({k: sorted(w["muscle_id"] for w in v) for k, v in organ_wires.items()}))
        return 0
    organs = build(a.state, organ_wires, a.kubectl, a.feed)
    stop = {"why": None}
    signal.signal(signal.SIGTERM, lambda s, _f: stop.update(why=f"signal {s}"))
    signal.signal(signal.SIGINT, lambda s, _f: stop.update(why=f"signal {s}"))
    for o in organs:
        o.start(a.mode == "write")
        print(f"organ {o.name}: {a.mode}, {len(o.procs)} governor(s)", flush=True)
    while stop["why"] is None:
        time.sleep(0.5)
    bad = 0
    for o in organs:
        rec = o.stop(stop["why"])
        if rec:
            print(f"organ {o.name} stopped ({stop['why']}): exit {rec['exit']}, restore proof {rec['restore_only_exit']}",
                  flush=True)
            bad += sum(1 for x in rec["exit"] if x not in (0, None)) + sum(1 for x in rec["restore_only_exit"] if x != 0)
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(run())
