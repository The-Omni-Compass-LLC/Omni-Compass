# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""More of the open-source managers beside the standard organism's control plane (standard/run_arm.py --kuberay --volcano
--lws --jobset), each built from its release source (standard/build_managers.sh) and run as the project documents it,
as a local process against the cluster's API server, every one with its own workload, the same in both arms:

  KubeRay v1.8.0 (ray-project/kuberay)   one RayCluster a copy (ray-NNN): a head, a worker group of 1 to 8 workers (2
                                         cores each), the in-tree autoscaler on; with --volcano its pods are
                                         gang-scheduled by Volcano (KubeRay's own Volcano integration: a PodGroup, a queue)
  Volcano v1.16.1 (volcano-sh/volcano)   the scheduler and the controller manager; one Queue a copy (ray-NNN) whose
                                         capability holds the Ray cluster (16 cores, 64 GiB) and the default queue
  LeaderWorkerSet v1.1.0 (kubernetes-sigs/lws)  one LeaderWorkerSet a copy (lws-NNN): 2 groups of a leader and a worker
  JobSet v0.13.1 (kubernetes-sigs/jobset)       one JobSet a copy (jobset-NNN): a driver and 2 workers

LeaderWorkerSet and JobSet do part of their work in their own admission webhooks (each pod labelled with its group or
job); they serve them from the local process, registered with the release's own selectors (standard/webhook_local.py).
Every object is written with its fields explicit. Their objects are Kubernetes objects, so the
v28 wires read and move them like any other (v28/wire_objects_v28.csv). The pods carry the KWOK toleration and run
on the KWOK nodes like the organism's own. Called by standard/run_arm.py."""
from __future__ import annotations

import json
import socket
from pathlib import Path

KWOK = {"nodeSelector": {"type": "kwok"},
        "tolerations": [{"key": "kwok.x-k8s.io/node", "operator": "Exists", "effect": "NoSchedule"}]}
TAGS = {"kuberay": "v1.8.0", "volcano": "v1.16.1", "lws": "v1.1.0", "jobset": "v0.13.1"}
RAY_QUEUE_CPU, RAY_QUEUE_MEM = "16", "64Gi"


def api_port(arm):
    """The stack's API server port, from its kubeconfig."""
    import re
    import subprocess
    r = subprocess.run([arm.kubectl, "config", "view", "--minify", "-o", "jsonpath={.clusters[0].cluster.server}"],
                       env=arm.env, capture_output=True, text=True, check=True)
    return int(re.search(r":(\d+)$", r.stdout.strip()).group(1))


def free_port():
    """A port no process holds now (the system's choice): the managers' metrics, health and webhook servers never
    collide with the cluster's own components, which take theirs at random."""
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        return so.getsockname()[1]


def wait_port(port, timeout=90.0):
    """Until a server answers on the port (a manager's webhook), so no object is sent before it can be admitted."""
    import time
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0):
                return True
        except OSError:
            time.sleep(1.0)
    raise SystemExit(f"no server on 127.0.0.1:{port} after {timeout:.0f} s")


def _pod(name, image, cpu, mem, extra=None):
    spec = dict(KWOK)
    spec["containers"] = [{"name": name, "image": image,
                           "resources": {"requests": {"cpu": cpu, "memory": mem}, "limits": {"cpu": cpu, "memory": mem}}}]
    if extra:
        spec.update(extra)
    return {"spec": spec}


def _apply_list(arm, name, items):
    p = arm.work / f"{name}.json"
    p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": items}))
    for _ in range(20):                                   # a new CRD may take a moment to be served
        if arm.k_quiet("apply", "-f", str(p)) == 0:
            return
        import time
        time.sleep(3)
    arm.k("apply", "-f", str(p))


