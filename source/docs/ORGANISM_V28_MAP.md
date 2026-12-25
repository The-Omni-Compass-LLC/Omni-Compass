# The omni-v28 organism, family by family

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The organism is the 1,385 muscles of `v28/catalog_v28.csv`, one body, nothing added and nothing removed here. Every one of its 104 families is listed with the real software, simulator or hardware its settings plug into, the native controller Omni-Compass sits on, and the evidence class it earns on GitHub's machines and on the paid machines (the three clouds, 8× Hopper H100, 8× Blackwell B200). Written by `tools/organism_map_v28.py`; the founder's order of 25 December 2026: go through the 104 families and bring the list and the count, then build it and run it on GitHub's machines before any money.

## The count

| Where the settings go | Families | Muscles |
|---|---|---|
| real software on the cluster | 40 | 511 |
| real data software in the cluster | 10 | 145 |
| real on the 8-GPU machines | 9 | 122 |
| real on the machine's own system | 3 | 53 |
| real controller on the field's standard simulator | 20 | 317 |
| stays modelled | 12 | 159 |
| out (a rival) | 10 | 78 |
| **all** | **104** | **1,385** |

- **Real software or hardware:** 831 muscles (cluster, data, GPU machines, the machine's own system).
- **A real native controller on its field's standard simulator:** 317 muscles (the physics simulated, the controller code real: software in the loop).
- **Stays our own model:** 159 muscles, every report saying so on its rows.
- **Out, rivals of a kept manager:** 78 muscles; the count of 1,385 is kept by refilling them from the kept managers' own documented settings, by the organism's written rule, where enough settings pass it.
- **Partly:** 216 of the muscles above sit in families whose main settings are real while a few have nothing real behind them; those few stay modelled inside the family.

On GitHub's machines there is no GPU: the GPU families run on the modelled card there (class S) and become real on the 8-GPU machines. The 100-copy cluster runs on KWOK nodes (class S); a small real cluster on one GitHub machine gives class L. The simulators are the same everywhere.

## Compute, AI and cloud

| # | Family | Muscles | Where | Plugs into | Native controller | GitHub | Paid machines |
|---|---|---|---|---|---|---|---|
| 11 | AI Inference Serving | 24 | real on the 8-GPU machines | vLLM serving real models | vLLM's own scheduler | S (no GPU on GitHub) | L, the card's meter |
| 12 | AI Training | 18 | real on the 8-GPU machines | PyTorch training jobs run by JobSet (data, tensor and pipeline parallel) | PyTorch / JobSet | S (no GPU on GitHub) | L, the card's meter |
| 7 | Cloud VM & Capacity | 21 | real software on the cluster | the cloud's own machine groups (in the three clouds only) | AWS, Azure, Google machine groups | L small / S at 100 copies | L, with the cloud's bill |
| 3 | Container Resources | 25 | real software on the cluster | requests and limits of the apps' containers on real machines | the kubelet | L small / S at 100 copies | L, with the cloud's bill |
| 39 | Cross-Cluster, Multi-Region & Edge | 18 | stays modelled | several clusters at once (real only in a multi-cluster run with MultiKueue) | — | S, our model | S, our model |
| 64 | DPU SmartNIC & Programmable IO | 12 | stays modelled | DPUs (BlueField): not in the machines we rent | — | S, our model | S, our model |
| 14 | Distributed Cluster Managers | 15 | real software on the cluster | admission, quota, preemption and packing through Kueue and the scheduler | Kueue, kube-scheduler | L small / S at 100 copies | L, with the cloud's bill |
| 10 | GPU Fabric & RDMA | 18 | real on the 8-GPU machines (partly) | NVLink placement and collective settings inside one 8-GPU machine (RDMA across machines: modelled) | NCCL | S (no GPU on GitHub) | L, the card's meter |
| 13 | HPC & Distributed Compute | 19 | real software on the cluster | Slurm and MPI jobs on the cluster, with the HPL and HPCG loads | Slurm | L small / S at 100 copies | L, with the cloud's bill |
| 8 | Host CPU & Memory | 26 | real on the machine's own system (partly) | CPU frequency, energy preference and the RAPL power limit (bare metal only; modelled on VMs) | the Linux cpufreq governor | L (cgroups); S (frequency, RAPL) | L on bare metal |
| 65 | Kubernetes Dynamic Device Allocation | 8 | real on the 8-GPU machines | Kubernetes dynamic resource allocation with NVIDIA's DRA driver | NVIDIA DRA driver | S (no GPU on GitHub) | L, the card's meter |
| 4 | Kubernetes Placement & Scheduling | 21 | real software on the cluster (partly) | affinity, anti-affinity, topology spread (NUMA and GPU topology on the GPU machines) | kube-scheduler | L small / S at 100 copies | L, with the cloud's bill |
| 2 | Kubernetes Workload Scaling | 32 | real software on the cluster | HPA, KEDA and VPA on the standard apps | Kubernetes HPA, KEDA, VPA | L small / S at 100 copies | L, with the cloud's bill |
| 9 | GPU Hardware | 22 | real on the 8-GPU machines | the card's power limit, clocks, MIG and modes through NVML | the GPU's firmware and driver | S (no GPU on GitHub) | L, the card's meter |
| 5 | Node Fleet & Karpenter-Class Control | 24 | real software on the cluster | Karpenter (AWS, Azure) and the Cluster Autoscaler (Google) adding and removing real machines | Karpenter / Cluster Autoscaler | L small / S at 100 copies | L, with the cloud's bill |
| 6 | OpenShift & Machine API | 9 | stays modelled | OpenShift's machine API (Red Hat's paid product; its open upstream OKD is a later option) | — | S, our model | S, our model |
| 38 | Quantum Computing Control Simulation | 16 | real controller on the field's standard simulator | Qiskit Aer (the standard quantum circuit simulator) and Qiskit's transpiler | Qiskit's transpiler and scheduler | S, outside simulator | S, outside simulator |
| 1 | Work Admission & Demand Shaping | 19 | real software on the cluster (partly) | the standard apps' gateway and queue limits; Kueue admission | Envoy Gateway limits, Kueue | L small / S at 100 copies | L, with the cloud's bill |
| 53 | Linux Kernel & OS Control | 20 | real on the machine's own system | cgroups, the CPU scheduler, huge pages and the I/O scheduler of every Linux machine | the Linux kernel | L (cgroups); S (frequency, RAPL) | L on bare metal |
| 54 | Serverless & Functions (FaaS) | 9 | real software on the cluster | the KEDA-scaled function layer | KEDA | L small / S at 100 copies | L, with the cloud's bill |
| 55 | Virtualization & Hypervisor | 9 | real software on the cluster | KubeVirt virtual machines (needs KVM: GitHub's machines and bare metal carry it) | KubeVirt | L small / S at 100 copies | L, with the cloud's bill |
| 57 | Gut: Data-plane Intake & Waste | 8 | real data software in the cluster | intake pacing, dead-letter retries and compaction in Kafka and Redis | Kafka, Redis | L | L |
| 58 | Skin: Perimeter & Admission | 5 | real software on the cluster | the gateway's rate limits, TLS cache and admission | Envoy Gateway | L small / S at 100 copies | L, with the cloud's bill |
| 60 | Media Streaming & CDN | 14 | real software on the cluster (partly) | FFmpeg transcoding workers (GPU clocks on the GPU machines) | FFmpeg workers | L small / S at 100 copies | L, with the cloud's bill |
| 61 | Game Servers & Real-Time Interactive | 12 | real software on the cluster | Agones game-server fleets with its sample server | Agones | L small / S at 100 copies | L, with the cloud's bill |
| 62 | Blockchain & Ledger Nodes | 10 | real data software in the cluster | a Bitcoin Core node on its own local test network | Bitcoin Core | L | L |
| 63 | CI/CD & Build Farms | 10 | real software on the cluster | GitHub's Actions Runner Controller scale sets | Actions Runner Controller | L small / S at 100 copies | L, with the cloud's bill |
| 72 | Standard stack: Online Boutique (Google, microservices-demo v0.10.7) | 10 | real software on the cluster | Online Boutique | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 73 | Standard stack: TeaStore (SPEC Research Group, v1.4.2) | 5 | real software on the cluster | TeaStore | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 74 | Standard stack: Sock Shop (Weaveworks) | 8 | real software on the cluster | Sock Shop | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 75 | Standard stack: DeathStarBench hotel reservation | 8 | real software on the cluster | DeathStarBench hotel | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 76 | Standard stack: DeathStarBench social network | 13 | real software on the cluster | DeathStarBench social network | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 77 | Standard stack: DeathStarBench media microservices | 14 | real software on the cluster | DeathStarBench media | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 78 | Standard stack: Train-Ticket (FudanSELab, v1.0.0) | 41 | real software on the cluster | Train-Ticket | Kubernetes HPA | L small / S at 100 copies | L, with the cloud's bill |
| 79 | Standard stack: the KEDA-scaled layer (messaging consumers, functions) | 4 | real software on the cluster | the queue consumers and functions | KEDA | L small / S at 100 copies | L, with the cloud's bill |
| 80 | v28 manager: Kubernetes scheduler (kube-scheduler) | 10 | real software on the cluster | kube-scheduler (its configuration file: real on clusters we run ourselves, the GPU machines and GitHub; the three clouds' managed clusters let no one change it) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 81 | v28 manager: Kubernetes pod scaler (kube-controller-manager, HPA controller) | 3 | real software on the cluster | the HPA controller's flags (as kube-scheduler: real on clusters we run ourselves, closed on the managed clouds) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 82 | v28 manager: Kubernetes metrics-server | 1 | real software on the cluster | metrics-server (its start-up flags: a flag wire restarts it with the new value and hands the old back) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 83 | v28 manager: Vertical Pod Autoscaler, recommend mode (kubernetes/autoscaler 1.8.1) | 8 | real software on the cluster | VPA, suggest only (its recommender's start-up flags, the same flag wire) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 84 | v28 manager: KEDA (v2.21.2) | 9 | real software on the cluster | KEDA | itself | L small / S at 100 copies | L, with the cloud's bill |
| 85 | v28 manager: Karpenter (v1.16.0; KWOK provider on GitHub; Amazon and Azure on the clouds) | 9 | real software on the cluster | Karpenter (AWS, Azure) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 86 | v28 manager: Kubernetes cluster autoscaler (1.37.0) | 14 | real software on the cluster | the Cluster Autoscaler (Google's cloud, where Karpenter has no official provider) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 87 | v28 manager: Kueue (v0.21.2) | 4 | real software on the cluster | Kueue | itself | L small / S at 100 copies | L, with the cloud's bill |
| 88 | v28 manager: Volcano (v1.16.1) | 10 | out (a rival) | Volcano: Kueue keeps the batch line | — | — | — |
| 89 | v28 manager: NVIDIA KAI scheduler | 7 | out (a rival) | NVIDIA KAI: Kueue keeps the batch line | — | — | — |
| 90 | v28 manager: Koordinator (v1.9.0) | 22 | out (a rival) | Koordinator | — | — | — |
| 91 | v28 manager: Crane | 1 | out (a rival) | Crane | — | — | — |
| 92 | v28 manager: KubeRay (v1.8.0) | 4 | real software on the cluster | KubeRay | itself | L small / S at 100 copies | L, with the cloud's bill |
| 93 | v28 manager: NVIDIA GPU Operator, device plugin and the card (NVML) | 5 | real on the 8-GPU machines | NVIDIA GPU Operator | itself | S (no GPU on GitHub) | L, the card's meter |
| 94 | v28 manager: Kubernetes descheduler (v0.37.0) | 7 | out (a rival) | the descheduler: Karpenter packs the machines | — | — | — |
| 95 | v28 manager: Knative Serving autoscaler (KPA, knative-v1.24.2) | 15 | out (a rival) | Knative: KEDA scales the functions | — | — | — |
| 96 | v28 manager: Apache YuniKorn | 5 | out (a rival) | YuniKorn: Kueue keeps the batch line | — | — | — |
| 97 | v28 manager: JobSet (v0.13.1) and LeaderWorkerSet (v1.1.0) | 6 | real software on the cluster | JobSet and LeaderWorkerSet | itself | L small / S at 100 copies | L, with the cloud's bill |
| 98 | v28 manager: vLLM | 6 | real on the 8-GPU machines | vLLM | itself | S (no GPU on GitHub) | L, the card's meter |
| 99 | v28 manager: llm-d inference scheduler | 3 | real on the 8-GPU machines | llm-d (Kubernetes' own distributed serving, on LeaderWorkerSet) | itself | S (no GPU on GitHub) | L, the card's meter |
| 100 | v28 manager: NVIDIA Dynamo planner | 3 | out (a rival) | NVIDIA Dynamo: a rival of llm-d for distributed serving | — | — | — |
| 101 | v28 manager: HAMi (GPU sharing) | 4 | out (a rival) | HAMi: the GPU Operator shares the cards | — | — | — |
| 102 | v28 manager: Intel Kubernetes Power Manager | 7 | real on the machine's own system | Intel's Kubernetes Power Manager (Intel bare metal only) | itself | L (cgroups); S (frequency, RAPL) | L on bare metal |
| 103 | v28 manager: cluster-proportional-autoscaler (v1.11.0) | 4 | real software on the cluster | the cluster-proportional autoscaler (its ConfigMap, read live; found by its Deployment on a real cluster) | itself | L small / S at 100 copies | L, with the cloud's bill |
| 104 | v28 manager: kubernetes-sigs scheduler-plugins (v0.36.8, Capacity Scheduling) | 4 | out (a rival) | scheduler-plugins' capacity scheduling: Kueue keeps the quotas | — | — | — |
| 105 | v28 manager: Argo Workflows (v4.1.8) | 4 | real software on the cluster | Argo Workflows | itself | L small / S at 100 copies | L, with the cloud's bill |

## Distribution and specialized

| # | Family | Muscles | Where | Plugs into | Native controller | GitHub | Paid machines |
|---|---|---|---|---|---|---|---|
| 20 | Cache & Memory Services | 16 | real data software in the cluster | Redis (Valkey) | Redis | L | L |
| 26 | Commerce & Payment Systems | 15 | stays modelled | payment routing and fraud gates: no open, standard payment system carries these settings | — | S, our model | S, our model |
| 22 | Data Analytics & ETL | 15 | real data software in the cluster | Apache Spark run by its Kubernetes operator, with a TPC-DS-style load | Spark | L | L |
| 18 | Database & Transactions | 19 | real data software in the cluster | PostgreSQL run by CloudNativePG | PostgreSQL | L | L |
| 19 | Messaging & Streaming | 22 | real data software in the cluster | Kafka run by Strimzi | Kafka | L | L |
| 15 | Network Routing & Switching | 19 | real software on the cluster (partly) | load-balancing weights, route weights and limits in the gateway (switch hardware: modelled) | Envoy Gateway | L small / S at 100 copies | L, with the cloud's bill |
| 24 | Observability & Telemetry | 9 | real software on the cluster | Prometheus and the OpenTelemetry collector | Prometheus, OpenTelemetry | L small / S at 100 copies | L, with the cloud's bill |
| 25 | Reliability, Security & Recovery | 18 | real software on the cluster (partly) | restarts, rollbacks and isolation through Kubernetes' own rollouts | Kubernetes controllers | L small / S at 100 copies | L, with the cloud's bill |
| 23 | Runtime & Application | 21 | real data software in the cluster | the Java apps' heap, threads and pools (TeaStore, Train-Ticket) | the JVM | L | L |
| 21 | Search, Indexing & Vector DB | 16 | real data software in the cluster | OpenSearch, and Qdrant for vectors | OpenSearch, Qdrant | L | L |
| 16 | Service Mesh & API Reliability | 16 | real software on the cluster | circuit breakers, retries, timeouts in the mesh | Istio | L small / S at 100 copies | L, with the cloud's bill |
| 17 | Storage Block/File/Object | 20 | real software on the cluster (partly) | the clouds' disks through their CSI drivers (size, IOPS, throughput) | the cloud's CSI driver | L small / S at 100 copies | L, with the cloud's bill |
| 66 | Telecom RAN & Edge Radio | 12 | real controller on the field's standard simulator | srsRAN (an open 4G/5G radio stack) on a software radio link | srsRAN's scheduler | S, outside simulator | S, outside simulator |
| 27 | Workflow, Logistics & Fulfillment | 15 | real software on the cluster (partly) | workflow admission, retries and back-off in Argo Workflows | Argo Workflows | L small / S at 100 copies | L, with the cloud's bill |
| 41 | Medical Imaging & Clinical Systems | 12 | real data software in the cluster | Orthanc (an open PACS image archive) and HAPI FHIR (an open health-record server) | Orthanc, HAPI FHIR | L | L |
| 46 | Ports & Maritime Logistics | 12 | stays modelled | port cranes and berths: no open, standard port simulator | — | S, our model | S, our model |
| 56 | Content Delivery & Edge Cache | 6 | real data software in the cluster | Varnish cache in front of the apps | Varnish | L | L |
| 59 | Financial Markets & Trading Systems | 14 | stays modelled | exchange matching engines: no open, standard exchange | — | S, our model | S, our model |

## Energy, facility and industrial

| # | Family | Muscles | Where | Plugs into | Native controller | GitHub | Paid machines |
|---|---|---|---|---|---|---|---|
| 67 | Building & Critical Environment HVAC | 15 | real controller on the field's standard simulator | EnergyPlus buildings through Sinergym | EnergyPlus setpoint control | S, outside simulator | S, outside simulator |
| 35 | Cooling, Chillers & Thermodynamics | 18 | real controller on the field's standard simulator | EnergyPlus's data-center model through Sinergym | EnergyPlus setpoint control | S, outside simulator | S, outside simulator |
| 33 | Energy Storage & Microgrid | 19 | real controller on the field's standard simulator | CityLearn (batteries, solar, EV charging) | CityLearn's rule-based controller | S, outside simulator | S, outside simulator |
| 36 | Facility & Grid Optimization | 15 | real controller on the field's standard simulator | CityLearn's price and carbon signals | CityLearn's rule-based controller | S, outside simulator | S, outside simulator |
| 68 | Grid Transmission & Distribution | 12 | real controller on the field's standard simulator | OpenDSS on the IEEE 13, 34 and 123-bus feeders | OpenDSS regulator and capacitor controls | S, outside simulator | S, outside simulator |
| 30 | Industrial PLC & Process Automation | 18 | real controller on the field's standard simulator | the Tennessee Eastman plant with its standard control, the control run in OpenPLC (an IEC 61131-3 runtime) | Tennessee Eastman decentralized control on OpenPLC | S, outside simulator | S, outside simulator |
| 34 | PDU, UPS & Electrical Distribution | 18 | real on the 8-GPU machines (partly) | server and card power caps on the GPU machines (PDU and UPS hardware: modelled) | nvidia-smi power cap | S (no GPU on GitHub) | L, the card's meter |
| 69 | Semiconductor Fab & Precision Manufacturing | 13 | stays modelled | chip fabs: the SMT2020 testbed is published, an open runnable model is not yet found | — | S, our model | S, our model |
| 70 | Water Wastewater & Pumping | 12 | real controller on the field's standard simulator | EPANET (the US EPA's water network model) and BSM1 (the wastewater benchmark) | EPANET rules, BSM1 PI loops | S, outside simulator | S, outside simulator |
| 40 | Healthcare Critical Environments | 13 | real controller on the field's standard simulator | EnergyPlus's reference hospital | EnergyPlus setpoint control | S, outside simulator | S, outside simulator |
| 42 | Agriculture & Irrigation | 14 | real controller on the field's standard simulator (partly) | AquaCrop (the UN FAO's crop and irrigation model); greenhouse settings modelled | AquaCrop irrigation schedule | S, outside simulator | S, outside simulator |
| 43 | Oil & Gas Pipelines | 14 | stays modelled | pipelines: the standard simulators are commercial | — | S, our model | S, our model |
| 47 | Mining & Mineral Processing | 14 | stays modelled | mineral processing: the standard simulators are commercial | — | S, our model | S, our model |
| 48 | District Heating & Cooling | 13 | real controller on the field's standard simulator | district heating in the Modelica Buildings library (OpenModelica) | the library's own controls | S, outside simulator | S, outside simulator |
| 49 | Power Generation & Turbine Control | 14 | real controller on the field's standard simulator | ANDES on the IEEE 39-bus system with its standard governor and exciter models | the TGOV1 and IEEEG1 turbine models | S, outside simulator | S, outside simulator |
| 50 | Renewable Generation & Inverter Control | 13 | real controller on the field's standard simulator | OpenDSS inverters (volt-var, volt-watt) and OpenFAST wind turbines with NREL's ROSCO controller | IEEE 1547 inverter curves, ROSCO | S, outside simulator | S, outside simulator |
| 52 | Pharmaceutical & Food Manufacturing | 14 | real controller on the field's standard simulator (partly) | IndPenSim (the industrial penicillin fermentation benchmark); other plant settings modelled | IndPenSim's recipe control | S, outside simulator | S, outside simulator |

## Physics, robotics and autonomous

| # | Family | Muscles | Where | Plugs into | Native controller | GitHub | Paid machines |
|---|---|---|---|---|---|---|---|
| 71 | Automotive EV & Mobile Powertrain | 14 | real controller on the field's standard simulator | FASTSim (NREL's vehicle energy simulator); driving in CARLA with Autoware | FASTSim controls, Autoware | S, outside simulator | S, outside simulator |
| 31 | Aviation & Autonomous Flight | 28 | real controller on the field's standard simulator | PX4 software-in-the-loop with Gazebo and JSBSim | the PX4 autopilot | S, outside simulator | S, outside simulator |
| 29 | Robotics Fleet & Warehouse Automation | 17 | real controller on the field's standard simulator | Open-RMF (ROS fleet management) in Gazebo | Open-RMF | S, outside simulator | S, outside simulator |
| 28 | Robotics Motion Control | 26 | real controller on the field's standard simulator | MuJoCo with the Menagerie robot models | ros2_control | S, outside simulator | S, outside simulator |
| 32 | Spacecraft & Flight Software | 14 | real controller on the field's standard simulator | Basilisk (an open spacecraft simulator) with its flight-software modules | Basilisk flight software | S, outside simulator | S, outside simulator |
| 44 | Rail Traction & Train Control | 14 | stays modelled | rail traction: the standard simulators are commercial | — | S, our model | S, our model |
| 45 | Marine Propulsion & Vessel Automation | 12 | stays modelled | ship propulsion: no open, standard simulator | — | S, our model | S, our model |
| 51 | Elevators & Vertical Transport | 12 | stays modelled | elevators: the standard simulators are commercial | — | S, our model | S, our model |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
