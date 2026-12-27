# Omni-Compass organism: what a company stack runs, and what ours has

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Status words: **IN** = running in the GitHub organism today, both arms. **SWAP** = built and runnable, but only one at a time
as a rival, not inside the organism. **ADD** = can be added on GitHub, no money. **BUILD** = no open-source product to
install; built from the published method and tuned fairly. **HW** = needs real hardware (Lambda or a cloud, the founder's
word and the cost first). **LIC** = a paid product; needs a licence.

**The benchmark rule (the founder's order of 27 December):** only software whose source code is open and whose licence
allows running and publishing it is installed and named in a benchmark. Methods with no open product (PID, MPC, Kalman and
the rest) are written from their published method by us and named as our implementation of that method, never as anyone's
product. Paid or closed products are never installed, run or named in a result; many of their licences also forbid publishing
benchmarks. Source-available licences that are not open source are left out and their open forks used instead: OpenTofu
(not Terraform), OpenBao (not Vault), Valkey (not Redis), OpenSearch where a search store is needed. Every component's
licence is written beside it in the organism's register before its first run.

What the 1,751 counts (28 December; it was 1,556 before the rival methods' 193 parameters and 1,749 before SelfTune's two): the catalog of muscles (settings and mechanisms) Omni-Compass can turn, across every domain. It does
not count rival controllers or optimizers. Those are listed here.

Other people's benchmarks taken apart and counted against Omni-Compass's: `docs/PUBLISHED_BENCHMARKS_COUNTED.md`.

## A. Native managers (the 26 in the organism)

| Manager | Status |
|---|---|
| Kubernetes scheduler; copy manager (HPA, in kube-controller-manager); API priority and fairness; kubelet | IN |
| KEDA; memory manager (VPA: recommender, updater, admission) | IN |
| Karpenter (machines) | IN |
| Kueue; KubeRay; LeaderWorkerSet; JobSet; Argo Workflows | IN |
| Cluster-proportional autoscaler; CoreDNS | IN |
| Istio; Cilium; Envoy Gateway | IN |
| CloudNativePG (PostgreSQL); Strimzi (Kafka); Valkey (cache); Rook with Ceph (storage) | IN |
| vLLM; llm-d inference scheduler | IN |
| OpenKruise; Intel power manager; the machines' own Linux kernel (node agent) | IN |
| Descheduler; scheduler-plugins capacity scheduling | IN (together stack) |

## B. Rival managers on hand, not yet inside the organism

| Manager | Status |
|---|---|
| Cluster autoscaler (the other machine manager; never beside Karpenter) | SWAP |
| Volcano; Apache YuniKorn; KAI scheduler; Koordinator scheduler | SWAP |
| Knative autoscaler and serving | SWAP |

## C. Optimizers (missing)

| Optimizer | Method | Status |
|---|---|---|
| Crane | Load forecasting; sets copy targets and sizes | ADD (built for an earlier side test) |
| Koordinator manager | Quality of service, colocation, lending spare capacity | ADD (programs on hand) |
| Goldilocks | Recommends only, never acts | not a rival (nothing to beat) |
| SelfTune and its successor OPPerTune (Microsoft, MIT) | Tunes a manager's settings online from a reward (Bluefin, a two-point gradient method; OPPerTune adds Bayesian optimization, DDPG, exponential weights and more) | IN for SelfTune (28 December, the fifteenth stamp: its own code, pinned, tunes each service's use target in the methods stack's `selftune` plan; its step size and probe radius are wires V28-0722 and V28-0723); ADD for OPPerTune (source read, commit 74334d0: its tuners import only with PyTorch, Vowpal Wabbit and numpy below 2 installed, which cannot sit beside the stack's own; `docs/PUBLISHED_BENCHMARKS_COUNTED.md`) |
| Autothrottle (Microsoft, MIT) | Two levels: a controller on each container's CPU limit, an application-wide bandit setting their targets | ADD (source read; its three applications are already in the organism) |
| MLOS (Microsoft, MIT) | Tuning experiments: Bayesian optimizers and a benchmark runner | ADD |
| Paid optimizers | Commercial | never installed, run or named (the benchmark rule) |

