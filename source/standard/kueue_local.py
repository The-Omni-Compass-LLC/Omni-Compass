# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Kueue beside the standard organism's control plane: its manager from its release source, its CRDs from its release
manifest, its own configuration (the release's, with leader election off and the batch/job integration only), one
ClusterQueue for the batch layer and a LocalQueue in every copy's batch namespace. The batch jobs arrive suspended with
the queue's label (standard/plant.py), which is what Kueue's webhook would have done; Kueue admits them by its quota.
Called by standard/run_arm.py: start(arm)."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

KUEUE_TAG = "v0.21.2"
CPU_PER_COPY, MEM_PER_COPY = 16, 64    # the batch layer's quota per copy (cores, GiB), the same in both arms
RAY_CPU_PER_COPY, RAY_MEM_PER_COPY = 17, 68   # a Ray cluster at its largest: a head of 1 core, 4 GiB and 8 workers of 2 cores, 8 GiB


def start(arm):
    from keda_local import certs  # noqa: PLC0415
    from run_arm import fetch  # noqa: PLC0415
    w = arm.work
    man = fetch(f"https://github.com/kubernetes-sigs/kueue/releases/download/{KUEUE_TAG}/manifests.yaml", w / "kueue-manifests.yaml")
    crds = [d for d in yaml.safe_load_all(man.read_text()) if d and d.get("kind") == "CustomResourceDefinition"]
    p = w / "kueue-crds.yaml"; p.write_text("---\n".join(yaml.safe_dump(d) for d in crds))
    arm.k("apply", "--server-side", "-f", str(p))
    for d in crds:
        arm.k("wait", "--for=condition=Established", f"crd/{d['metadata']['name']}", "--timeout=120s")
    cd = w / "keda-certs"; certs(cd)
    # with its own certificate management off, Kueue reads its certificates from the paths its documentation fixes for
    # the mounted secret: /etc/kueue/metrics/certs (metrics) and /visibility (the visibility server), tls.crt and tls.key
    import shutil
    import subprocess
    for mc in (Path("/etc/kueue/metrics/certs"), Path("/visibility")):
        try:
            mc.mkdir(parents=True, exist_ok=True)
            for f in ("tls.crt", "tls.key"):
                shutil.copy(cd / f, mc / f)
        except PermissionError:
            subprocess.run(["sudo", "mkdir", "-p", str(mc)], check=True)
            for f in ("tls.crt", "tls.key"):
                subprocess.run(["sudo", "cp", str(cd / f), str(mc / f)], check=True)
            subprocess.run(["sudo", "chmod", "a+r", str(mc / "tls.key")], check=True)
    off = arm.port_off
    cfg = {"apiVersion": "config.kueue.x-k8s.io/v1beta2", "kind": "Configuration",
           "health": {"healthProbeBindAddress": f"127.0.0.1:{18181 + off}"}, "metrics": {"bindAddress": "0"},   # its metrics page off (it would want a certificate)
           "webhook": {"port": 19443 + off, "host": "127.0.0.1", "certDir": str(cd)},
           "leaderElection": {"leaderElect": True, "resourceNamespace": "kueue-system"}, "internalCertManagement": {"enable": False},
           "clientConnection": {"qps": 300, "burst": 500},
           # its release's shipped controller concurrency (config/components/manager/controller_manager_config.yaml, as in
           # the release's manifests.yaml): native as Kueue ships it, never at controller-runtime's 1 a kind
           "controller": {"groupKindConcurrency": {"Job.batch": 5, "Pod": 5, "Workload.kueue.x-k8s.io": 10,
                                                   "LocalQueue.kueue.x-k8s.io": 5, "Cohort.kueue.x-k8s.io": 1,
                                                   "ClusterQueue.kueue.x-k8s.io": 5, "ResourceFlavor.kueue.x-k8s.io": 1}},
           "integrations": {"frameworks": ["batch/job"] + (["ray.io/raycluster"] if getattr(arm.a, "kueue_ray", False) else [])}}
    cp = w / "kueue-config.yaml"; cp.write_text(yaml.safe_dump(cfg))
    n = arm.a.copies
    objs = [{"apiVersion": "kueue.x-k8s.io/v1beta2", "kind": "ResourceFlavor", "metadata": {"name": "default"}},
            {"apiVersion": "kueue.x-k8s.io/v1beta2", "kind": "ClusterQueue", "metadata": {"name": "batch"},
             "spec": {"namespaceSelector": {}, "resourceGroups": [{"coveredResources": ["cpu", "memory"], "flavors": [
                 {"name": "default", "resources": [{"name": "cpu", "nominalQuota": str(CPU_PER_COPY * n)},
                                                   {"name": "memory", "nominalQuota": f"{MEM_PER_COPY * n}Gi"}]}]}]}}]
    objs += [{"apiVersion": "kueue.x-k8s.io/v1beta2", "kind": "LocalQueue", "metadata": {"name": "batch", "namespace": f"batch-{c:03d}"},
              "spec": {"clusterQueue": "batch"}} for c in range(1, n + 1)]
    if getattr(arm.a, "kueue_ray", False):   # the 9-best stack: Kueue keeps the Ray clusters' line too (Volcano out)
        objs += [{"apiVersion": "kueue.x-k8s.io/v1beta2", "kind": "ClusterQueue", "metadata": {"name": "ray"},
                  "spec": {"namespaceSelector": {}, "resourceGroups": [{"coveredResources": ["cpu", "memory"], "flavors": [
                      {"name": "default", "resources": [{"name": "cpu", "nominalQuota": str(RAY_CPU_PER_COPY * n)},
                                                        {"name": "memory", "nominalQuota": f"{RAY_MEM_PER_COPY * n}Gi"}]}]}]}}]
        objs += [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": f"ray-{c:03d}"}} for c in range(1, n + 1)]
        objs += [{"apiVersion": "kueue.x-k8s.io/v1beta2", "kind": "LocalQueue", "metadata": {"name": "ray", "namespace": f"ray-{c:03d}"},
                  "spec": {"clusterQueue": "ray"}} for c in range(1, n + 1)]
    qp = w / "kueue-queues.json"; qp.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": objs}))
    arm.k_quiet("create", "namespace", "kueue-system")    # where its leader-election lease lives, as in a production install
    arm.spawn("kueue", [str(arm.bin / "kueue"), f"--config={cp}", f"--kubeconfig={arm.kubeconfig}", "--zap-log-level=info"],
              deploy=("kueue-system", "kueue-controller-manager", "manager"),
              config=(cp, "kueue-manager-config", "controller_manager_config.yaml"))
    for t in range(20):
        r = arm.k_quiet("apply", "-f", str(qp))
        if r == 0:
            break
        import time
        time.sleep(3)
    arm.ran["kueue"] = (f"kubernetes-sigs/kueue {KUEUE_TAG} (batch/job; one ClusterQueue, {CPU_PER_COPY} cores and {MEM_PER_COPY} GiB a copy"
                        + (f"; the Ray clusters on a ClusterQueue of their own, {RAY_CPU_PER_COPY} cores and {RAY_MEM_PER_COPY} GiB a copy)"
                           if getattr(arm.a, "kueue_ray", False) else ")"))
