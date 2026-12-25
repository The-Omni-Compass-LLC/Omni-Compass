# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Kubernetes project's scheduler-plugins beside the standard organism's control plane (run_arm.py --schedplug): a
second scheduler, built from its release source by standard/build_managers.sh (kubernetes-sigs/scheduler-plugins v0.36.8),
running the Capacity Scheduling plugin as the release documents it (manifests/capacityscheduling/scheduler-config.yaml),
under its own name. The batch layer's pods are scheduled by it (the plant sets their schedulerName); every other pod stays
with the cluster's own scheduler.

Capacity Scheduling holds each batch namespace to an ElasticQuota: min is guaranteed, max is the ceiling a namespace may
borrow up to while others leave their min unused. One per copy (batch-NNN): min 16 cores and 64 GiB, the copy's Kueue
quota; max 32 cores and 128 GiB, twice it. The same in both arms. ElasticQuota objects are Kubernetes objects, so the v28
wires read and move them like any other (v28/wires_more_v28.csv). Called by standard/run_arm.py: start(arm, src)."""
from __future__ import annotations

import json
from pathlib import Path

TAG = "v0.36.8"
NAME = "scheduler-plugins-scheduler"
MIN_CPU, MIN_MEM, MAX_CPU, MAX_MEM = "16", "64Gi", "32", "128Gi"


def config(kubeconfig):
    return {"apiVersion": "kubescheduler.config.k8s.io/v1", "kind": "KubeSchedulerConfiguration",
            "leaderElection": {"leaderElect": True, "resourceNamespace": "kube-system", "resourceName": NAME,
                               "resourceLock": "leases", "leaseDuration": "15s", "renewDeadline": "10s", "retryPeriod": "2s"},
            "clientConnection": {"kubeconfig": str(kubeconfig)},
            "profiles": [{"schedulerName": NAME, "plugins": {
                "multiPoint": {"enabled": [{"name": "CapacityScheduling"}]},
                "postFilter": {"enabled": [{"name": "CapacityScheduling"}], "disabled": [{"name": "*"}]}}}]}


def quotas(copies):
    return [{"apiVersion": "scheduling.x-k8s.io/v1alpha1", "kind": "ElasticQuota",
             "metadata": {"name": "batch", "namespace": f"batch-{c:03d}"},
             "spec": {"min": {"cpu": MIN_CPU, "memory": MIN_MEM}, "max": {"cpu": MAX_CPU, "memory": MAX_MEM}}}
            for c in range(1, copies + 1)]


def start(arm, src):
    """src: the scheduler-plugins source tree of the release (its manifests)."""
    crd = Path(src) / "manifests" / "capacityscheduling" / "crd.yaml"
    arm.k("apply", "--server-side", "-f", str(crd))
    arm.k("wait", "--for=condition=Established", "crd/elasticquotas.scheduling.x-k8s.io", "--timeout=120s")
    q = arm.work / "elasticquotas.json"
    q.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": quotas(arm.a.copies)}))
    arm.k("apply", "-f", str(q))
    cfg = arm.work / "scheduler-plugins.json"
    cfg.write_text(json.dumps(config(arm.kubeconfig)))
    arm.spawn("scheduler-plugins", [str(arm.bin / "kube-scheduler-plugins"), f"--config={cfg}",
                                    f"--secure-port={10360 + arm.port_off}", "--v=1"])
    arm.ran["scheduler-plugins"] = (f"kubernetes-sigs/scheduler-plugins {TAG} (Capacity Scheduling; ElasticQuota per batch "
                                    f"namespace: min {MIN_CPU} cores {MIN_MEM}, max {MAX_CPU} cores {MAX_MEM})")
    return NAME
