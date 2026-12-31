# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Karpenter beside the standard organism's control plane, in place of the cluster autoscaler (run_arm.py --node-manager
karpenter): the Kubernetes project's own KWOK provider for Karpenter (kubernetes-sigs/karpenter, kwok/), built from its
release source by standard/build_managers.sh, its CRDs from the same release, one KWOKNodeClass and one NodePool.

One machine type, the same as the cluster autoscaler's arm (8 cores, 32 GiB, 110 pods), through Karpenter's documented
instance-types file, so the two node managers are compared on the same machine; on demand, one zone. Every other setting is
Karpenter's own default (consolidation WhenEmptyOrUnderutilized after 0 s, a disruption budget of 10% of nodes), and the
pool's limit is the stack's machine ceiling. Karpenter keeps no floor of machines of its own; it runs with leader election
off, like the stack's other managers. Called by standard/run_arm.py: start(arm, max_nodes)."""
from __future__ import annotations

import json

KARPENTER_TAG = "v1.16.0"
TYPE = "std8-amd64-linux"


def instance_types(cpu, mem_gi):
    """The machine menu (standard/prices.py): every size on-demand and spot, priced; cpu and mem_gi are kept for the
    node limit's arithmetic (the 8-core type is the one every earlier run used)."""
    import prices  # standard/prices.py
    out = []
    for name, m in prices.MENU.items():
        out.append({"name": name, "architecture": "amd64", "operatingSystems": ["linux"],
                    "resources": {"cpu": str(m["cores"]), "memory": f"{m['mem_gi']}Gi", "pods": "110", "ephemeral-storage": "100Gi"},
                    "offerings": [{"Price": m[cap], "Available": True, "Compatible": True, "Requirements": [
                        {"key": "karpenter.sh/capacity-type", "operator": "In", "values": [cap]},
                        {"key": "topology.kubernetes.io/zone", "operator": "In", "values": ["test-zone-a"]}]}
                        for cap in ("on-demand", "spot")]})
    return out


def _menu_names():
    import prices  # standard/prices.py
    return list(prices.MENU)


# a machine that starts for a while before it is Ready (run_arm.py --boot-s): Karpenter puts this mark on the node in the same
# write that takes its unregistered mark off, as a kubelet registers with it; the plant lifts it once the node reads Ready
# (standard/plant.py STARTING, preregistration 6x), and Karpenter's own planning reads it as a startup mark that will go
BOOT_TAINT = {"key": "omni.io/starting", "effect": "NoSchedule"}


def objects(max_nodes, cpu, boot=False):
    spec = {"nodeClassRef": {"group": "karpenter.kwok.sh", "kind": "KWOKNodeClass", "name": "default"},
            "requirements": [{"key": "node.kubernetes.io/instance-type", "operator": "In", "values": _menu_names()},
                             {"key": "karpenter.sh/capacity-type", "operator": "In", "values": ["on-demand"]}],
            "expireAfter": "720h"}
    if boot:
        spec["startupTaints"] = [dict(BOOT_TAINT)]
    return [
        {"apiVersion": "karpenter.kwok.sh/v1alpha1", "kind": "KWOKNodeClass", "metadata": {"name": "default"}, "spec": {}},
        {"apiVersion": "karpenter.sh/v1", "kind": "NodePool", "metadata": {"name": "std8"}, "spec": {
            "template": {"metadata": {"labels": {"type": "kwok"}}, "spec": spec},
            "disruption": {"consolidationPolicy": "WhenEmptyOrUnderutilized", "consolidateAfter": "0s",
                           "budgets": [{"nodes": "10%"}]},
            "limits": {"cpu": str(max_nodes * int(cpu))}}},
    ]


def start(arm, max_nodes, src, cpu="8", mem_gi=32):
    """src: the Karpenter source tree of the release (its kwok/charts/crds)."""
    from pathlib import Path
    w = arm.work
    for crd in sorted((Path(src) / "kwok" / "charts" / "crds").glob("*.yaml")):
        arm.k("apply", "--server-side", "-f", str(crd))
    for name in ("nodepools.karpenter.sh", "nodeclaims.karpenter.sh", "kwoknodeclasses.karpenter.kwok.sh"):
        arm.k("wait", "--for=condition=Established", f"crd/{name}", "--timeout=120s")
    it = w / "karpenter-instance-types.json"
    it.write_text(json.dumps(instance_types(cpu, mem_gi)))
    p = w / "karpenter-objects.json"
    boot = float(getattr(arm.a, "boot_s", 0) or 0) > 0
    p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": objects(max_nodes, cpu, boot)}))
    arm.k("apply", "-f", str(p))
    off = arm.port_off
    env = dict(arm.env, SYSTEM_NAMESPACE="kube-system", DISABLE_LEADER_ELECTION="false",
               LEADER_ELECTION_NAMESPACE="kube-system",   # outside the cluster it is told where its lease lives
               METRICS_PORT=str(18380 + off), HEALTH_PROBE_PORT=str(18381 + off), INSTANCE_TYPES_FILE_PATH=str(it),
               KUBERNETES_MIN_VERSION="1.19.0-0", LOG_LEVEL="info")
    arm.spawn("karpenter", [str(arm.bin / "karpenter-kwok")], env=env, deploy=("kube-system", "karpenter", "controller"))
    arm.ran["karpenter"] = f"kubernetes-sigs/karpenter {KARPENTER_TAG} (kwok provider; one type {TYPE}: {cpu} cores, {mem_gi} GiB)"
