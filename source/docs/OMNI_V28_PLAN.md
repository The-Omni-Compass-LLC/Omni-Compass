# omni-v28: the plan, written before it is built

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Status: plan. Nothing in it is a result.** Written 22 December 2026 on the founder's order of the night before: "Version
28, you are to write the biggest, best version for a harness, for the mechanism, for C++, for Python ... before we run it,
we need to reverse engineer everything we have and confirm what we see ... I'm not running another version." omni-v28 is
the last campaign engine. When the founder calls it final it is published as Omni-Compass 1.0, and every earlier engine goes
to the history as the road to it.

## 1. What omni-v28 is

**Multi-stack only.** The founder's order of 22 December: "No one organism run nowhere in this new version ... It has to be 10 and
100 only ... This is a multi-stack governor that will only be on multiple stacks." Every omni-v28 run, tuning or counted, is
at 10 or 100 stacks, and the Python governor and the C++ agent are built to govern many stacks and many cards as one body.

One engine, frozen and fingerprinted, that carries every receipt: the clouds, the chip on bare metal, Kubernetes, the
governors and orchestrators, the data stores, the grid, the batteries and the robots. Built in Python and in C++, each C++
piece proved decision for decision against its Python before any run counts. It takes from each earlier engine the part
its receipts show worked best (section 3), adds the fixes the receipts call for (section 4), is tuned only on declared
tuning cases (section 5), and is then run once, in one campaign, on cases it was never tuned on (section 8).

## 2. What we have: the inventory

| | Count | Where |
|---|---:|---|
| Engine versions with a frozen fingerprint | 26 (omni-v1 to omni-v27; no v4) | `OMNI_V*.json`, `versions/v*/`, `docs/OMNI_V*.md` |
| Benchmarks in the register | 118 | `docs/REGISTER.md`, `results/CARRY.json` |
| Benchmarks with a judged three-run table | 107 | `results/live/`, `results/gpu/`, `results/orchestrator/` |
| Muscles in the catalog | 1,107, in 70 families over four realms | `realms/catalog_v5.csv`, `docs/MUSCLE_CATALOG.md` |
| Organisms | 7: the four realms, the spine, the tower (the whole catalog once), the stack (all realms stacked) | `realms/` |
| C++ twins proved against their Python | 18 sealed pairs, plus the C++ chip agent (every decision identical) | `results/SEAL.json`, `cpp/`, `cpp/agent/` |

The 118 benchmarks by place: the chip 9 (class P, the card's meter), the clouds 4 (class L, the cloud's bill), Kubernetes 20,
the governors and orchestrators on Kubernetes 66, the data stores 13, the grid, batteries and robots 5, Omni-Compass's own
orchestrator 1. On omni-v27: 79 on the engine, 18 carry unchanged code, 21 run again.

## 3. What the receipts say, engine against engine (read on the same gauges)

