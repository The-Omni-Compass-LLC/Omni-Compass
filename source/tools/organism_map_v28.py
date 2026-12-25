#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 organism, family by family: what each of its 104 families plugs into on real machines, or that it stays
modelled (the founder's order of 25 December: "go through 104 families and bring me the list and count"; then build it
and run it on GitHub's machines before any money).

One organism, one body: the 1,385 muscles of v28/catalog_v28.csv. Nothing is added here and nothing is removed; this
page says, for every family, where its settings become real settings of real software or hardware:

  cluster    real software on a real Kubernetes cluster: the 9-best stack, the standard applications, their gateway,
             mesh and telemetry (on GitHub: a small real cluster, class L, and the 100-copy stack on KWOK nodes, class S;
             in the three clouds: class L with the cloud's bill)
  data       real data software inside the cluster: PostgreSQL, Kafka, Redis, OpenSearch, Spark, Orthanc, HAPI FHIR, ...
  gpu        real on the 8-GPU machines (Hopper H100, Blackwell B200): the card's own settings and meter, the serving and
             training software (GitHub's machines carry no GPU: there the family runs on the modelled card, class S)
  host       real on the machine's own operating system: cgroups on every Linux machine; CPU frequency and the RAPL
             power limit only on bare metal
  sil        software in the loop: the field's standard simulator gives the physics and the field's own native
             controller code runs on it unchanged; Omni-Compass sits on top of that controller (class S: an outside,
             recognized simulator, run by our runner, the same on GitHub and in the clouds)
  modelled   no open, standard simulator or software to plug into: the family stays in our own model, class S, and
             every report says so on its rows
  out        a manager that is a rival of one kept (one manager a job; the founder's order: "only the best")

partly: a family whose main settings are real while some of its settings have nothing real behind them (those few
stay modelled inside the family; the page names the family, never hides it).

  python3 tools/organism_map_v28.py            write docs/ORGANISM_V28_MAP.md and docs/organism_map_v28.csv
  python3 tools/organism_map_v28.py --check    exit 1 when either differs from the catalog and this map
"""
from __future__ import annotations

import collections
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "v28" / "catalog_v28.csv"
OUT_MD = ROOT / "docs" / "ORGANISM_V28_MAP.md"
OUT_CSV = ROOT / "docs" / "organism_map_v28.csv"

# family_id: (kind, partly, plugs into, the native controller Omni-Compass sits on)
MAP = {
    # ---- compute, AI and cloud: the tower's families
    1: ("cluster", True, "the standard apps' gateway and queue limits; Kueue admission", "Envoy Gateway limits, Kueue"),
    2: ("cluster", False, "HPA, KEDA and VPA on the standard apps", "Kubernetes HPA, KEDA, VPA"),
    3: ("cluster", False, "requests and limits of the apps' containers on real machines", "the kubelet"),
    4: ("cluster", True, "affinity, anti-affinity, topology spread (NUMA and GPU topology on the GPU machines)", "kube-scheduler"),
    5: ("cluster", False, "Karpenter (AWS, Azure) and the Cluster Autoscaler (Google) adding and removing real machines", "Karpenter / Cluster Autoscaler"),
    6: ("modelled", False, "OpenShift's machine API (Red Hat's paid product; its open upstream OKD is a later option)", "—"),
    7: ("cluster", False, "the cloud's own machine groups (in the three clouds only)", "AWS, Azure, Google machine groups"),
    8: ("host", True, "CPU frequency, energy preference and the RAPL power limit (bare metal only; modelled on VMs)", "the Linux cpufreq governor"),
    9: ("gpu", False, "the card's power limit, clocks, MIG and modes through NVML", "the GPU's firmware and driver"),
    10: ("gpu", True, "NVLink placement and collective settings inside one 8-GPU machine (RDMA across machines: modelled)", "NCCL"),
    11: ("gpu", False, "vLLM serving real models", "vLLM's own scheduler"),
    12: ("gpu", False, "PyTorch training jobs run by JobSet (data, tensor and pipeline parallel)", "PyTorch / JobSet"),
    13: ("cluster", False, "Slurm and MPI jobs on the cluster, with the HPL and HPCG loads", "Slurm"),
    14: ("cluster", False, "admission, quota, preemption and packing through Kueue and the scheduler", "Kueue, kube-scheduler"),
    38: ("sil", False, "Qiskit Aer (the standard quantum circuit simulator) and Qiskit's transpiler", "Qiskit's transpiler and scheduler"),
    39: ("modelled", False, "several clusters at once (real only in a multi-cluster run with MultiKueue)", "—"),
    53: ("host", False, "cgroups, the CPU scheduler, huge pages and the I/O scheduler of every Linux machine", "the Linux kernel"),
    54: ("cluster", False, "the KEDA-scaled function layer", "KEDA"),
    55: ("cluster", False, "KubeVirt virtual machines (needs KVM: GitHub's machines and bare metal carry it)", "KubeVirt"),
    57: ("data", False, "intake pacing, dead-letter retries and compaction in Kafka and Redis", "Kafka, Redis"),
    58: ("cluster", False, "the gateway's rate limits, TLS cache and admission", "Envoy Gateway"),
    60: ("cluster", True, "FFmpeg transcoding workers (GPU clocks on the GPU machines)", "FFmpeg workers"),
    61: ("cluster", False, "Agones game-server fleets with its sample server", "Agones"),
    62: ("data", False, "a Bitcoin Core node on its own local test network", "Bitcoin Core"),
    63: ("cluster", False, "GitHub's Actions Runner Controller scale sets", "Actions Runner Controller"),
    64: ("modelled", False, "DPUs (BlueField): not in the machines we rent", "—"),
    65: ("gpu", False, "Kubernetes dynamic resource allocation with NVIDIA's DRA driver", "NVIDIA DRA driver"),
    # ---- distribution and specialized
    15: ("cluster", True, "load-balancing weights, route weights and limits in the gateway (switch hardware: modelled)", "Envoy Gateway"),
    16: ("cluster", False, "circuit breakers, retries, timeouts in the mesh", "Istio"),
    17: ("cluster", True, "the clouds' disks through their CSI drivers (size, IOPS, throughput)", "the cloud's CSI driver"),
    18: ("data", False, "PostgreSQL run by CloudNativePG", "PostgreSQL"),
    19: ("data", False, "Kafka run by Strimzi", "Kafka"),
    20: ("data", False, "Redis (Valkey)", "Redis"),
    21: ("data", False, "OpenSearch, and Qdrant for vectors", "OpenSearch, Qdrant"),
    22: ("data", False, "Apache Spark run by its Kubernetes operator, with a TPC-DS-style load", "Spark"),
    23: ("data", False, "the Java apps' heap, threads and pools (TeaStore, Train-Ticket)", "the JVM"),
    24: ("cluster", False, "Prometheus and the OpenTelemetry collector", "Prometheus, OpenTelemetry"),
    25: ("cluster", True, "restarts, rollbacks and isolation through Kubernetes' own rollouts", "Kubernetes controllers"),
    26: ("modelled", False, "payment routing and fraud gates: no open, standard payment system carries these settings", "—"),
    27: ("cluster", True, "workflow admission, retries and back-off in Argo Workflows", "Argo Workflows"),
    41: ("data", False, "Orthanc (an open PACS image archive) and HAPI FHIR (an open health-record server)", "Orthanc, HAPI FHIR"),
    46: ("modelled", False, "port cranes and berths: no open, standard port simulator", "—"),
    56: ("data", False, "Varnish cache in front of the apps", "Varnish"),
    59: ("modelled", False, "exchange matching engines: no open, standard exchange", "—"),
    66: ("sil", False, "srsRAN (an open 4G/5G radio stack) on a software radio link", "srsRAN's scheduler"),
    # ---- energy, facility and industrial
    30: ("sil", False, "the Tennessee Eastman plant with its standard control, the control run in OpenPLC (an IEC 61131-3 runtime)", "Tennessee Eastman decentralized control on OpenPLC"),
    33: ("sil", False, "CityLearn (batteries, solar, EV charging)", "CityLearn's rule-based controller"),
    34: ("gpu", True, "server and card power caps on the GPU machines (PDU and UPS hardware: modelled)", "nvidia-smi power cap"),
    35: ("sil", False, "EnergyPlus's data-center model through Sinergym", "EnergyPlus setpoint control"),
    36: ("sil", False, "CityLearn's price and carbon signals", "CityLearn's rule-based controller"),
    40: ("sil", False, "EnergyPlus's reference hospital", "EnergyPlus setpoint control"),
    42: ("sil", True, "AquaCrop (the UN FAO's crop and irrigation model); greenhouse settings modelled", "AquaCrop irrigation schedule"),
    43: ("modelled", False, "pipelines: the standard simulators are commercial", "—"),
    47: ("modelled", False, "mineral processing: the standard simulators are commercial", "—"),
    48: ("sil", False, "district heating in the Modelica Buildings library (OpenModelica)", "the library's own controls"),
    49: ("sil", False, "ANDES on the IEEE 39-bus system with its standard governor and exciter models", "the TGOV1 and IEEEG1 turbine models"),
    50: ("sil", False, "OpenDSS inverters (volt-var, volt-watt) and OpenFAST wind turbines with NREL's ROSCO controller", "IEEE 1547 inverter curves, ROSCO"),
    52: ("sil", True, "IndPenSim (the industrial penicillin fermentation benchmark); other plant settings modelled", "IndPenSim's recipe control"),
    67: ("sil", False, "EnergyPlus buildings through Sinergym", "EnergyPlus setpoint control"),
    68: ("sil", False, "OpenDSS on the IEEE 13, 34 and 123-bus feeders", "OpenDSS regulator and capacitor controls"),
    69: ("modelled", False, "chip fabs: the SMT2020 testbed is published, an open runnable model is not yet found", "—"),
    70: ("sil", False, "EPANET (the US EPA's water network model) and BSM1 (the wastewater benchmark)", "EPANET rules, BSM1 PI loops"),
    # ---- physics, robotics and autonomous
    28: ("sil", False, "MuJoCo with the Menagerie robot models", "ros2_control"),
    29: ("sil", False, "Open-RMF (ROS fleet management) in Gazebo", "Open-RMF"),
    31: ("sil", False, "PX4 software-in-the-loop with Gazebo and JSBSim", "the PX4 autopilot"),
    32: ("sil", False, "Basilisk (an open spacecraft simulator) with its flight-software modules", "Basilisk flight software"),
    44: ("modelled", False, "rail traction: the standard simulators are commercial", "—"),
    45: ("modelled", False, "ship propulsion: no open, standard simulator", "—"),
    51: ("modelled", False, "elevators: the standard simulators are commercial", "—"),
    71: ("sil", False, "FASTSim (NREL's vehicle energy simulator); driving in CARLA with Autoware", "FASTSim controls, Autoware"),
    # ---- the standard applications' services (103)
    72: ("cluster", False, "Online Boutique", "Kubernetes HPA"), 73: ("cluster", False, "TeaStore", "Kubernetes HPA"),
    74: ("cluster", False, "Sock Shop", "Kubernetes HPA"), 75: ("cluster", False, "DeathStarBench hotel", "Kubernetes HPA"),
    76: ("cluster", False, "DeathStarBench social network", "Kubernetes HPA"), 77: ("cluster", False, "DeathStarBench media", "Kubernetes HPA"),
    78: ("cluster", False, "Train-Ticket", "Kubernetes HPA"), 79: ("cluster", False, "the queue consumers and functions", "KEDA"),
    # ---- the managers' settings (175): the 9 best and the cluster's own, kept; rivals out
    80: ("cluster", False, "kube-scheduler (its configuration file: real on clusters we run ourselves, the GPU machines and GitHub; the three clouds' managed clusters let no one change it)", "itself"),
    81: ("cluster", False, "the HPA controller's flags (as kube-scheduler: real on clusters we run ourselves, closed on the managed clouds)", "itself"),
    82: ("cluster", False, "metrics-server (its start-up flags: a flag wire restarts it with the new value and hands the old back)", "itself"),
    83: ("cluster", False, "VPA, suggest only (its recommender's start-up flags, the same flag wire)", "itself"),
    84: ("cluster", False, "KEDA", "itself"), 85: ("cluster", False, "Karpenter (AWS, Azure)", "itself"),
    86: ("cluster", False, "the Cluster Autoscaler (Google's cloud, where Karpenter has no official provider)", "itself"),
    87: ("cluster", False, "Kueue", "itself"), 92: ("cluster", False, "KubeRay", "itself"),
    97: ("cluster", False, "JobSet and LeaderWorkerSet", "itself"), 103: ("cluster", False, "the cluster-proportional autoscaler (its ConfigMap, read live; found by its Deployment on a real cluster)", "itself"),
    105: ("cluster", False, "Argo Workflows", "itself"),
    93: ("gpu", False, "NVIDIA GPU Operator", "itself"), 98: ("gpu", False, "vLLM", "itself"),
    99: ("gpu", False, "llm-d (Kubernetes' own distributed serving, on LeaderWorkerSet)", "itself"),
    102: ("host", False, "Intel's Kubernetes Power Manager (Intel bare metal only)", "itself"),
    88: ("out", False, "Volcano: Kueue keeps the batch line", "—"), 89: ("out", False, "NVIDIA KAI: Kueue keeps the batch line", "—"),
    90: ("out", False, "Koordinator", "—"), 91: ("out", False, "Crane", "—"),
    94: ("out", False, "the descheduler: Karpenter packs the machines", "—"), 95: ("out", False, "Knative: KEDA scales the functions", "—"),
    96: ("out", False, "YuniKorn: Kueue keeps the batch line", "—"),
    100: ("out", False, "NVIDIA Dynamo: a rival of llm-d for distributed serving", "—"),
    101: ("out", False, "HAMi: the GPU Operator shares the cards", "—"),
    104: ("out", False, "scheduler-plugins' capacity scheduling: Kueue keeps the quotas", "—"),
}

KIND_WORDS = {
    "cluster": "real software on the cluster", "data": "real data software in the cluster",
    "gpu": "real on the 8-GPU machines", "host": "real on the machine's own system",
    "sil": "real controller on the field's standard simulator", "modelled": "stays modelled", "out": "out (a rival)",
}
GITHUB = {"cluster": "L small / S at 100 copies", "data": "L", "gpu": "S (no GPU on GitHub)", "host": "L (cgroups); S (frequency, RAPL)",
          "sil": "S, outside simulator", "modelled": "S, our model", "out": "—"}
PAID = {"cluster": "L, with the cloud's bill", "data": "L", "gpu": "L, the card's meter", "host": "L on bare metal",
        "sil": "S, outside simulator", "modelled": "S, our model", "out": "—"}
REALM_WORDS = {"compute_ai_cloud": "Compute, AI and cloud", "distribution_specialized": "Distribution and specialized",
               "energy_facility_industrial": "Energy, facility and industrial", "physics_robotics_autonomous": "Physics, robotics and autonomous"}


# the rivals' families: retired from the organism on 25 December (evening), their numbers kept (tools/organism_v28.py, RIVAL)
OUT_MGR = {88: "volcano", 89: "kai", 90: "koordinator", 91: "crane", 94: "descheduler", 95: "knative", 96: "yunikorn",
           100: "dynamo", 101: "hami", 104: "scheduler-plugins"}
MANIFEST = ROOT / "results" / "organism_v28" / "ORGANISM_V28.json"


def retired_by_manager():
    import json
    rec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return collections.Counter(r["muscle"].split(".")[0] for r in rec.get("retired", []))


def families():
    rows = list(csv.DictReader(open(CATALOG, encoding="utf-8")))
    fam = collections.OrderedDict()
    for r in rows:
        fam.setdefault(int(r["family_id"]), {"family": r["family"], "realm": r["realm"], "n": 0})["n"] += 1
    missing = sorted(set(fam) - set(MAP))
    extra = sorted(set(MAP) - set(fam) - set(OUT_MGR))
    if missing or extra:
        raise SystemExit(f"the map and the catalog differ: families not mapped {missing}, mapped but not in the catalog {extra}")
    return len(rows), fam


def render():
    total, fam = families()
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["family_id", "family", "realm", "muscles", "kind", "partly", "plugs_into", "native_controller", "github", "paid"])
    for fid, f in fam.items():
        k, part, what, native = MAP[fid]
        w.writerow([fid, f["family"], f["realm"], f["n"], k, "partly" if part else "", what, native, GITHUB[k], PAID[k]])
    retired = retired_by_manager()
    for fid, key in OUT_MGR.items():
        if fid not in fam:
            w.writerow([fid, f"retired: {key}", "compute_ai_cloud", 0, "out", "", MAP[fid][2], MAP[fid][3], "—", "—"])
    by_kind = collections.Counter()
    fams_kind = collections.Counter()
    partly_n = 0
    for fid, f in fam.items():
        by_kind[MAP[fid][0]] += f["n"]
        fams_kind[MAP[fid][0]] += 1
        partly_n += f["n"] if MAP[fid][1] else 0
    n_retired = sum(retired.values())
    real = sum(by_kind[k] for k in ("cluster", "data", "gpu", "host"))
    L = ["# The omni-v28 organism, family by family", "",
         f"The organism is the {total:,} muscles of `v28/catalog_v28.csv`, one body, nothing added and nothing removed here. "
         "Every one of its 104 families is listed with the real software, simulator or hardware its settings plug into, the "
         "native controller Omni-Compass sits on, and the evidence class it earns on GitHub's machines and on the paid "
         "machines (the three clouds, 8× Hopper H100, 8× Blackwell B200). Written by `tools/organism_map_v28.py`; the "
         "founder's order of 25 December 2026: go through the 104 families and bring the list and the count, then build "
         "it and run it on GitHub's machines before any money.", "",
         "## The count", "",
         "| Where the settings go | Families | Muscles |", "|---|---|---|"]
    for k in ("cluster", "data", "gpu", "host", "sil", "modelled"):
        L.append(f"| {KIND_WORDS[k]} | {fams_kind[k]} | {by_kind[k]:,} |")
    L += [f"| **all** | **{len(fam)}** | **{total:,}** |", "",
          f"Retired as rivals of a kept manager (the 9-best stack, 25 December): {len(OUT_MGR)} families, {n_retired} settings, "
          "their numbers kept and never reused; their places taken by settings of the kept managers, each read in its maker's "
          "source (`tools/organism_v28.py`).", "",
          f"- **Real software or hardware:** {real:,} muscles (cluster, data, GPU machines, the machine's own system).",
          f"- **A real native controller on its field's standard simulator:** {by_kind['sil']:,} muscles (the physics simulated, "
          "the controller code real: software in the loop).",
          f"- **Stays our own model:** {by_kind['modelled']:,} muscles, every report saying so on its rows.",

          f"- **Partly:** {partly_n:,} of the muscles above sit in families whose main settings are real while a few have nothing "
          "real behind them; those few stay modelled inside the family.", "",
          "On GitHub's machines there is no GPU: the GPU families run on the modelled card there (class S) and become real on "
          "the 8-GPU machines. The 100-copy cluster runs on KWOK nodes (class S); a small real cluster on one GitHub machine "
          "gives class L. The simulators are the same everywhere.", ""]
    L += ["## Retired as rivals", "", "| # | Manager | Settings retired | Why |", "|---|---|---|---|"]
    for fid, key in OUT_MGR.items():
        L.append(f"| {fid} | {key} | {retired.get(key, 0)} | {MAP[fid][2]} |")
    L.append("")
    for realm in REALM_WORDS:
        L += [f"## {REALM_WORDS[realm]}", "",
              "| # | Family | Muscles | Where | Plugs into | Native controller | GitHub | Paid machines |",
              "|---|---|---|---|---|---|---|---|"]
        for fid, f in fam.items():
            if f["realm"] != realm:
                continue
            k, part, what, native = MAP[fid]
            L.append(f"| {fid} | {f['family']} | {f['n']} | {KIND_WORDS[k]}{' (partly)' if part else ''} | {what} | {native} | "
                     f"{GITHUB[k]} | {PAID[k]} |")
        L.append("")
    sys.path.insert(0, str(ROOT))
    from tools.legal import stamp   # the notice under the title and at the end, written once in tools/legal.py
    return "\n".join(stamp(L)) + "\n", out.getvalue()


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    md, data = render()
    if "--check" in argv:
        bad = [p.name for p, t in ((OUT_MD, md), (OUT_CSV, data)) if not p.exists() or p.read_text(encoding="utf-8") != t]
        if bad:
            print(f"organism map: {', '.join(bad)} differ (python3 tools/organism_map_v28.py)")
            return 1
        print("organism map: current")
        return 0
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_CSV.write_text(data, encoding="utf-8")
    print(md.split("## The count")[1].split("On GitHub")[0].strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
