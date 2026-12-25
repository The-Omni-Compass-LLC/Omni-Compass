# The managers of the omni-v28 organism: what is in, what is to add

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Every manager here is a native controller. Omni-Compass sits on top of it and never replaces it. The list was made from
three sources: the organism's own table (`v28/managers_v28.csv`), the managers named to the founder, and a sweep of the
CNCF landscape (the Cloud Native Computing Foundation's public map of the industry, its data file `landscape.yml`, read
section by section: Scheduling & Orchestration, Continuous Optimization, Serverless, Inference, Training, AI Native
Infra, Automation & Configuration). 96 open-source managers in all: 18 in the stack, 78 to add.

## 1. In the stack (18)

| # | Manager | Version | Omni wired to it |
| --- | --- | --- | --- |
| 1 | Kubernetes pod autoscaler (HPA) | Kubernetes 1.37.4 | yes, live-tested |
| 2 | KEDA | v2.21.2 | yes, live-tested |
| 3 | Kueue | v0.21.2 | yes, live-tested |
| 4 | Karpenter | v1.16.0 | yes, live-tested |
| 5 | scheduler-plugins (Capacity Scheduling) | v0.36.8 | yes, live-tested |
| 6 | Volcano | v1.16.1 | yes, live-tested |
| 7 | KubeRay | v1.8.0 | yes, live-tested |
| 8 | LeaderWorkerSet | v1.1.0 | yes, live-tested |
| 9 | JobSet | v0.13.1 | yes, live-tested |
| 10 | Knative Serving autoscaler | knative-v1.24.2 | yes, live-tested |
| 11 | cluster-proportional-autoscaler | v1.11.0 | yes, live-tested (its settings inside a JSON document) |
| 12 | Koordinator | v1.9.0 | running; its wire next |
| 13 | Argo Workflows | v4.1.8 | running; its wire next |
| 14 | Kubernetes scheduler | 1.37.4 | flag wire (step 8) |
| 15 | metrics-server | KWOK's | flag wire (step 8) |
| 16 | Vertical Pod Autoscaler (recommend) | 1.8.1 | flag wire (step 8) |
| 17 | descheduler | v0.37.0 | flag wire (step 8) |
| 18 | cluster autoscaler | 1.37.0 | in place of Karpenter in some runs; flag wire (step 8) |

## 2. To add (78)

Where each one runs: **stack** (the test stack, now), **chip** (the 8-card machines), **host** (a metered machine),
**own** (outside Kubernetes, its own small test cluster).

| # | Manager | Runs on | # | Manager | Runs on |
| --- | --- | --- | --- | --- | --- |
| 1 | Apache YuniKorn (built) | stack | 40 | Clusternet | stack |
| 2 | OpenKruise (built, parked) | stack | 41 | KubeAdmiral | stack |
| 3 | NVIDIA KAI Scheduler | stack, chip | 42 | KubeFleet | stack |
| 4 | Crane | stack | 43 | KubeStellar | stack |
| 5 | addon-resizer | stack | 44 | Crossplane | stack |
| 6 | Gödel | stack | 45 | KubeEdge | stack |
| 7 | Armada | stack | 46 | OpenYurt | stack |
| 8 | OpenCost (a cost reading) | stack | 47 | DolphinScheduler | stack |
| 9 | kube-green | stack | 48 | Kestra | stack |
| 10 | kube-downscaler | stack | 49 | Prefect | stack |
| 11 | Cluster API | stack | 50 | Temporal | stack |
| 12 | In-place pod resize | stack | 51 | OpenFaaS | stack |
| 13 | Slinky (Slurm on Kubernetes) | stack | 52 | Fission | stack |
| 14 | Kubeflow Trainer | stack | 53 | Apache OpenWhisk | stack |
| 15 | MPI Operator | stack | 54 | Nuclio | stack |
| 16 | Flux Operator | stack | 55 | KubeElasti | stack |
| 17 | Koordinator's descheduler | stack | 56 | OpenFunction | stack |
| 18 | Goldilocks | stack | 57 | KAITO | stack, chip |
| 19 | KRR | stack | 58 | llmaz | stack, chip |
| 20 | Winter Soldier | stack | 59 | RoleBasedGroup (RBG) | stack, chip |
| 21 | KServe | stack, chip | 60 | Volcano Kthena | stack, chip |
| 22 | Tekton | stack | 61 | Seldon Core | stack, chip |
| 23 | Flyte | stack | 62 | KubeDL | stack |
| 24 | Dynamic Resource Allocation | stack, chip | 63 | Topograph | stack, chip |
| 25 | Karmada | stack | 64 | SGLang | chip |
| 26 | Open Cluster Management | stack | 65 | Text Generation Inference | chip |
| 27 | Liqo | stack | 66 | NVIDIA Triton | chip |
| 28 | NVIDIA GPU Operator (time-slicing, MIG) | chip | 67 | Docker Swarm | own |
| 29 | HAMi | chip | 68 | Apache Mesos (retired by Apache) | own |
| 30 | vLLM | chip | 69 | OpenNebula | own |
| 31 | llm-d | chip | 70 | Backend.AI | own |
| 32 | NVIDIA Dynamo | chip | 71 | Azure Service Fabric | own |
| 33 | AIBrix | chip | 72 | Nomad (its license is no longer open source since 2023) | own |
| 34 | Intel Kubernetes Power Manager | host | 73 | Katalyst | stack |
| 35 | Linux cpufreq | host | 74 | Agones | stack |
| 36 | Kepler (the power reading) | host | 75 | Fluid | stack |
| 37 | Slurm | own | 76 | Capsule | stack |
| 38 | HTCondor | own | 77 | Kruize | stack |
| 39 | OpenPBS | own | 78 | OpenStack's scheduler | own |

## 3. Paid or closed (benchmark targets, never built in)

IBM Turbonomic, Cast AI, Spot.io, StormForge, ScaleOps, PerfectScale by DoiT, Kubex (Densify), Akamas, Opsani, Sedai,
Zesty, Granulate, CloudPilot AI, CloudZero, Platform9 Elastic Machine Pool, BMC Helix, ControlTheory, ParallelIQ, mPLAT,
vamp.io, TRaaS HAS, Kubecost Enterprise, Dynatrace, Datadog, IBM LSF, Altair PBS Pro, Amazon ECS, and the clouds' own
(GKE Autopilot, EKS Auto Mode, AKS node auto-provisioning). Google's Borg, Meta's Twine and the clouds' in-house machine
managers (Azure's Fabric Controller) are not sold at all; they sit under both arms of every cloud run.

## 4. Left out of the landscape, and why

Kubernetes distributions (k0s, kcp and the like: packagings of Kubernetes, not managers), set-up and infrastructure-as-code
tools (Terraform, Ansible, Pulumi: they set things up once, they do not steer them), the training frameworks (DeepSpeed,
Megatron-LM, Horovod: the work itself, not managers of machines), libraries and runtimes (kube-rs, Wasm runtimes).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
