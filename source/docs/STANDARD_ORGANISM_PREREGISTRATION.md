# The standard organism: preregistration (omni-v28 rehearsal on GitHub's machines)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Written before any run. Every rule below is the same for both arms. The code is `standard/`. The founder's order of
22 December 2026: stack every standard test the industry knows into one organism, Kubernetes and every native manager
on it, Omni-Compass on top; run it on GitHub's machines at 10 and 100 copies first, then a flat 10 copies on Azure, AWS,
Google and the 8× H100 chip.

## 1. What this run is and is not

- **Class S.** The control plane (kube-apiserver, etcd, scheduler, controller manager, Kubernetes 1.37.4) and every
  manager are the real programs, built from their release tags. The machines are **KWOK nodes** (the Kubernetes
  project's own tool for clusters at scale, v0.8.0). The work is **modelled** (`standard/plant.py`). So this run proves
  the wiring and shows how the real managers and Omni-Compass decide at 10 and 100 copies; its response times, failures
  and energy are modelled, never measured. The paid runs (clouds, chip) are where the apps run for real.
- It is never compared with a result of another engine or another harness.

## 2. The organism (one copy)

The seven standard web applications, from their makers' own Kubernetes files, pinned (`standard/sources.lock.json`:
commit and the git object of the exact file or folder; `standard/fetch.sh` refuses anything else):

| Application | Maker | Pinned | Pods |
|---|---|---|---|
| Online Boutique | Google | v0.10.7 | 12 |
| TeaStore | University of Würzburg / SPEC Research Group | v1.4.2 | 7 |
| Sock Shop | Weaveworks | commit 9dff06f | 14 |
| DeathStarBench Hotel Reservation | Cornell | commit 6ecb097 | 19 |
| DeathStarBench Social Network | Cornell | commit 6ecb097 (its chart, helm 3.16.3) | 27 |
| DeathStarBench Media Service | Cornell | commit 6ecb097 (its chart, helm 3.16.3) | 33 |
| TrainTicket | Fudan University | v1.0.0 (k8s-with-jaeger) | 64 |

The data, queue, function and batch layers of the standard tests, at their default topologies (`standard/render.py`):
YCSB on Cassandra (3 nodes), TPC-C-style orders through HammerDB on PostgreSQL, pgbench on PostgreSQL, memtier on Redis,
the OpenMessaging Benchmark on Kafka (3 brokers, driver, 2 workers, the consumers), the vSwarm functions aes, auth and
fibonacci, and the batch jobs of HiBench (word count, k-means), TeraSort and TPC-DS-derived queries. TPC-derived work is
labelled "derived, not comparable to published TPC results".

Rules (applied identically to every copy, counted in each run's `organism.json`): kept kinds Deployment, StatefulSet,
Service, ConfigMap, Secret, ServiceAccount; claims and host paths become emptyDir; the maker's placement is replaced by
the KWOK nodes; missing CPU and memory requests: the limits if given (what Kubernetes does), else 100m and 128Mi; roles by
image name (data, infra, load, web).

## 3. Native (both arms)

Kubernetes, and every manager that has work to do here:

| Manager | Version | Setting |
|---|---|---|
| HPA, one per web service | Kubernetes 1.37.4 | CPU 50%, from the maker's replicas (at least 1) to 10 |
| metrics server | kwokctl's (v0.7.1) | 15 s |
| cluster-autoscaler, KWOK provider | 1.37.0 | 8-core 32 GiB nodes, floor 2, scan 10 s, scale-down after 2 min |
| VPA recommender | 1.8.1 | recommend only (updateMode Off) |
| descheduler | v0.37.0 | its Helm chart's default policy, every 2 min |
| KEDA operator and metrics adapter | v2.21.2 | metrics-api scalers: the queue's backlog, the functions' requests |
| Kueue | v0.21.2 | batch/job; one ClusterQueue, 16 cores and 64 GiB a copy |

The controller manager runs 20 HPA workers and 100 API calls a second (both arms), so a thousand scalers are served.

## 4. Omni-Compass on top (the omni arm)

The same native with nothing taken out, and `omni_controller` (omni-v27, unchanged) in nodepool mode with the compass
law: it moves the HPAs' targets and the machines in service, through `standard/node_lever.py` (the rule of
`scripts/kind_nodepool.sh`, read once per call). Its response-time feed is the organism's modelled p95, its line 500 ms.
Its heartbeat is the factory beat unless the run names one.

## 5. The load (modelled, `standard/plant.py`)

Four public recordings, 24 hourly counts of their first day each, turned into the day's load by the repository's rule
(`tools/trace_schedule.py`: levels 1..8 by min and max, one step a bin toward the level; multiplier = step / 8):
English Wikipedia page views of 1 July 2019 drive the web applications; the Azure Functions trace 2019 the functions;
the Alibaba cluster trace 2018 (batch tasks) the batch layer; the Google cluster trace 2011 the databases and the queue.
A recording that cannot be read stops the run; nothing is substituted. Each bin lasts 108 s: the day takes 43.2 min,
after a warm-up (8 min at 10 copies, 20 min at 100) that is not scored.