## D. Control and optimizing methods as rival optimizers (built 27 December: `standard/methods`, the `methods` stack)

Each runs as a native optimizer on the stack, then with Omni-Compass on top, on the same day.

| Method | What it does | Status |
|---|---|---|
| PID | Corrects by error, its sum and its rate | IN (P, PI, PD, PID, cascade, feedforward) |
| MPC (model predictive control) | Predicts ahead, plans the next moves under limits | IN (nonlinear, economic, tube) |
| Kalman filter (with a predictive scaler) | Estimates the true load and trend from noisy readings | IN (Kalman, extended, unscented, particle, moving-horizon) |
| LQR | Textbook optimal control on a linear model | IN (LQR, LQG) |
| Adam and gradient tuners | Steps downhill on the cost, adapting step sizes | IN (SGD, momentum, Adam, AdamW, RMSProp, AdaGrad, L-BFGS) |
| Bayesian optimization | Tries settings smartly, learns which pay | IN (our own GP form); MLOS and OPPerTune ADD |
| Reinforcement learning | Learns a policy from trial and reward | IN (Q-learning, discrete SAC, PPO, multi-agent) |
| Forecasting (Holt-Winters, ARIMA) | Predicts load, scales ahead | IN (Holt, Holt-Winters, ARIMA, Gaussian process, neural) |
| Fuzzy-logic control | Rules on graded readings | IN (Mamdani) |
| Genetic algorithms, simulated annealing | Search for good settings and placements | IN (genetic, differential evolution, sep-CMA-ES, particle swarm, ant colony, annealing) |
| Bin-packing heuristics | Fewest machines for the pods | IN (inside Karpenter and the scheduler) |

## E. Company platform layers (missing)

| Layer | What it does | Why it matters for Omni | Status |
|---|---|---|---|
| Git-driven deployment (Argo CD, Flux) | Puts settings back to what is in Git | Can undo Omni's moves; Omni must detect it and report | ADD |
| Disruption budgets, priority classes, preemption | Limit evictions; rank workloads | Block giving machines back | IN (the company stack, `--company`) |
| Namespace quotas, limit ranges | Team ceilings | Cap all scaling | IN (the company stack, `--company`) |
| Several machine types; spot machines mixed in | Size and price choice; spot can be taken away | Real machine savings | IN (five sizes, on-demand and spot, priced: `standard/prices.py`, `standard/karpenter_local.py`) |
| Monitoring (Prometheus and its adapter, OpenTelemetry) | Feeds the scaling numbers; uses resources | Real copy managers scale on these | ADD |
| Policy engines (Kyverno, OPA Gatekeeper) | Refuse changes that break rules | Can refuse Omni's writes | ADD |
| Release tools (Argo Rollouts, Flagger) | Gradual rollouts | Mid-day load shifts | ADD |
| Backup (Velero), certificates (cert-manager), secrets (External Secrets), runtime security (Falco, Tetragon) | Background work | Load and cost Omni must not disturb | ADD |
| Ingress controllers (NGINX, HAProxy, Traefik); a second mesh (Linkerd); a second network (Calico) | Traffic | More silos; alternatives, never two on the same job unless an interference test | ADD |
| More data software (MySQL, Percona, Redis and RabbitMQ operators; Longhorn or OpenEBS storage) | Databases, queues, storage | More silos | ADD |
| Cost and energy accounting (OpenCost, Kepler) | Sensors | Better cost and energy readings | ADD |
| Chaos tools (Chaos Mesh, LitmusChaos) and the fault day | Failures | Recovery under faults | ADD |
| Cluster lifecycle and multicluster (Cluster API, Crossplane, Karmada) | Clusters and cloud resources | A second scale above one cluster | ADD (partly; real clouds for full) |

## F. Hardware domains