def _system_ns(arm, name):
    """A manager's own namespace, where its leader-election lease lives (as in a production install)."""
    _apply_list(arm, f"ns-{name}", [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": name}}])


def _namespaces(arm, prefix):
    _apply_list(arm, f"ns-{prefix}", [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": f"{prefix}-{c:03d}"}}
                                      for c in range(1, arm.a.copies + 1)])


def _wait_crd(arm, name, tries=40):
    """Until the CRD is served (kubectl wait fails at once, instead of waiting, while a new CRD has no status yet)."""
    import time
    for _ in range(tries):
        if arm.k_quiet("wait", "--for=condition=Established", f"crd/{name}", "--timeout=10s") == 0:
            return
        time.sleep(2)
    arm.k("wait", "--for=condition=Established", f"crd/{name}", "--timeout=30s")


def _crds(arm, d, names=None):
    for f in sorted(Path(d).glob("*.yaml")):
        if f.name.startswith("kustomization"):         # a build file beside the CRDs, not a CRD
            continue
        if names is None or any(n in f.name for n in names):
            arm.k("apply", "--server-side", "--force-conflicts", "-f", str(f))


def start_volcano(arm, src):
    _crds(arm, Path(src) / "config" / "crd" / "volcano" / "bases")
    _crds(arm, Path(src) / "config" / "crd" / "jobflow" / "bases")
    _wait_crd(arm, "queues.scheduling.volcano.sh")
    queues = [{"apiVersion": "scheduling.volcano.sh/v1beta1", "kind": "Queue", "metadata": {"name": "default"},
               "spec": {"weight": 1, "reclaimable": True}}]
    queues += [{"apiVersion": "scheduling.volcano.sh/v1beta1", "kind": "Queue", "metadata": {"name": f"ray-{c:03d}"},
                "spec": {"weight": 1, "reclaimable": True,
                         "capability": {"cpu": RAY_QUEUE_CPU, "memory": RAY_QUEUE_MEM}}}
               for c in range(1, arm.a.copies + 1)]
    _apply_list(arm, "volcano-queues", queues)
    conf = Path(src) / "installer" / "helm" / "chart" / "volcano" / "config" / "volcano-scheduler.conf"
    # leader election on, as a production install runs it: the lease is the sign a running controller leaves, read by
    # discovery (tools/discover_v28.py) to wire the manager by itself
    _system_ns(arm, "volcano-system")
    arm.spawn("vc-controller-manager", [str(arm.bin / "vc-controller-manager"), f"--kubeconfig={arm.kubeconfig}",
                                        "--leader-elect=true", "--leader-elect-resource-namespace=volcano-system",
                                        f"--listen-address=127.0.0.1:{free_port()}",
                                        f"--healthz-address=127.0.0.1:{free_port()}", "--v=1"])
    arm.spawn("vc-scheduler", [str(arm.bin / "vc-scheduler"), f"--kubeconfig={arm.kubeconfig}", f"--scheduler-conf={conf}",
                               "--leader-elect=true", "--leader-elect-resource-namespace=volcano-system",
                               "--scheduler-name=volcano",
                               f"--listen-address=127.0.0.1:{free_port()}", f"--healthz-address=127.0.0.1:{free_port()}",
                               f"--cache-dump-dir={arm.work}", "--v=1"])
    arm.ran["volcano"] = (f"volcano-sh/volcano {TAGS['volcano']} (scheduler, controller manager; a Queue a copy, ray-NNN, "
                          f"capability {RAY_QUEUE_CPU} cores {RAY_QUEUE_MEM}, holding the Ray cluster)")


def kuberay_crds(arm, src):
    """KubeRay's object types, served before Kueue starts when Kueue queues the Ray clusters (Kueue sets up an integration
    for a type it finds at its start)."""
    _crds(arm, Path(src) / "ray-operator" / "config" / "crd" / "bases")
    for crd in ("rayclusters", "rayjobs", "rayservices", "raycronjobs"):
        _wait_crd(arm, f"{crd}.ray.io")


def start_kuberay(arm, src, volcano=False, kueue=False):
    _crds(arm, Path(src) / "ray-operator" / "config" / "crd" / "bases")
    for crd in ("rayclusters", "rayjobs", "rayservices", "raycronjobs"):
        _wait_crd(arm, f"{crd}.ray.io")
    cmd = [str(arm.bin / "kuberay-operator"), f"--metrics-addr=127.0.0.1:{free_port()}",
           f"--health-probe-bind-address=127.0.0.1:{free_port()}", "--enable-leader-election=true",
           "--leader-election-namespace=ray-system"]
    _system_ns(arm, "ray-system")
    if volcano:
        cmd += ["--batch-scheduler=volcano"]
    arm.spawn("kuberay-operator", cmd, deploy=("ray-system", "kuberay-operator", "kuberay-operator"))
    _namespaces(arm, "ray")
    image = "rayproject/ray:2.52.0"
    clusters = []
    for c in range(1, arm.a.copies + 1):
        labels = {"omni.io/part": "ray"}
        if volcano:
            labels.update({"ray.io/scheduler-name": "volcano", "volcano.sh/queue-name": f"ray-{c:03d}"})
        if kueue:   # arrives suspended with its queue's label, as Kueue's webhook would make it; Kueue admits it by its quota
            labels.update({"kueue.x-k8s.io/queue-name": "ray"})
        clusters.append({
            "apiVersion": "ray.io/v1", "kind": "RayCluster",
            "metadata": {"name": "ray", "namespace": f"ray-{c:03d}", "labels": labels},
            "spec": {**({"suspend": True} if kueue else {}), "rayVersion": "2.52.0", "enableInTreeAutoscaling": True,
                     "autoscalerOptions": {"upscalingMode": "Default", "idleTimeoutSeconds": 60},
                     "headGroupSpec": {"rayStartParams": {}, "template": _pod("ray-head", image, "1", "4Gi")},
                     "workerGroupSpecs": [{"groupName": "workers", "replicas": 2, "minReplicas": 1, "maxReplicas": 8,
                                           "rayStartParams": {}, "template": _pod("ray-worker", image, "2", "8Gi")}]}})
    _apply_list(arm, "rayclusters", clusters)
    arm.ran["kuberay"] = (f"ray-project/kuberay {TAGS['kuberay']} (a RayCluster a copy: a head, 1 to 8 workers of 2 cores"
                          + ("; gang-scheduled by Volcano)" if volcano else "; queued by Kueue)" if kueue else ")"))


def _config(arm, name, group, port, metrics, health, cert_dir):
    cfg = {"apiVersion": f"{group}/v1alpha1", "kind": "Configuration", "internalCertManagement": {"enable": False},
           "webhook": {"port": port, "host": "127.0.0.1", "certDir": str(cert_dir)},
           "metrics": {"bindAddress": f"127.0.0.1:{metrics}"}, "health": {"healthProbeBindAddress": f"127.0.0.1:{health}"},
           "leaderElection": {"leaderElect": True, "resourceNamespace": f"{name}-system"}}
    _system_ns(arm, f"{name}-system")
    import yaml
    p = arm.work / f"{name}-config.yaml"      # written as YAML, as its release's ConfigMap holds it
    p.write_text(yaml.safe_dump(cfg))
    return p


def start_lws(arm, src):
    import webhook_local  # standard/webhook_local.py
    _crds(arm, Path(src) / "config" / "crd" / "bases")
    _wait_crd(arm, "leaderworkersets.leaderworkerset.x-k8s.io")
    certs = webhook_local.certs(arm.work / "webhook-certs")
    port = free_port()
    cfg = _config(arm, "lws", "config.lws.x-k8s.io", port, free_port(), free_port(), certs)
    arm.spawn("lws-manager", [str(arm.bin / "lws-manager"), f"--config={cfg}"],
              deploy=("lws-system", "lws-controller-manager", "manager"),
              config=(cfg, "lws-manager-config", "controller_manager_config.yaml"))
    wh = Path(src) / "config" / "webhook"
    webhook_local.register(arm, "lws", wh / "manifests.yaml", [wh / "mutating-patch.yaml", wh / "validating-patch.yaml"],
                           port, certs)
    wait_port(port)                                       # the webhook server up before the first object
    _namespaces(arm, "lws")
    image = "vllm/vllm-openai:standard"
    sets = [{"apiVersion": "leaderworkerset.x-k8s.io/v1", "kind": "LeaderWorkerSet",
             "metadata": {"name": "serve", "namespace": f"lws-{c:03d}", "labels": {"omni.io/part": "lws"}},
             "spec": {"replicas": 2, "startupPolicy": "LeaderCreated",
                      "rolloutStrategy": {"type": "RollingUpdate",
                                          "rollingUpdateConfiguration": {"maxSurge": 0, "maxUnavailable": 1}},
                      "leaderWorkerTemplate": {"size": 2, "restartPolicy": "RecreateGroupOnPodRestart",
                                               "leaderTemplate": _pod("leader", image, "1", "4Gi"),
                                               "workerTemplate": _pod("worker", image, "1", "4Gi")}}}
            for c in range(1, arm.a.copies + 1)]
    _apply_list(arm, "leaderworkersets", sets)
    arm.ran["lws"] = f"kubernetes-sigs/lws {TAGS['lws']} (a LeaderWorkerSet a copy: 2 groups of a leader and a worker)"


def start_jobset(arm, src):
    import webhook_local  # standard/webhook_local.py
    _crds(arm, Path(src) / "config" / "components" / "crd" / "bases")
    _wait_crd(arm, "jobsets.jobset.x-k8s.io")
    certs = webhook_local.certs(arm.work / "webhook-certs")
    port = free_port()
    cfg = _config(arm, "jobset", "config.jobset.x-k8s.io", port, free_port(), free_port(), certs)
    arm.spawn("jobset-manager", [str(arm.bin / "jobset-manager"), f"--config={cfg}"],
              deploy=("jobset-system", "jobset-controller-manager", "manager"),
              config=(cfg, "jobset-manager-config", "controller_manager_config.yaml"))
    wh = Path(src) / "config" / "components" / "webhook"
    webhook_local.register(arm, "jobset", wh / "manifests.yaml", sorted((wh / "patches").glob("*.yaml")), port, certs)
    wait_port(port)
    _namespaces(arm, "jobset")
    image = "train:standard"

    def job(name, n):
        return {"name": name, "replicas": 1, "template": {"spec": {
            "parallelism": n, "completions": n, "backoffLimit": 0,
            "template": _pod(name, image, "1", "2Gi", {"restartPolicy": "Never"})}}}
    sets = [{"apiVersion": "jobset.x-k8s.io/v1alpha2", "kind": "JobSet",
             "metadata": {"name": "train", "namespace": f"jobset-{c:03d}", "labels": {"omni.io/part": "jobset"}},
             "spec": {"startupPolicy": {"startupPolicyOrder": "AnyOrder"},
                      "replicatedJobs": [job("driver", 1), job("workers", 2)]}}
            for c in range(1, arm.a.copies + 1)]
    _apply_list(arm, "jobsets", sets)
    arm.ran["jobset"] = f"kubernetes-sigs/jobset {TAGS['jobset']} (a JobSet a copy: a driver and 2 workers)"


# Knative's documented defaults (config/core/configmaps/autoscaler.yaml, _example), set explicitly as an operator does, so
# every value carries its own unit ("60s", "2.0") and a step keeps it
KNATIVE_AUTOSCALER = {"container-concurrency-target-default": "100", "container-concurrency-target-percentage": "70",
                      "requests-per-second-target-default": "200", "target-burst-capacity": "211",
                      "stable-window": "60s", "panic-window-percentage": "10.0", "panic-threshold-percentage": "200.0",
                      "max-scale-up-rate": "1000.0", "max-scale-down-rate": "2.0", "enable-scale-to-zero": "true",
                      "scale-to-zero-grace-period": "30s", "scale-to-zero-pod-retention-period": "0s",
                      "initial-scale": "1", "scale-down-delay": "0s", "max-scale": "0"}


def start_knative(arm, src):
    """Knative Serving's autoscaler (knative/serving knative-v1.24.2) reading its config-autoscaler. No Knative Service
    runs in the stack: its data path (the queue-proxy beside each pod, the activator, a network layer) needs real pods,
    which the KWOK nodes do not run; the autoscaler and its settings are real."""
    core = Path(src) / "config" / "core"
    arm.k("apply", "-f", str(core / "100-namespace.yaml"))
    _crds(arm, core / "300-resources")
    for f in sorted((core / "configmaps").glob("*.yaml")):
        arm.k("apply", "-f", str(f))
    _wait_crd(arm, "podautoscalers.autoscaling.internal.knative.dev")
    cm = {"apiVersion": "v1", "kind": "ConfigMap",
          "metadata": {"name": "config-autoscaler", "namespace": "knative-serving"}, "data": KNATIVE_AUTOSCALER}
    p = arm.work / "knative-config-autoscaler.json"
    p.write_text(json.dumps(cm))
    arm.k("apply", "-f", str(p))
    # the autoscaler publishes its own address for the stats bucket it leads; the API server refuses a loopback one, so
    # this machine's own address (its stats server listens on every address)
    ip = socket.gethostbyname(socket.gethostname())
    if ip.startswith("127."):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as so:
            so.connect(("10.255.255.255", 1))
            ip = so.getsockname()[0]
    env = dict(arm.env, SYSTEM_NAMESPACE="knative-serving", POD_NAME="autoscaler-local", POD_IP=ip,
               METRICS_DOMAIN="knative.dev/serving")
    arm.spawn("knative-autoscaler", [str(arm.bin / "knative-autoscaler"), f"--kubeconfig={arm.kubeconfig}"], env=env)
    arm.ran["knative"] = ("knative/serving knative-v1.24.2 (the autoscaler, reading config-autoscaler with its documented "
                          "defaults set; no Knative Service: its data path needs real pods)")


CPA_LINEAR = '{"coresPerReplica":256,"nodesPerReplica":16,"min":1,"max":20,"preventSinglePointFailure":true}'


def start_cpa(arm):
    """The Kubernetes project's cluster-proportional-autoscaler (kubernetes-sigs v1.11.0), as clusters run it for their DNS:
    it sizes the cluster's DNS server, CoreDNS's Deployment kube-system/coredns, as kubeadm's and the clouds' clusters run
    it, by the cluster's cores and machines, by its "linear" parameters, a JSON document in the ConfigMap
    kube-system/dns-autoscaler (the v28 wires write inside it: v28/wire_objects_v28.csv, embed json). One DNS service, one
    manager of its size (26 December 2026: a second, stand-alone DNS service beside CoreDNS was two doing one job; CoreDNS's
    Corefile is standard/bodies_local.py's)."""
    dep = {"apiVersion": "apps/v1", "kind": "Deployment",
           "metadata": {"name": "coredns", "namespace": "kube-system", "labels": {"k8s-app": "kube-dns", "omni.io/part": "dns"}},
           "spec": {"replicas": 1, "selector": {"matchLabels": {"k8s-app": "kube-dns"}},
                    "template": {"metadata": {"labels": {"k8s-app": "kube-dns"}},
                                 "spec": dict(KWOK, containers=[{"name": "coredns", "image": "coredns/coredns:1.15.0",
                                                                 "args": ["-conf", "/etc/coredns/Corefile"],
                                                                 "resources": {"requests": {"cpu": "100m",
                                                                                            "memory": "70Mi"}}}])}}}
    cm = {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "dns-autoscaler", "namespace": "kube-system"},
          "data": {"linear": CPA_LINEAR}}
    _apply_list(arm, "cpa-objects", [dep, cm])
    # its health server takes :8080, written in its code, as Knative's stats server does: in a cluster each is its own
    # pod; here it runs in a network of its own that reaches only the API server (standard/podnet_local.py)
    import podnet_local  # standard/podnet_local.py
    podnet_local.spawn(arm, "cluster-proportional-autoscaler",
                       [str(arm.bin / "cluster-proportional-autoscaler"), f"--kubeconfig={arm.kubeconfig}",
                        "--namespace=kube-system", "--configmap=dns-autoscaler", "--target=deployment/coredns",
                        "--poll-period-seconds=10", "--logtostderr=true", "--v=1"], api_port(arm),
                       deploy=("kube-system", "dns-autoscaler", "autoscaler"))
    arm.ran["cpa"] = ("kubernetes-sigs/cluster-proportional-autoscaler v1.11.0 (sizing CoreDNS, kube-system/coredns, by the "
                      "cluster's cores and machines; its linear parameters a JSON document in kube-system/dns-autoscaler)")


def start_koordinator(arm, src):
    """Koordinator (koordinator-sh/koordinator v1.9.0): its manager (the SLO controller, reading slo-controller-config,
    whose colocation-config and resource-threshold-config keys hold JSON documents the v28 wires write inside), its
    admission webhooks off by its own feature gate. Its node agent (koordlet) and its scheduler's plugin settings need a
    real node and the scheduler's flags (step 8); the config is read and written for real."""
    _apply_list(arm, "ns-koordinator", [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": "koordinator-system"}}])
    _crds(arm, Path(src) / "config" / "crd" / "bases")
    _wait_crd(arm, "nodeslos.slo.koordinator.sh")
    cm = {"apiVersion": "v1", "kind": "ConfigMap",
          "metadata": {"name": "slo-controller-config", "namespace": "koordinator-system"},
          "data": {"colocation-config": '{\n  "enable": true\n}\n',
                   "resource-threshold-config": '{\n  "clusterStrategy": {\n    "enable": true\n  }\n}\n'}}
    _apply_list(arm, "koordinator-config", [cm])
    arm.spawn("koord-manager", [str(arm.bin / "koord-manager"), "--enable-leader-election=true",
                                "--leader-election-namespace=koordinator-system",
                                f"--metrics-addr=127.0.0.1:{free_port()}", f"--health-probe-addr=127.0.0.1:{free_port()}",
                                "--enable-pprof=false", "--feature-gates=WebhookFramework=false",
                                "--config-namespace=koordinator-system", "--v=1"])
    arm.ran["koordinator"] = ("koordinator-sh/koordinator v1.9.0 (the manager's SLO controller reading "
                              "slo-controller-config, the release's own config; webhooks off by its feature gate)")


def start_argo(arm, src):
    """Argo Workflows (argoproj/argo-workflows v4.1.8): its workflow controller, its settings flat keys of the ConfigMap
    argo/workflow-controller-configmap (parallelism: how many workflows run at once, cluster-wide and per namespace),
    and a CronWorkflow a copy (argo-NNN) starting a fan-out of 3 steps every minute. The steps' pods run on the KWOK
    nodes and do not finish (no Job owns them), so the parallelism settings decide how many run at once."""
    _apply_list(arm, "ns-argo", [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": "argo"}}])
    _crds(arm, Path(src) / "manifests" / "base" / "crds" / "minimal")
    _wait_crd(arm, "cronworkflows.argoproj.io")
    cm = {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "workflow-controller-configmap", "namespace": "argo"},
          # resourceRateLimit: the release's documented example (docs/workflow-controller-configmap.yaml: limit 10, burst 25),
          # written as JSON, which is YAML, so the v28 wire reads and writes it as one document
          "data": {"parallelism": "20", "namespaceParallelism": "10", "resourceRateLimit": '{"limit": 10, "burst": 25}',
                   "metricsConfig": "enabled: false\n",
                   "telemetryConfig": "enabled: false\n"}}
    _namespaces(arm, "argo")
    step = {"name": "work", "container": {"image": "work:standard", "command": ["work"],
                                          "resources": {"requests": {"cpu": "500m", "memory": "512Mi"}}}}
    crons = [{"apiVersion": "argoproj.io/v1alpha1", "kind": "CronWorkflow",
              "metadata": {"name": "fanout", "namespace": f"argo-{c:03d}", "labels": {"omni.io/part": "argo"}},
              "spec": {"schedules": ["* * * * *"], "concurrencyPolicy": "Allow",
                       "workflowSpec": {"entrypoint": "fan", "podSpecPatch": json.dumps(KWOK),
                                        "templates": [{"name": "fan", "steps": [[{"name": f"s{i}", "template": "work"}
                                                                                 for i in range(3)]]}, step]}}}
             for c in range(1, arm.a.copies + 1)]
    _apply_list(arm, "argo-objects", [cm] + crons)
    env = dict(arm.env, LEADER_ELECTION_IDENTITY="omni-stack")   # leader election on: its lease argo/workflow-controller
    arm.spawn("argo-workflow-controller", [str(arm.bin / "argo-workflow-controller"), f"--kubeconfig={arm.kubeconfig}",
                                           "--namespace=argo", "--configmap=workflow-controller-configmap"], env=env,
              deploy=("argo", "workflow-controller", "workflow-controller"))
    arm.ran["argo"] = ("argoproj/argo-workflows v4.1.8 (the workflow controller; parallelism 20, 10 a namespace; pods made at "
                       "10 a second, 25 at once; a "
                       "CronWorkflow a copy fanning out 3 steps every minute)")