Demand of a service: U x its CPU request x the multiplier (U = 2.0 web, 0.6 data and infra, 0.8 load). Each pod's CPU
reading (KWOK's ClusterResourceUsage) is that demand shared by the service's ready pods. Service time BASE 50 ms / (1 - rho),
rho = demand / (ready pods x request x 2), capped at 0.95; above rho 1 the share 1 - 1/rho fails; an application's time is
its slowest web service's, its p95 three times the mean. Queue: 400 messages a second at peak, 100 per consumer.
Functions: 60 requests a second at peak. Batch: 2 jobs a bin a copy at peak, cycling the four shapes (4 to 8 pods of
1 core, 120 to 300 s). Power: 100 W idle to 300 W busy per node.

## 6. The scorecard (`standard/score.py`)

Useful work (demand served without failing), node-hours (the bill), work per node-hour and the headline
G = (1 + d_work) / (1 + d_bill) - 1, modelled energy, the organism's p95 and the share of time over 500 ms, failed
requests, the SPEC Research Group's scaling scorecard (under- and over-provisioning accuracy and time share, jitter) and
pod-minutes waiting. Pairs: native and Omni back to back on the same machine (A and C native first, B Omni first). Each
row read with the house key (GAIN / STEADY / LOSS / power given, 0.5% floor) and across A, B and C: better in every run
with the interval clear of zero, worse in every run, no difference beyond the noise, or the runs disagree. Every row is
shown.

## 6a. Amendment of 22 December 2026, written before the second run

The first run at 10 copies (run 50989041243, A, B and C) is the tuning case; it is never counted. It ran omni-v27 at its
10-second on-site beat on a day squeezed into 43 minutes: Omni-Compass's give-back trial comes every 10 minutes and may
take 20, so the day left it almost no room, and it changed no scaler. Two settings change for the second run, nothing
else: each hour of the recorded day lasts 300 s (a 2-hour day), and Omni-Compass decides every 60 s, the cloud beat of
omni-v26 behind the Azure receipt (docs/OMNI_V28_PLAN.md, section 3). The engine stays omni-v27, unchanged.

## 6b. Amendment of 25 December 2026, written before the omni-v28 run

The founder's order of 25 December: run omni-v28 at 100 copies, A, B and C, on GitHub's machines, "so we can see what it
does before we spend money in clouds and chips to see what tuning and tweaking we might need". This run is omni-v28's
**tuning case**: every row is shown, and it is never counted as a result; what it teaches goes into the rules before the
counted runs. What changes from sections 3, 4 and 6a, and nothing else:

- **Native: the maxed stack** (`docs/OMNI_V28_PLAN.md`, section 6), the same in both arms, every manager one a job:
  Kubernetes 1.37.4 (scheduler, HPA, metrics server), the VPA recommender (recommend only), the descheduler, KEDA,
  Kueue, Karpenter (its KWOK provider, in place of the cluster autoscaler), scheduler-plugins (Capacity Scheduling),
  Volcano, KubeRay, LeaderWorkerSet, JobSet, the Knative autoscaler, the cluster-proportional autoscaler, Koordinator and
  Argo Workflows, each at the version `standard/build_managers.sh` pins and with leader election on, as a production
  install runs it (`standard/`).
- **Omni-Compass on top: the omni-v28 governor** (`docs/OMNI_V28.md`), C++ (`omni_wire`), self-wiring (`--managers auto`:
  it wires every running manager with a v28 wire built and live-tested, and the scaled services; nobody names one), the
  v28 brain at its factory settings (a trial: 120 s to settle and 3 minutes of samples, twice), reading the plant's
  gauges every 5 s, under its own master switch; at the end of the day it hands every written setting back.
- **The day:** each hour of the recorded day lasts 200 s (an 80-minute day), after the 20-minute warm-up at 100 copies:
  room for about eight trials, and both arms of a repetition inside one machine's six hours.
- **The organism:** 1,385 muscles (`docs/ORGANISM_V28.md`); on a cluster the governor drives the ones with a live wire
  (the 103 scaled services and the settings of the managers it finds); the tower's modelled muscles are not on a cluster.

## 6c. Amendment of 25 December 2026 (evening), written before the 9-best run

The founder's orders of 25 December, evening: no managers fighting over the same job, "only the best" in every section,
one organism run native and with Omni-Compass on top. The 6b run stopped on all three machines four minutes in (a file of
Karpenter's kept as a link that pointed nowhere; fixed, `standard/build_managers.sh`), so no 6b row exists. What changes
from 6b, and nothing else:

- **Native: the 9-best stack** (`docs/ORGANISM_V28_MAP.md`), one manager a job, the same in both arms: Kubernetes 1.37.4
  (scheduler, HPA, metrics server), the VPA recommender (suggest only), KEDA (the queue and the functions), Karpenter (its
  KWOK provider), Kueue (the batch jobs, and the Ray clusters on a queue of their own: 17 cores and 68 GiB a copy, a Ray
  cluster at its largest), KubeRay, LeaderWorkerSet, JobSet, the cluster-proportional autoscaler and Argo Workflows. Out,
  as rivals of a kept manager: Volcano and the capacity plugin (Kueue keeps the line), Koordinator, the descheduler
  (Karpenter packs the machines) and Knative (KEDA scales the functions).
- **Who owns what, read in both arms** inside the warm-up, 150 s before the day and before Omni-Compass starts
  (`standard/owners.py`): a workload whose copies two managers set stops the arm; the record is each arm's `owners.json`.
- **The organism:** the 1,385 of `v28/catalog_v28.csv` as they stand. The 78 settings of the managers now out find no
  running manager, so no wire is built for them and they stay native in both arms; their replacement by settings of the
  kept managers, each read in its maker's source by the organism's written rule, comes before the counted runs and is
  written here when it lands.
- Everything else as 6b: omni-v28's C++ governor self-wiring on top, 100 copies, A, B and C, a 200-second hour (an
  80-minute day) after the 20-minute warm-up; the tuning case, every row shown and never counted.

## 6d. Amendment of 25 December 2026 (night), written before the run that carries it

The founder's orders of 25 December, night: every manager applies what it decides; the organism refilled from the kept
managers; the stack as the industry runs it. What changes from 6c, the same in both arms, and nothing else:

- **The organism refilled.** The 78 settings of the rivals are retired (their numbers kept, never reused) and 78 settings
  of the kept managers take their places, each read in its maker's source (`tools/organism_v28.py`; `docs/ORGANISM_V28_MAP.md`):
  still 1,385 = 1,107 + 103 + 175. A setting with no live-tested wire stays native, as in 6c.
- **VPA applies** (its updater and its admission controller beside the recommender, `InPlaceOrRecreate`): memory only on
  the services whose copies the HPA sets by CPU, CPU and memory on every other workload; who owns what (`standard/owners.py`)
  counts a VPA setting CPU where the HPA scales by CPU as two setters and stops the arm.
- **Kueue runs with its release's shipped controller concurrency** (Job 5, Workload 10, ClusterQueue 5, LocalQueue 5), not
  controller-runtime's 1 a kind.
- **A machine menu** (`standard/prices.py`): Karpenter chooses among 2, 4, 8, 16 and 32-core machines (4 GiB a core) by
  price, on-demand at 0.048 dollars a core-hour (the 8-core type at 0.384, the one machine of every earlier run) and spot at
  30% of it; the NodePool asks for on-demand, as before.
- **The scorecard follows the menu** (`standard/score.py`): a machine's modelled power is 100 W idle and 300 W busy for every
  8 cores; the bill is dollars (each ready machine's price an hour, over the day), node-hours reported beside it; the headline
  G = (1 + change in useful work) / (1 + change in dollars) - 1. A run before the menu reads the same as before (its
  8-core machines at 0.384 dollars an hour).

## 6e. Amendment of 25 December 2026 (night, later), written before the run that carries it

Every manager's own start-up flags, environment and configuration file can now be written, the same in both arms:

- **The manager host** (`standard/manager_host.py`). In a cluster a manager is a Deployment: its flags are its container's
  args, its environment its env, its configuration file a ConfigMap; a change to its pod template restarts it. On the KWOK
  stack the managers run as processes beside the API server, so the host plays the kubelet's part: each manager (KEDA's
  operator, Karpenter, KubeRay, Argo's controller, VPA's recommender and updater, the proportional autoscaler, Kueue, JobSet,
  LeaderWorkerSet, the Cluster Autoscaler where it runs, and Kubernetes' own scheduler and controller manager) is held as a
  Deployment (replicas 0: its process runs beside the cluster and takes no machine from the workload) with its own flags,
  the environment the stack sets, and its file in a ConfigMap under its release's own name; when the pod template changes
  the host writes the file again and restarts the process (SIGTERM, ten seconds, SIGKILL), and a manager that exits on its
  own starts again after 10 s, doubling to 300 s. Every restart is written to `manager_host.json`. A restart caused by a
  governor's write costs the omni arm that manager's downtime, judged as any other cost.
- **The control plane under the host.** kwokctl starts the scheduler and the controller manager; the arm stops them and
  starts each again with the same binary and the same flags. The scheduler reads a configuration file holding
  Kubernetes 1.37's defaults written out (`scheduler_native` in `standard/run_arm.py`); before it starts, the scheduler
  itself writes the configuration it would run from that file and from no file at all (`--write-config-to`), and the arm
  stops unless the two are identical (recorded in RUN.json, `scheduler_file`). Topology spread keeps its System defaulting,
  so its skew setting stays native (no constraint is written to move).
- **The settings this opens** (each stays native until its wire is live-tested, both governors, `v28/wire_tests_v28.csv`):
  the scheduler's 18 configuration settings (17 can move; the skew stays native), the controller manager's 11 flags (the HPA's sync period, tolerance and
  downscale window among them), and the flags, environment and files of the managers above.
- **Hand-backs proven after native managers settle.** After a hand-back every setting is read again at once and, while
  anything differs, every 5 s for up to 30 s; both readings are recorded. A RayCluster queued by Kueue is the known case:
  a change to its group sizes makes Kueue suspend it, delete its pods and admit it again, on the write and on the
  hand-back alike.

## 6f. Amendment of 25 December 2026 (evening), written before any run that carries it

The founder's order of 25 December: the benchmark engine is fed by his Monte Carlo jump generator; the product engine,
the same governor, carries none of it and reads a company's own gauges. What this adds, the same in both arms:

- **The Monte Carlo day** (`standard/montecarlo.py`). Run k's seed is the live engine's own jump generator, seed_k = base +
  k x 0x9E3779B9 (mod 2^32) (`tools/engine_runs.py`), feeding a mulberry32 stream in one fixed order. For each recording
  (Wikipedia, Azure Functions, Alibaba, Google): a scale for the day, uniform 0.85 to 1.15; a shift of the day's shape by
  -1, 0, 0 or +1 bin; then each bin's wobble, exp(gauss(0, 0.08)); and with probability 0.05 a bin starts a burst of
  height uniform 1.3 to 2.0 lasting 1, 2 or 3 bins (the highest where two overlap). Each multiplier is rounded to 4
  decimals and held within 0.0625 and 2.0 (the recorded day runs 0.125 to 1.0). The plant and KWOK's usage formula both
  read the drawn day; the draw, its seed, every burst and the day's digest are written with the run (RUN.json,
  "montecarlo"). Class S, as the recorded day is.
- **Which day a run meets.** With the workflow's `mc_base` set, repetition A meets run 0's day, B run 1's, C run 2's, both
  arms of a repetition the same day. The three readings of a row then span three different days: a row better in all
  three is better across workloads, not only across repeats of one day. Without `mc_base`, every repetition meets the
  recorded day, as before.
- **The meter.** Every two minutes the job's live log carries the machine's memory, swap, disk and load, so a machine that
  shuts down mid-run leaves its last readings (25 December: two 100-copy machines of run 51804463939 shut down, their files
  lost with them).

## 6g. Amendment of 25 December 2026 (evening, later), written before any run that carries it

The founder's order of 25 December: "Everywhere is going to be 10 stacks. No 1, no 100, just a 10 ... Cloud, in the chip,
it's all one organism", with the Monte Carlo jump generator built into the benchmark. From here:

- **One size: 10 copies**, on GitHub's machines, on the clouds and on the 8-card machines alike. The workflow refuses any
  other size. The two 100-copy runs of 25 December (51771008591: a socket path too long, fixed; 51804463939: all three
  machines shut down mid-run) are kept on record as what they were and are not run again.
- **The Monte Carlo is the default.** The workflow's `mc_base` defaults to 20261225: repetition A meets day 0, B day 1,
  C day 2 of that base (6f). `mc_base` set to `recorded` runs the recorded day.

## 6h. Amendment of 25 December 2026 (night), written before any run that carries it

The founder's orders of 25 December: "anything that has a knob that could be tweaked, turned and adjusted is what
OmniCompass must wire into"; "it must automatically wire ... if it's not wired right, it will give wrong metrics". Two
changes to the engine (a new stamp), the same in both governors:

- **Every knob has a ladder.** A setting marked "choice" used to have no step, so the brain never tried it. Now a named
  choice steps through its documented alternatives in order (low, native, high; a number among them in the setting's own
  duration unit), one alternative a rung, and a numeric choice steps through its safe range, "more" the higher number. The
  trial's verdict alone decides whether a step is kept. On the 10-copy stack this opens 27 settings the brain could not
  turn before (the scheduler's scoring choice and plugin weights, VPA's intervals and thresholds, Karpenter's
  consolidation policy and expiry, Kueue's preemption and queueing, KubeRay's upscaling mode, LeaderWorkerSet's size and
  start-up policy, JobSet's start-up order).
- **Commissioning before any write.** Each muscle's first write each way (the brain's first rung) is sent to the API
  server as a server-side dry-run: the object, the field, the permission, the schema and the cluster's own admission
  webhooks judge it, and nothing changes. A direction the server refuses is barred (the brain never steps that way); a
  muscle refused both ways is left native, with the server's own words in `commission.json`. The governor commissions at
  its start and each time it reads the cluster again. On the 10-copy stack: 218 muscles, 216 passed, 1 refused (JobSet's
  start-up order, immutable once a JobSet exists), 1 with no number to start from (Karpenter's memory limit, unset);
  LeaderWorkerSet's maxUnavailable barred toward 0 (its webhook: not 0 while maxSurge is 0), live the other way. With a
  read-only install every write is refused and nothing is governed; with an install missing two managers, exactly their
  settings are refused.

## 6i. Amendment of 25 December 2026 (late night), written before any run that carries it

The founder's orders of 25 December: v28 is the engine already built, v1 to v27, with new pieces wired into it, never a new
engine; the best receipts' mechanisms carried; one manager per job, never rivals stacked, never a manager with no work;
nobody can hijack it. Four changes, the same in both governors (a new stamp of omni-v28; no omni-v28 table exists yet):

- **The proven governors run as organs** (`omni_v28/organs.py`). The knobs the wires table gives to an old governor
  (column `engine_wire_today`) are that governor's, unchanged: the Kubernetes governor of the Azure receipts
  (`omni_controller/controller.py`: the compass law, the max dial, the closure law, nodepool mode with the machine lever
  `standard/node_lever.py` on top of Karpenter, a decision every 60 s) takes the 99 scaled services' HPA targets; the card
  governor of the A10 and A100 receipts (`omni_controller/gpu_compass.py`) takes the cards wherever nvidia-smi answers. The
  v28 brain takes every other knob. One master switch and one hand-back: the organs stop and are proved back at every
  hand-back of the governor, and start again when it governs again. The processor conveyance is on only where every worker's
  kubelet can resize a pod in place (on KWOK's machines it cannot: off).
- **The brain's steps are the engine's own move** (`omni_controller/controller.py` COMPASS_UP, COMPASS_DOWN): toward more
  capacity a tenth of the safe range a step, toward less a fiftieth, each way out to the whole safe range (fast up, gently
  down). Planner parity across every step: 276,552 of 276,552 cases identical.
- **Pods waiting are read as the engine reads them** (`omni_controller/controller.py`, its queue ratio): the brain's
  wall counts the pods waiting as a share of the pods there, at most 2, where it read one waiting pod anywhere as the
  whole body at its wall (in a 10-copy stack of thousands of pods that stopped every trial: replayed on the live day of
  25 December, 203 of 527 readings at the wall under the old rule, 43 under the engine's, those 43 a part past its
  response line). A part at its response line or its failure line is the wall whatever waits. Brain parity: 1,500 of
  1,500 cases identical (634,018 readings, 55,988 writes).
- **One manager per job, each with work of its own in the organism** (`standard/rehearsal.sh`): the scheduler; the HPA
  (web services by CPU); KEDA (queue consumers and functions by their queue, down to none); VPA (memory where the HPA
  scales by CPU); Karpenter (the machines); Kueue (the batch jobs' queue); the cluster-proportional autoscaler (the DNS
  service by the cluster's size). Out of the organism: the cluster autoscaler (Karpenter's job), JobSet, LeaderWorkerSet,
  Argo Workflows and KubeRay (the organism's batch work is Kubernetes Jobs queued by Kueue: they had none), each to be
  proven on its own work with Omni on top of it alone. Their 48 settings leave the organism's count until refilled with
  real settings of the kept managers.
- **The guard in both governors** (`omni_v28/guard.py`, `cpp/v28/guard.hpp`): the tables' seal against the release's
  fingerprint and the operator's signed, one-use, expiring arming token, both needed to write (without either the
  governor watches); every move away from native checked again apart from the brain (inside the safe range, commissioned,
  not barred, at most 30 writes a minute, at most half the muscles away from native; three refusals hand everything back
  and stop it); every write, refusal, hand-back and stop on a hash-chained audit line signed with the arming key; an
  impossible reading refused before the brain sees it. A move toward native never waits on the guard. The benchmark arm
  issues its own key and one token for the day (`standard/run_arm.py`).

## 6j. Amendment of 25 December 2026 (late night, last), written before any run that carries it

The founder's order of 25 December (late night): "If it's something that's used and is in a tower and a stack, then it's still
supposed to be there. Especially if it's open source and can be benchmarked." Two changes to 6i, nothing else:

- **The organism keeps every setting the rule keeps, and has no cap** (the founder, 25 December: "I don't have no cap"):
  the 50 settings 6i took out (the cluster autoscaler's 23, KubeRay's 7, JobSet's and LeaderWorkerSet's 10, Argo
  Workflows' 8, Kueue's 2 for the Ray clusters' queue) stay in it, and 25 more settings of the cluster's managers, each
  kept by the rule (`docs/ORGANISM_V28.md`, section 2) and read in its maker's source at the pinned version (VPA 14, the
  HPA 4, KEDA 4, the scheduler 3), go in: 1,410 = 1,107 tower + 103 scaled services + 200 manager settings (planner parity over every wire: 301,152
  of 301,152 cases identical). Then the departments found and not yet in, each read in its maker's source at its
  newest release: the API server's own limits 20, the kubelet 18, CoreDNS 11, Envoy Gateway 12, Istio 14,
  CloudNativePG with PostgreSQL 19.0 and PgBouncer 1.26.2 30, Strimzi with Kafka 4.4.0 11, Valkey 9.2.2 6, Cilium
  7, Rook with Ceph v20.2.4 5, the Linux host (Linux 7.4) 9, OpenKruise 3: **1,556 = 1,107 tower + 103 scaled
  services + 346 manager settings of 28 managers**. Those of the new ones that act only on real machines (all but the
  API server's) are measured where they have a body: the clouds and the 8-card machines; on GitHub's KWOK machines
  they stay native.
- **KubeRay, LeaderWorkerSet, JobSet and Argo Workflows are back in the stack, each with its own work** (`standard/rehearsal.sh`):
  a Ray cluster a copy (its queue in Kueue), a group of a leader and its workers a copy, a set of jobs run as one a copy, a
  workflow a copy. None does another's job: each owns its own kind of work, and Kueue admits the batch kinds. The
  cluster autoscaler is the machines' manager on Google's cloud, where Karpenter has no provider; never both in one
  cluster. The rivals of 6i stay out, each to be proven on its own work with Omni on top of it alone.

## 6k. Amendment of 26 December 2026 (evening), written before any run that carries it

The founder's order of 26 December: "push the GitHub machines on the organism's native and with the organisms with
OmniCompass on top of it. Make sure everything is wired in there, mapped, navigated." One change to 6j, nothing else:

- **Every software the v28 wires reach is in the organism on GitHub's machines, the same in both arms**
  (`standard/bodies_local.py`, `run_arm.py --bodies`), each body the one its own live test ran on
  (`results/organism_v28/live_wire_*`): CoreDNS (kubeadm's Corefile and its Deployment; every Corefile seen started by
  CoreDNS 1.15.0 itself after the day), Cilium (its ConfigMap and its agent's DaemonSet), Valkey 9.2.2 (two real servers
  a copy, reached by kubectl exec through KWOK's Exec objects), the node agent (`omni_node` on a machine of its own: the
  kernel settings of the machine the arm runs on and a kubelet file checked by the real kubelet 1.37.4), CloudNativePG,
  Strimzi, Envoy Gateway, Istio, Rook and OpenKruise (their makers' object definitions at their release tags, their
  objects a copy or once, each operator's Deployment), llm-d and a vLLM v0.36.0 server a copy, and the Intel Kubernetes
  Power Manager v2.5.0. Omni-Compass finds them by itself (self-wiring, `v28/discovery_v28.csv`) and wires each one whose
  wires are live-tested; the card's 5 settings stay the card governor's (no card on GitHub's machines), the API server's 2
  flags stay native (the test stack does not hold the API server under the manager host), and the cluster autoscaler
  stays out (Karpenter is the machines' manager here, 6j). The pods are KWOK's but for Valkey's and the agent's commands;
  none carries the plant's service annotation, so the plant reads them only as the room they take, the same in both
  arms, and the agent's machine is not one of the plant's. Each manager's own Deployment holds one replica that asks for
  nothing (`standard/manager_host.py`), as in a cluster, so a manager that holds no lease (the DNS autoscaler) is seen
  running. One DNS service: the DNS autoscaler sizes CoreDNS's own Deployment, as in kubeadm's and the clouds' clusters
  (the stand-alone DNS-like service it sized before is gone: beside CoreDNS it would have been two doing one job).
- **The static in plain sight.** Every process of each arm, the managers, the plant and, in the Omni arm, the governor, has
  its processor seconds over the measured day recorded, with the API server's requests over the day (`run_arm.py`
  Static, `static.json` in each arm); both arms are printed side by side in every run's log, shown and not judged, so the
  managers' own static is visible in both arms and never read as Omni-Compass's saving. The scorecard (6), the sizes (7)
  and the readings are unchanged; a result of this organism is never read against one of 6j's.

What a company stack runs beyond this organism, and the order it is added, is kept in `docs/ORGANISM_GAP_REGISTER.md`; each addition is written here as an amendment before its first run.

## 6x. Amendment of 31 December 2026, written before any run that carries it

Two faults of the harness, not of either arm, kept some applications from ever serving in **both** arms of the
fifteenth-stamp runs 46 to 52; those runs are kept with every row and are not read as Omni-Compass's effect, and the
sixteenth-stamp runs 53 to 59 (commit 66f2148), which carried the same faults, were stopped and are not read.

1. **The boot race.** A pod placed on a new machine in the instant the machine had no Ready reading was marked not ready
   for good. A new machine now carries its own starting mark (`omni.io/starting`, NoSchedule), put on by the machine
   manager (Karpenter's startup mark; the cluster autoscaler's template, with the autoscaler told it is a startup mark) and
   lifted by the plant only once the node reads Ready (`standard/plant.py` STARTING; `tests/test_machine_start.py`).
2. **The company limit range.** Its default limit (1 core, 1 GiB) sat below the requests some stores set without a limit of
   their own, so the API server refused their pods as invalid. The limit range now gives default requests only
   (`standard/render.py`; `tests/test_company_layers.py`).

Every arm now prints, at the end of its day, each workload that wants a copy and has none ready, with the reason its pods
or controller give (`run_arm.py` stuck_workloads, into the job log and RUN.json). A run with a stuck application in either
arm is named as such beside its rows. Every stack runs again on the stamp that stands.

## 6w. Amendment of 27 December 2026 (morning, New York), written before any run that carries it

The engine's sixteenth v28 stamp (`docs/CHANGE_CONTROL.md`, `docs/OMNI_V28.md` section 3h): the organs (the engine's proven
governors inside the v28 governor) write only while the brain keeps their switch, a muscle tried and judged like any wire;
they start native. The first runs on the fourteenth stamp (39 and 40) stay as they read, a loss, with every row; nothing run
on an earlier stamp is read as this stamp's result, and every stack runs again on it.

## 6v. Amendment of 28 December 2026, written before any run that carries it

The harness, not the engine (`docs/ORGANISM_GAP_REGISTER.md`, "machines arriving at cloud speed"): a KWOK machine was Ready
the moment it was made, where a cloud's takes one to two minutes from launch to Ready. Each new machine now starts for 90
seconds before it is Ready (`standard/rehearsal.sh`, `STD_BOOT_S`; `standard/run_arm.py --boot-s`), the same in both arms: KWOK
reads a new node Ready False at once and Ready after the boot time (`standard/usage.py`, stages node-boot and
node-initialize); Karpenter puts the not-ready mark on its new nodes as a kubelet registers with it, and the cluster
autoscaler's template is born starting, so nothing is placed on a machine before it is Ready, while the machine counts from
its launch as a cloud bills it. Checked live on a KWOK cluster (Karpenter: the waiting pods placed only when the node turned
Ready, 31 s after launch with a 30 s boot); `tests/test_machine_start.py`. A run made before this amendment had machines
Ready at once; no result on it is read beside a result with the boot time.

## 6u. Amendment of 28 December 2026, written before any run that carries it

The engine's fifteenth v28 stamp (`docs/CHANGE_CONTROL.md`, `docs/OMNI_V28.md` section 3g). The brain's verdict reads each body
cost's 95% interval with Student's t at the Welch-Satterthwaite degrees of freedom in place of 1.96, and a gain must also
pass Holm's correction across the body costs read at once (one-sided, 2.5% for the family; a loss uncorrected); the judge, the samples, the
two references, the 2% verdict and every other rule are unchanged. A second plan for the methods stack, `selftune`: the same
manager with Microsoft SelfTune's one-point bandit (its own code, installed from its source at a pinned commit, named as itself)
tuning each service's use target in place of Adam, the same plan in both arms; in the omni arm Omni-Compass governs SelfTune's
step size and probe radius besides every method's parameters (195 muscles). The organism is 1,751 muscles. The `mc` and
`selftune` plans are separate tables, never pooled; nothing run on an earlier stamp is read as this stamp's result.

## 6t. Amendment of 27 December 2026 (night), written before any run that carries it

The founder's order of 27 December: the benchmark days come from recordings of 2024 to 2026 only. The jump generator's four
base recordings (`standard/traces.py`) are now English Wikipedia page views of 1 December 2026 (the web applications), the
Azure LLM inference trace of 10 May 2024 (the functions), the Azure Pod Trace 2026 (the batch layer: AKS pods created each
hour) and the Azure multimodal inference trace of 15 October 2024 (the databases and the queue); the Azure ones under CC BY
4.0, Wikipedia's under CC0. Each gives the 24 hourly counts of its first day, placed on the eight load levels by the
repository's unchanged rule; the large ones are read as a stream and only their first day is read, the bytes read and their
SHA-256 kept in TRACES.json. The 2011 to 2019 recordings stay only for the receipts already made on them; no result on them
is read beside a result on these.

## 6s. Amendment of 27 December 2026 (evening), written before any run that carries it

The engine's thirteenth v28 stamp (`docs/CHANGE_CONTROL.md`, `docs/OMNI_V28.md` section 3e): the rival methods wired. A sixth
stack, `methods`: the company stack with the rival methods' manager (`standard/methods_local.py`) on half the pod scaler's
services, the same plan in both arms (each service's controller drawn by the run's Monte Carlo seed from the 39 controllers
and predictive scalers, Adam tuning their use target each 5-minute round from the stack's own cost, utility maximization
dividing each team's ceiling of copies). In the omni arm Omni-Compass governs every method's parameters through
omni-methods/method-params (193 muscles) besides every other wire. The manager's own processor time counts as a manager's,
the same in both arms. The organism is 1,749 muscles. Each stack is its own three-run table, never pooled; nothing run on an
earlier stamp is read as this stamp's result.

## 6r. Amendment of 27 December 2026 (afternoon), written before any run that carries it

The engine's twelfth v28 stamp (`docs/CHANGE_CONTROL.md`, `docs/OMNI_V28.md` section 3d), on the founder's order of 27
December: each wire's own clock. Each wire waits its own settling time before a phase's samples count, learned from its trials
(doubled when a body cost still moved between the two halves of B or A2, halved when they agree, between 10 s and 600 s); a
trial waits for its slowest wire. The samples, the judge and every other rule are unchanged. Every stack's result runs again
on this stamp; nothing run on an earlier stamp is read as its result.

## 6q. Amendment of 27 December 2026 (night), written before any run that carries it

The founder's order of 27 December: the organism must be the stack a company runs, not the managers alone
(`docs/ORGANISM_GAP_REGISTER.md`). A fifth stack, `company`: the together stack inside the layers a company's platform team
sets around every workload, the same in both arms (`standard/render.py --company`): three priority classes by role (the
services people wait on at 100,000, the stores and queues at 1,000, batch at 100 and never preempting; the day's batch jobs,
naming none, run at 0); a disruption budget of at most one pod away on every workload that runs or may run more than one pod,
which Karpenter's consolidation, the descheduler and VPA's updater respect; a quota in each team's namespace sized to what its
workloads reach at their autoscalers' ceilings with a quarter more as headroom (CPU requests and pods); a limit range giving
defaults to containers that set none. These layers can refuse or slow a move, native's and Omni-Compass's alike; a write the
API server refuses is recorded as refused. The machine menu (five sizes, on-demand and spot, `standard/prices.py`) is already
in every stack. Each stack is its own three-run table, never pooled.

## 6p. Amendment of 27 December 2026 (later), written before any run that carries it

The engine's eleventh v28 stamp (`docs/CHANGE_CONTROL.md`, `docs/OMNI_V28.md` section 3c), on the founder's order of 27
December: Omni on every silo and on top of the whole together, the whole judged, all moved at once. In the brain (both
twins): every silo (the software a wire belongs to) names its own loudest wire and the top layer moves them all at once as
one trial, judged on the body's total by the unchanged rule; a whole refused is halved and each half tried again, down to one
wire; one part at its own line ends only a trial with a wire of that part (the body at its line ends any); the balance point
is the band's middle (0.5). The Kubernetes organ runs at the save dial. Why: runs 51927023877 and 51985250939 kept none of
their 30 trials, 13 of the later run's 20 were ended by one application's burst outside the trial's own wires, and the max
dial never gave a machine back. The score gains two judged rows, the stack's own cost, read like every other row: the
processor seconds of every process of the arm over the measured day (the managers, Omni-Compass's own and the plant's, so
Omni's own cost counts against it), and the API server's requests (`standard/score.py`, from each arm's `static.json`).
A fourth stack, `together` (the founder's order of 27 December: "if there's more than one that can work per silo ...
maybe they all can work in each silo"): every kind once, as `full`, and where real stacks run more than one manager on the
same silo, both work on it: the descheduler (its chart's default policy) moves pods beside the scheduler and Karpenter; VPA
sets CPU and memory on the HPA's services too, both acting on the same service's CPU; scheduler-plugins' capacity plugin
schedules the batch jobs Kueue admits. The same stack runs in both arms; `standard/owners.py` writes each overlap into the
run's record. Each pairing is its own three-run table, never pooled. Nothing else in the rules changes; the jump-generator
days, the arms and the three-run reading stay as written; every result runs again on the eleventh stamp, and no
tenth-stamp result is read as one of its.

## 6o. Amendment of 27 December 2026, written before any run that carries it

Run 51985250939 (omni-v28, ninth stamp, full stack) gave back no machine in any of its three runs: its machine organ asked
for one machine more than it saw in every decision (A 45, B 44, C 43), and the brain's 50 to 60 writes all went toward more
copies, none kept. The cause is the dial: the organs run at `--dial max` ("the most work, faster; never a machine given back
below the cluster's own", `omni_controller/controller.py`), and so did version 26 in the harness of 6n. On this organism the
work is all done in both arms (useful work within 0.2%) and the response time stands well inside the line most of the day
(160 to 310 ms against 500), so the max dial has nothing to win and the dial that gives machines back was off. One choice of
the workflow, the same rules otherwise:

- **The dial** (`omni_dial`), with `omni_engine: v26`: `max` (as in 6n) or `save`: version 26's own tune-down, unchanged
  from the saved copy, machines given back only after their own trial and woken on a breach, the copies never fewer than
  the operator's target gives. omni-v28's organs keep their own dial (`max`) until the engine's next stamp; the harness
  refuses `save` with `cpp` or `python`.

Each dial is its own three-run table against its own native arm on the same jump-generator days, never pooled.

## 6n. Amendment of 26 December 2026 (late night), written before any run that carries it

The founder's order of 26 December, night: "run version 26 ... on the same ... organism ... and tell me what happens", and
"I have to do what everybody else does. Gain with the smallest". Two choices of the workflow, the same rules otherwise:

- **The engine on top** (`omni_engine`): `cpp` or `python` (omni-v28), or `v26`: version 26's own replica governor, run
  unchanged from the saved copy (`versions/v26`, `OMNI_V26.json`), on every autoscaler in the body and on the machines,
  reading the plant's one response time at the same line (500 ms), law, dial and closure as the organ inside omni-v28. It
  moves only what version 26 moved; every other manager stays native in both arms.
- **The stack** (`stack`): `small` (the scheduler, the copy autoscaler and the machines, Karpenter: what version 26's
  Azure receipt had), `typical` (about ten: those, KEDA, the memory autoscaler, the batch queue, the DNS autoscaler and
  DNS), or `full` (every kind once, as in 6k). The same stack runs in both arms of a run.

- **Where omni-v28 sits** (`omni_managers`, `omni_split`): `auto`, one governor on every running manager (one brain over the
  group); a list, one governor on those managers only, every other manager native (a silo at a time, e.g.
  `hpa,hpa-controller,karpenter` for the copies and the machines); a list with `omni_split: yes`, one governor per manager,
  each with its own state, arming and hand-back, all reading the same body (one Omni per silo, all at once).

Each pairing (engine × stack × placement) is its own three-run table against its own native arm on the same
jump-generator days; a gain is read only within a table, and tables are set side by side, never pooled.

## 6m. Amendment of 26 December 2026 (night), written before any run that carries it

The engine's tenth v28 stamp (`95fda77df42a96e9`, `docs/CHANGE_CONTROL.md`): the replica governor inside the organs answers a
response-time breach with more pods (its fail up, the target to 60% of the operator's) only for a service whose own
application reads at or over the line in the plant's `apps.csv` (each application's newest 95th percentile); every other
service keeps its operator's target, and a service with no reading of its own answers as before. The organs' supervisor
waits up to 900 s for a hand-back. Why: run 51947525400, repetition C, where one body-wide breach lowered all 990 targets
from 50% to 30% at once and the run used 2.7% more machine-hours than native; A and B, which had no such move, used 5.2% and
6.1% fewer. Nothing else in the rules changes; every result runs again on the tenth stamp.

## 6l. Plain words of 26 December 2026: the jump generator (no rule changed)

**The load the benchmarks use: the jump generator.** Every benchmark day is drawn by the founder's jump generator
(`standard/montecarlo.py`; its seeds from `tools/engine_runs.py`). It starts from four public recordings of real traffic
(Wikipedia, Azure Functions, Alibaba, Google) and pushes random workload into every hour of the day: the whole day busier
or quieter (0.85 to 1.15 times), the day's shape an hour early or late, each hour's own wobble (about 8% either way), and
sudden jumps in demand, 1.3 to 2.0 times the hour's load for 1 to 3 hours, that start without warning (each hour has a 1
in 20 chance), up to twice the recorded peak: overload the managers must meet. The jumps follow no schedule; neither native
nor Omni-Compass knows when or where the next one lands. Each day comes from its own seed, so native and Omni-Compass on
top meet exactly the same day, repetitions A, B and C meet three different days, and anyone can draw any day again from
its seed and get it byte for byte.

**It is a theoretical workload, class S.** The control plane, the managers and Omni-Compass are the real software; the
load the jump generator pushes and the machines (KWOK nodes) are modelled. A result on it shows how the governor behaves
against random, bursting demand; it is not a company's traffic and not a receipt from a company's system. That receipt
comes only from the company's own systems (the Evaluation Trial or a Paid Pilot, `LICENSE` 1.15 and 1.16).

**Why a random number generator, and why Monte Carlo.** The jump generator is a seeded random number generator (RNG): a
mulberry32 stream, its seeds spaced by the golden-ratio jump (0x9E3779B9) so that runs land far apart among its 4.29
billion (2^32) seeds, each seed a different day. Drawing many random days and judging the system over all of them is the
Monte Carlo method, the standard way in benchmarking, reliability engineering, finance and physics to test a system
against variation it cannot predict: random noise is injected on purpose, so a result cannot rest on one lucky or
convenient day. The seed makes it fair and checkable: every draw is reproducible, and both arms meet exactly the same
draw.

## 7. Sizes

10 copies only (6g), on GitHub's machines (4 cores, 16 GB), the clouds and the 8-card machines.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