| Domain | Status |
|---|---|
| Graphics cards: GPU operator, partitioning (MIG, HAMi, dynamic resource allocation) | HW (the card organ already governs card power through the cards' own tools) |
| Fast networks: RDMA, SR-IOV, InfiniBand | HW |
| Server management (Redfish, OpenBMC); processor power (RAPL powercap) | HW (the node agent reads the kernel; real meters need real machines) |
| Cooling and building controllers (BACnet, Modbus) | HW |
| HPC scheduling (Slurm) | ADD (software) / HW (at scale) |

## G. Realism of the day itself

| Item | Status |
|---|---|
| Jump-generator days from four public traffic recordings | IN |
| 13 stacked standard benchmarks (DeathStarBench three, Online Boutique, Sock Shop, TeaStore, TrainTicket, TPC-C, YCSB, pgbench, memtier, OpenMessaging, functions) | IN (modelled load, class S) |
| Kube-burner, K-Bench, ClusterLoader2 (Kubernetes at scale) | ADD |
| Newer AI-era traffic recordings (2023 to 2026) | ADD (licence check first) |
| Machines arriving at cloud speed (1 to 2 minutes) | IN (28 December: 90 s from launch to Ready, both arms; preregistration 6v) |
| Longer days so more trials fit | IN (step_s setting; 80-minute days next) |

The day's recordings (27 December, night): every base recording of the jump generator is now from 2024 to 2026 (Wikipedia
2026, Azure LLM inference 2024, Azure Pod Trace 2026, Azure multimodal inference 2024; preregistration 6t).

## H. Every method family, each a rival optimizer and a muscle Omni-Compass governs

Each method runs two ways: alone as a native optimizer on the stack, and with Omni-Compass on top. Its own parameters
(gains, horizons, noise levels, learning rates, step sizes) are also wired as muscles, so Omni-Compass governs the method
itself; it never replaces it.

| Family | Methods | Status |
|---|---|---|
| Classical control | P, PI, PD, PID, cascade, feedforward | IN |
| Optimal control | LQR, LQG, nonlinear MPC, economic MPC | IN |
| Distributed control | distributed and decentralized MPC, consensus control | IN |
| Adaptive control | model-reference adaptive control, self-tuning regulators | IN |
| Robust control | H-infinity, sliding mode, tube MPC | IN (sliding mode, tube MPC); H-infinity BUILD (needs a multivariable model) |
| State estimation | Kalman, extended Kalman, unscented Kalman, particle filters, moving-horizon estimation | IN |
| Stability and safety | Lyapunov-based control, control barrier functions, passivity-based control | IN (Lyapunov, barrier filter); passivity BUILD |
| Online optimization | online convex optimization, mirror descent, multiplicative weights | IN |
| Gradient optimization | SGD, momentum, Adam, AdamW, RMSProp, AdaGrad, L-BFGS | IN |
| Mathematical programming | linear, quadratic, nonlinear, mixed-integer programming | IN (exact for the budget forms used) |
| Distributed optimization | ADMM, primal-dual, dual decomposition | IN |
| Stochastic optimization | stochastic approximation, SPSA, stochastic programming | IN |
| Evolutionary and swarm | genetic algorithms, differential evolution, CMA-ES, particle swarm, ant colony | IN |
| Learning-based control | Q-learning, PPO, SAC, multi-agent reinforcement learning | IN |
| Decision theory | Markov decision processes, contextual bandits | IN |
| Forecasting | ARIMA, exponential smoothing (Holt-Winters), Gaussian processes, neural forecasting | IN |
| Scheduling | bin packing, constraint programming, earliest deadline first, fair share | IN (bin packing, fair share in the schedulers); the rest BUILD |
| Networks and queues | max-weight, backpressure, congestion control, admission control, load balancing | IN |
| Economic allocation | utility maximization, resource pricing, auctions | IN |
| Self-organizing | consensus, gossip | IN |
| Hybrid and supervisory | switching, supervisory, event-triggered control | IN |

## I. More infrastructure silos

