#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 organism: one body, first set at 1,358 muscles, growing with every manager added (docs/ORGANISM_V28.md).

  python3 tools/organism_v28.py            build v28/catalog_v28.csv, v28/wires_v28.csv, v28/candidates_v28.csv
                                           and results/organism_v28/ORGANISM_V28.json, and check them
  python3 tools/organism_v28.py --check    rebuild in memory and fail if any written file differs or any rule is broken

The organism, by the founder's orders of 22 to 24 December 2026 ("one big organism ... 1,358 ... stack it all and wire it
all"):

  1,107  the tower: every muscle of realms/catalog_v5.csv once, carried byte for byte (modelled bodies, class S)
    103  every service the standard stack scales with a native scaler: 99 under the Kubernetes pod scaler, 4 under KEDA
         (standard/render.py, one copy; the real applications from their makers' own files)
    148  settings of the public managers in the maxed stack (docs/OMNI_V28_PLAN.md section 6), by the rule below
  -----
  1,358

A muscle is one knob on one body that a native controller already moves, which Omni-Compass may move on top of it within a
safe range and always hand back. The tower holds each kind of knob once, on a modelled body. The 251 added muscles sit on
the real software of the stack: the 103 services are 103 real bodies, and a manager's setting is a knob on that manager's
real body. Where a tower muscle is the same kind of knob, the row names it (kin_in_tower), so nothing is counted twice
without being shown.

The rule for the managers' settings, written before the count:
  in        a documented field or flag of a public manager in the maxed stack that, in normal running, moves capacity,
            pace, placement or admission
  out       (a) acts only when something breaks (failure handling)
            (b) has no body in one arm: needs a second cluster, a second node pool, a cohort or a second queue, and the
                stack has one of each
            (c) a manager's own on/off switch for one of its features (Omni-Compass never switches a manager's feature off;
                it moves settings inside it)
            (d) a second copy of a limit or setting another kept muscle already holds
            (e) acts only once at start-up
  order     the managers in the plan's section 6 order, each manager's settings in its maker's documented order
  size      every kept setting is in the organism (the founder's order of 25 December 2026: everything added goes into
            the organism); the count follows from the rule: 1,107 + 103 + the kept settings. The first 1,358 were set on
            22 to 24 December; the settings of managers added since take the next numbers, so no muscle's number moves