| Place | Best engine on the record | What it shows | What it still loses |
|---|---|---|---|
| The chip | v21 to v27: **the chip governor's code is byte for byte the same in all of them** (`omni_controller/gpu_compass.py`, `gpu_governor.py`, `compass_law.py`, `verdict.py`, `edge.py`, and the two response-time readers in `muscles.py`); the C++ chip agent is the same decisions | A10 under an operator's cap: energy per request lower in all three runs (0.78% to 1.79%); A100 tune-down: 6 GAIN, 0 LOSS | the organisms with the card inside, fully loaded: the card's 95th percentile and work LOSS by the mean of three runs in robotics, the spine and the tower |
| The cloud | omni-v26 at the cloud beat (60 s) | Azure work per dollar +30.1% pooled (8,624 to 11,221 on-time answers per machine-hour); response time, failed requests and alert minutes GAIN in all three runs | pods with no machine and pod start wait LOSS in all three runs; the full-control burst (v25, v26) LOSS on response time by the mean |
| Batch and orchestrator clusters | omni-v12: the fewest losses in 37 of 66 tests, on the same 22 gauges | the default scheduler under the batch stream: 4 LOSS on v12, 9 on v25, v26 and v27 | **found**: in the same test omni-v12 decided every 62 s (25 decisions in 1,494 s), omni-v27 every 10 s (150 in 1,490 s); the 10 s factory beat on site came in at omni-v24 |
| Data stores | omni-v26 (with omni-v22's wires at their maximum) | best in 4 of 12 | |
| Kubernetes core | mixed: v10, v21, v26, v27 | | |
| Omni-Compass by itself | omni-v18 | 9 GAIN, 0 LOSS | |

No engine is free of loss in the cloud, on the chip's organism stacks, or in shared batch clusters. omni-v28 is therefore
the best part of each, plus the fixes below; never a copy of one earlier engine.

## 4. The parts list

| Part | Taken from | Fix omni-v28 adds |
|---|---|---|
| Chip governor (Python `gpu_compass.py`, C++ `cpp/agent`) | as it stands (v21 to v27) | the lid (the power limit held at the card's own busy draw plus 10%) re-read under an organism's swinging load: tuning test T3 |
| Cloud governor | omni-v26's Kubernetes governor at 60 s | omni-v27's "no pod asked for that no machine can take" (placement before asking), kept only if tuning test T2 shows it removes the pods-waiting loss without costing the work-per-dollar gain |
| Batch and orchestrator clusters | omni-v12's pace | the heartbeat per place re-set from tuning test T1; a guard: never give back capacity while a queue or the service is over its line |
| Data stores | omni-v26 | |
| Omni-Compass by itself | omni-v18 | |
| Kill switch, watchdog, restore | as they stand, Python and C++ | the kill-switch drill and fault injection run inside the campaign |

## 5. Every knob that might add benefit, and how each is settled

Tuned only on the declared tuning case of its place, then frozen. A knob is changed only where its tuning test reads
GAIN or STEADY on every service gauge.

| Knob | Today | Candidate | Test |
|---|---|---|---|
| Heartbeat on site | 10 s (factory beat, since v24) | 60 s (v12's pace) | **T1**, first look on one stack (runs 50935618985 at 60 s and 50935622697 at 10 s, 22 December, ten pairs each, not counted): at 60 s the 95th percentile went from +14.2% (clear LOSS) to +4.4% (noise) and job turnaround from +12.8% to +3.3% (both clear LOSS), machine-hours from -27.1% (clear GAIN) to -9.5% (noise). The beat is a cause, not the whole fix. Repeated at 10 and 100 stacks with the batch guard |
| Placement before asking | v27 on, v26 off | on or off | **T2**: the Kubernetes autoscaler tuning case, v27 against v26 |
| Chip lid headroom | 10% over the busy draw | 20%, or no lid while the load swings | **T3**: the modelled card (`realms/gpu_card.py`, class S) for the direction; confirmed only on the 8x H100 |
| Chip dial | max | max or save | the A100 tune-down (6 GAIN, 0 LOSS) against the A10 max |
| Give-back trials | every 600 s, 200 requests, allowance 2% | per place | T1 and T2 read them |
| Scale-down wait | 300 s | per place | T1 |
| Headroom over pod requests | 50% | per place | T2 |
| Compass law | center 0.4 (chip) / 0.3 (cluster), cushion 5%, damping 60 s, kd x3 | left as proved | the formal checks (section 7) |
| The six-state core (RK4) | fixed step | step-size check against a finer integrator | a numerical check, free; the core is the model, not a knob on a live system |

## 6. The industry's tools: what runs in native, what cannot, and what is studied instead

**One native: the maxed stack** (the founder's decision of 22 December: "I want maxed stack only ... Max stack shows the typical inside of it"). Every public manager below is on every organism's native, one manager per job, and the omni arm is the same stack with Omni-Compass on top.

**Runs in native (real, open source, one manager per job):** Kubernetes' scheduler and Horizontal Pod Autoscaler; the
Vertical Pod Autoscaler in recommend mode (so it does not fight the autoscaler); KEDA; Karpenter (on Amazon, and on Azure
as its node auto-provisioning); the cluster autoscaler (Google); Kueue; Volcano; NVIDIA's KAI scheduler; Koordinator;
Crane; Godel; KubeRay; Karmada and Open Cluster Management where a run has more than one cluster; on the chip NVIDIA's GPU
Operator, device plugin and DCGM, under the card's own firmware. Added for omni-v28 (public, real): in-place pod resize; the
Descheduler; the Knative autoscaler; Apache YuniKorn; JobSet and LeaderWorkerSet; vLLM with llm-d; NVIDIA Dynamo's parts;
GPU sharing (MIG, time-slicing, HAMi); Intel's Kubernetes Power Manager; kube-green; the cluster proportional autoscaler;
the Linux CPU governor; OpenCost and DCGM as meters.

**Cannot be run without a paid license, so studied, not benchmarked:** IBM Turbonomic (Kubeturbo); Cast AI; ScaleOps;
PerfectScale; StormForge; Spot Ocean; NVIDIA Run:ai. For each, `docs/INDUSTRY_LANDSCAPE.md` gets its published claims and
documented mechanism, read beside Omni-Compass's place on top of it: what governing it would add is written as a
**hypothesis**, marked so, and never as a result. Any of them the founder licenses joins native and is benchmarked.

## 7. The proof classes omni-v28 will carry

| Class | What | Built how | Cost |
|---|---|---|---|
| **Formal** | machine-checked properties of the mechanism: the force never past its authority; no take-back while the reading climbs above the center; the verdict never allows a step read as a LOSS; every setting restored on every stop | a proof tool (the Z3 solver) over the law, the verdict and the restore, Python and C++ | $0 |
| **L+** | real software, real recorded traffic: published data-centre traces (Google, Alibaba, Azure) replayed through real Kubernetes with every native manager | GitHub's machines | $0 |
| **L** | a real application organism: a standard microservice suite (DeathStarBench or Online Boutique) with Postgres, Redis, Kafka and batch jobs, no model anywhere | GitHub's machines, then the clouds | $0 on GitHub |
| **S+** | the energy, robotics and distribution organisms' physical side on the industry's standard simulators (CityLearn, pandapower and SimBench, MuJoCo, EnergyPlus) instead of our own models | GitHub's machines | $0 |
| **P** | the card's meter (DCGM) on the 8x H100; each cloud's billing export | the paid campaign | section 8 |
| **Independent** | the rerun kit: anyone forks the repository and reruns any arm on their own free GitHub account, one button, their own signed receipt | the kit is free; it needs one outside party to press the button | $0 |

## 8. The campaign: one run, one receipt

**Decided by the founder, 22 December:** one organism, **the tower** (the whole catalog once: 1,107 muscles, the 267 spine
muscles among them once, and 840 that live in one realm only), at **100 stacks**, two ways on each platform: native (the tower's
own muscles with their own controllers, Kubernetes and every public manager of section 6) and Omni-Compass on top of all of it.
The stack organism is not run: it is the tower with the spine three more times (1,908 muscles, 56% the spine), so it would
weigh the spine four times without adding a muscle; the 100 stacks give the multi-site scale. Each arm three times (A, B, C).

| Platform | Native: the tower (1,107 muscles) + Kubernetes + every manager | Omni arm: Omni-Compass on top of that same native (the tower + Kubernetes + every manager, all running) | Runs (A, B, C) |
|---|---|---|---|
| Azure | 1 | 1 | 6 |
| Amazon AWS | 1 | 1 | 6 |
| Google Cloud | 1 | 1 | 6 |
| 8x H100 (bare metal, Kubernetes on the machine) | 1 | 1 | 6 |
| **Total** | **4** | **4** | **24** |

**What runs in each arm, in the founder's words of 22 December, so nothing is left out again:**

- **Native** = the tower's 1,107 muscles, each with its own native controller, **plus Kubernetes, plus every public
  scheduler, scaler, orchestrator and manager** of section 6.
- **Omni arm** = **Omni-Compass on top of that same native**: the tower's 1,107 muscles, plus Kubernetes, plus every manager,
  all still running, with Omni-Compass added on top.
- **Nothing is taken out of the Omni arm.** The only difference between the two arms is Omni-Compass on top. (The A10 and
  A100 chip runs of omni-v21 and omni-v23 had no Kubernetes and no manager in either arm: native was the card's firmware and
  the organisms' modelled controllers alone. That is not repeated.)
- **The start gate refuses any run where a piece is missing.** Before the measured window opens, in both arms, the run checks
  that the tower is built at 100 stacks with all 1,107 muscles, that Kubernetes is up, and that every manager of section 6 is
  running, and records the list; on the chip it also checks the GPU Operator, DCGM and all eight cards. A run with any piece
  missing is refused, and on a rented machine the machine is given back at once.

The receipt breaks the one run down by home realm (compute 444, distribution 277, energy 249, robotics 137), by family, and
the spine group (267) on its own row, so a loss in one realm cannot hide under a gain in another. The two arms side by side
where the platform allows (twin clusters in one region) and alternated on the one machine. Native set up as each vendor
recommends, its settings published. The bill from each cloud's own billing export; energy from the card's own meter. The kill
switch pulled, Omni killed outright, a machine dropped and a burst sent inside the runs. Omni-Compass's own CPU, memory and
API calls reported. Every row shown.

**The bar, set now:** no confirmed LOSS on response time or failed requests anywhere; work per dollar a confirmed GAIN on at
least two of the three clouds; energy per unit of work a confirmed GAIN on the chip; restore 100%; C++ equal to Python
100%. Whatever the runs read is what the receipt says.

**First, free:** the whole design on GitHub's machines at 10, 100 and 1,000 stacks (section 8a), read by the founder before
anything is rented. **Then, on the founder's word, prices first:** the three clouds and the 8x H100 at 10 and 100 stacks
(section 8c). Each cloud's CPU quota raised for 100 stacks beforehand.

## 8a. The arms, written out

**Every arm, native:** the maxed stack (section 6) on every organism, one manager per job. **Omni:** the same stack with
Omni-Compass on top: the Python Kubernetes governor over every stack in the cluster as one body, and on a card the C++ chip
agent over every card in one process (`omni_gpu_agent --gpus all`). Sizes 10 and 100 stacks everywhere; on GitHub also 1,000.

**The cloud, written once and the same on all three.** A fresh cluster per arm in one region, the two arms side by side,
small general machines at list price as on the Azure receipt, a work pool under the cloud's own machine manager, the bill
from the cloud's own billing export:

| | Azure | Amazon | Google |
|---|---|---|---|
| Kubernetes | AKS | EKS | GKE |
| Machines | `Standard_D2s_v4` (2 CPU, 8 GB, $0.096/h), eastus | `m5.large` (2 CPU, 8 GB, $0.096/h), us-east-1 | `e2-standard-2` (2 CPU, 8 GB), us-central1 |
| Native machine manager | node auto-provisioning (Karpenter) | Karpenter | the cluster autoscaler with node auto-provisioning (no official Karpenter on Google) |
| Bill | Cost Management export | Cost and Usage Report | billing export |
| Workflow | `aks-metered.yml` | `eks-metered.yml` | `gke-metered.yml` (stored; switched on by the founder's word) |

**The chip, 8x H100, bare metal.** One machine, Kubernetes on it (a single-node cluster), NVIDIA's GPU Operator, device
plugin and DCGM exporter, the KAI scheduler for the cards, Kueue with JobSet and LeaderWorkerSet for the jobs, vLLM with
llm-d for AI serving, GPU sharing (MIG or time-slicing, HAMi), Intel's Kubernetes Power Manager on the host's processors,
every other manager of the maxed stack on the organisms' work, the card's firmware under all of it. One organism per card,
seven cards; the arms alternated on the one machine. Energy from each card's own meter, and the whole machine's from its
management board where Lambda exposes it. Workflow `lambda-gpu.yml` with `engine: cpp` (stored; switched on by the
founder's word).

**GitHub's machines (free): 10, 100 and 1,000 stacks.** A GitHub machine is 4 processors and 16 GB. At 10 stacks
everything is real: real pods on kind, every manager, real requests (class L). At 100 and 1,000 stacks no free machine
holds the pods, so the machines and pods are KWOK's (the Kubernetes project's own tool: real Node and Pod objects in the
real API server, nothing behind them; `scripts/kwok_scale.sh` has run 500 nodes): the control plane and every manager that
can act on KWOK's nodes are real, and Karpenter and the cluster autoscaler have KWOK providers of their own, but the load and
the response times are modelled. So at 100 and 1,000 stacks on GitHub the managers' decisions, the machine counts and the
fighting gauges are real software (class L), and the service and energy rows are modelled (class S), marked so on every row.
The counted service and energy proof at 100 stacks is the paid clouds' and the chip's.

## 8b. The metrics omni-v28 starts from, taken from each engine's receipts

Each is the bar the same place must meet or beat in the campaign, read by the one key.

| Place | Receipt | Engine | The number |
|---|---|---|---|
| Cloud | Azure work meter, three sets of ten pairs | v26 | work per dollar +30.1% pooled (+28.3%, +34.2%, +28.8%); work +62.2%, bill +24.6%; response time, failed requests, alert minutes GAIN in all three runs; pods waiting and pod start wait LOSS in all three |
| Kubernetes | KEDA head-to-head, three runs of ten pairs | v27 | 95th percentile -36% to -44% (CPU and requests), -69% to -71% (web add-on); CPU used +51% to +62%; pod start wait LOSS in the CPU setup |
| Kubernetes, batch | the 11 four-way tests | v27 | machine-hours -17.3% and energy -11.9% (median, Omni on top of a manager); 95th percentile +5.7% (LOSS, the batch hole) |
| Kubernetes, batch | the default scheduler | v12 | 4 LOSS against 9 on v25 to v27, on the same 22 gauges |
| Chip | A10 under an operator's cap, three runs of five pairs | v23 | energy per served request -0.78% to -1.79% in all three |
| Chip | A100 tune-down, three runs of ten pairs | v21 | 6 GAIN, 0 LOSS |
| Chip, organisms on the card | A10 stacks, fully loaded | v23 | the card's 95th percentile and work LOSS by the mean in robotics, the spine and the tower |
| Data stores | best in 4 of 12 | v26 | |
| Omni-Compass by itself | three arms | v18 | 9 GAIN, 0 LOSS |
| The mechanism | the formal checks | v27 code | 16 properties PROVED; one counterexample (the trial's cover), its fix PROVED |

## 8c. The bill

| Where | Sizes | Cost |
|---|---|---|
| GitHub's machines | the tower at 100 and 500 stacks, both arms, three runs | $0 (a public repository's standard runners are free; 20 jobs at once, 6 hours a job) |
| Three clouds | the tower at 100 stacks, both arms, three runs (18 runs) | about $1,300 to $1,800 |
| 8x H100 | the tower at 100 stacks, both arms, three runs (6 runs) | about $500 to $700 at $36.72 an hour |
| **Paid total** | **24 runs** | **about $1,800 to $2,500**, each part priced exactly, line by line, after the GitHub rehearsal has measured the machines the tower takes at 100 stacks |

## 9. Order

1. This plan (now).
2. The tuning tests T1, T2, T3 (free; T1 running).
3. The formal checks, the trace replay, the real-application organism, the standard simulators, the rerun kit (free).
4. omni-v28 assembled from section 4 with the knobs from section 5, fingerprinted, every C++ piece proved against its Python.
5. The GitHub rehearsal of the whole campaign (free); the founder reads it.
6. The paid campaign, on the founder's word.

[LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [DISCLOSURES.md](../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com


## Architecture correction: minimum effective manager set (28 December 2026)

**Supersedes the mandatory all-manager stacking requirement in sections 6, 8 and 8a.** The previously proposed requirement to run every available public manager simultaneously in both arms is withdrawn as a primary benchmark condition. Those sections remain as historical campaign planning text, not as an instruction to activate mutually competing controllers.

**Objective.** Select the smallest operationally sufficient manager set that maximizes deadline-qualified useful work per **total** dollar, subject to service, safety, availability and recovery requirements. Count the overhead of Omni and every retained manager. More managers is not itself an objective; component counts and muscle counts are not throughput or efficiency denominators.

**Controller ownership.** Assign exactly one writer of each actuator or resource decision at a given scope unless a documented arbitration protocol guarantees non-conflicting authority. Distinguish complementary scopes (e.g. pod replica scaling versus node provisioning) from competing controllers of the same scope. Observe-only, recommend-only and metering components may coexist where their measured overhead is justified. Keep the native provider's essential infrastructure and safety controls.

**Primary matched comparison.** Arm N: a fully functional, properly tuned *optimized native* configuration with necessary controllers and no redundant active writers. Arm O: the *same* native configuration, workload, quotas, hardware, deadlines and accounting rules, with Omni added as hierarchical coordinator. Do not remove a needed native capability from N to inflate O's gain. If Omni changes an underlying manager's setpoint or authority, log that intervention, the arbitration rule and any overhead. Publish the complete bill, on-time work, latency, pending/unschedulable pods, startup waiting, recovery and failure metrics for both arms.

**Manager selection and ablation.** Inventory each candidate's actual control surface, dependencies, default state, resource cost and overlap. Keep a candidate only if it is necessary for functionality, mandated by the platform, or shows a reproducible net benefit against the otherwise identical configuration without unacceptable service regression. Test candidates individually or in compatible groups, with paired repetitions and uncertainty intervals; never assume their individual gains add. Preserve the exact selected manager manifest and version hashes in each receipt.

**Competitor comparisons.** Benchmark named competing managers separately as alternatives when available and authorized; do not require them all to be simultaneously installed beneath Omni. A comprehensive optional compatibility stress test may use multiple managers with explicitly partitioned authority, but it must not replace the optimized-native primary benchmark or supply its headline.

**Reporting.** The existing V26 Azure +30.44% equal-campaign mean work-per-dollar result is a historical result for its own tested configuration, not a forecast for the corrected V28 architecture. No +15% or other speculative figure is to be published as measured. V28 gains are determined only by completed matched runs. Existing seven-organism model percentages are not to be summed with Azure work-per-dollar percentages.

**Gate before paid runs.** Refuse the run if two active managers can write the same actuator without documented arbitration, if baseline and Omni arms differ in native capabilities, if manager overhead is missing from costs, or if the manifest does not identify each active component. Run a minimal-configuration baseline first, then add Omni, then run optional ablations and competitor comparisons.