| Silo | Representative mechanisms | Status |
|---|---|---|
| Operating system | systemd, cgroups v2, eBPF | partly IN (the node agent reads the kernel); ADD |
| Virtualization | KVM, QEMU, libvirt, KubeVirt | HW |
| Memory | NUMA, huge pages, memory bandwidth, cache allocation (Intel RDT) | partly IN (kubelet managers); HW for the rest |
| AI inference | vLLM (IN), SGLang, TensorRT-LLM, Triton | ADD (software) / HW (cards) |
| AI training | DeepSpeed, FSDP, training schedulers | HW |
| Network congestion | TCP BBR, CUBIC, ECN, traffic shaping | ADD (kernel settings on the machines) |
| Network acceleration | RDMA, DPDK, SR-IOV | HW |
| Storage performance | SPDK, I/O schedulers, caching, tiering | partly ADD; HW |
| Database tuning | query planners, connection pooling (PgBouncer), automatic tuning | ADD |
| Distributed processing | Spark, Flink, Ray (IN), Dask | ADD |
| Messaging and backpressure | Kafka (IN), Pulsar, RabbitMQ, NATS | ADD |
| Provisioning | OpenTofu, Pulumi | ADD (against a local test cloud only; real clouds HW) |
| Serverless | Knative (SWAP), OpenFaaS, scale to zero | ADD |
| Coordination | etcd, Raft systems, ZooKeeper | partly IN (etcd under the control plane); ADD |
| High availability | failover, replication, leader election | ADD |
| Resource economics | spot pricing, reserved capacity, placement by price | ADD |
| Software supply chain | build systems, registries, deployment pipelines | ADD |
| Traffic protection | rate limits, circuit breakers, admission control | ADD |
| Tenant isolation | fairness, quotas, priorities, reservations | ADD |
| Self-healing | health detection, remediation controllers | ADD |
| Thermal, data-center power and cooling, edge, industrial | fans, throttling, power distribution, PLCs, OPC UA | HW |

## J. Counted separately, never added together

Physical resources; muscles (settings and mechanisms); managers; sub-managers; optimizers; mathematical controllers;
estimators; solvers; wires (read and write interfaces); Omni-Compass brains (independently running instances of the law);
collective brains. The 1,751 is the muscles' catalog. Each other count is kept in its own column of the organism's register.

## K. One master organism, many configurations

One organism holds every qualified component. Each component can be switched on or off in both arms. The benchmark engine
draws the configurations: a single component, pairs, silos, domains, the full compatible organism, and random compatible
mixes from the jump generator's seeds (Monte Carlo over configurations as well as over load). The jump generator's jumps
widen from load to capacity (machines added and taken away), topology (managers joining and leaving), parameters, prices,
failures, timing, and several at once. Components that fight over the same actuator are never on together, except in a
declared interference test. Every configuration runs native and Omni-Compass on top on the same seed.

## L. Measures beyond efficiency

Besides useful work, cost, energy, latency, failures, machine-hours and the stack's own cost: the operating envelope (the
highest load each arm serves inside the line), recovery time after each burst, copies and machines after each peak, stranded
capacity, conflicts between managers, and states Omni-Compass reaches that native never does (shown, not judged, until a
rule for them is written before a run). Scale is measured, not assumed: whether the gain rises, holds or falls as the
organism grows is what the runs answer.

## Order of work

1. The eleventh build's GitHub proof (clean and together stacks).
2. The pieces that can block or overrule Omni: Git-driven deployment, disruption budgets and priorities, quotas, policy
   engines. Then several machine types with spot, the monitoring stack, and the optimizers (Crane, Koordinator).
3. The method rivals: PID, MPC, Kalman, LQR, Adam, Bayesian, reinforcement learning, forecasting, fuzzy, genetic and
   annealing, each alone and with Omni on top.
4. The octopus (each manager its own law, the head over all), self-wiring on unknown stacks, and the self-check.
5. The rest of section E, then section F on hardware with the founder's word.

Every addition runs in both arms, is written into the preregistration before its first run, and every row is reported.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
