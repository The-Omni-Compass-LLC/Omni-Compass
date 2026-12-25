# The omni-v28 organism: one body, 1,385 muscles, the founder's cap

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Status: built and tested on live clusters; not run as a benchmark. Nothing on this page is a result.** The engine is omni-v28
(declared by the founder on 25 December; `docs/OMNI_V28.md`), omni-v27's 65 files byte for byte plus these tables and the governor. This page describes the organism omni-v28 will be run on, the rule that fixed its
muscles, and the self-wiring steps that are built and tested. Built 24 December 2026 on the founder's order: "Put it all
into one big organism ... 1,358 ... stack it all and wire it all and build it all."

## 1. What is in it

| Part | Muscles | What they are | Class when run |
|---|---:|---|---|
| The tower | 1,107 | every muscle of `realms/catalog_v5.csv` once, carried byte for byte | S (modelled bodies) |
| The standard stack's scaled services | 103 | every service the stack scales with a native scaler: 99 under the Kubernetes pod scaler, 4 under KEDA, from the makers' own files (`standard/render.py`) | real software on KWOK nodes on GitHub; real machines on the clouds |
| The managers' settings | 175 | documented settings of the public managers in the stack, by the rule in section 2: the first 148 set with the count on 22 to 24 December; 8 from the managers added since (scheduler-plugins 4, the proportional autoscaler 2, Argo 2); 19 on 25 December on the founder's order ("You make it 1385 and you go find another 19"): settings of managers already in the stack not yet in the organism, each field and default read in the manager's own source; on 25 December, night, on the founder's order of one manager a job, the 78 settings of the 9-best stack's rivals retired (their numbers kept, never reused) and 78 settings of the kept managers in their places, each read in its maker's source (`tools/organism_v28.py`) | real software on KWOK nodes on GitHub; real machines on the clouds |
| **The organism** | **1,385** | one body, one clock; capped at 1,385 by the founder's order of 25 December: a piece goes in only by displacing a less valuable one (section 2) | |

A muscle is one knob on one body that a native controller already moves, which Omni-Compass may move on top of it within a
safe range and always hand back. The tower holds each kind of knob once, on a modelled body. The 278 added muscles sit on
the stack's real software: each of the 103 services is its own body, and a manager's setting is a knob on that manager.
Where a tower muscle is the same kind of knob, the added row names it (`kin_in_tower` in `v28/wires_v28.csv`), so a
reader sees every pairing.

The 103 services, by application: Online Boutique 10, TeaStore 5, Sock Shop 8, DeathStarBench hotel 8, DeathStarBench
social network 13, DeathStarBench media 14, Train-Ticket 41, and the KEDA layer 4 (the OpenMessaging consumers and three
functions).

The 175 settings, by manager (from `v28/managers_v28.csv`):

| Manager | Settings | With a wire live-tested in both governors | In the 9-best stack |
|---|---:|---:|---|
| Kubernetes scheduler (kube-scheduler) | 18 | 18 | yes |
| Kubernetes pod scaler (kube-controller-manager, HPA controller) | 17 | 17 | yes |
| Kubernetes metrics-server | 1 |  | yes (run by kwokctl) |
| Vertical Pod Autoscaler (kubernetes/autoscaler 1.8.1: recommender, updater, admission controller) | 14 | 14 | yes |
| KEDA (v2.21.2) | 15 | 15 | yes |
| Karpenter (v1.16.0; KWOK provider on GitHub; Amazon and Azure on the clouds) | 15 | 15 | yes |
| Kubernetes cluster autoscaler (1.37.0) | 23 |  | no: Karpenter keeps the machines here; it is the native on Google, where Karpenter has no provider |
| Kueue (v0.21.2) | 12 | 10 | yes |
| KubeRay (v1.8.0) | 7 | 7 | yes |
| NVIDIA GPU Operator, device plugin and the card (NVML) | 5 |  | no: on the 8-card machines |
| JobSet (v0.13.1) and LeaderWorkerSet (v1.1.0) | 10 | 10 | yes |
| vLLM | 12 |  | no: on the 8-card machines |
| llm-d inference scheduler | 5 |  | no: on the 8-card machines |
| Intel Kubernetes Power Manager | 7 |  | no: on a real host |
| cluster-proportional-autoscaler (v1.11.0) | 6 | 5 | yes |
| Argo Workflows (v4.1.8) | 8 | 8 | yes |
| The rivals of the kept managers (Volcano, NVIDIA KAI, Koordinator, Crane, the descheduler, Knative, YuniKorn, scheduler-plugins, HAMi, NVIDIA Dynamo): their 78 settings retired on 25 December, their numbers kept and never reused | 0 | | out (one manager a job) |
| **Total** | **175** | **119** | |