Every added muscle also carries a template, preset and knob so the realm harness (realms/harness.py) runs all 1,358 as
modelled bodies (class S); its real wire (object, field, range, direction, how it is found, how it is handed back) is in
v28/wires_v28.csv. engine_wire_today says whether the omni-v27 engine already drives it (the pod scaler's target, the
card's power and clock) or whether its wire is v28 work. Nothing here is a result.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOWER = ROOT / "realms" / "catalog_v5.csv"
OUT_CATALOG = ROOT / "v28" / "catalog_v28.csv"
OUT_WIRES = ROOT / "v28" / "wires_v28.csv"
OUT_WIRES_MORE = ROOT / "v28" / "wires_more_v28.csv"   # retired: every kept setting is now in the organism
OUT_CANDIDATES = ROOT / "v28" / "candidates_v28.csv"
OUT_MANAGERS = ROOT / "v28" / "managers_v28.csv"
OUT_MANIFEST = ROOT / "results" / "organism_v28" / "ORGANISM_V28.json"
FIRST_SIZE = 1358                                      # the organism as first set (22 to 24 December 2026)
# the founder's cap of 25 December 2026 ("no more than 1385") lifted late on 25 December: "I don't have no cap. If ... it can
# still go higher because there's more to show and it can be used and can be benchmarked, well then of course you're gonna
# do it." Every setting the rule keeps is in the organism; nothing a real stack runs leaves it. The value rule
# (docs/ORGANISM_V28.md, section 2) still decides what a removal would take first, if one is ever ordered.
CAP = None
# every set the organism stood at, pinned: (size, SHA-256 over "muscle_id,muscle" of its first rows); a later set keeps every one
PINNED = ((1358, "d396b0c3dce09fbf335bac4361341a90bedbbd059085649f72162000faaa7e83"),     # 24 December
          (1366, "2802599f5d15bc3df71a933548856f353b6c8e8900bfa666dcde89c2a570cf7b"),     # 25 December, before the 19
          (1385, "92263e1c651c1060b63ae98d3cb90da55ab855a8ab0cc575f13c26d38fdff67e"))     # 25 December, before the 36 services
TOWER_SIZE = 1107
SERVICES_SIZE = 103
REALM = "compute_ai_cloud"
FIRST_FAMILY = 72                                      # the tower's families run to 71

# ---------------------------------------------------------------------------------------------------------------
# The 103 scaled services of one standard copy (standard/render.py; 99 HPAs + 4 KEDA ScaledObjects). Listed here, and
# checked against a render when one is given (--render-manifest), so the organism never drifts from the stack.
APPS = [
    ("boutique", "Online Boutique (Google, microservices-demo v0.10.7)",
     "adservice cartservice checkoutservice currencyservice emailservice frontend paymentservice productcatalogservice "
     "recommendationservice shippingservice"),
    ("teastore", "TeaStore (SPEC Research Group, v1.4.2)",
     "teastore-auth teastore-image teastore-persistence teastore-recommender teastore-webui"),
    ("sockshop", "Sock Shop (Weaveworks)",
     "carts catalogue front-end orders payment queue-master shipping user"),
    ("hotel", "DeathStarBench hotel reservation",
     "frontend geo profile rate recommendation reservation search user"),
    ("social", "DeathStarBench social network",
     "compose-post-service home-timeline-service media-frontend media-service nginx-thrift post-storage-service "
     "social-graph-service text-service unique-id-service url-shorten-service user-mention-service user-service "
     "user-timeline-service"),
    ("media", "DeathStarBench media microservices",
     "cast-info-service compose-review-service movie-id-service movie-info-service movie-review-service "
     "nginx-web-server page-service plot-service rating-service review-storage-service text-service unique-id-service "
     "user-review-service user-service"),
    ("trainticket", "Train-Ticket (FudanSELab, v1.0.0)",
     "ts-admin-basic-info-service ts-admin-order-service ts-admin-route-service ts-admin-travel-service "
     "ts-admin-user-service ts-assurance-service ts-auth-service ts-basic-service ts-cancel-service ts-config-service "
     "ts-consign-price-service ts-consign-service ts-contacts-service ts-execute-service ts-food-map-service "
     "ts-food-service ts-inside-payment-service ts-news-service ts-notification-service ts-order-other-service "
     "ts-order-service ts-payment-service ts-preserve-other-service ts-preserve-service ts-price-service "
     "ts-rebook-service ts-route-plan-service ts-route-service ts-seat-service ts-security-service ts-station-service "
     "ts-ticket-office-service ts-ticketinfo-service ts-train-service ts-travel-plan-service ts-travel-service "
     "ts-travel2-service ts-ui-dashboard ts-user-service ts-verification-code-service ts-voucher-service"),
]
KEDA_SERVICES = [("omb", "consumers", "workflow", "the OpenMessaging consumers (Kafka lag)"),
                 ("functions", "aes", "server", "a function (request rate)"),
                 ("functions", "auth", "server", "a function (request rate)"),
                 ("functions", "fibonacci", "server", "a function (request rate)")]

# ---------------------------------------------------------------------------------------------------------------
# The managers of the maxed stack, in the plan's section 6 order. found_by: how discovery finds it on a live cluster
# (tools/discover_v28.py): crd:<plural.group>, deploy:<name fragment>, component:<control-plane component>,
# configmap:<namespace/name>, nvml, host:<path>. in_stack: whether standard/run_arm.py runs it today.
MANAGERS = [
    # key, software, found_by, in_stack, preset
    ("kube-scheduler", "Kubernetes scheduler (kube-scheduler)", "component:kube-scheduler", True, "server"),
    ("hpa-controller", "Kubernetes pod scaler (kube-controller-manager, HPA controller)", "component:kube-controller-manager", True, "server"),
    ("metrics-server", "Kubernetes metrics-server", "deploy:metrics-server", True, "server"),
    ("vpa", "Vertical Pod Autoscaler (kubernetes/autoscaler 1.8.1: recommender, updater, admission controller)", "crd:verticalpodautoscalers.autoscaling.k8s.io", True, "server"),
    ("keda", "KEDA (v2.21.2)", "crd:scaledobjects.keda.sh", True, "server"),
    ("karpenter", "Karpenter (v1.16.0; KWOK provider on GitHub; Amazon and Azure on the clouds)", "crd:nodepools.karpenter.sh", True, "node"),
    ("cluster-autoscaler", "Kubernetes cluster autoscaler (1.37.0)", "deploy:cluster-autoscaler", True, "node"),
    ("kueue", "Kueue (v0.21.2)", "crd:clusterqueues.kueue.x-k8s.io", True, "batch"),
    ("volcano", "Volcano (v1.16.1)", "crd:queues.scheduling.volcano.sh", False, "batch"),
    ("kai", "NVIDIA KAI scheduler", "crd:queues.scheduling.run.ai", False, "batch"),
    ("koordinator", "Koordinator (v1.9.0)", "crd:nodeslos.slo.koordinator.sh", False, "server"),
    ("crane", "Crane", "crd:effectivehorizontalpodautoscalers.autoscaling.crane.io", False, "server"),
    ("kuberay", "KubeRay (v1.8.0)", "crd:rayclusters.ray.io", True, "batch"),
    ("karmada", "Karmada and Open Cluster Management", "crd:propagationpolicies.policy.karmada.io", False, "server"),
    ("gpu", "NVIDIA GPU Operator, device plugin and the card (NVML)", "nvml", False, "gpu"),
    ("descheduler", "Kubernetes descheduler (v0.37.0)", "deploy:descheduler", False, "node"),
    ("knative", "Knative Serving autoscaler (KPA, knative-v1.24.2)", "configmap:knative-serving/config-autoscaler", False, "server"),
    ("yunikorn", "Apache YuniKorn", "configmap:yunikorn/yunikorn-configs", False, "batch"),
    ("jobset", "JobSet (v0.13.1) and LeaderWorkerSet (v1.1.0)", "crd:jobsets.jobset.x-k8s.io", True, "batch"),
    ("vllm", "vLLM", "deploy:vllm", False, "gpu"),
    ("llm-d", "llm-d inference scheduler", "deploy:llm-d", False, "gpu"),
    ("dynamo", "NVIDIA Dynamo planner", "deploy:dynamo", False, "gpu"),
    ("hami", "HAMi (GPU sharing)", "deploy:hami", False, "gpu"),
    ("power-manager", "Intel Kubernetes Power Manager", "crd:powerprofiles.power.intel.com", False, "cpu_host"),
    ("kube-green", "kube-green", "crd:sleepinfos.kube-green.com", False, "server"),
    ("cpa", "cluster-proportional-autoscaler (v1.11.0)", "deploy:cluster-proportional-autoscaler", True, "server"),
    ("linux-cpu", "Linux CPU frequency governor (cpufreq)", "host:/sys/devices/system/cpu/cpu0/cpufreq", False, "cpu_host"),
    # added after the first 1,358 were set (24 December 2026 on, the founder's list of more open-source managers): they come
    # after every manager above in the order, so the first 1,358 keep their numbers; their kept settings take the next numbers
    ("scheduler-plugins", "kubernetes-sigs scheduler-plugins (v0.36.8, Capacity Scheduling)", "crd:elasticquotas.scheduling.x-k8s.io", False, "batch"),
    ("argo", "Argo Workflows (v4.1.8)", "crd:workflows.argoproj.io", True, "batch"),
    # found and added 25 December 2026, late night (the founder: "you just found more ... and you didn't add them in yet")
    ("apf", "Kubernetes API server: API Priority and Fairness and its in-flight limits (v1.37.4)", "apiservice:v1.flowcontrol.apiserver.k8s.io", True, "server"),
    ("kubelet", "Kubernetes kubelet (KubeletConfiguration v1beta1, v1.37.4)", "node:kubelet", False, "node"),
    ("coredns", "CoreDNS (v1.15.0; the cluster's DNS server, its Corefile)", "configmap:kube-system/coredns", False, "server"),
    ("envoy-gateway", "Envoy Gateway (v1.10.1; the front door, Gateway API)", "crd:backendtrafficpolicies.gateway.envoyproxy.io", False, "server"),
    ("istio", "Istio (1.32.2; traffic between services: its DestinationRules and istiod)", "crd:destinationrules.networking.istio.io", False, "server"),
    ("cloudnative-pg", "CloudNativePG (v1.31.0) with PostgreSQL 19.0 and PgBouncer 1.26.2 (its Pooler)", "crd:clusters.postgresql.cnpg.io", False, "data"),
    ("strimzi", "Strimzi (1.4.0) with Apache Kafka 4.4.0, its default", "crd:kafkas.kafka.strimzi.io", False, "data"),
    ("valkey", "Valkey 9.2.2 (the cache; BSD licence, the Linux Foundation's fork of Redis)", "deploy:valkey", False, "data"),
    ("cilium", "Cilium (v1.20.6; the network and the service load balancer, eBPF)", "configmap:kube-system/cilium-config", False, "node"),
    ("rook-ceph", "Rook (v1.21.5) with Ceph v20.2.4 (storage: blocks, files and objects)", "crd:cephclusters.ceph.rook.io", False, "data"),
    ("linux-host", "Linux 7.4 (the host's own kernel: its network queues, memory and scheduler)", "host:/proc/sys", False, "cpu_host"),
    ("openkruise", "OpenKruise (v1.9.3; image pre-pull and workload spread; found by the unseen-stack reader)", "crd:imagepulljobs.apps.kruise.io", False, "server"),
    # 27 December 2026, the founder's order ("PID, MPC, Adam, Kalman filters ... and Omni on top of them"): the rival methods
    # (standard/methods), our own implementations of published methods, run as native managers of the organism; Omni-Compass
    # governs each method's own parameters, held in one ConfigMap, one JSON document a method
    ("methods", "Omni-Compass rival methods (our own implementations of 75 published control, estimation, optimization and allocation methods)", "configmap:omni-methods/method-params", True, "server"),
]
MANAGER_KEYS = [m[0] for m in MANAGERS]

# Out reasons (the rule's letters)
FAIL, NOBODY, SWITCH, COPY, START = "a: failure handling only", "b: no body in one arm", "c: a manager's own on/off switch", \
    "d: a second copy", "e: start-up only"
# f: the 9-best stack (25 December 2026, evening: the founder's "only the best", one manager a job): a setting of a manager
# out as a rival of a kept one. It was a muscle; its number is retired, kept and never reused, so no other muscle's moves
RIVAL = "f: a rival of a kept manager (the 9-best stack)"
RIVALS = ("volcano", "kai", "koordinator", "crane", "descheduler", "knative", "yunikorn", "scheduler-plugins", "hami", "dynamo")
# i: it decides what the data survives or what the application may rely on (durability, eviction of stored data, the
# pool's session mode, a pool's replica count): set down with its reason, never moved by Omni-Compass
SEMANTIC = "i: it decides what the data or the application may rely on: never moved"
# g: the setting is gone from the release the stack pins (26 December 2026: vLLM's --swap-space, absent from v0.36.0's own
# argument list): it was a muscle; its number is retired, kept and never reused, as a rival's is
GONE = "g: gone from the release the stack pins"


def S(mgr, name, obj, field, unit, default, low, high, more, knob, kin="", out="", note="", added=""):
    """One candidate setting. more: '+' a higher value gives more capacity or speed, '-' a lower one does, 'choice' a
    named choice with no up or down. added: the date a setting of a manager already in the list was added (empty for the
    settings set with the first 1,358 and for a manager's first settings); such a setting sits beside its manager's others
    here and takes the next number after every setting before it, so no muscle's number moves."""
    return dict(manager=mgr, name=name, object=obj, field=field, unit=unit, native_default=str(default), low=str(low),
                high=str(high), more_capacity=more, knob=knob, kin_in_tower=kin, out=out, note=note, added=added)


# 25 December 2026, the founder's order: "You make it 1385 and you go find another 19": 19 documented settings of managers
# already in the stack, not yet in the organism, each read in the manager's own source (the field and its default)
DEC25 = "2026-12-25"
DEC25E = "2026-12-25e"   # the evening refill, numbered after the 19 of the afternoon
DEC25L = "2026-12-25f"   # late night: 25 settings read in source, in on the founder's order (no cap)
DEC25M = "2026-12-25g"   # later that night: the departments found and not yet added, each read in source
DEC26 = "2026-12-26"     # a setting that takes a gone one's job, read in its release's own source


SETTINGS = [
    # --- Kubernetes scheduler (KubeSchedulerConfiguration)
    S("kube-scheduler", "percentage_of_nodes_to_score", "KubeSchedulerConfiguration", "percentageOfNodesToScore", "%", "0 (adaptive)", 5, 100, "choice", "admission"),
    S("kube-scheduler", "parallelism", "KubeSchedulerConfiguration", "parallelism", "count", 16, 4, 64, "+", "capacity"),
    S("kube-scheduler", "pod_initial_backoff", "KubeSchedulerConfiguration", "podInitialBackoffSeconds", "s", 1, 1, 10, "-", "admission", "scheduler_backoff"),
    S("kube-scheduler", "pod_max_backoff", "KubeSchedulerConfiguration", "podMaxBackoffSeconds", "s", 10, 5, 60, "-", "admission", "scheduler_backoff"),
    S("kube-scheduler", "fit_scoring_strategy", "KubeSchedulerConfiguration", "profiles[].pluginConfig[NodeResourcesFit].args.scoringStrategy.type", "choice", "LeastAllocated", "LeastAllocated", "MostAllocated", "choice", "capacity", "scheduler_scoring_strategy"),
    S("kube-scheduler", "balanced_allocation_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[NodeResourcesBalancedAllocation].weight", "weight", 1, 0, 10, "choice", "setpoint", "scheduler_plugin_weights"),
    S("kube-scheduler", "fit_cpu_weight", "KubeSchedulerConfiguration", "profiles[].pluginConfig[NodeResourcesFit].args.scoringStrategy.resources[cpu].weight", "weight", 1, 0, 10, "choice", "setpoint", "scheduler_plugin_weights"),
    S("kube-scheduler", "inter_pod_affinity_weight", "KubeSchedulerConfiguration", "profiles[].pluginConfig[InterPodAffinity].args.hardPodAffinityWeight", "weight", 1, 0, 100, "choice", "setpoint", "pod_anti_affinity"),
    S("kube-scheduler", "topology_spread_max_skew", "KubeSchedulerConfiguration", "profiles[].pluginConfig[PodTopologySpread].args.defaultConstraints[].maxSkew", "pods", 3, 1, 10, "choice", "capacity", "topology_spread"),
    S("kube-scheduler", "fit_memory_weight", "KubeSchedulerConfiguration", "profiles[].pluginConfig[NodeResourcesFit].args.scoringStrategy.resources[memory].weight", "weight", 1, 0, 10, "choice", "setpoint", "scheduler_plugin_weights", added=DEC25),
    # --- Kubernetes pod scaler controller (kube-controller-manager flags)
    S("hpa-controller", "hpa_sync_period", "kube-controller-manager flag", "--horizontal-pod-autoscaler-sync-period", "s", 15, 5, 60, "-", "capacity", "hpa_sync_period"),
    S("hpa-controller", "hpa_tolerance", "kube-controller-manager flag", "--horizontal-pod-autoscaler-tolerance", "ratio", 0.1, 0.02, 0.3, "-", "capacity", "hpa_tolerance"),
    S("hpa-controller", "hpa_downscale_stabilization", "kube-controller-manager flag", "--horizontal-pod-autoscaler-downscale-stabilization", "s", 300, 60, 900, "+", "setpoint", "hpa_scale_down_stabilisation_window"),
    S("hpa-controller", "hpa_cpu_initialization_period", "kube-controller-manager flag", "--horizontal-pod-autoscaler-cpu-initialization-period", "s", 300, 30, 600, "choice", "capacity", out=START, note="applies to a pod's first minutes"),
    S("hpa-controller", "hpa_initial_readiness_delay", "kube-controller-manager flag", "--horizontal-pod-autoscaler-initial-readiness-delay", "s", 30, 5, 120, "choice", "capacity", out=START, note="applies to a pod's first seconds"),
    # --- metrics-server
    S("metrics-server", "metric_resolution", "metrics-server flag", "--metric-resolution", "s", 15, 10, 60, "-", "setpoint", note="how fresh every scaler's CPU reading is"),
    # --- Vertical Pod Autoscaler recommender
    S("vpa", "target_cpu_percentile", "vpa-recommender flag", "--target-cpu-percentile", "ratio", 0.9, 0.5, 0.99, "+", "capacity", "vpa_minmax_allowed_resources"),
    S("vpa", "recommendation_margin_fraction", "vpa-recommender flag", "--recommendation-margin-fraction", "ratio", 0.15, 0.0, 0.5, "+", "capacity"),
    S("vpa", "cpu_histogram_decay_half_life", "vpa-recommender flag", "--cpu-histogram-decay-half-life", "h", 24, 1, 168, "choice", "setpoint"),
    S("vpa", "memory_histogram_decay_half_life", "vpa-recommender flag", "--memory-histogram-decay-half-life", "h", 24, 1, 168, "choice", "setpoint"),
    S("vpa", "oom_bump_up_ratio", "vpa-recommender flag", "--oom-bump-up-ratio", "ratio", 1.2, 1.05, 2.0, "+", "capacity", out=FAIL, note="acts after an out-of-memory kill"),
    S("vpa", "pod_min_cpu", "vpa-recommender flag", "--pod-recommendation-min-cpu-millicores", "m", 25, 10, 200, "+", "capacity"),
    S("vpa", "pod_min_memory", "vpa-recommender flag", "--pod-recommendation-min-memory-mb", "MB", 250, 64, 1024, "+", "capacity"),
    S("vpa", "recommender_interval", "vpa-recommender flag", "--recommender-interval", "s", 60, 15, 600, "-", "capacity"),
    S("vpa", "memory_aggregation_interval", "vpa-recommender flag", "--memory-aggregation-interval", "h", 24, 1, 168, "choice", "setpoint"),
    # --- KEDA (ScaledObject)
    S("keda", "polling_interval", "ScaledObject", "spec.pollingInterval", "s", 30, 5, 120, "-", "setpoint", "keda_polling_interval"),
    S("keda", "cooldown_period", "ScaledObject", "spec.cooldownPeriod", "s", 300, 30, 900, "+", "capacity"),
    S("keda", "initial_cooldown_period", "ScaledObject", "spec.initialCooldownPeriod", "s", 0, 0, 300, "+", "capacity", out=START),
    S("keda", "min_replica_count", "ScaledObject", "spec.minReplicaCount", "count", 0, 0, 5, "+", "capacity", "scale_to_zero"),
    S("keda", "max_replica_count", "ScaledObject", "spec.maxReplicaCount", "count", 100, 1, 200, "+", "capacity", "hpa_max_replicas"),
    S("keda", "activation_target_value", "ScaledObject", "spec.triggers[].metadata.activationTargetValue", "value", 0, 0, 50, "-", "admission"),
    S("keda", "fallback_replicas", "ScaledObject", "spec.fallback.replicas", "count", "none", 1, 10, "+", "capacity", out=FAIL, note="acts only when the scaler's source fails"),
    S("keda", "hpa_behavior_scale_down_window", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleDown.stabilizationWindowSeconds", "s", 300, 60, 900, "+", "setpoint", "hpa_scale_down_stabilisation_window"),
    S("keda", "hpa_behavior_scale_up_percent", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.policies[Percent].value", "%", 100, 50, 400, "+", "capacity", "hpa_scaling_rate_policies"),
    S("keda", "hpa_behavior_scale_up_window", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.stabilizationWindowSeconds", "s", 0, 0, 300, "-", "capacity", "hpa_scale_up_stabilisation_window", added=DEC25),
    S("keda", "hpa_behavior_scale_down_percent", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleDown.policies[Percent].value", "%", 100, 10, 100, "-", "capacity", "hpa_scaling_rate_policies", added=DEC25),
    # --- Karpenter (NodePool and controller settings)
    S("karpenter", "consolidation_policy", "NodePool", "spec.disruption.consolidationPolicy", "choice", "WhenEmptyOrUnderutilized", "WhenEmpty", "WhenEmptyOrUnderutilized", "choice", "capacity", "consolidation_policy"),
    S("karpenter", "consolidate_after", "NodePool", "spec.disruption.consolidateAfter", "s", 0, 0, 1800, "+", "capacity", "consolidate_after"),
    S("karpenter", "disruption_budget_nodes", "NodePool", "spec.disruption.budgets[].nodes", "%", 10, 0, 100, "-", "admission", "disruption_budget"),
    S("karpenter", "expire_after", "NodePool", "spec.template.spec.expireAfter", "h", 720, 24, "Never", "choice", "capacity", "expire_after"),
    S("karpenter", "termination_grace_period", "NodePool", "spec.template.spec.terminationGracePeriod", "s", "none", 60, 86400, "choice", "capacity", out=FAIL, note="forces a node off only when its pods block the drain"),
    S("karpenter", "limits_cpu", "NodePool", "spec.limits.cpu", "cores", "none", "stack", "stack x 2", "+", "capacity", "node_pool_limits"),
    S("karpenter", "limits_memory", "NodePool", "spec.limits.memory", "GiB", "none", "stack", "stack x 2", "+", "capacity", "node_pool_limits"),
    S("karpenter", "weight", "NodePool", "spec.weight", "weight", 0, 0, 100, "choice", "setpoint", "nodepool_weight", out=NOBODY, note="orders node pools; the stack has one"),
    S("karpenter", "batch_idle_duration", "karpenter controller env", "BATCH_IDLE_DURATION", "s", 1, 1, 30, "-", "capacity"),
    S("karpenter", "batch_max_duration", "karpenter controller env", "BATCH_MAX_DURATION", "s", 10, 2, 60, "-", "capacity"),
    S("karpenter", "capacity_type", "NodePool", "spec.template.spec.requirements[karpenter.sh/capacity-type]", "choice", "on-demand", "on-demand", "spot", "choice", "capacity", "spot_mix"),
    # --- Kubernetes cluster autoscaler (flags and the node group's own bounds)
    S("cluster-autoscaler", "scan_interval", "cluster-autoscaler flag", "--scan-interval", "s", 10, 5, 60, "-", "capacity"),
    S("cluster-autoscaler", "scale_down_utilization_threshold", "cluster-autoscaler flag", "--scale-down-utilization-threshold", "ratio", 0.5, 0.2, 0.8, "-", "admission", "scale_down_utilisation_threshold"),
    S("cluster-autoscaler", "scale_down_unneeded_time", "cluster-autoscaler flag", "--scale-down-unneeded-time", "s", 600, 60, 1800, "+", "capacity", "scale_down_unneeded_time"),
    S("cluster-autoscaler", "scale_down_delay_after_add", "cluster-autoscaler flag", "--scale-down-delay-after-add", "s", 600, 60, 1800, "+", "capacity", "scale_down_delay_after_add"),
    S("cluster-autoscaler", "scale_down_delay_after_delete", "cluster-autoscaler flag", "--scale-down-delay-after-delete", "s", 10, 0, 600, "+", "capacity"),
    S("cluster-autoscaler", "scale_down_delay_after_failure", "cluster-autoscaler flag", "--scale-down-delay-after-failure", "s", 180, 60, 900, "+", "capacity", out=FAIL),
    S("cluster-autoscaler", "max_node_provision_time", "cluster-autoscaler flag", "--max-node-provision-time", "s", 900, 120, 1800, "choice", "capacity", out=FAIL, note="gives up on a machine that never came"),
    S("cluster-autoscaler", "new_pod_scale_up_delay", "cluster-autoscaler flag", "--new-pod-scale-up-delay", "s", 0, 0, 60, "-", "admission"),
    S("cluster-autoscaler", "max_empty_bulk_delete", "cluster-autoscaler flag", "--max-empty-bulk-delete", "count", 10, 1, 50, "-", "capacity"),
    S("cluster-autoscaler", "max_scale_down_parallelism", "cluster-autoscaler flag", "--max-scale-down-parallelism", "count", 10, 1, 50, "-", "capacity"),
    S("cluster-autoscaler", "scale_down_candidates_pool_ratio", "cluster-autoscaler flag", "--scale-down-candidates-pool-ratio", "ratio", 0.1, 0.05, 1.0, "-", "capacity"),
    S("cluster-autoscaler", "max_graceful_termination_sec", "cluster-autoscaler flag", "--max-graceful-termination-sec", "s", 600, 30, 1200, "choice", "capacity"),
    S("cluster-autoscaler", "expander", "cluster-autoscaler flag", "--expander", "choice", "random", "random", "least-waste", "choice", "capacity", "expander"),
    S("cluster-autoscaler", "max_nodes_per_scaleup", "cluster-autoscaler flag", "--max-nodes-per-scaleup", "count", 1000, 1, 1000, "+", "capacity"),
    S("cluster-autoscaler", "max_nodes_total", "cluster-autoscaler flag", "--max-nodes-total", "count", "0 (none)", "stack", "stack x 2", "+", "capacity", "node_pool_max", out=COPY, note="the node group's own maximum below holds the same limit"),
    S("cluster-autoscaler", "node_group_max", "node group (kwok template annotation, cloud node pool)", "{cluster-autoscaler.kwok.nodegroup/max-count}", "count", "stack", "stack", "stack x 2", "+", "capacity", "node_pool_max"),
    S("cluster-autoscaler", "node_group_min", "node group (kwok template annotation, cloud node pool)", "{cluster-autoscaler.kwok.nodegroup/min-count}", "count", "stack", 2, "stack", "+", "capacity", "node_pool_min", note="never below the floor of 2 machines"),
    # --- Kueue (ClusterQueue, Configuration)
    S("kueue", "nominal_quota_cpu", "ClusterQueue", "spec.resourceGroups[].flavors[].resources[cpu].nominalQuota", "cores", "16 a copy", "8 a copy", "32 a copy", "+", "admission", "cluster_quota"),
    S("kueue", "nominal_quota_memory", "ClusterQueue", "spec.resourceGroups[].flavors[].resources[memory].nominalQuota", "GiB", "64 a copy", "32 a copy", "128 a copy", "+", "admission", "cluster_quota"),
    S("kueue", "borrowing_limit", "ClusterQueue", "spec.resourceGroups[].flavors[].resources[].borrowingLimit", "cores", "none", 0, "quota", "+", "admission", out=NOBODY, note="needs a cohort; the stack has one ClusterQueue"),
    S("kueue", "lending_limit", "ClusterQueue", "spec.resourceGroups[].flavors[].resources[].lendingLimit", "cores", "none", 0, "quota", "-", "admission", out=NOBODY, note="needs a cohort"),
    S("kueue", "preemption_within_cluster_queue", "ClusterQueue", "spec.preemption.withinClusterQueue", "choice", "Never", "Never", "LowerPriority", "choice", "admission", "task_preemption"),
    S("kueue", "reclaim_within_cohort", "ClusterQueue", "spec.preemption.reclaimWithinCohort", "choice", "Never", "Never", "Any", "choice", "admission", out=NOBODY, note="needs a cohort"),
    S("kueue", "borrow_within_cohort", "ClusterQueue", "spec.preemption.borrowWithinCohort.policy", "choice", "Never", "Never", "LowerPriority", "choice", "admission", out=NOBODY, note="needs a cohort"),
    S("kueue", "queueing_strategy", "ClusterQueue", "spec.queueingStrategy", "choice", "BestEffortFIFO", "BestEffortFIFO", "StrictFIFO", "choice", "admission", "queue_fairness"),
    S("kueue", "fair_sharing_weight", "ClusterQueue", "spec.fairSharing.weight", "weight", 1, 0, 10, "choice", "admission", out=NOBODY, note="shares between queues; the stack has one"),
    S("kueue", "wait_for_pods_ready_timeout", "Kueue Configuration", "waitForPodsReady.timeout", "s", 300, 60, 900, "choice", "admission", out=FAIL),
    S("kueue", "requeue_backoff_base", "Kueue Configuration", "waitForPodsReady.requeuingStrategy.backoffBaseSeconds", "s", 60, 10, 300, "-", "admission", out=FAIL),
    # --- Volcano (Queue, scheduler configuration)
    S("volcano", "queue_weight", "Queue", "spec.weight", "weight", 1, 1, 100, "choice", "admission", out=NOBODY, note="shares between queues; the stack has one"),
    S("volcano", "queue_capability_cpu", "Queue", "spec.capability.cpu", "cores", "none", "stack", "stack x 2", "+", "admission", "cluster_quota"),
    S("volcano", "queue_capability_memory", "Queue", "spec.capability.memory", "GiB", "none", "stack", "stack x 2", "+", "admission", "cluster_quota", added=DEC25),
    S("volcano", "queue_guarantee_cpu", "Queue", "spec.guarantee.resource.cpu", "cores", "none", 0, "stack", "+", "admission", out=NOBODY, note="reserves against other queues; the stack has one"),
    S("volcano", "queue_reclaimable", "Queue", "spec.reclaimable", "on/off", "true", "false", "true", "choice", "admission", out=SWITCH),
    S("volcano", "overcommit_factor", "volcano-scheduler conf (overcommit plugin)", "overcommit-factor", "ratio", 1.2, 1.0, 2.0, "+", "admission", "oversubscription"),
    S("volcano", "binpack_weight", "volcano-scheduler conf (binpack plugin)", "binpack.weight", "weight", 1, 0, 10, "choice", "capacity", "binpack_pressure"),
    S("volcano", "preempt_action", "volcano-scheduler conf", "actions: preempt", "on/off", "on", "off", "on", "choice", "admission", out=SWITCH),
    S("volcano", "reclaim_action", "volcano-scheduler conf", "actions: reclaim", "on/off", "on", "off", "on", "choice", "admission", out=SWITCH),
    S("volcano", "nodeorder_leastrequested_weight", "volcano-scheduler conf (nodeorder plugin)", "leastrequested.weight", "weight", 1, 0, 10, "choice", "capacity", "spread_pressure"),
    S("volcano", "nodeorder_mostrequested_weight", "volcano-scheduler conf (nodeorder plugin)", "mostrequested.weight", "weight", 0, 0, 10, "choice", "capacity", "binpack_pressure"),
    S("volcano", "nodeorder_balancedresource_weight", "volcano-scheduler conf (nodeorder plugin)", "balancedresource.weight", "weight", 1, 0, 10, "choice", "capacity"),
    S("volcano", "binpack_cpu", "volcano-scheduler conf (binpack plugin)", "binpack.cpu", "weight", 1, 0, 10, "choice", "capacity"),
    S("volcano", "binpack_memory", "volcano-scheduler conf (binpack plugin)", "binpack.memory", "weight", 1, 0, 10, "choice", "capacity", "binpack_pressure", added=DEC25),
    S("volcano", "schedule_period", "volcano-scheduler flag", "--schedule-period", "s", 1, 1, 10, "-", "admission"),
    # --- NVIDIA KAI scheduler (Queue, SchedulingShard)
    S("kai", "cpu_quota", "Queue", "spec.resources.cpu.quota", "cores", "stack", 0, "stack x 2", "+", "admission", "cluster_quota"),
    S("kai", "cpu_limit", "Queue", "spec.resources.cpu.limit", "cores", "-1 (none)", "stack", "stack x 2", "+", "admission"),
    S("kai", "cpu_over_quota_weight", "Queue", "spec.resources.cpu.overQuotaWeight", "weight", 1, 0, 10, "choice", "admission", out=NOBODY, note="shares between queues; the stack has one"),
    S("kai", "gpu_quota", "Queue", "spec.resources.gpu.quota", "cards", "cards", 0, "cards", "+", "admission", "accelerator_share"),
    S("kai", "gpu_limit", "Queue", "spec.resources.gpu.limit", "cards", "-1 (none)", 1, "cards", "+", "admission"),
    S("kai", "gpu_over_quota_weight", "Queue", "spec.resources.gpu.overQuotaWeight", "weight", 1, 0, 10, "choice", "admission", out=NOBODY, note="shares between queues"),
    S("kai", "queue_priority", "Queue", "spec.priority", "rank", 0, 0, 100, "choice", "admission", out=NOBODY, note="orders queues; the stack has one"),
    S("kai", "placement_strategy", "SchedulingShard", "spec.placementStrategy (gpu, cpu)", "choice", "binpack", "binpack", "spread", "choice", "capacity", "binpack_pressure"),
    S("kai", "memory_quota", "Queue", "spec.resources.memory.quota", "GiB", "stack", 0, "stack x 2", "+", "admission", "cluster_quota"),
    S("kai", "memory_limit", "Queue", "spec.resources.memory.limit", "GiB", "-1 (none)", "stack", "stack x 2", "+", "admission"),
    # --- Koordinator (slo-controller-config, koordlet thresholds, koord-scheduler, koord-descheduler)
    S("koordinator", "colocation_enable", "slo-controller-config colocation-config", "enable", "on/off", "false", "false", "true", "choice", "capacity", out=SWITCH),
    S("koordinator", "cpu_reclaim_threshold", "slo-controller-config colocation-config", "cpuReclaimThresholdPercent", "%", 60, 30, 90, "+", "capacity", "resource_reclaim"),
    S("koordinator", "memory_reclaim_threshold", "slo-controller-config colocation-config", "memoryReclaimThresholdPercent", "%", 65, 30, 90, "+", "capacity", "resource_reclaim"),
    S("koordinator", "degrade_time", "slo-controller-config colocation-config", "degradeTimeMinutes", "min", 15, 5, 60, "choice", "capacity", out=FAIL, note="acts when node metrics go stale"),
    S("koordinator", "cpu_suppress_threshold", "slo-controller-config resource-threshold-config", "cpuSuppressThresholdPercent", "%", 65, 30, 90, "+", "capacity", "oversubscription"),
    S("koordinator", "memory_evict_threshold", "slo-controller-config resource-threshold-config", "memoryEvictThresholdPercent", "%", 70, 40, 95, "+", "admission", "memory_pressure_gate"),
    S("koordinator", "cpu_evict_be_satisfaction_lower", "slo-controller-config resource-threshold-config", "cpuEvictBESatisfactionLowerPercent", "%", 60, 30, 90, "choice", "admission"),
    S("koordinator", "load_aware_cpu_threshold", "koord-scheduler LoadAwareScheduling", "usageThresholds.cpu", "%", 65, 40, 95, "+", "admission"),
    S("koordinator", "load_aware_memory_threshold", "koord-scheduler LoadAwareScheduling", "usageThresholds.memory", "%", 95, 50, 99, "+", "admission"),
    S("koordinator", "load_aware_cpu_scaling_factor", "koord-scheduler LoadAwareScheduling", "estimatedScalingFactors.cpu", "%", 85, 50, 100, "choice", "setpoint"),
    S("koordinator", "low_node_load_high_cpu", "koord-descheduler LowNodeLoad", "highThresholds.cpu", "%", 65, 40, 95, "+", "capacity", "deschedule"),
    S("koordinator", "low_node_load_low_cpu", "koord-descheduler LowNodeLoad", "lowThresholds.cpu", "%", 45, 10, 60, "-", "capacity", "deschedule"),
    S("koordinator", "memory_evict_lower", "slo-controller-config resource-threshold-config", "memoryEvictLowerPercent", "%", 68, 30, 95, "+", "admission", "memory_pressure_gate"),
    S("koordinator", "cpu_calculate_policy", "slo-controller-config colocation-config", "cpuCalculatePolicy", "choice", "usage", "usage", "maxUsageRequest", "choice", "capacity"),
    S("koordinator", "memory_calculate_policy", "slo-controller-config colocation-config", "memoryCalculatePolicy", "choice", "usage", "usage", "maxUsageRequest", "choice", "capacity", note="usage, request or maxUsageRequest", added=DEC25),
    S("koordinator", "mid_cpu_threshold", "slo-controller-config colocation-config", "midCPUThresholdPercent", "%", 100, 50, 100, "+", "capacity", "resource_reclaim", note="the Mid tier's CPU cap, a share of the node", added=DEC25),
    S("koordinator", "mid_memory_threshold", "slo-controller-config colocation-config", "midMemoryThresholdPercent", "%", 100, 50, 100, "+", "capacity", "resource_reclaim", note="the Mid tier's memory cap, a share of the node", added=DEC25),
    S("koordinator", "mid_unallocated_percent", "slo-controller-config colocation-config", "midUnallocatedPercent", "%", 0, 0, 50, "+", "capacity", note="the share of unallocated resources the Mid tier may take", added=DEC25),
    S("koordinator", "metric_aggregate_duration", "slo-controller-config colocation-config", "metricAggregateDurationSeconds", "s", 300, 60, 900, "choice", "setpoint", note="the window the node's usage is averaged over", added=DEC25),
    S("koordinator", "metric_report_interval", "slo-controller-config colocation-config", "metricReportIntervalSeconds", "s", 60, 15, 300, "-", "setpoint", note="how often the node agent reports usage", added=DEC25),
    S("koordinator", "update_time_threshold", "slo-controller-config colocation-config", "updateTimeThresholdSeconds", "s", 300, 60, 900, "-", "capacity", note="the longest the batch resources go without an update", added=DEC25),
    S("koordinator", "resource_diff_threshold", "slo-controller-config colocation-config", "resourceDiffThreshold", "ratio", 0.1, 0.02, 0.5, "-", "capacity", note="the change in batch resources that triggers an update", added=DEC25),
    S("koordinator", "cpu_suppress_policy", "slo-controller-config resource-threshold-config", "cpuSuppressPolicy", "choice", "cpuset", "cpuset", "cfsQuota", "choice", "capacity", note="how best-effort CPU is held back", added=DEC25),
    S("koordinator", "cpu_evict_be_usage_threshold", "slo-controller-config resource-threshold-config", "cpuEvictBEUsageThresholdPercent", "%", 90, 60, 99, "+", "admission", note="the best-effort CPU use above which eviction is weighed (koordlet's default 90)", added=DEC25),
    # --- Crane
    S("crane", "ehpa_prediction_window", "EffectiveHorizontalPodAutoscaler", "spec.prediction.predictionWindowSeconds", "s", 3600, 600, 7200, "choice", "setpoint", "predictive_scaling"),
    S("crane", "ehpa_scale_strategy", "EffectiveHorizontalPodAutoscaler", "spec.scaleStrategy", "choice", "Auto", "Preview", "Auto", "choice", "capacity", out=SWITCH, note="Crane's own watch-or-act switch"),
    # --- KubeRay (RayCluster)
    S("kuberay", "upscaling_mode", "RayCluster", "spec.autoscalerOptions.upscalingMode", "choice", "Default", "Conservative", "Aggressive", "choice", "capacity", "elastic_worker_count"),
    S("kuberay", "idle_timeout_seconds", "RayCluster", "spec.autoscalerOptions.idleTimeoutSeconds", "s", 60, 30, 900, "+", "capacity"),
    S("kuberay", "worker_min_replicas", "RayCluster", "spec.workerGroupSpecs[].minReplicas", "count", 0, 0, 8, "+", "capacity", "training_workers"),
    S("kuberay", "worker_max_replicas", "RayCluster", "spec.workerGroupSpecs[].maxReplicas", "count", 8, 1, 32, "+", "capacity"),
    # --- Karmada and Open Cluster Management (a second cluster)
    S("karmada", "static_weight", "PropagationPolicy", "spec.placement.replicaScheduling.weightPreference.staticWeightList", "weight", 1, 0, 10, "choice", "setpoint", "multi_cluster_dispatch", out=NOBODY, note="needs a second cluster; each arm is one cluster"),
    S("karmada", "dynamic_weight", "PropagationPolicy", "spec.placement.replicaScheduling.weightPreference.dynamicWeight", "choice", "AvailableReplicas", "none", "AvailableReplicas", "choice", "setpoint", out=NOBODY, note="needs a second cluster"),
    S("karmada", "federated_hpa_target", "FederatedHPA", "spec.metrics[cpu].target.averageUtilization", "%", 50, 30, 50, "-", "setpoint", out=NOBODY, note="needs a second cluster"),
    S("karmada", "ocm_number_of_clusters", "Placement (Open Cluster Management)", "spec.numberOfClusters", "count", 1, 1, 3, "+", "capacity", "federation_quota", out=NOBODY, note="needs a second cluster"),
    # --- NVIDIA GPU Operator, device plugin and the card
    S("gpu", "card_power_limit", "the card (NVML)", "nvmlDeviceSetPowerManagementLimit", "W", "the card's default", "the card's minimum", "the card's default", "+", "power", "gpu_power_limit", note="omni-v27's chip wire (C++ agent and Python governor)"),
    S("gpu", "card_clock_ceiling", "the card (NVML)", "nvmlDeviceSetGpuLockedClocks (upper)", "MHz", "the card's maximum", "the card's base", "the card's maximum", "+", "power", "gpu_sm_clock", note="omni-v27's chip wire"),
    S("gpu", "sharing_mode", "device plugin config", "sharing (timeSlicing | mps) / mig.strategy", "choice", "none", "none", "timeSlicing", "choice", "capacity", out=SWITCH, note="which sharing feature runs is the operator's choice"),
    S("gpu", "time_slicing_replicas", "device plugin config", "sharing.timeSlicing.resources[nvidia.com/gpu].replicas", "count", 1, 1, 8, "+", "capacity", "gpu_timeslice"),
    S("gpu", "mig_profile", "MIG manager (mig-parted config)", "nvidia.com/mig.config", "choice", "all-disabled", "all-disabled", "all-1g", "choice", "capacity", "mig_geometry"),
    S("gpu", "card_memory_clock", "the card (NVML)", "nvmlDeviceSetMemoryLockedClocks (upper)", "MHz", "the card's maximum", "the card's lowest supported", "the card's maximum", "+", "power", "gpu_memory_clock"),
    # --- Kubernetes descheduler (policy v1alpha2)
    S("descheduler", "descheduling_interval", "descheduler flag", "--descheduling-interval", "s", 300, 60, 1800, "choice", "capacity", "deschedule"),
    S("descheduler", "low_util_threshold_cpu", "DeschedulerPolicy LowNodeUtilization", "args.thresholds.cpu", "%", 20, 5, 50, "-", "capacity", "deschedule"),
    S("descheduler", "low_util_target_cpu", "DeschedulerPolicy LowNodeUtilization", "args.targetThresholds.cpu", "%", 50, 30, 90, "choice", "capacity"),
    S("descheduler", "high_util_threshold_cpu", "DeschedulerPolicy HighNodeUtilization", "args.thresholds.cpu", "%", 20, 5, 50, "-", "capacity", out=COPY, note="the opposite strategy to LowNodeUtilization; one of the two runs"),
    S("descheduler", "remove_duplicates", "DeschedulerPolicy", "RemoveDuplicates", "on/off", "on", "off", "on", "choice", "capacity", out=SWITCH),
    S("descheduler", "topology_spread_violation", "DeschedulerPolicy", "RemovePodsViolatingTopologySpreadConstraint", "on/off", "on", "off", "on", "choice", "capacity", out=SWITCH),
    S("descheduler", "max_evict_per_node", "DeschedulerPolicy", "maxNoOfPodsToEvictPerNode", "count", "none", 1, 50, "choice", "admission"),
    S("descheduler", "low_util_threshold_memory", "DeschedulerPolicy LowNodeUtilization", "args.thresholds.memory", "%", 20, 5, 50, "-", "capacity"),
    S("descheduler", "low_util_target_memory", "DeschedulerPolicy LowNodeUtilization", "args.targetThresholds.memory", "%", 50, 30, 90, "choice", "capacity"),
    S("descheduler", "max_evict_per_namespace", "DeschedulerPolicy", "maxNoOfPodsToEvictPerNamespace", "count", "none", 1, 50, "choice", "admission"),
    # --- Knative Serving autoscaler (config-autoscaler)
    S("knative", "container_concurrency_target_default", "config-autoscaler", "container-concurrency-target-default", "requests", 100, 10, 200, "-", "setpoint", "fn_concurrency_limit"),
    S("knative", "container_concurrency_target_percentage", "config-autoscaler", "container-concurrency-target-percentage", "%", 70, 40, 100, "-", "setpoint", "autoscaling_target_concurrency_qps"),
    S("knative", "requests_per_second_target_default", "config-autoscaler", "requests-per-second-target-default", "rps", 200, 20, 400, "-", "setpoint"),
    S("knative", "stable_window", "config-autoscaler", "stable-window", "s", 60, 6, 3600, "+", "capacity"),
    S("knative", "panic_window_percentage", "config-autoscaler", "panic-window-percentage", "%", 10, 1, 100, "choice", "capacity", "scale_to_zero_panic_window"),
    S("knative", "panic_threshold_percentage", "config-autoscaler", "panic-threshold-percentage", "%", 200, 110, 1000, "-", "admission"),
    S("knative", "max_scale_up_rate", "config-autoscaler", "max-scale-up-rate", "ratio", 1000, 2, 1000, "+", "capacity"),
    S("knative", "max_scale_down_rate", "config-autoscaler", "max-scale-down-rate", "ratio", 2, 1.1, 10, "-", "capacity"),
    S("knative", "scale_to_zero_grace_period", "config-autoscaler", "scale-to-zero-grace-period", "s", 30, 6, 600, "+", "capacity", "fn_scale_to_zero_idle"),
    S("knative", "scale_to_zero_pod_retention_period", "config-autoscaler", "scale-to-zero-pod-retention-period", "s", 0, 0, 600, "+", "capacity"),
    S("knative", "target_burst_capacity", "config-autoscaler", "target-burst-capacity", "requests", 211, 0, 1000, "+", "admission", "fn_burst_admission"),
    S("knative", "initial_scale", "config-autoscaler", "initial-scale", "count", 1, 0, 5, "+", "capacity", out=START),
    S("knative", "scale_down_delay", "config-autoscaler", "scale-down-delay", "s", 0, 0, 3600, "+", "capacity", "hpa_scale_down_stabilisation_window"),
    S("knative", "max_scale", "config-autoscaler", "max-scale", "count", "0 (none)", 1, 1000, "+", "capacity", "hpa_max_replicas"),
    S("knative", "min_scale", "config-autoscaler", "min-scale", "count", 0, 0, 5, "+", "capacity", "hpa_min_replicas", added=DEC25),
    S("knative", "activator_capacity", "config-autoscaler", "activator-capacity", "requests", 100, 50, 500, "+", "admission", note="the requests one activator takes, read into the burst capacity", added=DEC25),
    # --- Apache YuniKorn (queues.yaml)
    S("yunikorn", "queue_max_cpu", "yunikorn-configs queues.yaml", "queues[].resources.max.vcore", "cores", "none", "stack", "stack x 2", "+", "admission", "cluster_quota"),
    S("yunikorn", "queue_guaranteed_cpu", "yunikorn-configs queues.yaml", "queues[].resources.guaranteed.vcore", "cores", "none", 0, "stack", "+", "admission", out=NOBODY, note="reserves against sibling queues; the stack has one"),
    S("yunikorn", "application_sort_policy", "yunikorn-configs queues.yaml", "queues[].properties.application.sort.policy", "choice", "fifo", "fifo", "fair", "choice", "admission", "queue_fairness"),
    S("yunikorn", "node_sort_policy", "yunikorn-configs queues.yaml", "partitions[].nodesortpolicy.type", "choice", "fair", "fair", "binpacking", "choice", "capacity", "binpack_pressure"),
    S("yunikorn", "queue_max_applications", "yunikorn-configs queues.yaml", "queues[].maxapplications", "count", "none", 1, 1000, "+", "admission"),
    S("yunikorn", "preemption_delay", "yunikorn-configs queues.yaml", "partitions[].preemption.delay", "s", 30, 5, 300, "-", "admission", "task_preemption"),
    # --- JobSet and LeaderWorkerSet
    S("jobset", "jobset_max_restarts", "JobSet", "spec.failurePolicy.maxRestarts", "count", 0, 0, 5, "choice", "admission", out=FAIL),
    S("jobset", "jobset_startup_policy", "JobSet", "spec.startupPolicy.startupPolicyOrder", "choice", "AnyOrder", "AnyOrder", "InOrder", "choice", "admission", "gang_schedule"),
    S("jobset", "lws_replicas", "LeaderWorkerSet", "spec.replicas", "groups", 1, 1, 8, "+", "capacity", "model_replicas"),
    S("jobset", "lws_group_size", "LeaderWorkerSet", "spec.leaderWorkerTemplate.size", "pods", 2, 1, 8, "choice", "capacity", "tensor_parallel_degree"),
    S("jobset", "lws_max_surge", "LeaderWorkerSet", "spec.rolloutStrategy.rollingUpdateConfiguration.maxSurge", "groups", 0, 0, 2, "+", "capacity", "max_surge"),
    S("jobset", "lws_max_unavailable", "LeaderWorkerSet", "spec.rolloutStrategy.rollingUpdateConfiguration.maxUnavailable", "groups", 1, 0, 2, "-", "capacity", "max_unavailable"),
    S("jobset", "lws_startup_policy", "LeaderWorkerSet", "spec.startupPolicy", "choice", "LeaderCreated", "LeaderCreated", "LeaderReady", "choice", "admission"),
    # --- vLLM engine arguments
    S("vllm", "max_num_seqs", "vLLM engine argument", "--max-num-seqs", "sequences", 256, 16, 512, "+", "admission", "inference_concurrency"),
    S("vllm", "max_num_batched_tokens", "vLLM engine argument", "--max-num-batched-tokens", "tokens", "the card's", 2048, 16384, "+", "capacity", "max_batch_size",
      note="v0.36.0 arg_utils: unset, the server takes 2,048 on most cards, 8,192 on H100 and H200, 16,384 from 160 GB"),
    S("vllm", "gpu_memory_utilization", "vLLM engine argument", "--gpu-memory-utilization", "ratio", "the engine's", 0.6, 0.95, "+", "capacity", "kv_cache_budget",
      note="v0.36.0 CacheConfig: unset, 1.0 with the extensible KV cache (the default on CUDA and ROCm), else 0.92; moved only where the operator set it"),
    S("vllm", "enable_chunked_prefill", "vLLM engine argument", "--enable-chunked-prefill", "on/off", "on", "off", "on", "choice", "capacity", "chunked_prefill", out=SWITCH),
    S("vllm", "enable_prefix_caching", "vLLM engine argument", "--enable-prefix-caching", "on/off", "on", "off", "on", "choice", "capacity", "prefix_cache_budget", out=SWITCH),
    S("vllm", "swap_space", "vLLM engine argument", "--swap-space", "GiB", 4, 0, 16, "+", "capacity", "kv_cache_swap_space", out=GONE,
      note="gone from v0.36.0 (its job is --kv-offloading-size's, below): vLLM would refuse to start with it"),
    S("vllm", "kv_offloading_size", "vLLM engine argument", "--kv-offloading-size", "GiB", "none (no offloading)", 1, 16, "+", "capacity", "kv_cache_swap_space",
      note="v0.36.0 CacheConfig: the KV cache's buffer in the machine's memory, the job --swap-space had", added=DEC26),
    S("vllm", "scheduling_policy", "vLLM engine argument", "--scheduling-policy", "choice", "fcfs", "fcfs", "priority", "choice", "admission", "request_priority_levels"),
    S("vllm", "max_model_len", "vLLM engine argument", "--max-model-len", "tokens", "model's", 2048, "model's", "+", "admission", "inference_max_tokens"),
    # --- llm-d inference scheduler (endpoint picker scorers)
    S("llm-d", "prefix_cache_scorer_weight", "inference scheduler plugins config", "schedulingProfiles[].plugins[pluginRef=prefix-cache-scorer].weight", "weight", 1, 0, 10, "choice", "setpoint", "model_route_weight", note="DefaultScorerWeight 1 where the file writes none (pkg/epp/config/loader); llm-d's chart writes 3"),
    S("llm-d", "kv_cache_utilization_scorer_weight", "inference scheduler plugins config", "schedulingProfiles[].plugins[pluginRef=kv-cache-utilization-scorer].weight", "weight", 1, 0, 10, "choice", "setpoint", note="the chart writes 2"),
    S("llm-d", "queue_scorer_weight", "inference scheduler plugins config", "schedulingProfiles[].plugins[pluginRef=queue-scorer].weight", "weight", 1, 0, 10, "choice", "setpoint", note="the chart writes 2"),
    # --- NVIDIA Dynamo planner
    S("dynamo", "adjustment_interval", "Dynamo planner argument", "--adjustment-interval", "s", 180, 30, 600, "-", "capacity"),
    S("dynamo", "ttft_target", "Dynamo planner argument", "--ttft", "ms", "operator's", "operator's x 0.5", "operator's", "-", "setpoint", "inference_slo_gate"),
    S("dynamo", "itl_target", "Dynamo planner argument", "--itl", "ms", "operator's", "operator's x 0.5", "operator's", "-", "setpoint", "inference_slo_gate"),
    # --- HAMi (GPU sharing)
    S("hami", "device_split_count", "HAMi device plugin", "devicePlugin.deviceSplitCount", "count", 10, 1, 20, "+", "capacity", "gpu_timeslice"),
    S("hami", "node_scheduler_policy", "HAMi scheduler", "scheduler.defaultSchedulerPolicy.nodeSchedulerPolicy", "choice", "binpack", "binpack", "spread", "choice", "capacity", "binpack_pressure"),
    S("hami", "gpu_scheduler_policy", "HAMi scheduler", "scheduler.defaultSchedulerPolicy.gpuSchedulerPolicy", "choice", "spread", "binpack", "spread", "choice", "capacity"),
    S("hami", "device_memory_scaling", "HAMi device plugin", "devicePlugin.deviceMemoryScaling", "ratio", 1.0, 1.0, 1.5, "+", "capacity"),
    # --- Intel Kubernetes Power Manager
    S("power-manager", "profile_max_frequency", "PowerProfile", "spec.max", "MHz", "the host's maximum", "the host's base", "the host's maximum", "+", "power", "cpufreq_max"),
    S("power-manager", "profile_min_frequency", "PowerProfile", "spec.min", "MHz", "the host's minimum", "the host's minimum", "the host's base", "+", "power", "cpufreq_min"),
    S("power-manager", "profile_epp", "PowerProfile", "spec.epp", "choice", "balance_performance", "power", "performance", "choice", "power", "energy_perf_preference"),
    S("power-manager", "shared_pool_profile", "PowerWorkload (shared pool)", "spec.powerProfile", "choice", "balance-performance", "balance-power", "performance", "choice", "power", "k8s_power_manager_core_profile"),
    S("power-manager", "uncore_max_frequency", "Uncore", "spec.sysMax", "MHz", "the host's maximum", "the host's minimum", "the host's maximum", "+", "power", "uncore_frequency"),
    S("power-manager", "shared_pool_cstates", "CStates", "spec.sharedPoolCStates", "choice", "the host's", "C1 only", "all", "choice", "power", "cpu_idle_policy"),
    S("power-manager", "uncore_min_frequency", "Uncore", "spec.sysMin", "MHz", "the host's minimum", "the host's minimum", "the host's maximum", "+", "power", "uncore_frequency_per_node"),
    # --- kube-green
    S("kube-green", "sleep_at", "SleepInfo", "spec.sleepAt", "clock time", "none", "", "", "choice", "capacity", out=SWITCH, note="a timetable that switches workloads off, not feedback"),
    S("kube-green", "wake_up_at", "SleepInfo", "spec.wakeUpAt", "clock time", "none", "", "", "choice", "capacity", out=SWITCH, note="a timetable"),
    S("kube-green", "suspend_deployments", "SleepInfo", "spec.suspendDeployments", "on/off", "true", "false", "true", "choice", "capacity", out=SWITCH),
    # --- cluster-proportional-autoscaler (linear mode)
    S("cpa", "cores_per_replica", "cluster-proportional-autoscaler ConfigMap", "linear.coresPerReplica", "cores", 256, 32, 512, "-", "capacity"),
    S("cpa", "nodes_per_replica", "cluster-proportional-autoscaler ConfigMap", "linear.nodesPerReplica", "nodes", 16, 2, 64, "-", "capacity"),
    S("cpa", "min_replicas", "cluster-proportional-autoscaler ConfigMap", "linear.min", "count", 1, 1, 5, "+", "capacity", "hpa_min_replicas"),
    S("cpa", "max_replicas", "cluster-proportional-autoscaler ConfigMap", "linear.max", "count", "none", 2, 50, "+", "capacity", "hpa_max_replicas"),
    S("cpa", "prevent_single_point_failure", "cluster-proportional-autoscaler ConfigMap", "linear.preventSinglePointFailure", "on/off", "true", "false", "true", "choice", "capacity", out=SWITCH),
    # --- Linux CPU frequency governor (hosts with no Power Manager)
    S("linux-cpu", "scaling_governor", "cpufreq sysfs", "scaling_governor", "choice", "the host's", "powersave", "performance", "choice", "power", "frequency_governor", out=COPY, note="the Power Manager writes it on its hosts; one manager per job"),
    S("linux-cpu", "energy_performance_preference", "cpufreq sysfs", "energy_performance_preference", "choice", "the host's", "power", "performance", "choice", "power", "energy_perf_preference", out=COPY, note="the Power Manager's epp holds it"),
    S("linux-cpu", "scaling_max_freq", "cpufreq sysfs", "scaling_max_freq", "kHz", "the host's maximum", "the host's base", "the host's maximum", "+", "power", "cpufreq_max", out=COPY, note="the Power Manager's profile maximum holds it"),
    S("linux-cpu", "scaling_min_freq", "cpufreq sysfs", "scaling_min_freq", "kHz", "the host's minimum", "the host's minimum", "the host's base", "+", "power", "cpufreq_min", out=COPY, note="the Power Manager's profile minimum holds it"),
    S("scheduler-plugins", "elasticquota_max_cpu", "ElasticQuota", "spec.max.cpu", "cores", "32", "16", "64", "+", "admission", "cluster_quota", note="a batch namespace's ceiling, one per copy"),
    S("scheduler-plugins", "elasticquota_max_memory", "ElasticQuota", "spec.max.memory", "GiB", "128", "64", "256", "+", "admission", "cluster_quota", note="a batch namespace's ceiling, one per copy"),
    S("scheduler-plugins", "elasticquota_min_cpu", "ElasticQuota", "spec.min.cpu", "cores", "16", "8", "32", "+", "admission", "cluster_quota", note="a batch namespace's guarantee, one per copy"),
    S("scheduler-plugins", "elasticquota_min_memory", "ElasticQuota", "spec.min.memory", "GiB", "64", "32", "128", "+", "admission", "cluster_quota", note="a batch namespace's guarantee, one per copy"),
    S("scheduler-plugins", "podgroup_min_member", "PodGroup", "spec.minMember", "pods", "the job's", 1, "the job's", "+", "admission", out="the workload's own spec", note="a gang's own size"),
    S("scheduler-plugins", "podgroup_schedule_timeout", "PodGroup", "spec.scheduleTimeoutSeconds", "s", "the job's", 0, 600, "-", "admission", out=FAIL, note="acts only when a gang cannot be placed"),
    # --- Argo Workflows (workflow-controller-configmap, flat keys)
    S("argo", "parallelism", "workflow-controller-configmap", "parallelism", "workflows", "0 (none)", 5, "stack x 2", "+", "admission", note="how many workflows run at once, cluster-wide"),
    S("argo", "namespace_parallelism", "workflow-controller-configmap", "namespaceParallelism", "workflows", "0 (none)", 2, "stack x 2", "+", "admission", note="how many workflows run at once in one namespace"),
    S("argo", "resource_rate_limit", "workflow-controller-configmap resourceRateLimit", "limit", "pods/s", "none", 2, 50, "+", "admission", "rate_limit_token_bucket", note="how fast the controller makes pods (no limit when unset)", added=DEC25),
    S("argo", "resource_rate_burst", "workflow-controller-configmap resourceRateLimit", "burst", "pods", "none", 1, 50, "+", "admission", "rate_limit_token_bucket", note="the pods it may make at once above the rate", added=DEC25),
    # --- 25 December 2026, evening: the founder's order "only the best", one manager a job (docs/ORGANISM_V28_MAP.md).
    # The 78 settings of the managers now out as rivals are retired (their numbers kept, never reused); these 78 settings of
    # the kept managers take their place, each read in its maker's source at the version the stack pins (the field, its
    # default): Kueue v0.21.2 (apis/config/v1beta2, its release's shipped configuration), KEDA v2.21.2 (cmd/operator),
    # Kubernetes v1.37.4 (pkg/apis/autoscaling/v2/defaults.go, pkg/controller/*/config/v1alpha1/defaults.go,
    # pkg/scheduler/apis/config/v1), Karpenter v1.16.0 (pkg/operator/options, pkg/apis/v1/nodepool.go), KubeRay v1.8.0,
    # JobSet v0.13.1 and LeaderWorkerSet v1.1.0 (api/config/v1alpha1/defaults.go), Argo Workflows v4.1.8, the
    # cluster-proportional autoscaler v1.11.0, the cluster autoscaler 1.37.0 (its FAQ's flag table), vLLM v0.36.0
    # (vllm/config/scheduler.py), llm-d inference scheduler v1.1.0 (its prefix-cache affinity filter), VPA 1.8.1
    # (pkg/updater/config/config.go; VPA now applies its recommendations). A setting read only at a manager's start is
    # moved by a restart wire: the manager restarted with the new value, the old one handed back the same way.
    S("kueue", "client_qps", "Kueue Configuration", "clientConnection.qps", "qps", 300, 100, 1000, "+", "capacity", note="its release's shipped configuration (the code's own default is 1000)", added=DEC25E),
    S("kueue", "client_burst", "Kueue Configuration", "clientConnection.burst", "requests", 500, 200, 1000, "+", "capacity", note="its release's shipped configuration", added=DEC25E),
    S("kueue", "job_concurrency", "Kueue Configuration", "controller.groupKindConcurrency[Job.batch]", "workers", 5, 1, 20, "+", "admission", note="its release's shipped configuration", added=DEC25E),
    S("kueue", "workload_concurrency", "Kueue Configuration", "controller.groupKindConcurrency[Workload.kueue.x-k8s.io]", "workers", 10, 2, 40, "+", "admission", note="its release's shipped configuration", added=DEC25E),
    S("kueue", "clusterqueue_concurrency", "Kueue Configuration", "controller.groupKindConcurrency[ClusterQueue.kueue.x-k8s.io]", "workers", 5, 1, 20, "+", "admission", note="its release's shipped configuration", added=DEC25E),
    S("kueue", "localqueue_concurrency", "Kueue Configuration", "controller.groupKindConcurrency[LocalQueue.kueue.x-k8s.io]", "workers", 5, 1, 20, "+", "admission", note="its release's shipped configuration", added=DEC25E),
    S("kueue", "ray_nominal_quota_cpu", "ClusterQueue ray", "spec.resourceGroups[].flavors[].resources[cpu].nominalQuota", "cores a copy", 17, 9, 17, "+", "capacity", note="the Ray clusters' own queue (Volcano out): a Ray cluster at its largest", added=DEC25E),
    S("kueue", "ray_nominal_quota_memory", "ClusterQueue ray", "spec.resourceGroups[].flavors[].resources[memory].nominalQuota", "GiB a copy", 68, 36, 68, "+", "capacity", note="the Ray clusters' own queue", added=DEC25E),
    S("keda", "kube_api_qps", "keda-operator flag", "--kube-api-qps", "qps", 20, 10, 100, "+", "capacity", added=DEC25E),
    S("keda", "kube_api_burst", "keda-operator flag", "--kube-api-burst", "requests", 30, 15, 150, "+", "capacity", added=DEC25E),
    S("keda", "scaledobject_max_reconciles", "keda-operator env", "KEDA_SCALEDOBJECT_CTRL_MAX_RECONCILES", "workers", 5, 1, 20, "+", "admission", added=DEC25E),
    S("keda", "hpa_behavior_scale_up_period", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.policies[].periodSeconds", "s", 15, 5, 60, "-", "capacity", note="the Kubernetes default the HPA it builds inherits", added=DEC25E),
    S("keda", "hpa_behavior_scale_down_period", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleDown.policies[].periodSeconds", "s", 15, 15, 120, "+", "capacity", added=DEC25E),
    S("keda", "hpa_behavior_scale_up_pods", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.policies[Pods].value", "pods", 4, 1, 16, "+", "capacity", added=DEC25E),
    S("hpa-controller", "hpa_scale_up_window", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.stabilizationWindowSeconds", "s", 0, 0, 120, "-", "capacity", note="open on the managed clouds too (an object field, not a flag)", added=DEC25E),
    S("hpa-controller", "hpa_scale_up_pods", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.policies[Pods].value", "pods", 4, 1, 16, "+", "capacity", added=DEC25E),
    S("hpa-controller", "hpa_scale_up_percent", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.policies[Percent].value", "%", 100, 25, 400, "+", "capacity", added=DEC25E),
    S("hpa-controller", "hpa_scale_up_period", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.policies[].periodSeconds", "s", 15, 5, 60, "-", "capacity", added=DEC25E),
    S("hpa-controller", "hpa_scale_down_percent", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleDown.policies[Percent].value", "%", 100, 10, 100, "-", "capacity", added=DEC25E),
    S("hpa-controller", "hpa_scale_down_period", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleDown.policies[].periodSeconds", "s", 15, 15, 120, "+", "capacity", added=DEC25E),
    S("hpa-controller", "concurrent_hpa_syncs", "kube-controller-manager flag", "--concurrent-horizontal-pod-autoscaler-syncs", "workers", 20, 5, 50, "+", "capacity", note="the stack runs 20 (the upstream default is 5)", added=DEC25E),
    S("hpa-controller", "kube_api_qps", "kube-controller-manager flag", "--kube-api-qps", "qps", 100, 20, 300, "+", "capacity", note="the stack runs 100", added=DEC25E),
    S("hpa-controller", "kube_api_burst", "kube-controller-manager flag", "--kube-api-burst", "requests", 200, 30, 600, "+", "capacity", note="the stack runs 200", added=DEC25E),
    S("hpa-controller", "concurrent_job_syncs", "kube-controller-manager flag", "--concurrent-job-syncs", "workers", 5, 1, 20, "+", "admission", added=DEC25E),
    S("hpa-controller", "concurrent_replicaset_syncs", "kube-controller-manager flag", "--concurrent-replicaset-syncs", "workers", 5, 2, 30, "+", "capacity", added=DEC25E),
    S("hpa-controller", "concurrent_deployment_syncs", "kube-controller-manager flag", "--concurrent-deployment-syncs", "workers", 5, 2, 30, "+", "capacity", added=DEC25E),
    S("hpa-controller", "concurrent_statefulset_syncs", "kube-controller-manager flag", "--concurrent-statefulset-syncs", "workers", 5, 1, 20, "+", "capacity", added=DEC25E),
    S("hpa-controller", "concurrent_endpointslice_syncs", "kube-controller-manager flag", "--concurrent-service-endpoint-syncs", "workers", 5, 2, 30, "+", "capacity", note="how fast a new copy joins its service's traffic", added=DEC25E),
    S("kube-scheduler", "client_qps", "KubeSchedulerConfiguration", "clientConnection.qps", "qps", 50, 20, 300, "+", "capacity", added=DEC25E),
    S("kube-scheduler", "client_burst", "KubeSchedulerConfiguration", "clientConnection.burst", "requests", 100, 40, 600, "+", "capacity", added=DEC25E),
    S("kube-scheduler", "taint_toleration_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[TaintToleration].weight", "weight", 3, 0, 10, "choice", "setpoint", added=DEC25E),
    S("kube-scheduler", "node_affinity_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[NodeAffinity].weight", "weight", 2, 0, 10, "choice", "setpoint", added=DEC25E),
    S("kube-scheduler", "topology_spread_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[PodTopologySpread].weight", "weight", 2, 0, 10, "choice", "setpoint", added=DEC25E),
    S("kube-scheduler", "inter_pod_affinity_score_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[InterPodAffinity].weight", "weight", 2, 0, 10, "choice", "setpoint", note="the plugin's score weight (inter_pod_affinity_weight is its hard-affinity weight)", added=DEC25E),
    S("kube-scheduler", "image_locality_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[ImageLocality].weight", "weight", 1, 0, 10, "choice", "setpoint", added=DEC25E),
    S("kube-scheduler", "dynamic_resources_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[DynamicResources].weight", "weight", 2, 0, 10, "choice", "setpoint", note="the GPU machines (dynamic resource allocation)", added=DEC25E),
    S("karpenter", "kube_client_qps", "karpenter env", "KUBE_CLIENT_QPS", "qps", 200, 50, 1000, "+", "capacity", added=DEC25E),
    S("karpenter", "kube_client_burst", "karpenter env", "KUBE_CLIENT_BURST", "requests", 300, 100, 1500, "+", "capacity", added=DEC25E),
    S("karpenter", "budget_underutilized_nodes", "NodePool", "spec.disruption.budgets[reasons=Underutilized].nodes", "% of nodes", "none (the 10% budget holds)", 0, 20, "-", "capacity", added=DEC25E),
    S("karpenter", "budget_empty_nodes", "NodePool", "spec.disruption.budgets[reasons=Empty].nodes", "% of nodes", "none (the 10% budget holds)", 0, 30, "-", "capacity", added=DEC25E),
    S("karpenter", "instance_cpu_min", "NodePool", "spec.template.spec.requirements[instance-cpu Gt]", "cores", "none", 2, 16, "choice", "capacity", note="a choice among the stack's machine types and their prices", added=DEC25E),
    S("karpenter", "instance_cpu_max", "NodePool", "spec.template.spec.requirements[instance-cpu Lt]", "cores", "none", 8, 64, "choice", "capacity", note="a choice among the stack's machine types and their prices", added=DEC25E),
    S("cluster-autoscaler", "cores_total", "cluster-autoscaler flag", "--cores-total (max)", "cores", 320000, 64, 320000, "+", "capacity", note="on clusters we run ourselves (Google's managed autoscaler keeps its flags closed)", added=DEC25E),
    S("cluster-autoscaler", "memory_total", "cluster-autoscaler flag", "--memory-total (max)", "GiB", 6400000, 256, 6400000, "+", "capacity", added=DEC25E),
    S("cluster-autoscaler", "kube_client_qps", "cluster-autoscaler flag", "--kube-client-qps", "qps", 5, 5, 100, "+", "capacity", added=DEC25E),
    S("cluster-autoscaler", "kube_client_burst", "cluster-autoscaler flag", "--kube-client-burst", "requests", 10, 10, 200, "+", "capacity", added=DEC25E),
    S("cluster-autoscaler", "max_bulk_soft_taint_count", "cluster-autoscaler flag", "--max-bulk-soft-taint-count", "nodes", 10, 0, 50, "choice", "setpoint", added=DEC25E),
    S("cluster-autoscaler", "max_drain_parallelism", "cluster-autoscaler flag", "--max-drain-parallelism", "nodes", 1, 1, 10, "-", "capacity", added=DEC25E),
    S("cluster-autoscaler", "scale_down_non_empty_candidates_count", "cluster-autoscaler flag", "--scale-down-non-empty-candidates-count", "nodes", 30, 5, 100, "-", "capacity", added=DEC25E),
    S("cluster-autoscaler", "expendable_pods_priority_cutoff", "cluster-autoscaler flag", "--expendable-pods-priority-cutoff", "priority", -10, -100, 0, "choice", "admission", added=DEC25E),
    S("cluster-autoscaler", "scale_down_gpu_utilization_threshold", "cluster-autoscaler flag", "--scale-down-gpu-utilization-threshold", "ratio", 0.5, 0.2, 0.8, "-", "capacity", added=DEC25E),
    S("kuberay", "reconcile_concurrency", "kuberay-operator flag", "--reconcile-concurrency", "workers", 1, 1, 10, "+", "capacity", added=DEC25E),
    S("kuberay", "client_qps", "kuberay-operator flag", "--qps", "qps", 100, 20, 500, "+", "capacity", added=DEC25E),
    S("kuberay", "client_burst", "kuberay-operator flag", "--burst", "requests", 200, 50, 1000, "+", "capacity", added=DEC25E),
    S("jobset", "jobset_client_qps", "JobSet Configuration", "clientConnection.qps", "qps", 500, 100, 1000, "+", "capacity", added=DEC25E),
    S("jobset", "jobset_client_burst", "JobSet Configuration", "clientConnection.burst", "requests", 500, 100, 1000, "+", "capacity", added=DEC25E),
    S("jobset", "lws_client_qps", "LeaderWorkerSet Configuration", "clientConnection.qps", "qps", 500, 100, 1000, "+", "capacity", added=DEC25E),
    S("jobset", "lws_client_burst", "LeaderWorkerSet Configuration", "clientConnection.burst", "requests", 500, 100, 1000, "+", "capacity", added=DEC25E),
    S("argo", "workflow_workers", "workflow-controller flag", "--workflow-workers", "workers", 32, 8, 128, "+", "capacity", added=DEC25E),
    S("argo", "cron_workflow_workers", "workflow-controller flag", "--cron-workflow-workers", "workers", 8, 2, 32, "+", "admission", added=DEC25E),
    S("argo", "client_qps", "workflow-controller flag", "--qps", "qps", 20, 10, 200, "+", "capacity", added=DEC25E),
    S("argo", "client_burst", "workflow-controller flag", "--burst", "requests", 30, 15, 300, "+", "capacity", added=DEC25E),
    S("cpa", "poll_period_seconds", "cluster-proportional-autoscaler flag", "--poll-period-seconds", "s", 10, 5, 60, "-", "capacity", added=DEC25E),
    S("cpa", "include_unschedulable_nodes", "ConfigMap dns-autoscaler", "linear.includeUnschedulableNodes", "choice", "false", "false", "true", "choice", "capacity", added=DEC25E),
    S("vllm", "long_prefill_token_threshold", "vllm flag", "--long-prefill-token-threshold", "tokens", 0, 0, 8192, "choice", "admission", note="v0.36.0 SchedulerConfig, set at launch", added=DEC25E),
    S("vllm", "max_num_queued_reqs", "vllm flag", "--max-num-queued-reqs", "requests", "none (unlimited)", 64, 4096, "+", "admission", added=DEC25E),
    S("vllm", "watermark", "vllm flag", "--watermark", "ratio", 0.0, 0.0, 0.1, "-", "admission", added=DEC25E),
    S("vllm", "prefill_schedule_interval", "vllm flag", "--prefill-schedule-interval", "steps", 1, 1, 8, "choice", "admission", added=DEC25E),
    S("vllm", "cache_aware_admission_window", "vllm flag", "--cache-aware-admission-window", "requests", 0, 0, 256, "choice", "admission", added=DEC25E),
    S("vllm", "stream_interval", "vllm flag", "--stream-interval", "tokens", 1, 1, 16, "choice", "capacity", added=DEC25E),
    S("llm-d", "prefix_affinity_threshold", "EndpointPickerConfig prefix-cache affinity filter", "plugins[type=prefix-cache-affinity-filter].parameters.affinityThreshold", "score", 0.80, 0.5, 0.95, "choice", "setpoint", note="v1.1.0 DefaultConfig 0.80; each filter of the type its own (the chart's strict one at 0.99, its loose one at 0.80)", added=DEC25E),
    S("llm-d", "prefix_max_ttft_penalty_ms", "EndpointPickerConfig prefix-cache affinity filter", "plugins[type=prefix-cache-affinity-filter].parameters.maxTTFTPenaltyMs", "ms", 18000, 2000, 30000, "choice", "setpoint", note="v1.1.0 DefaultConfig 18000; the chart writes 5000", added=DEC25E),
    S("vpa", "updater_interval", "vpa-updater flag", "--updater-interval", "s", 60, 30, 600, "choice", "setpoint", note="VPA applies its recommendations (updater and admission controller)", added=DEC25E),
    S("vpa", "pod_update_threshold", "vpa-updater flag", "--pod-update-threshold", "ratio", 0.1, 0.05, 0.5, "choice", "setpoint", added=DEC25E),
    S("vpa", "eviction_tolerance", "vpa-updater flag", "--eviction-tolerance", "ratio", 0.5, 0.1, 0.5, "-", "capacity", added=DEC25E),
    S("vpa", "eviction_rate_limit", "vpa-updater flag", "--eviction-rate-limit", "pods/s", "-1 (off)", 0.1, 10, "choice", "capacity", added=DEC25E),
    S("vpa", "eviction_rate_burst", "vpa-updater flag", "--eviction-rate-burst", "pods", 1, 1, 10, "choice", "capacity", added=DEC25E),
    S("vpa", "eviction_lifetime_threshold", "vpa-updater flag", "--in-recommendation-bounds-eviction-lifetime-threshold", "h", 12, 1, 48, "+", "capacity", added=DEC25E),
    # --- 25 December 2026, late night: 25 more documented settings of the seven managers that run the organism's cluster, each kept by
    # the rule and acting on the organism's own work, each read in its maker's source at the pinned
    # version (the field and its default): Kubernetes v1.37.4 (staging/src/k8s.io/kube-scheduler/config/v1/
    # types_pluginargs.go; staging/src/k8s.io/api/autoscaling/v2/types.go, the per-direction tolerance GA in 1.37 by
    # pkg/features/kube_features.go; pkg/apis/autoscaling/v2/defaults.go), KEDA v2.21.2 (its ScaledObject carries the same
    # autoscaling/v2 behavior), VPA 1.8.1 (pkg/recommender/config/config.go, pkg/recommender/model/aggregations_config.go,
    # pkg/updater/config/config.go). 25 qualify; Karpenter, Kueue, the proportional autoscaler and metrics-server have no
    # further setting the rule keeps that acts here (MIN_VALUES_POLICY and PREFERENCE_POLICY: the organism sets no
    # minValues and no preferences; idleReplicaCount: only 0, a scale-to-zero switch). The founder's orders of
    # 25 December (late night): nothing a real stack runs leaves the organism, and no cap: all 1,385 stay and these 25 go in (1,410).
    S("kube-scheduler", "balanced_allocation_cpu_weight", "KubeSchedulerConfiguration", "profiles[].pluginConfig[NodeResourcesBalancedAllocation].args.resources[cpu].weight", "weight", 1, 1, 10, "choice", "setpoint", "scheduler_plugin_weights", added=DEC25L),
    S("kube-scheduler", "balanced_allocation_memory_weight", "KubeSchedulerConfiguration", "profiles[].pluginConfig[NodeResourcesBalancedAllocation].args.resources[memory].weight", "weight", 1, 1, 10, "choice", "setpoint", "scheduler_plugin_weights", added=DEC25L),
    S("kube-scheduler", "fit_plugin_weight", "KubeSchedulerConfiguration", "profiles[].plugins.multiPoint.enabled[NodeResourcesFit].weight", "weight", 1, 1, 10, "choice", "setpoint", "scheduler_plugin_weights", note="the plugin's score weight (fit_cpu_weight and fit_memory_weight weigh its resources)", added=DEC25L),
    S("hpa-controller", "hpa_scale_up_tolerance", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.tolerance", "ratio", "0.1 (the controller's)", 0.02, 0.3, "-", "capacity", "hpa_tolerance", note="GA in Kubernetes 1.37; unset, the controller's one tolerance holds both ways", added=DEC25L),
    S("hpa-controller", "hpa_scale_down_tolerance", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleDown.tolerance", "ratio", "0.1 (the controller's)", 0.02, 0.3, "+", "capacity", "hpa_tolerance", added=DEC25L),
    S("hpa-controller", "hpa_scale_up_select_policy", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleUp.selectPolicy", "choice", "Max", "Max", "Min", "choice", "capacity", "hpa_scaling_rate_policies", note="which of its policies wins: the largest change or the smallest (Disabled, the switch, never)", added=DEC25L),
    S("hpa-controller", "hpa_scale_down_select_policy", "HorizontalPodAutoscaler (every scaled service's)", "spec.behavior.scaleDown.selectPolicy", "choice", "Max", "Max", "Min", "choice", "capacity", "hpa_scaling_rate_policies", added=DEC25L),
    S("keda", "hpa_behavior_scale_up_tolerance", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.tolerance", "ratio", "0.1 (the controller's)", 0.02, 0.3, "-", "capacity", "hpa_tolerance", added=DEC25L),
    S("keda", "hpa_behavior_scale_down_tolerance", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleDown.tolerance", "ratio", "0.1 (the controller's)", 0.02, 0.3, "+", "capacity", "hpa_tolerance", added=DEC25L),
    S("keda", "hpa_behavior_scale_up_select_policy", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleUp.selectPolicy", "choice", "Max", "Max", "Min", "choice", "capacity", "hpa_scaling_rate_policies", added=DEC25L),
    S("keda", "hpa_behavior_scale_down_select_policy", "ScaledObject", "spec.advanced.horizontalPodAutoscalerConfig.behavior.scaleDown.selectPolicy", "choice", "Max", "Max", "Min", "choice", "capacity", "hpa_scaling_rate_policies", added=DEC25L),
    S("vpa", "target_memory_percentile", "vpa-recommender flag", "--target-memory-percentile", "ratio", 0.9, 0.5, 0.99, "+", "capacity", "vpa_minmax_allowed_resources", added=DEC25L),
    S("vpa", "lower_bound_cpu_percentile", "vpa-recommender flag", "--recommendation-lower-bound-cpu-percentile", "ratio", 0.5, 0.1, 0.9, "+", "capacity", note="below its lower bound a pod is evicted to grow", added=DEC25L),
    S("vpa", "upper_bound_cpu_percentile", "vpa-recommender flag", "--recommendation-upper-bound-cpu-percentile", "ratio", 0.95, 0.9, 0.99, "+", "capacity", note="above its upper bound a pod is evicted to shrink", added=DEC25L),
    S("vpa", "confidence_interval_cpu", "vpa-recommender flag", "--confidence-interval-cpu", "h", 24, 1, 72, "choice", "setpoint", added=DEC25L),
    S("vpa", "lower_bound_memory_percentile", "vpa-recommender flag", "--recommendation-lower-bound-memory-percentile", "ratio", 0.5, 0.1, 0.9, "+", "capacity", added=DEC25L),
    S("vpa", "upper_bound_memory_percentile", "vpa-recommender flag", "--recommendation-upper-bound-memory-percentile", "ratio", 0.95, 0.9, 0.99, "+", "capacity", added=DEC25L),
    S("vpa", "confidence_interval_memory", "vpa-recommender flag", "--confidence-interval-memory", "h", 24, 1, 72, "choice", "setpoint", added=DEC25L),
    S("vpa", "round_cpu_millicores", "vpa-recommender flag", "--round-cpu-millicores", "m", 1, 1, 100, "+", "capacity", note="every recommendation rounded up to a multiple", added=DEC25L),
    S("vpa", "round_memory_bytes", "vpa-recommender flag", "--round-memory-bytes", "bytes", 1, 1, 67108864, "+", "capacity", added=DEC25L),
    S("vpa", "max_allowed_cpu", "vpa-recommender flag", "--container-recommendation-max-allowed-cpu", "cores", "none (no cap)", 1, 32, "+", "capacity", "vpa_minmax_allowed_resources", note="a VPA object's own maximum takes precedence", added=DEC25L),
    S("vpa", "max_allowed_memory", "vpa-recommender flag", "--container-recommendation-max-allowed-memory", "GiB", "none (no cap)", 2, 128, "+", "capacity", "vpa_minmax_allowed_resources", added=DEC25L),
    S("vpa", "memory_aggregation_interval_count", "vpa-recommender flag", "--memory-aggregation-interval-count", "intervals", 8, 1, 16, "choice", "setpoint", note="the memory peak window is this count of aggregation intervals", added=DEC25L),
    S("vpa", "update_worker_count", "vpa-recommender flag", "--update-worker-count", "workers", 10, 2, 40, "+", "capacity", added=DEC25L),
    S("vpa", "updater_min_replicas", "vpa-updater flag", "--min-replicas", "replicas", 2, 1, 5, "choice", "capacity", note="a workload with fewer replicas is never evicted to apply a recommendation", added=DEC25L),
    # --- 25 December 2026, later that night: the departments found and not yet added (the founder's order), each read in
    # its maker's source at the pinned version. The API server's own limits (Kubernetes v1.37.4: the suggested priority
    # levels in staging/src/k8s.io/apiserver/pkg/apis/flowcontrol/bootstrap/default.go; the in-flight limits in
    # staging/src/k8s.io/apiserver/pkg/server/config.go): the levels that carry the controllers' and the managers' own
    # requests. The API server keeps its suggested levels as written unless a level carries the annotation
    # apf.kubernetes.io/autoupdate-spec "false": the wire sets it while the level is away from native and takes it off on
    # the hand-back. A level is open on the managed clouds (an API object); the in-flight limits only where the operator
    # runs the API server. On the GitHub cluster the managers run as local processes under its admin identity, which the
    # levels exempt: there they act on what reaches the API server as a workload. The leader-election, system and
    # node-high levels are failure and heartbeat traffic (a); exempt and catch-all are fixed by the API server.
    S("apf", "workload_high_concurrency_shares", "PriorityLevelConfiguration workload-high", "spec.limited.nominalConcurrencyShares", "shares", 40, 20, 80, "+", "admission", note="its share of the server's concurrency", added=DEC25M),
    S("apf", "workload_high_lendable_percent", "PriorityLevelConfiguration workload-high", "spec.limited.lendablePercent", "%", 50, 0, 100, "choice", "admission", note="the share of its seats other levels may borrow", added=DEC25M),
    S("apf", "workload_high_borrowing_limit_percent", "PriorityLevelConfiguration workload-high", "spec.limited.borrowingLimitPercent", "%", "not set (no limit)", 0, 200, "+", "admission", added=DEC25M),
    S("apf", "workload_high_queues", "PriorityLevelConfiguration workload-high", "spec.limited.limitResponse.queuing.queues", "queues", 128, 64, 256, "+", "admission", added=DEC25M),
    S("apf", "workload_high_hand_size", "PriorityLevelConfiguration workload-high", "spec.limited.limitResponse.queuing.handSize", "queues", 6, 2, 7, "choice", "placement", note="shuffle sharding: how many queues a flow may land in; at most 7, so that with up to 256 queues ceil(log2(queues) x handSize) stays within the API server's 60 bits (staging/src/k8s.io/apiserver/pkg/util/shufflesharding, MaxHashBits; pkg/apis/flowcontrol/validation)", added=DEC25M),
    S("apf", "workload_high_queue_length_limit", "PriorityLevelConfiguration workload-high", "spec.limited.limitResponse.queuing.queueLengthLimit", "requests", 50, 25, 200, "+", "admission", added=DEC25M),
    S("apf", "workload_low_concurrency_shares", "PriorityLevelConfiguration workload-low", "spec.limited.nominalConcurrencyShares", "shares", 100, 50, 200, "+", "admission", note="its share of the server's concurrency", added=DEC25M),
    S("apf", "workload_low_lendable_percent", "PriorityLevelConfiguration workload-low", "spec.limited.lendablePercent", "%", 90, 0, 100, "choice", "admission", note="the share of its seats other levels may borrow", added=DEC25M),
    S("apf", "workload_low_borrowing_limit_percent", "PriorityLevelConfiguration workload-low", "spec.limited.borrowingLimitPercent", "%", "not set (no limit)", 0, 200, "+", "admission", added=DEC25M),
    S("apf", "workload_low_queues", "PriorityLevelConfiguration workload-low", "spec.limited.limitResponse.queuing.queues", "queues", 128, 64, 256, "+", "admission", added=DEC25M),
    S("apf", "workload_low_hand_size", "PriorityLevelConfiguration workload-low", "spec.limited.limitResponse.queuing.handSize", "queues", 6, 2, 7, "choice", "placement", note="shuffle sharding: how many queues a flow may land in; at most 7, so that with up to 256 queues ceil(log2(queues) x handSize) stays within the API server's 60 bits (staging/src/k8s.io/apiserver/pkg/util/shufflesharding, MaxHashBits; pkg/apis/flowcontrol/validation)", added=DEC25M),
    S("apf", "workload_low_queue_length_limit", "PriorityLevelConfiguration workload-low", "spec.limited.limitResponse.queuing.queueLengthLimit", "requests", 50, 25, 200, "+", "admission", added=DEC25M),
    S("apf", "global_default_concurrency_shares", "PriorityLevelConfiguration global-default", "spec.limited.nominalConcurrencyShares", "shares", 20, 10, 40, "+", "admission", note="its share of the server's concurrency", added=DEC25M),
    S("apf", "global_default_lendable_percent", "PriorityLevelConfiguration global-default", "spec.limited.lendablePercent", "%", 50, 0, 100, "choice", "admission", note="the share of its seats other levels may borrow", added=DEC25M),
    S("apf", "global_default_borrowing_limit_percent", "PriorityLevelConfiguration global-default", "spec.limited.borrowingLimitPercent", "%", "not set (no limit)", 0, 200, "+", "admission", added=DEC25M),
    S("apf", "global_default_queues", "PriorityLevelConfiguration global-default", "spec.limited.limitResponse.queuing.queues", "queues", 128, 64, 256, "+", "admission", added=DEC25M),
    S("apf", "global_default_hand_size", "PriorityLevelConfiguration global-default", "spec.limited.limitResponse.queuing.handSize", "queues", 6, 2, 7, "choice", "placement", note="shuffle sharding: how many queues a flow may land in; at most 7, so that with up to 256 queues ceil(log2(queues) x handSize) stays within the API server's 60 bits (staging/src/k8s.io/apiserver/pkg/util/shufflesharding, MaxHashBits; pkg/apis/flowcontrol/validation)", added=DEC25M),
    S("apf", "global_default_queue_length_limit", "PriorityLevelConfiguration global-default", "spec.limited.limitResponse.queuing.queueLengthLimit", "requests", 50, 25, 200, "+", "admission", added=DEC25M),
    S("apf", "max_requests_inflight", "kube-apiserver flag", "--max-requests-inflight", "requests", 400, 200, 1600, "+", "capacity", note="with --max-mutating-requests-inflight, the server's whole concurrency under the priority levels; only where the operator runs the API server", added=DEC25M),
    S("apf", "max_mutating_requests_inflight", "kube-apiserver flag", "--max-mutating-requests-inflight", "requests", 200, 100, 800, "+", "capacity", added=DEC25M),
    # The kubelet (Kubernetes v1.37.4: staging/src/k8s.io/kubelet/config/v1beta1/types.go, pkg/kubelet/apis/config/v1beta1/
    # defaults.go): every machine's own manager. On the clouds it is written through the node pool's kubelet settings
    # (Karpenter's NodeClass kubelet section on AWS and Azure; the node system configuration on Google); on a machine the
    # operator runs, through its configuration file. The GitHub cluster's KWOK machines have no kubelet. Eviction
    # thresholds, image clean-up, log size and shutdown grace are failure or housekeeping (a); the CFS quota switch and
    # serialized pulls are switches (c).
    S("kubelet", "max_pods", "KubeletConfiguration", "maxPods", "pods", 110, 32, 250, "+", "capacity", added=DEC25M),
    S("kubelet", "pods_per_core", "KubeletConfiguration", "podsPerCore", "pods", "0 (no limit)", 4, 32, "+", "capacity", added=DEC25M),
    S("kubelet", "kube_reserved_cpu", "KubeletConfiguration", "kubeReserved.cpu", "cores", "not set", 0.05, 1, "-", "capacity", note="reserved for the node's own daemons; less reserved, more for pods", added=DEC25M),
    S("kubelet", "kube_reserved_memory", "KubeletConfiguration", "kubeReserved.memory", "GiB", "not set", 0.25, 4, "-", "capacity", added=DEC25M),
    S("kubelet", "system_reserved_cpu", "KubeletConfiguration", "systemReserved.cpu", "cores", "not set", 0.05, 1, "-", "capacity", added=DEC25M),
    S("kubelet", "system_reserved_memory", "KubeletConfiguration", "systemReserved.memory", "GiB", "not set", 0.25, 4, "-", "capacity", added=DEC25M),
    S("kubelet", "cpu_manager_policy", "KubeletConfiguration", "cpuManagerPolicy", "choice", "none", "none", "static", "choice", "placement", note="static gives a guaranteed pod whole cores of its own", added=DEC25M),
    S("kubelet", "cpu_manager_reconcile_period", "KubeletConfiguration", "cpuManagerReconcilePeriod", "s", 10, 2, 60, "-", "setpoint", added=DEC25M),
    S("kubelet", "memory_manager_policy", "KubeletConfiguration", "memoryManagerPolicy", "choice", "None", "None", "Static", "choice", "placement", added=DEC25M),
    S("kubelet", "topology_manager_policy", "KubeletConfiguration", "topologyManagerPolicy", "choice", "none", "none", "single-numa-node", "choice", "placement", note="none, best-effort, restricted or single-numa-node", added=DEC25M),
    S("kubelet", "topology_manager_scope", "KubeletConfiguration", "topologyManagerScope", "choice", "container", "container", "pod", "choice", "placement", added=DEC25M),
    S("kubelet", "cpu_cfs_quota_period", "KubeletConfiguration", "cpuCFSQuotaPeriod", "ms", 100, 10, 200, "choice", "capacity", note="the window a container's CPU limit is enforced over", added=DEC25M),
    S("kubelet", "max_parallel_image_pulls", "KubeletConfiguration", "maxParallelImagePulls", "pulls", "not set (one at a time)", 2, 16, "+", "capacity", note="how fast a new machine takes its pods", added=DEC25M),
    S("kubelet", "registry_pull_qps", "KubeletConfiguration", "registryPullQPS", "qps", 5, 2, 50, "+", "capacity", added=DEC25M),
    S("kubelet", "registry_burst", "KubeletConfiguration", "registryBurst", "pulls", 10, 5, 100, "+", "capacity", added=DEC25M),
    S("kubelet", "kube_api_qps", "KubeletConfiguration", "kubeAPIQPS", "qps", 50, 20, 200, "+", "capacity", added=DEC25M),
    S("kubelet", "kube_api_burst", "KubeletConfiguration", "kubeAPIBurst", "requests", 100, 40, 400, "+", "capacity", added=DEC25M),
    S("kubelet", "sync_frequency", "KubeletConfiguration", "syncFrequency", "s", 60, 10, 300, "-", "setpoint", note="how often it brings its pods to their spec", added=DEC25M),
    # CoreDNS v1.15.0 (plugin/cache, plugin/forward and plugin/kubernetes, their README and setup.go): the cluster's DNS
    # server; the native values are kubeadm's own Corefile (cache 30, forward with max_concurrent 1000, kubernetes ttl
    # 30). Each setting is named plugin[.directive]#position in the Corefile (omni_v28/wires.py corefile_*): "cache.denial#1"
    # is the second argument of the denial line in the cache block; what the Corefile does not write is CoreDNS's own value
    # (v28/corefile_defaults_v28.csv); kubeadm's cache block keeps cluster names out of the cache (disable success and
    # denial cluster.local), so its sizes and TTLs govern answers from outside the cluster. Every service lookup of every
    # app passes through it. serve_stale, servfail and health_check are failure (a);
    # loadbalance is a switch (c). Its replicas are the proportional autoscaler's. On real machines (the GitHub
    # cluster's DNS pods are KWOK's).
    S("coredns", "cache_ttl", "ConfigMap kube-system/coredns Corefile", "cache#0", "s", 30, 10, 300, "+", "capacity", note="longer cached answers, fewer lookups upstream", added=DEC25M),
    S("coredns", "cache_success_capacity", "ConfigMap kube-system/coredns Corefile", "cache.success#0", "answers", 10000, 2000, 100000, "+", "capacity", added=DEC25M),
    S("coredns", "cache_denial_capacity", "ConfigMap kube-system/coredns Corefile", "cache.denial#0", "answers", 10000, 2000, 100000, "+", "capacity", added=DEC25M),
    S("coredns", "cache_min_ttl", "ConfigMap kube-system/coredns Corefile", "cache.success#2", "s", 5, 1, 60, "+", "capacity", added=DEC25M),
    S("coredns", "prefetch_amount", "ConfigMap kube-system/coredns Corefile", "cache.prefetch#0", "queries", "not set (off)", 2, 20, "-", "capacity", note="popular answers refreshed before they expire", added=DEC25M),
    S("coredns", "prefetch_percentage", "ConfigMap kube-system/coredns Corefile", "cache.prefetch#2", "%", 10, 10, 90, "+", "capacity", added=DEC25M),
    S("coredns", "forward_max_concurrent", "ConfigMap kube-system/coredns Corefile", "forward.max_concurrent#0", "queries", 1000, 250, 5000, "+", "admission", note="above it a query is refused", added=DEC25M),
    S("coredns", "forward_policy", "ConfigMap kube-system/coredns Corefile", "forward.policy#0", "choice", "random", "random", "round_robin", "choice", "placement", note="random, round_robin or sequential", added=DEC25M),
    S("coredns", "forward_expire", "ConfigMap kube-system/coredns Corefile", "forward.expire#0", "s", 10, 5, 60, "+", "capacity", note="how long an upstream connection is kept for reuse", added=DEC25M),
    S("coredns", "kubernetes_ttl", "ConfigMap kube-system/coredns Corefile", "kubernetes.ttl#0", "s", 30, 5, 300, "+", "capacity", note="the plugin's own default is 5; kubeadm writes 30", added=DEC25M),
    S("coredns", "cache_denial_ttl", "ConfigMap kube-system/coredns Corefile", "cache.denial#1", "s", 30, 10, 3600, "+", "capacity", note="the cache line's TTL where no denial line gives one (kubeadm writes cache 30), else 1800", added=DEC25M),
    # Envoy Gateway v1.10.1 (api/v1alpha1: circuitbreaker_types.go, loadbalancer_types.go, connection_types.go,
    # shared_types.go; internal/xds/translator/cluster.go: no load balancer set means LeastRequest): the front door, in
    # front of the apps. Retries, retry budgets, timeouts and health checks are failure (a). On real machines (no
    # traffic flows through the GitHub cluster's KWOK machines).
    S("envoy-gateway", "max_connections", "BackendTrafficPolicy", "spec.circuitBreaker.maxConnections", "connections", 1024, 256, 8192, "+", "admission", added=DEC25M),
    S("envoy-gateway", "max_pending_requests", "BackendTrafficPolicy", "spec.circuitBreaker.maxPendingRequests", "requests", 1024, 256, 8192, "+", "admission", added=DEC25M),
    S("envoy-gateway", "max_parallel_requests", "BackendTrafficPolicy", "spec.circuitBreaker.maxParallelRequests", "requests", 1024, 256, 8192, "+", "admission", added=DEC25M),
    S("envoy-gateway", "max_requests_per_connection", "BackendTrafficPolicy", "spec.circuitBreaker.maxRequestsPerConnection", "requests", "not set (unlimited)", 100, 10000, "choice", "capacity", added=DEC25M),
    S("envoy-gateway", "per_endpoint_max_connections", "BackendTrafficPolicy", "spec.circuitBreaker.perEndpoint.maxConnections", "connections", 1024, 64, 8192, "+", "admission", added=DEC25M),
    S("envoy-gateway", "load_balancer_type", "BackendTrafficPolicy", "spec.loadBalancer.type", "choice", "LeastRequest", "LeastRequest", "RoundRobin", "choice", "placement", note="LeastRequest, RoundRobin, Random or ConsistentHash", added=DEC25M),
    S("envoy-gateway", "slow_start_window", "BackendTrafficPolicy", "spec.loadBalancer.slowStart.window", "s", "not set (off)", 5, 120, "choice", "setpoint", note="a new pod's share of traffic ramped over the window", added=DEC25M),
    S("envoy-gateway", "local_rate_limit_requests", "BackendTrafficPolicy", "spec.rateLimit.local.rules[].limit.requests", "requests a unit", "not set (no limit)", 100, 100000, "+", "admission", added=DEC25M),
    S("envoy-gateway", "client_connection_limit", "ClientTrafficPolicy", "spec.connection.connectionLimit.value", "connections", "not set (no limit)", 100, 100000, "+", "admission", added=DEC25M),
    S("envoy-gateway", "client_buffer_limit", "ClientTrafficPolicy", "spec.connection.bufferLimit", "KiB", "not set (Envoy's 32)", 16, 1024, "+", "capacity", added=DEC25M),
    S("envoy-gateway", "http2_max_concurrent_streams", "ClientTrafficPolicy", "spec.http2.maxConcurrentStreams", "streams", 100, 50, 1000, "+", "capacity", added=DEC25M),
    S("envoy-gateway", "proxy_replicas", "EnvoyProxy", "spec.provider.kubernetes.envoyDeployment.replicas", "replicas", 1, 1, 10, "+", "capacity", note="the proxy fleet's size when no autoscaler owns it", added=DEC25M),
    # Istio 1.32.2 (istio/api networking/v1alpha3/destination_rule.proto at 1.32.2; istio/istio pilot/pkg/features/tuning.go):
    # traffic between the services. Outlier detection, retries, connect timeouts and TCP keepalive are failure (a); the
    # EDS debounce is a switch (c); istiod's replicas are its autoscaler's. On real machines (no traffic flows through the
    # GitHub cluster's KWOK machines).
    S("istio", "tcp_max_connections", "DestinationRule", "spec.trafficPolicy.connectionPool.tcp.maxConnections", "connections", "not set (2^32-1)", 100, 100000, "+", "admission", added=DEC25M),
    S("istio", "http1_max_pending_requests", "DestinationRule", "spec.trafficPolicy.connectionPool.http.http1MaxPendingRequests", "requests", "not set (2^32-1)", 100, 100000, "+", "admission", added=DEC25M),
    S("istio", "http2_max_requests", "DestinationRule", "spec.trafficPolicy.connectionPool.http.http2MaxRequests", "requests", "not set (2^32-1)", 100, 100000, "+", "admission", added=DEC25M),
    S("istio", "max_requests_per_connection", "DestinationRule", "spec.trafficPolicy.connectionPool.http.maxRequestsPerConnection", "requests", "0 (unlimited)", 10, 10000, "choice", "capacity", added=DEC25M),
    S("istio", "http_idle_timeout", "DestinationRule", "spec.trafficPolicy.connectionPool.http.idleTimeout", "s", 3600, 60, 7200, "+", "capacity", note="how long an idle connection is kept for reuse", added=DEC25M),
    S("istio", "h2_upgrade_policy", "DestinationRule", "spec.trafficPolicy.connectionPool.http.h2UpgradePolicy", "choice", "DEFAULT", "DO_NOT_UPGRADE", "UPGRADE", "choice", "capacity", added=DEC25M),
    S("istio", "max_concurrent_streams", "DestinationRule", "spec.trafficPolicy.connectionPool.http.maxConcurrentStreams", "streams", "not set (2^31-1)", 100, 10000, "+", "capacity", added=DEC25M),
    S("istio", "load_balancer", "DestinationRule", "spec.trafficPolicy.loadBalancer.simple", "choice", "UNSPECIFIED (Istio picks LEAST_REQUEST)", "LEAST_REQUEST", "ROUND_ROBIN", "choice", "placement", note="LEAST_REQUEST, ROUND_ROBIN or RANDOM", added=DEC25M),
    S("istio", "warmup_duration", "DestinationRule", "spec.trafficPolicy.loadBalancer.warmup.duration", "s", "not set (off)", 5, 120, "choice", "setpoint", note="a new pod's share of traffic ramped over the span (Istio 1.32: warmupDurationSecs is its deprecated form, never set beside it)", added=DEC25M),
    S("istio", "warmup_aggression", "DestinationRule", "spec.trafficPolicy.loadBalancer.warmup.aggression", "ratio", 1.0, 0.5, 3.0, "choice", "setpoint", note="moved only where the operator set warmup.duration, which Istio requires beside it (v28/wire_needs_v28.csv)", added=DEC25M),
    S("istio", "pilot_push_throttle", "istiod env", "PILOT_PUSH_THROTTLE", "pushes", "0 (sized by istiod's cores)", 10, 500, "+", "capacity", note="concurrent configuration pushes to the proxies", added=DEC25M),
    S("istio", "pilot_max_requests_per_second", "istiod env", "PILOT_MAX_REQUESTS_PER_SECOND", "requests/s", "0 (sized by istiod's cores)", 25, 500, "+", "capacity", added=DEC25M),
    S("istio", "pilot_debounce_after", "istiod env", "PILOT_DEBOUNCE_AFTER", "ms", 100, 10, 1000, "-", "setpoint", note="the quiet a change waits for before it is pushed", added=DEC25M),
    S("istio", "pilot_debounce_max", "istiod env", "PILOT_DEBOUNCE_MAX", "s", 10, 1, 30, "-", "setpoint", added=DEC25M),
    # CloudNativePG v1.31.0 (api/v1/cluster_types.go, api/v1/pooler_types.go, pkg/postgres/configuration.go: it sets
    # max_parallel_workers and max_worker_processes to 32 and leaves the rest to PostgreSQL), PostgreSQL 19.0, its default
    # image (src/backend/utils/misc/postgresql.conf.sample at REL_19_0), and PgBouncer 1.26.2 (doc/config.md): the
    # database, its own manager and its connection pooler, the data stores of the v22 to v26 receipts. Out, with their
    # reasons: synchronous_commit and the pool mode (they change what the data or the application may rely on: never
    # moved); huge_pages (a switch, c); timeouts (failure, a). The resources of its pods are VPA's (d). On real machines.
    S("cloudnative-pg", "instances", "Cluster", "spec.instances", "instances", 1, 1, 5, "+", "capacity", note="a primary and its replicas; the read service spreads over them", added=DEC25M),
    S("cloudnative-pg", "pg_max_connections", "Cluster spec.postgresql.parameters", "max_connections", "connections", 100, 50, 1000, "+", "admission", note="a change restarts the instances, rolling, by CloudNativePG", added=DEC25M),
    S("cloudnative-pg", "pg_shared_buffers", "Cluster spec.postgresql.parameters", "shared_buffers", "memory", "128MB", "128MB", "8GB", "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_work_mem", "Cluster spec.postgresql.parameters", "work_mem", "memory", "4MB", "1MB", "256MB", "+", "capacity", note="per sort or hash, per query", added=DEC25M),
    S("cloudnative-pg", "pg_maintenance_work_mem", "Cluster spec.postgresql.parameters", "maintenance_work_mem", "memory", "64MB", "16MB", "2GB", "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_effective_cache_size", "Cluster spec.postgresql.parameters", "effective_cache_size", "memory", "4GB", "1GB", "64GB", "choice", "setpoint", note="the planner's estimate of the cache", added=DEC25M),
    S("cloudnative-pg", "pg_max_parallel_workers_per_gather", "Cluster spec.postgresql.parameters", "max_parallel_workers_per_gather", "workers", 2, 0, 8, "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_max_parallel_workers", "Cluster spec.postgresql.parameters", "max_parallel_workers", "workers", 32, 4, 64, "+", "capacity", note="CloudNativePG's default", added=DEC25M),
    S("cloudnative-pg", "pg_max_worker_processes", "Cluster spec.postgresql.parameters", "max_worker_processes", "workers", 32, 8, 64, "+", "capacity", note="CloudNativePG's default; a change restarts", added=DEC25M),
    S("cloudnative-pg", "pg_max_parallel_maintenance_workers", "Cluster spec.postgresql.parameters", "max_parallel_maintenance_workers", "workers", 2, 0, 8, "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_random_page_cost", "Cluster spec.postgresql.parameters", "random_page_cost", "cost", 4.0, 1.1, 4.0, "choice", "setpoint", note="the planner's price of a random read", added=DEC25M),
    S("cloudnative-pg", "pg_effective_io_concurrency", "Cluster spec.postgresql.parameters", "effective_io_concurrency", "requests", 16, 1, 1000, "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_checkpoint_completion_target", "Cluster spec.postgresql.parameters", "checkpoint_completion_target", "ratio", 0.9, 0.5, 0.95, "choice", "setpoint", added=DEC25M),
    S("cloudnative-pg", "pg_max_wal_size", "Cluster spec.postgresql.parameters", "max_wal_size", "size", "1GB", "512MB", "16GB", "+", "capacity", note="fewer checkpoints under write load", added=DEC25M),
    S("cloudnative-pg", "pg_min_wal_size", "Cluster spec.postgresql.parameters", "min_wal_size", "size", "80MB", "32MB", "4GB", "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_wal_buffers", "Cluster spec.postgresql.parameters", "wal_buffers", "memory", "-1 (from shared_buffers)", "1MB", "64MB", "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_autovacuum_max_workers", "Cluster spec.postgresql.parameters", "autovacuum_max_workers", "workers", 3, 1, 10, "choice", "capacity", note="background clean-up competing for the cores", added=DEC25M),
    S("cloudnative-pg", "pg_autovacuum_naptime", "Cluster spec.postgresql.parameters", "autovacuum_naptime", "s", "1min", "10s", "10min", "choice", "setpoint", added=DEC25M),
    S("cloudnative-pg", "pg_temp_buffers", "Cluster spec.postgresql.parameters", "temp_buffers", "memory", "8MB", "1MB", "256MB", "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pg_commit_delay", "Cluster spec.postgresql.parameters", "commit_delay", "us", 0, 0, 1000, "choice", "capacity", note="group commit: commits gathered over the delay", added=DEC25M),
    S("cloudnative-pg", "pooler_instances", "Pooler", "spec.instances", "instances", 1, 1, 10, "+", "capacity", note="the PgBouncer pods in front of the database", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_default_pool_size", "Pooler spec.pgbouncer.parameters", "default_pool_size", "connections", 20, 5, 200, "+", "capacity", note="server connections a database and user pair holds", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_max_client_conn", "Pooler spec.pgbouncer.parameters", "max_client_conn", "connections", 100, 50, 10000, "+", "admission", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_min_pool_size", "Pooler spec.pgbouncer.parameters", "min_pool_size", "connections", "0 (off)", 1, 50, "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_reserve_pool_size", "Pooler spec.pgbouncer.parameters", "reserve_pool_size", "connections", "0 (off)", 1, 50, "+", "capacity", note="extra connections for a pool that waits", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_reserve_pool_timeout", "Pooler spec.pgbouncer.parameters", "reserve_pool_timeout", "s", 5.0, 1.0, 30.0, "-", "setpoint", note="how long a client waits before the reserve opens", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_max_db_connections", "Pooler spec.pgbouncer.parameters", "max_db_connections", "connections", "0 (unlimited)", 10, 1000, "+", "admission", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_server_idle_timeout", "Pooler spec.pgbouncer.parameters", "server_idle_timeout", "s", 600.0, 60.0, 3600.0, "+", "capacity", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_server_lifetime", "Pooler spec.pgbouncer.parameters", "server_lifetime", "s", 3600.0, 600.0, 86400.0, "choice", "capacity", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_max_prepared_statements", "Pooler spec.pgbouncer.parameters", "max_prepared_statements", "statements", 200, 0, 1000, "+", "capacity", added=DEC25M),
    # Strimzi 1.4.0 (kafka-versions.yaml: Kafka 4.4.0 its default) and Apache Kafka 4.4.0 (server-common ServerConfigs.java
    # and ServerLogConfigs.java, server SocketServerConfigs.java and ReplicationConfigs.java): the message queue of the
    # OpenMessaging load, its brokers and their threads. Out, with their reasons: the log flush settings (they decide what
    # survives a crash: never moved); num.partitions (the workload's own topics); the recovery threads (start-up, e);
    # socket.request.max.bytes (a refusal limit, a). On real machines.
    S("strimzi", "kafka_num_io_threads", "Kafka spec.kafka.config", "{num.io.threads}", "threads", 8, 4, 32, "+", "capacity", note="the threads that serve requests from disk", added=DEC25M),
    S("strimzi", "kafka_num_network_threads", "Kafka spec.kafka.config", "{num.network.threads}", "threads", 3, 2, 16, "+", "capacity", added=DEC25M),
    S("strimzi", "kafka_queued_max_requests", "Kafka spec.kafka.config", "{queued.max.requests}", "requests", 500, 250, 5000, "+", "admission", added=DEC25M),
    S("strimzi", "kafka_num_replica_fetchers", "Kafka spec.kafka.config", "{num.replica.fetchers}", "threads", 1, 1, 8, "+", "capacity", added=DEC25M),
    S("strimzi", "kafka_background_threads", "Kafka spec.kafka.config", "{background.threads}", "threads", 10, 4, 32, "choice", "capacity", added=DEC25M),
    S("strimzi", "kafka_socket_send_buffer_bytes", "Kafka spec.kafka.config", "{socket.send.buffer.bytes}", "bytes", 102400, 65536, 1048576, "+", "capacity", added=DEC25M),
    S("strimzi", "kafka_socket_receive_buffer_bytes", "Kafka spec.kafka.config", "{socket.receive.buffer.bytes}", "bytes", 102400, 65536, 1048576, "+", "capacity", added=DEC25M),
    S("strimzi", "kafka_replica_fetch_max_bytes", "Kafka spec.kafka.config", "{replica.fetch.max.bytes}", "bytes", 1048576, 524288, 16777216, "+", "capacity", added=DEC25M),
    S("strimzi", "kafka_replica_fetch_wait_max_ms", "Kafka spec.kafka.config", "{replica.fetch.wait.max.ms}", "ms", 500, 100, 1000, "choice", "setpoint", added=DEC25M),
    S("strimzi", "kafka_compression_type", "Kafka spec.kafka.config", "{compression.type}", "choice", "producer", "producer", "zstd", "choice", "capacity", note="producer, lz4 or zstd: disk and network against the cores", added=DEC25M),
    S("strimzi", "node_pool_replicas", "KafkaNodePool", "spec.replicas", "brokers", "as the operator set it", 3, 9, "+", "capacity", note="the brokers of a node pool; Strimzi moves partitions with Cruise Control when they change", added=DEC25M),
    # Valkey 9.2.2 (src/config.c: each setting's default and limits; every one below is changed live with CONFIG SET and
    # handed back the same way): the cache the memtier load drives. Out, with their reasons: maxmemory and
    # maxmemory-policy (they decide what data survives or whether a write fails: never moved); maxmemory-clients (it
    # disconnects clients, a); repl-backlog-size (resynchronising after a break, a); tcp-backlog (start-up, e). On real
    # machines.
    S("valkey", "io_threads", "valkey CONFIG SET (valkey.conf)", "io-threads", "threads", 1, 1, 8, "+", "capacity", note="single-threaded by default", added=DEC25M),
    S("valkey", "prefetch_batch_max_size", "valkey CONFIG SET (valkey.conf)", "prefetch-batch-max-size", "keys", 16, 0, 128, "choice", "capacity", added=DEC25M),
    S("valkey", "hz", "valkey CONFIG SET (valkey.conf)", "hz", "per second", 10, 1, 100, "choice", "setpoint", note="how often its background work runs", added=DEC25M),
    S("valkey", "active_expire_effort", "valkey CONFIG SET (valkey.conf)", "active-expire-effort", "effort", 1, 1, 10, "choice", "capacity", added=DEC25M),
    S("valkey", "maxclients", "valkey CONFIG SET (valkey.conf)", "maxclients", "clients", 10000, 1000, 100000, "+", "admission", added=DEC25M),
    S("valkey", "timeout", "valkey CONFIG SET (valkey.conf)", "timeout", "s", "0 (none)", 60, 3600, "choice", "capacity", note="an idle client's connection closed after it; 0 (Valkey's own) never closes one, and a step from it would start closing them, so it moves only where the operator set a timeout", added=DEC25M),
    # Cilium v1.20.6 (pkg/option/config.go: the connection-tracking and address-translation tables; pkg/loadbalancer/
    # config.go: the service load balancer; pkg/defaults/defaults.go: the agent's own API pace): the network. Its agents
    # read the table sizes when they start: the wire restarts them, rolling, and hands back the same way. Out: the
    # load-balancer mode (direct return needs the network's own support: a switch, c); the per-pod bandwidth limits (they
    # act only with the bandwidth manager, which is off: c). On real machines.
    S("cilium", "ct_global_tcp_max", "ConfigMap kube-system/cilium-config", "bpf-ct-global-tcp-max", "entries", 524288, 262144, 4194304, "+", "capacity", note="the TCP connections every node can track", added=DEC25M),
    S("cilium", "ct_global_any_max", "ConfigMap kube-system/cilium-config", "bpf-ct-global-any-max", "entries", 262144, 131072, 2097152, "+", "capacity", added=DEC25M),
    S("cilium", "nat_global_max", "ConfigMap kube-system/cilium-config", "bpf-nat-global-max", "entries", 524288, 262144, 4194304, "+", "capacity", note="two thirds of the two tracking tables, by default", added=DEC25M),
    S("cilium", "lb_map_max", "ConfigMap kube-system/cilium-config", "bpf-lb-map-max", "entries", 65536, 32768, 1048576, "+", "capacity", added=DEC25M),
    S("cilium", "lb_algorithm", "ConfigMap kube-system/cilium-config", "bpf-lb-algorithm", "choice", "random", "random", "maglev", "choice", "placement", note="random or maglev (consistent hashing)", added=DEC25M),
    S("cilium", "k8s_client_qps", "ConfigMap kube-system/cilium-config", "k8s-client-qps", "qps", 10, 5, 100, "+", "capacity", added=DEC25M),
    S("cilium", "k8s_client_burst", "ConfigMap kube-system/cilium-config", "k8s-client-burst", "requests", 20, 10, 200, "+", "capacity", added=DEC25M),
    # Rook v1.21.5 (pkg/apis/ceph.rook.io/v1/types.go; deploy/examples/cluster.yaml: its Ceph image v20.2.4) and Ceph
    # v20.2.4 (src/common/options/osd.yaml.in): storage. The Ceph settings are written through the CephCluster's
    # cephConfig and handed back the same way. Out: the monitor and manager counts (quorum and standby: failure, a); the
    # pools' replica counts (they decide what survives a lost disk: never moved); backfill and recovery (a); the cache
    # autotune switch (c). On real machines.
    S("rook-ceph", "osd_memory_target", "CephCluster spec.cephConfig.osd", "osd_memory_target", "GiB", 4, 2, 16, "+", "capacity", note="the memory each storage daemon aims to use for its caches", added=DEC25M),
    S("rook-ceph", "osd_op_num_shards_ssd", "CephCluster spec.cephConfig.osd", "osd_op_num_shards_ssd", "shards", 8, 4, 32, "+", "capacity", note="read when a daemon starts: the wire restarts them, rolling", added=DEC25M),
    S("rook-ceph", "osd_op_num_threads_per_shard_ssd", "CephCluster spec.cephConfig.osd", "osd_op_num_threads_per_shard_ssd", "threads", 2, 1, 8, "+", "capacity", added=DEC25M),
    S("rook-ceph", "osd_mclock_profile", "CephCluster spec.cephConfig.osd", "osd_mclock_profile", "choice", "balanced", "high_client_ops", "high_recovery_ops", "choice", "admission", note="the share of each disk the clients get against background work", added=DEC25M),
    S("rook-ceph", "mds_active_count", "CephFilesystem", "spec.metadataServer.activeCount", "servers", "as the operator set it", 1, 4, "+", "capacity", note="the active metadata servers of a shared file system", added=DEC25M),
    # Linux 7.4 (include/linux/socket.h SOMAXCONN; net/core/hotdata.c the input backlog; net/ipv4/tcp_ipv4.c the SYN
    # backlog, sized from the host's memory; mm/vmscan.c swappiness; mm/page-writeback.c the write-back ratios;
    # kernel/sched/fair.c the scheduler's slice and migration cost): every machine's own kernel, beside the Power Manager's
    # CPU speed settings (its seven). Written through sysctl and the scheduler's debug files by the node agent the
    # installer places, read first and written back on the hand-back. On real machines.
    S("linux-host", "somaxconn", "sysctl", "net.core.somaxconn", "connections", 4096, 1024, 65535, "+", "admission", note="a listening socket's queue", added=DEC25M),
    S("linux-host", "netdev_max_backlog", "sysctl", "net.core.netdev_max_backlog", "packets", 1000, 1000, 65536, "+", "capacity", added=DEC25M),
    S("linux-host", "tcp_max_syn_backlog", "sysctl", "net.ipv4.tcp_max_syn_backlog", "connections", "the host's (from its memory)", 1024, 65536, "+", "admission", added=DEC25M),
    S("linux-host", "swappiness", "sysctl", "vm.swappiness", "weight", 60, 0, 100, "choice", "capacity", added=DEC25M),
    S("linux-host", "dirty_background_ratio", "sysctl", "vm.dirty_background_ratio", "%", 10, 1, 50, "choice", "setpoint", added=DEC25M),
    S("linux-host", "dirty_ratio", "sysctl", "vm.dirty_ratio", "%", 20, 5, 80, "choice", "setpoint", added=DEC25M),
    S("linux-host", "sched_base_slice", "debugfs sched", "/sys/kernel/debug/sched/base_slice_ns", "ns", 700000, 100000, 3000000, "choice", "setpoint", note="the scheduler's time slice, in nanoseconds as the file holds it: shorter answers sooner, longer wastes less on switching", added=DEC25M),
    S("linux-host", "sched_migration_cost", "debugfs sched", "/sys/kernel/debug/sched/migration_cost_ns", "ns", 500000, 50000, 5000000, "choice", "placement", note="how readily a task moves to another core, in nanoseconds as the file holds it", added=DEC25M),
    S("linux-host", "transparent_hugepage", "sysfs", "/sys/kernel/mm/transparent_hugepage/enabled", "choice", "the host's", "madvise", "always", "choice", "capacity", note="always, madvise or never", added=DEC25M),
    # OpenKruise v1.9.3 (cmd/daemon/main.go; config/manager/manager.yaml; apis/apps/v1beta1/imagepulljob_types.go;
    # apis/apps/v1alpha1/workloadspread_types.go), found by the unseen-stack reader (results/organism_v28/unseen_kruise):
    # the jobs no kept manager does, pulling images onto machines before pods need them and spreading a workload over
    # groups of machines. Its CloneSet, Advanced StatefulSet and Advanced DaemonSet do the Kubernetes workload controllers'
    # job (one manager a job): set down as rivals. On real machines (KWOK's machines pull no images).
    S("openkruise", "daemon_pull_workers", "kruise-daemon flag", "--max-workers-for-pull-image", "workers", "2 (its release's manifest; the code's -1)", 1, 8, "+", "capacity", note="images pulled at once on every machine", added=DEC25M),
    S("openkruise", "image_pull_parallelism", "ImagePullJob", "spec.parallelism", "machines", 1, 1, 16, "+", "capacity", note="machines pulling a job's images at once", added=DEC25M),
    S("openkruise", "workload_spread_max_replicas", "WorkloadSpread", "spec.subsets[].maxReplicas", "pods", "as the operator set it", 1, 100, "choice", "placement", note="a group of machines' share of a workload (the on-demand group first, then spot, for one)", added=DEC25M),
    S("openkruise", "workload_spread_reschedule", "WorkloadSpread", "spec.scheduleStrategy.adaptive.rescheduleCriticalSeconds", "s", "not set", 10, 300, "-", "placement", out=FAIL, note="acts on a pod that failed to schedule", added=DEC25M),
    S("openkruise", "cloneset_replicas", "CloneSet", "spec.replicas", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    S("openkruise", "cloneset_maxunavailable", "CloneSet", "spec.updateStrategy.maxUnavailable", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    S("openkruise", "cloneset_maxsurge", "CloneSet", "spec.updateStrategy.maxSurge", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    S("openkruise", "cloneset_partition", "CloneSet", "spec.updateStrategy.partition", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    S("openkruise", "cloneset_scale_max_unavailable", "CloneSet", "spec.scaleStrategy.maxUnavailable", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    S("openkruise", "cloneset_minreadyseconds", "CloneSet", "spec.minReadySeconds", "as set", "as set", "as set", "as set", "choice", "capacity", out=RIVAL, note="the Kubernetes Deployment controller's job", added=DEC25M),
    # set down with their reason (i): what the data survives or the application relies on
    S("cloudnative-pg", "pg_synchronous_commit", "Cluster spec.postgresql.parameters", "synchronous_commit", "choice", "on", "off", "on", "choice", "capacity", out=SEMANTIC, note="off loses the last commits in a crash", added=DEC25M),
    S("cloudnative-pg", "pgbouncer_pool_mode", "Pooler", "spec.pgbouncer.poolMode", "choice", "session", "session", "transaction", "choice", "capacity", out=SEMANTIC, note="transaction mode breaks what a session relies on", added=DEC25M),
    S("cloudnative-pg", "pg_huge_pages", "Cluster spec.postgresql.parameters", "huge_pages", "choice", "try", "off", "on", "choice", "capacity", out=SWITCH, added=DEC25M),
    S("strimzi", "kafka_log_flush_interval_messages", "Kafka spec.kafka.config", "{log.flush.interval.messages}", "messages", "Long.MAX (the OS decides)", 1000, 100000, "choice", "capacity", out=SEMANTIC, note="decides what survives a crash", added=DEC25M),
    S("valkey", "maxmemory_policy", "valkey CONFIG SET (valkey.conf)", "maxmemory-policy", "choice", "noeviction", "noeviction", "allkeys-lru", "choice", "capacity", out=SEMANTIC, note="decides which stored data is dropped", added=DEC25M),
    S("valkey", "maxmemory", "valkey CONFIG SET (valkey.conf)", "maxmemory", "bytes", "0 (no limit)", "1GB", "64GB", "+", "capacity", out=SEMANTIC, note="with noeviction, a write past it fails", added=DEC25M),
    S("rook-ceph", "pool_replicated_size", "CephBlockPool", "spec.replicated.size", "copies", 3, 2, 3, "-", "capacity", out=SEMANTIC, note="decides what survives a lost disk", added=DEC25M),
    S("rook-ceph", "mon_count", "CephCluster", "spec.mon.count", "monitors", 3, 3, 5, "+", "capacity", out=FAIL, note="quorum", added=DEC25M),
]


# 27 December 2026: every rival method's own parameters (standard/methods), each a setting of the method's manager, in the
# methods' order and each method's parameter order; numbered after every setting before them, so no muscle's number moves.
# A parameter with no range (fixed by the method's form: P has no integral) is not a setting.
DEC27 = "2026-12-27"


def _method_settings():
    sys.path.insert(0, str(ROOT / "standard"))
    import methods as RM  # noqa: PLC0415  standard/methods
    from methods.control import Predictive  # noqa: PLC0415
    out = []
    rows = [(n, RM.REGISTRY[n][0], RM.REGISTRY[n][2]) for n in sorted(RM.REGISTRY)]
    rows.append(("predictive", "state estimation", Predictive))

    class _SelfTune:                                   # Microsoft's SelfTune, its own settings as the manager reads them
        PARAMS = {"eta": (0.01, 0.0001, 0.5), "delta": (0.1, 0.01, 0.5)}   # standard/methods_local.py SelfTuneTuner
        REF = "Microsoft SelfTune (github.com/microsoft/SelfTune, MIT; Karthikeyan et al., NSDI 2023), installed from its source"
    rows.append(("selftune", "stochastic optimization", _SelfTune))
    for name, fam, cls in rows:
        for k, (d, lo, hi) in cls.PARAMS.items():
            if lo == hi:
                continue
            out.append(S("methods", f"{name}_{k}", "rival methods ConfigMap", f"{name}.{k}", "value", d, lo, hi, "choice",
                         "capacity", note=f"{fam}; {cls.REF or 'the predictive scaler around any estimator'}", added=DEC27))
    return out


SETTINGS += _method_settings()

CATALOG_FIELDS = ["muscle_id", "family_id", "family", "muscle", "realm", "realms", "template", "preset", "knob"]
WIRE_FIELDS = ["muscle_id", "group", "software", "body", "object", "field", "unit", "native_default", "low", "high",
               "more_capacity", "write_as", "found_by", "in_stack_today", "engine_wire_today", "kin_in_tower", "restore", "note"]
CANDIDATE_FIELDS = ["order", "manager", "setting", "object", "field", "status", "reason", "muscle_id", "kin_in_tower"]
RESTORE = "read before the first write, kept on disk, written back on reset, on the kill switch and by the watchdog"


def services():
    out = []
    for app, title, names in APPS:
        for name in names.split():
            out.append(dict(app=app, title=title, service=name, scaler="hpa", preset="server"))
    for app, name, preset, what in KEDA_SERVICES:
        out.append(dict(app=app, title="the standard stack's KEDA layer", service=name, scaler="keda", preset=preset,
                        what=what))
    return out


def order_settings():
    """The settings in the rule's order: managers in the plan's order, each in its maker's documented order."""
    rank = {k: i for i, k in enumerate(MANAGER_KEYS)}
    return sorted(enumerate(SETTINGS), key=lambda t: (t[1]["added"], rank[t[1]["manager"]], t[0]))


def build():
    tower_text = TOWER.read_text()
    tower = list(csv.DictReader(io.StringIO(tower_text)))
    assert len(tower) == TOWER_SIZE, f"the tower has {len(tower)} muscles, not {TOWER_SIZE}"
    names = {r["muscle"] for r in tower}
    mgr = {m[0]: m for m in MANAGERS}

    cat_rows, wire_rows, cand_rows = [], [], []
    fam = FIRST_FAMILY
    n = 0

    def mid():
        return f"V28-{n:04d}"

    # 1. the 103 scaled services
    svc = services()
    assert len(svc) == SERVICES_SIZE, f"{len(svc)} scaled services, not {SERVICES_SIZE}"
    fam_of = {}
    for s in svc:
        key = s["app"] if s["scaler"] == "hpa" else "keda-layer"
        if key not in fam_of:
            fam_of[key] = (fam, (f"Standard stack: {s['title']}" if s["scaler"] == "hpa"
                                 else "Standard stack: the KEDA-scaled layer (messaging consumers, functions)"))
            fam += 1
        n += 1
        fid, fname = fam_of[key]
        muscle = f"{s['app']}/{s['service']}.{'hpa_cpu_target' if s['scaler'] == 'hpa' else 'keda_target'}"
        cat_rows.append(dict(muscle_id=mid(), family_id=str(fid), family=fname, muscle=muscle, realm=REALM, realms=REALM,
                             template="compute_pool", preset=s["preset"], knob="setpoint"))
        if s["scaler"] == "hpa":
            wire_rows.append(dict(muscle_id=mid(), group="scaled service", software="Kubernetes pod scaler (HPA)",
                                  body=f"{s['app']}-NNN/{s['service']}", object="HorizontalPodAutoscaler",
                                  field="spec.metrics[cpu].target.averageUtilization", unit="%", native_default="50",
                                  low="30", high="50", more_capacity="-", found_by="api:autoscaling/v2 HorizontalPodAutoscaler",
                                  in_stack_today="yes", engine_wire_today="yes (omni-v27 replicas wire)",
                                  kin_in_tower="hpa_cpu_target", restore=RESTORE,
                                  note="the engine's own range: never above the operator's target, never below 60% of it"))
        else:
            wire_rows.append(dict(muscle_id=mid(), group="scaled service", software="KEDA",
                                  body=f"{s['app']}-NNN/{s['service']}", object="ScaledObject",
                                  field="spec.triggers[].metadata.targetValue", unit="value", native_default="the stack's",
                                  low="the stack's x 0.6", high="the stack's", more_capacity="-",
                                  found_by="crd:scaledobjects.keda.sh", in_stack_today="yes",
                                  engine_wire_today="no (v28 KEDA wire)", kin_in_tower="keda_threshold", restore=RESTORE,
                                  note=s["what"]))

    # 2. the managers' settings, by the rule
    kept = 0
    retired = []
    for order, (_, st) in enumerate(order_settings(), 1):
        if st["kin_in_tower"] and st["kin_in_tower"] not in names:
            raise SystemExit(f"{st['manager']}/{st['name']}: kin_in_tower {st['kin_in_tower']!r} is not a tower muscle")
        status, reason, muscle_id = "out", st["out"], ""
        if (not st["out"] and st["manager"] in RIVALS) or st["out"] == GONE:
            # retired (the 9-best stack): the number and the family stay reserved, never reused, so no other muscle moves
            key = st["manager"]
            if key not in fam_of:
                fam_of[key] = (fam, f"v28 manager: {mgr[key][1]}")
                fam += 1
            n += 1
            muscle_id = mid()
            retired.append((muscle_id, f"{key}.{st['name']}"))
            reason = st["out"] or RIVAL
        elif not st["out"]:
            kept += 1
            status, reason = "in", "kept by the rule"
        if status == "in":
            key = st["manager"]
            if key not in fam_of:
                fam_of[key] = (fam, f"v28 manager: {mgr[key][1]}")
                fam += 1
            n += 1
            muscle_id = mid()
            fid, fname = fam_of[key]
            cat_rows.append(dict(muscle_id=muscle_id, family_id=str(fid), family=fname, muscle=f"{key}.{st['name']}",
                                 realm=REALM, realms=REALM, template="compute_pool", preset=mgr[key][4], knob=st["knob"]))
            v27 = st["note"].startswith("omni-v27's")
            wire_rows.append(dict(muscle_id=muscle_id, group="manager setting", software=mgr[key][1], body=key,
                                  object=st["object"], field=st["field"], unit=st["unit"],
                                  native_default=st["native_default"], low=st["low"], high=st["high"],
                                  more_capacity=st["more_capacity"], found_by=mgr[key][2],
                                  in_stack_today="yes" if mgr[key][3] else "no (to add to the maxed stack)",
                                  engine_wire_today="yes (omni-v27 chip wire)" if v27 else "no (v28 wire)",
                                  kin_in_tower=st["kin_in_tower"], restore=RESTORE, note=st["note"]))
        cand_rows.append(dict(order=str(order), manager=st["manager"], setting=st["name"], object=st["object"],
                              field=st["field"], status=status, reason=reason or "", muscle_id=muscle_id,
                              kin_in_tower=st["kin_in_tower"]))

    added = len(cat_rows)
    if added != SERVICES_SIZE + kept:
        raise SystemExit(f"{added} added muscles, not {SERVICES_SIZE} services + {kept} kept settings")
    return tower_text, tower, cat_rows, wire_rows, cand_rows, kept, retired


def _pinned_rows(rows, retired):
    """The organism's rows with every retired muscle put back at its number: each earlier set, rebuilt, so its pin proves
    that no muscle still in the organism changed its number."""
    def key(r):
        mid = r["muscle_id"]
        return (1, int(mid.split("-")[1])) if mid.startswith("V28-") else (0, 0)
    head = [r for r in rows if not r["muscle_id"].startswith("V28-")]
    tail = sorted([r for r in rows if r["muscle_id"].startswith("V28-")] +
                  [dict(muscle_id=m, muscle=name) for m, name in retired], key=key)
    return head + tail


def _flat_configmap_objects():
    """The objects whose settings are a ConfigMap's own keys (v28/wire_objects_v28.csv: resource configmaps, no embedded
    document): a ConfigMap's data holds strings only."""
    with open(ROOT / "v28" / "wire_objects_v28.csv", newline="") as f:
        return {r["object"] for r in csv.DictReader(f) if r["resource"] == "configmaps" and not r["embed"]}


def write_as(obj, field):
    """How a value is written when the operator never set it: KEDA's trigger metadata and a ConfigMap's own keys hold
    strings only (the API server refuses a number there; found 25 December, when Knative's min-scale and
    activator-capacity were absent from config-autoscaler and the first write was refused); every other field, and a
    field inside a JSON document in a ConfigMap key, takes the number itself."""
    if obj == "ScaledObject" and ".metadata." in field:
        return "string"
    if obj.endswith(" flag") or obj.endswith(" env"):   # a manager's start-up flag or variable: text, always
        return "string"
    if obj.endswith(".parameters") or "cephConfig" in obj:   # PostgreSQL's, PgBouncer's and Ceph's settings: text maps
        return "string"
    return "string" if obj in _flat_configmap_objects() else ""


def to_csv(fields, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in fields})
    return buf.getvalue()


def render_all():
    tower_text, tower, cat_rows, wire_rows, cand_rows, kept, retired = build()
    added_csv = to_csv(CATALOG_FIELDS, cat_rows)
    catalog_text = tower_text.rstrip("\n") + "\n" + added_csv.split("\n", 1)[1]
    for w in wire_rows:
        w["write_as"] = write_as(w["object"], w["field"])
    wires_text = to_csv(WIRE_FIELDS, wire_rows)
    cands_text = to_csv(CANDIDATE_FIELDS, cand_rows)
    managers_text = to_csv(["manager", "software", "found_by", "in_stack_today", "muscles"],
                           [dict(manager=m[0], software=m[1], found_by=m[2], in_stack_today="yes" if m[3] else "no",
                                 muscles=str(sum(1 for w in wire_rows if w["body"] == m[0]))) for m in MANAGERS])
    rows = list(csv.DictReader(io.StringIO(catalog_text)))
    ids = [r["muscle_id"] for r in rows]
    muscles = [r["muscle"] for r in rows]
    checks = {
        "size": len(rows) == TOWER_SIZE + SERVICES_SIZE + kept,
        "no cap (the founder's order of 25 December, late night)": CAP is None,
        "the first 1,358 keep their numbers": len(rows) >= FIRST_SIZE,
        "every earlier set keeps its numbers (1,358, 1,366 and 1,385; retired numbers put back)": all(
            len(full) >= n and hashlib.sha256("".join(f"{r['muscle_id']},{r['muscle']}\n" for r in full[:n]).encode()).hexdigest() == d
            for full in [_pinned_rows(rows, retired)] for n, d in PINNED),
        "the retired are the rivals' settings, none reused": len({m for m, _ in retired}) == len(retired)
        and not ({m for m, _ in retired} & set(ids)),
        "tower carried byte for byte": catalog_text.startswith(tower_text.rstrip("\n")),
        "ids unique": len(set(ids)) == len(ids),
        "added muscle names unique and new to the tower": len({r["muscle"] for r in cat_rows}) == len(cat_rows)
        and not ({r["muscle"] for r in cat_rows} & {r["muscle"] for r in tower}),
        "every added muscle has a wire": [r["muscle_id"] for r in cat_rows] == [w["muscle_id"] for w in wire_rows],
        "every row complete": all(all(r[k] for k in CATALOG_FIELDS) for r in rows),
        "every wire has a range and a restore": all(w["restore"] and w["object"] and w["field"] for w in wire_rows),
    }
    from collections import Counter
    out_reasons = Counter(c["reason"] for c in cand_rows if c["status"] == "out")
    manifest = {
        "organism": "omni-v28", "size": len(rows), "cap": "none (the founder, 25 December 2026, late night)", "tower": TOWER_SIZE, "scaled_services": SERVICES_SIZE,
        "manager_settings": kept, "candidates": len(cand_rows), "kept_by_rule": kept, "first_size": FIRST_SIZE,
        "retired": [{"muscle_id": m, "muscle": name} for m, name in retired],
        "out_by_reason": dict(sorted(out_reasons.items())),
        "by_realm": dict(Counter(r["realm"] for r in rows)),
        "by_template": dict(Counter(r["template"] for r in rows)),
        "managers": {m[0]: {"software": m[1], "found_by": m[2], "in_stack_today": m[3],
                            "muscles": sum(1 for w in wire_rows if w["body"] == m[0])} for m in MANAGERS},
        "engine_wire_today": dict(Counter(w["engine_wire_today"].split(" (")[0] for w in wire_rows)),
        "checks": checks,
        "tower_names_repeated": sorted(k for k, v in Counter(r["muscle"] for r in tower).items() if v > 1),
        "sha256": {"catalog_v28.csv": hashlib.sha256(catalog_text.encode()).hexdigest(),
                   "wires_v28.csv": hashlib.sha256(wires_text.encode()).hexdigest(),
                   "candidates_v28.csv": hashlib.sha256(cands_text.encode()).hexdigest(),
                   "managers_v28.csv": hashlib.sha256(managers_text.encode()).hexdigest(),
                   "catalog_v5.csv (the tower)": hashlib.sha256(tower_text.encode()).hexdigest()},
        "class": "the catalog is a definition, not a result; run in the realm harness every muscle is a modelled body "
                 "(class S); the 251 added muscles' real wires are the v28 work listed in wires_v28.csv",
    }
    return {OUT_CATALOG: catalog_text, OUT_WIRES: wires_text, OUT_CANDIDATES: cands_text, OUT_MANAGERS: managers_text,
            OUT_MANIFEST: json.dumps(manifest, indent=2) + "\n"}, manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if any written file differs from a fresh build")
    ap.add_argument("--render-manifest", help="a standard/render.py --manifest JSON to check the 103 services against")
    a = ap.parse_args()
    files, manifest = render_all()
    bad = [k for k, v in manifest["checks"].items() if not v]
    if bad:
        raise SystemExit("organism_v28: failed checks: " + ", ".join(bad))
    if a.check:
        stale = [str(p.relative_to(ROOT)) for p, text in files.items() if not p.exists() or p.read_text() != text]
        if stale:
            raise SystemExit("organism_v28: out of date (run tools/organism_v28.py): " + ", ".join(stale))
        print(f"organism_v28: OK, {manifest['size']} muscles")
        return
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    print(f"organism_v28: {manifest['size']} muscles = {manifest['tower']} tower + {manifest['scaled_services']} scaled "
          f"services + {manifest['manager_settings']} manager settings; {manifest['candidates']} candidate settings, "
          f"{manifest['kept_by_rule']} kept by the rule, all in the organism; out: "
          f"{manifest['out_by_reason']}")


if __name__ == "__main__":
    main()