## 2. The rule for the managers' settings (written before the count)

- **In:** a documented field or flag of a public manager in the maxed stack that, in normal running, moves capacity, pace,
  placement or admission.
- **Out:** (a) acts only when something breaks; (b) has no body in one arm (needs a second cluster, a second node pool, a
  cohort or a second queue, and the stack has one of each); (c) a manager's own on/off switch for one of its features
  (Omni-Compass never switches a manager's feature off; it moves settings inside it); (d) a second copy of a limit another
  kept muscle already holds; (e) acts only once at start-up.
- **Order:** the managers in the plan's section 6 order, each manager's settings in its maker's documented order.
- **Size:** every setting the rule keeps is in the organism (the founder's order of 24 December). 226 settings are listed in
  `v28/candidates_v28.csv`: 175 kept and in, 51 out, each with its reason. The first 1,358 were set on 22 to 24 December;
  8 more came with the managers added after; 19 more on 25 December. Every earlier set's numbers are pinned by a
  fingerprint (`tools/organism_v28.py --check`, 1,358 and 1,366), so no muscle's number moves. The list is every setting
  written down so far, not every setting these managers have.
- **The cap (the founder's order of 25 December 2026):** "I want no more than 1385 with the whole thing collected ... whatever's
  the most least valuable benchmark can be deleted". `tools/organism_v28.py --check` fails above 1,385.
- **The value rule, written before it was applied:** when something would take the organism past 1,385, the least valuable
  pieces come out first, judged in this order: (1) outside the preregistration (`docs/STANDARD_ORGANISM_PREREGISTRATION.md`):
  a result on it compares with no planned or published run; (2) the maker's files incomplete or not reproducible (images not
  pinned, names left as placeholders, parts missing); (3) a second copy of a kept body (a fork of a kept application); (4) a
  sample or demo, not built or used as a performance benchmark.
- **Applied the same day:** four applications from their makers' own files had been added (36 services, the organism at 1,421).
  By the rule all 36 came out, and the organism is 1,385 again: Spring PetClinic 4 (its files lack its databases and its
  image names are unresolved placeholders), Bookinfo 6 (a service-mesh routing sample), Stan's Robot Shop 8 (its images are
  not pinned), the OpenTelemetry Demo 18 (forked from Online Boutique, a second copy of a kept shop); all four outside the
  preregistration. Next in line by the same rule: Sock Shop 8 (its maker, Weaveworks, closed in 2024; its images are from its
  last release) and Online Boutique 10 only if the OpenTelemetry Demo were taken in its place. `docs/SWEEP_V28.md` keeps
  every one with its reason.

## 3. What is built and tested

| Piece | File | Test | What it showed |
|---|---|---|---|
| The organism | `tools/organism_v28.py` writes `v28/catalog_v28.csv`, `wires_v28.csv`, `candidates_v28.csv`, `managers_v28.csv`, `results/organism_v28/ORGANISM_V28.json` | `--check` rebuilds and compares; checks: 1,358 rows, the tower byte for byte, ids unique, added names unique and new, every added muscle has a wire with a range and a hand-back | all checks pass |
| The organism in the harness | `tools/run_organism_v28.py` | all 1,358 as one body in `realms/harness.py`, development seeds 11 to 13 (never reported), three arms | about 97 s a seed; Omni watching wrote nothing and equalled native on every seed; nothing written after the kill switch; every setting handed back |
| Self-wiring step 1: find | `tools/discover_v28.py`; signals in `v28/discovery_v28.csv` | read a live one-copy standard stack (real Kubernetes control plane, KWOK nodes, every manager the stack runs) | found 7 of the 27 managers (5 running, 2 installed only), 103 of 103 services; read only |
| Self-wiring step 2: snapshot | `tools/snapshot_v28.py` | the same live stack | read 119 settings (all 99 pod-scaler targets, KEDA's, Kueue's), 16 the operator never set (recorded as not set), 126 kept in flags or the card and read by their own wire |
| C++ twin of step 1 | `cpp/v28/discover.cpp` (built on its own, no omni-v27 file touched) | `tools/discover_v28_parity.py`: four live clusters' facts (cluster autoscaler, Karpenter, Karpenter with scheduler-plugins, the last with the safe installer's objects), the empty and the full cluster, 500 generated cases | 506 of 506 identical, byte for byte; on the live cluster both read the same 366 facts. Both read a ConfigMap only by the name its signal table gives, never by listing them all (the safe installer grants nothing more). Each manager's report counts its muscles wired today by omni-v27 and those whose v28 wire is built and live-tested (`v28/wire_tests_v28.csv` names the evidence: 18 muscles of KEDA, Karpenter and Kueue on the test stack); every muscle not wired today stays native until its v28 wire passes native against Omni on top, three runs |
| Self-wiring steps 3 to 5: move within range, hand back | `omni_v28/wires.py` (the pure planning), `tools/wire_v28.py` (watch, recommend, auto, under the master switch) | `tools/wire_v28_livetest.py` on a live one-copy stack, twice: with the cluster autoscaler (pod scaler, KEDA, Kueue) and with Karpenter (the same and Karpenter's NodePool) | with Karpenter: 137 settings read in 105 objects; recommend planned 123 moves and wrote nothing; auto wrote 126 settings, every one inside its range and the asked way, none refused by the API server; the kill switch handed all back in 6.6 s, and after a SIGKILL the watchdog ran the registered commands; both times every setting and every touched object's whole spec equal to before |
| C++ twin of the planning | `cpp/v28/wire.cpp` | `tools/wire_v28_parity.py`: all 251 added muscles' wires, every kind of present value, 1, 10 and 100 copies, both directions, four step sizes, plus 3,000 random cases | 159,624 of 159,624 moves, patches and hand-backs identical, byte for byte |
| The C++ executor of the wires | `cpp/v28/omni_wire.cpp` (reads the objects, plans with `cpp/v28/plan.hpp`, writes the patches, keeps the hand-backs in the C++ chip agent's registry, the same records the Python keeps) | `tools/wire_v28_livetest.py --cpp` on a live one-copy stack with Karpenter | its plan equal to the Python's, line for line, both directions (128 and 26 lines); 126 writes, every one inside its range and the asked way, none refused; the kill switch handed all back in 7.1 s; after a SIGKILL the watchdog ran the C++'s registered commands; both times every setting and every touched object's spec equal to before |
| Karpenter in the stack | `standard/karpenter_local.py`; `standard/run_arm.py --node-manager karpenter`; built by `standard/build_managers.sh` (kubernetes-sigs/karpenter v1.16.0, its KWOK provider) | a live one-copy stack with Karpenter as the machine manager | its NodePool brought up 9 machines of the cluster autoscaler arm's own type (8 cores, 32 GiB); 572 pods running |
| The brain: the direction chosen | `omni_v28/brain.py` (the engine's own CompassLaw, unchanged, at the cluster's settings) and its C++ twin `cpp/v28/brain.hpp` | `tools/brain_v28_parity.py`: 1,500 modelled bodies, 636,779 ticks, 37,142 trials, every path (keep, refuse, re-test, pull back, load moved, abandon, wall, brake) | 1,500 of 1,500 cases identical, every decision line byte for byte |
| How well the brain judges | `tools/brain_v28_judge.py` (class S: a modelled body whose wires' true effects are known, its load a random walk, harder than the plant's day) | 600 bodies at the brain's own settings | of 2,188 harmful steps tried, 0 kept; of 1,041 good steps tried, 117 kept (11%): it refuses far more than it keeps, by design (do no harm first) |
| The governor: the brain drives the wires on a live cluster | `tools/govern_v28.py`; C++ `omni_wire --mode govern` and `govern-watch` | `tools/govern_v28_livetest.py` on a live one-copy stack with Karpenter (test settings: settle 20 s, three batches of two ticks) | both twins read the same live feed: 76 of 76 decision lines identical; C++ wrote 10 settings, handed all back on the kill switch; C++ killed outright after 10 writes, the watchdog restored all; Python wrote 18 and handed back at the end; every time every setting and spec equal to before. In this short test the wall (pods waiting for machines) ended 7 of the 8 C++ trials, so no step was kept: a test of the mechanism, not a result |
| The live switch, the stale-feed hand-back, the tamper stop | `--mode-file` (AUTO, WATCH or RECOMMEND, read every second), `--stale-s`, the wires table's SHA-256 (C++: `cpp/v28/sha256.hpp`, checked against `sha256sum`) | `tools/govern_v28_switchtest.sh` on the live stack, C++ and Python | WATCH wrote nothing; AUTO wrote; back to WATCH handed every setting back without a restart (equal to before, read by the Python snapshot as referee); AUTO again, then the wires table altered: everything handed back and the governor stopped (exit 3); equal to before |
| scheduler-plugins in the stack (Capacity Scheduling) | `standard/schedplug_local.py`; `standard/run_arm.py --schedplug`; built by `standard/build_managers.sh` (kubernetes-sigs/scheduler-plugins v0.36.8); its four ElasticQuota settings wired beyond the 1,358 in `v28/wires_more_v28.csv` (the written rule keeps them; the count stays 1,358) | a live one-copy stack with Karpenter, KEDA, Kueue and scheduler-plugins; `tools/wire_v28_livetest.py --cpp` | the batch layer's 20 pods placed by scheduler-plugins' own scheduler, all finished; 141 settings read; both twins' plans identical both ways; the ElasticQuota writes (cores 32 to 37, memory 128 to 147 GiB, guaranteed cores 16 to 18, memory 64 to 74 GiB) accepted; the live switch handed back 130 moved settings, none wrong; after a SIGKILL the watchdog handed back 28; every time equal to before; both discovery twins see it (505 of 505 facts identical) |
| More managers in the stack, all running at once | `standard/more_managers_local.py` (`run_arm.py --volcano --kuberay --lws --jobset --knative`), each built from its release source: Volcano v1.16.1, KubeRay v1.8.0, LeaderWorkerSet v1.1.0, JobSet v0.13.1, Knative Serving knative-v1.24.2 (its autoscaler); `standard/webhook_local.py` serves a manager's own admission webhooks from the local process, registered with the release's own selectors; the wires find their objects through one table, `v28/wire_objects_v28.csv`, read by both twins (a ConfigMap read and patched by its name only, never listed); a documented "no limit" value ("0 (none)", "-1 (none)") is never stepped from, since a step would set a limit (both twins; planner parity 159,624 of 159,624) | a live one-copy stack running the pod scaler, KEDA, Kueue, Karpenter, scheduler-plugins, Volcano, KubeRay, LeaderWorkerSet, JobSet and Knative's autoscaler together; `tools/wire_v28_livetest.py --cpp` | the Ray cluster's head and workers gang-scheduled by Volcano in their own queue; the LeaderWorkerSet's 4 pods labelled by its webhook; the JobSet ran; Knative's autoscaler leading its bucket. With eight managers wired: 154 settings read in 112 objects; both twins' plans identical (137 and 34 lines); 135 written, none outside its range, the wrong way or refused; the kill switch put every one back; after a SIGKILL the watchdog put back the 32 moved; every setting and every touched object equal to before. Knative alone: 13 settings read, 11 written and put back both ways (max-scale refused by the no-limit rule), and its autoscaler logged no error for any value written. Discovery on that cluster: 11 of 28 managers found, both twins identical (507 of 507 cases) |
| A setting inside a JSON document in a ConfigMap key (the cluster-proportional-autoscaler's "linear", Koordinator's slo-controller-config) | both twins: the document read fresh, the one field set, written back whole on condition the ConfigMap has not changed since (its resourceVersion); every other value keeps its own text; handed back whole, exactly as snapshotted (`omni_v28/wires.py` embed_patch, `cpp/v28/omni_wire.cpp`; the object table's embed and key columns, "key#path" for a setting under a path). The test found a fault older than it: both twins' string writer escaped each byte of a UTF-8 letter on its own, so "é" read back as two other letters; no wire had written one (every value written was a number or plain text); fixed in both | `tools/wire_v28_embedtest.py`: 4,000 generated documents and changes; the live stack with the cluster-proportional-autoscaler (run in a network of its own, `standard/podnet_local.py`, since it and Knative's autoscaler both bind :8080 in their code), Koordinator v1.9.0 (its manager's SLO controller) and Argo Workflows v4.1.8 (a CronWorkflow a copy) | 4,000 of 4,000 patches identical; planner parity still 159,624 of 159,624. Live: the autoscaler's three moves made inside its JSON document, and it re-read its parameters and resized its Deployment each time; Koordinator's five settings written where none was set, under clusterStrategy too, and its documents put back to the byte, spacing included; Argo's parallelism moved and its controller held workflows back by it; both twins' plans identical; the kill switch and, after a SIGKILL, the watchdog put back every one |
| The governor with every wired manager | `tools/govern_v28_livetest.py --managers` the pod scaler, KEDA, Kueue, Karpenter, scheduler-plugins, KubeRay, Volcano, JobSet and LeaderWorkerSet, Knative, the proportional autoscaler | the live stack running all of them | both twins read 151 muscles and decided 112 of 112 ticks the same; C++ wrote and the kill switch put back (0 failed, 0 not back); killed outright, the watchdog put back; Python wrote and handed back at the end; every time equal to before. A first run on the previous stack was cut by the tamper guard when the wires table was rebuilt during it; the guard handed everything back and stopped, as it should; that run is not counted |
| The Prometheus reader: the gauges a pilot needs from a buyer's own cluster | `tools/feed_prom_v28.py`: every 5 s it asks the Prometheus (instant queries) for the body's readings and each application's and writes the feed the governor reads; a required reading that comes back empty writes no tick (a reading is never invented); a restarted reader keeps the feed's clock; the queries are data (`v28/feed_prom_example_kube.json` maps an HTTP latency histogram, kube-state-metrics and Kepler) | the test stack's plant serves its gauges at `/metrics`; a real Prometheus 3.17.0 (its checksum checked against the published list) scrapes them every 5 s; `tools/feed_prom_v28_check.py` sets every reader tick against the plant's own rows by the clock | on the stack the governor tests ran on: 284 of 284 reader ticks agree with the plant on every body reading, and 3,692 of 3,692 application rows on every application reading, the reader at most one tick behind; an earlier stack, 300 of 300 and 3,900 of 3,900. On those days the failed share stayed 0 and the 95th percentile took few values, so a stack held to 4 machines (pods waiting from 11 to 356) was read too: 219 of 219 ticks and 2,847 of 2,847 application rows agree. Even there the plant's 95th percentile sat at its 3,000 ms ceiling and its failed share at 0, so `tools/feed_prom_v28_apitest.py` sets the answers itself (a local server answering the Prometheus HTTP API): 14 of 14 cases held (a failed share of 0.0375 and three applications written to their precision; readings over several series summed; a required reading empty, NaN or infinite, an error, HTTP 500, no answer within 5 s: no tick; no power reading: the tick written with power 0; a series without its application label left out; no work reading counted). With the example queries for a buyer's exporters (absent on the test stack) every query parsed on Prometheus 3.17.0 and the reader wrote no tick (4 of 4 passed over); a restarted reader carried on the same clock (0, 5, 10, then 18 and 23 s) |
| The governor on the Prometheus feed | `tools/govern_v28_livetest.py --feed <the reader's feed>`; `tools/govern_v28_switchtest.sh` under the governor's own account (the safe installer's token) | a live one-copy stack with Karpenter, KEDA, Kueue and scheduler-plugins, at test settings (settle 20 s, three batches of two ticks) | both twins read the same feed from its first row: 67 of 67 decision lines identical, the cluster unchanged; C++ in AUTO wrote 5 settings and the kill switch handed back in 1.1 s; C++ killed outright, the watchdog put it back; Python in AUTO wrote 5 and handed back at the end; under the governor's own account the switch's write was accepted, WATCH handed it back, the tamper stop ended it (exit 3); every time every setting and every touched object's spec equal to before. One step was kept in the C++ run: at these short settings a keep is an event of the mechanism, not a result. An earlier run on another stack, before the start-at-the-end fix, held the same way (99 of 99 identical; 12, 12 and 6 writes) |
| Prometheus down while the governor writes | `tools/govern_v28_outagetest.py`: the Prometheus frozen (SIGSTOP) for 90 s with the C++ governor in AUTO under its own account, the stale-feed limit 30 s | the same live stack | the reader wrote no tick while frozen; after 30 s the governor handed its written setting back (1 written, 0 failed, 0 not back), equal to before while the Prometheus was down; thawed, 12 ticks came in the next 60 s and the governor read every setting afresh before writing again; stopped, equal to before |
| Where a governor starts reading | both twins start at the end of the feed: ticks already there are passed over, and the first new one too if its applications' rows were being written at that moment; `--from-start` replays the feed for an audit and never writes (refused with AUTO; the live switch ignored) | `tools/govern_v28_feedtest.py`: seven cases, no cluster (a kubectl that lists nothing) | seven of seven held, both twins' decision lines identical in every case (the seventh, a feed ending in a blank line, was added with a guard after the live runs; the guard changes nothing on a feed without one). The fault it closes: a governor restarted in AUTO used to read the whole feed from its first row at once and write for each old tick, judging its moves on readings taken before they were made; the earlier live tests started their governors on a running feed, so their trials judged partly on old ticks (none was kept). The C++ twin also made its state folder without its parents and, when that failed, ran on writing no log: it now makes every parent and stops if it cannot write its logs |
| The safe installer | `tools/install_v28.py` writes the namespace, the permissions, the configuration, the volume claim and the Deployment, every permission derived from discovery's queries and signal table and the chosen managers' wires (a kind discovery lists without a rule stops it); `--read-only`; `--helm` writes the same objects as a Helm chart; the image from `deploy/v28/Dockerfile`, its entry point `deploy/v28/entrypoint.sh` (the watchdog first; if a hand-back is left, the governor does not start) | `tools/install_v28_test.py` on the live stack: the API server asked under the governor's own token; `tools/install_v28_helmtest.py` (Helm 3.19, built from its source) | 17 of 17 permissions it must have, 36 of 36 it must not have refused (Secrets anywhere, ConfigMaps by list, pods outside kube-system, create, update and delete, status, nodes, Deployments, exec, RBAC objects, impersonation, the wildcard); the read-only install patches nothing; discovery under the governor's token reads the same 366 facts as the admin; the Deployment and the claim accepted by the API server (a dry run); the image's tree assembled from the Dockerfile alone built `omni_wire`, and its entry point ran a dead governor's hand-back and then watched, and refused to start when a hand-back failed; the chart renders exactly the installer's objects for four sets of values |

What the tests showed that must be read with them:

- **The 103 services do not move in the model.** In the realm harness the engine leaves a pod-scaler-target muscle on a
  modelled server pool native in an organism run; the 17 tower muscles of the same kind stay native too. Their test is the
  real stack, where the pod scaler's target is the omni-v27 engine's main live wire.
- **A wire hands back only what it wrote.** Each setting's hand-back command is put in the master switch's registry, on
  disk and read back, just before that setting's first write; a setting whose record cannot be read back is not written. A
  field the operator never set is removed again from the shallowest part that was missing, so no empty parent is left.
  KEDA's trigger metadata holds strings only, so a value written there where none was set is written as a string (the
  wire table's `write_as`); the first live run found this when the API server refused a number, and nothing was changed.
- **Discovery sees a manager only by what it leaves in the API.** On the GitHub stack, Kueue, the VPA recommender and the
  descheduler run as local processes with leader election off, so Kueue and the VPA read as installed only and the
  descheduler is not seen. On a buyer's cluster they run as Deployments, which discovery sees.

## 4. What is not built yet

| Step | State |
|---|---|
| Wires for settings kept outside the API (the scheduler's, the controller manager's and the cluster autoscaler's flags, the card through NVML, the host's power profiles) | **not built** in the v28 wire layer; the card's power and clock are driven by omni-v27's chip agent. A flag wire restarts its manager with the new flag, so it waits on the brain's slower beat |
| More managers in the stack | **in progress: 18 of 96 in the stack** (`docs/MANAGERS_V28.md`, from the organism's table, the founder's list and a sweep of the CNCF landscape). Wired and live-tested: the pod scaler, KEDA, Kueue, Karpenter, scheduler-plugins, Volcano, KubeRay, LeaderWorkerSet, JobSet, Knative's autoscaler, the cluster-proportional-autoscaler, Koordinator, Argo Workflows. Running, their flag wires to build: the scheduler, metrics-server, the VPA recommender, the descheduler (and the cluster autoscaler in place of Karpenter). Built, to wire: YuniKorn (YAML inside a ConfigMap: a YAML reader in both twins), OpenKruise (parked). The other 76 in the order of `docs/MANAGERS_V28.md`: those the test stack can run first, then those that need the card, a metered host, or a cluster of their own |
| The engine itself | **omni-v27, unchanged** and fingerprinted. The brain is the v28 engine's piece; it becomes the engine when omni-v28 is declared, and every result is run again on it |
| The pilot package | **built and tested on the test stack** (section 3): the safe installer, the image's Dockerfile and entry point, the Prometheus reader, the pilot manual (`docs/PILOT_MANUAL_V28.md`). Not yet: the image built by a container runtime (none where this was built; its tree was assembled from the Dockerfile and built and run outside one), the Deployment run as a pod (the KWOK nodes run no containers; the API server checked it as a dry run). The Helm chart is built and tested (installed and removed on the live stack) |
| The paid runs (Azure, Amazon, Google, 8x Hopper, 8x Blackwell) | **not started**; the founder's word and the price come first |

## 5. The founder's 251, row for row

The founder gave the 251 added parts by name in the chat of 24 December 2026 (groups A to F, #1,108 to #1,358). They are
kept word for word in `v28/text_251.csv`, and `tools/text_251_v28.py` reads each for what it is and where it stands
(`v28/text_251_map.csv`, every row with its note and the v28 wires that carry it):

| Kind | Rows | Where they stand |
|---|---:|---|
| a setting a manager or a device has | 140 | 11 wired live (they carry the 99 pod-scaler targets, the 4 KEDA services, Karpenter's, KEDA's and Kueue's settings); 7 in the stack with their wire to build; 8 in the table with their manager to add; 6 to add; 22 need the card; 7 need the clouds; 12 need other hardware; 25 not in the stack; 8 modelled in the tower; 34 out by the written rule |
| a reading the brain takes in | 19 | the brain reads the response time, the work served and the failed share; the rest need their exporters |
| a part of Omni-Compass itself | 20 | 10 built (the 0.95 wall, the per-part veto, the snapshot and hand-back, the kill switch and watchdog, the twins' parity, no language model in the loop, ...); 6 not built (a live Lyapunov monitor, a reaction-time estimator, a hash-chained ledger, a clock-skew guard, a spend breaker, a drift detector); 4 built in part or differently |
| a workload the organism runs | 70 | 12 in the stack today (TeaStore, DeathStarBench social network and hotel, TPC-C, YCSB, OpenMessaging, TPC-DS, the Google 2011 and Alibaba traces); 15 need the card; 34 not in the stack; the rest modelled or needing the clouds or a metered host |
| no such setting exists | 2 | |

Read with it: the same chat held numbers presented as results from an "executed" arbitration test and a "SHA-256 seal";
no such run exists in this repository, and those numbers are never quoted. It described the engine's law as a bistable
order parameter; the v28 brain's law is the engine's own compass law (`omnicompass/compass_law.py`). Its evidence classes
use "P" for live production, where this repository's "P" means a physical meter: the repository's classes (P, L, S) stand.

## 6. Running it

```
python3 tools/organism_v28.py --check
python3 tools/run_organism_v28.py                              # development seeds; a look, never reported
python3 tools/discover_v28.py --record facts.txt --json report.json     # on a live cluster, read only
python3 tools/snapshot_v28.py --out snapshot.json                # on a live cluster, read only
python3 tools/discover_v28_parity.py --facts results/organism_v28/facts/standard_1copy_native_live.txt
python3 tools/wire_v28.py --managers karpenter,keda,kueue --mode recommend --direction more   # on a live cluster, writes nothing
python3 tools/wire_v28_livetest.py --kubectl PATH --out DIR --managers karpenter,hpa,keda,kueue # writes, then hands back
python3 tools/wire_v28_parity.py
python3 tools/brain_v28_parity.py --cpp BUILD/omni_brain        # 1,500 modelled bodies, both twins
python3 tools/brain_v28_judge.py                                  # how well the brain judges (class S)
python3 tools/govern_v28.py --feed RUN/native --state DIR --mode watch [--mode-file FILE]   # the brain on a live cluster
python3 tools/govern_v28_livetest.py --kubectl PATH --feed RUN/native --out DIR --cpp BUILD/omni_wire
tools/govern_v28_switchtest.sh BUILD/omni_wire KUBECTL KUBECONFIG RUN/native DIR
python3 tools/text_251_v28.py --check
python3 tools/feed_prom_v28.py --prometheus http://PROM:9090 --out FEED [--queries v28/feed_prom_example_kube.json]
python3 tools/feed_prom_v28_check.py --plant RUN/ticks.csv --plant-apps RUN/apps.csv --plant-t0 T0 --feed FEED --out R.json
python3 tools/govern_v28_feedtest.py --cpp BUILD/omni_wire       # where a restarted governor starts reading, both twins
python3 tools/govern_v28_outagetest.py --cpp BUILD/omni_wire --kubectl PATH --feed FEED --prom-pid PID --out DIR
python3 tools/install_v28.py --managers hpa,keda,kueue,karpenter --image REGISTRY/omni-v28@sha256:... --out DIR
python3 tools/install_v28_test.py --kubectl PATH --kubeconfig ADMIN --out DIR   # then the switch test with DIR/sa.kubeconfig, then --clean
```

The v28 tables live in `v28/`, outside the engine's folders: while omni-v27 stood, a file added under `realms/` would make
every checkout read as a different engine (`tools/omni_version.py`). They join the engine's fingerprint when omni-v28 is
declared.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
