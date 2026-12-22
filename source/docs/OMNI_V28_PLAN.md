# omni-v28: the plan, written before it is built

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Status: plan. Nothing in it is a result.** Written 22 December 2026 on the founder's order of the night before: "Version
28, you are to write the biggest, best version for a harness, for the mechanism, for C++, for Python ... before we run it,
we need to reverse engineer everything we have and confirm what we see ... I'm not running another version." omni-v28 is
the last campaign engine. When the founder calls it final it is published as Omni-Compass 1.0, and every earlier engine goes
to the history as the road to it.

## 1. What omni-v28 is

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
| Heartbeat on site | 10 s (factory beat, since v24) | 60 s (v12's pace) | **T1**: the batch tuning case, the two beats side by side (started 22 December, runs 50935618985 and 50935622697) |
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

| Platform | Native: everything real, no Omni | Everything plus Omni on top | Organisms |
|---|---|---|---|
| Azure | 7 | 7 | 14 |
| Amazon AWS | 7 | 7 | 14 |
| Google Cloud | 7 | 7 | 14 |
| 8x H100 (bare metal, Kubernetes on the machine, one organism per card) | 7 | 7 | 14 |
| **Total** | **28** | **28** | **56**, each at 100 copies |

Each arm three times (A, B, C), the two arms side by side at the same time where the platform allows (twin clusters in one
region) and alternated on the one machine. Native set up as each vendor recommends, its settings published. The bill from
each cloud's own billing export; energy from the card's own meter. The kill switch pulled, Omni killed outright, a machine
dropped and a burst sent inside the runs. Omni-Compass's own CPU, memory and API calls reported. Every row shown.

**The bar, set now:** no confirmed LOSS on response time or failed requests anywhere; work per dollar a confirmed GAIN on at
least two of the three clouds; energy per unit of work a confirmed GAIN on the chip; restore 100%; C++ equal to Python
100%. Whatever the runs read is what the receipt says.

**First, free:** the whole design on GitHub's machines (the cloud arms on kind; the chip arms' Kubernetes side with the
stand-in card), read by the founder before anything is rented. **Then, on the founder's word, prices first:** the three
clouds (about $5,100 with the three runs) and the 8x H100 (about $500 to $1,100 at $36.72 an hour); about $5,600 to $6,200
in all. Each cloud's CPU quota raised for 100 copies beforehand.

## 9. Order

1. This plan (now).
2. The tuning tests T1, T2, T3 (free; T1 running).
3. The formal checks, the trace replay, the real-application organism, the standard simulators, the rerun kit (free).
4. omni-v28 assembled from section 4 with the knobs from section 5, fingerprinted, every C++ piece proved against its Python.
5. The GitHub rehearsal of the whole campaign (free); the founder reads it.
6. The paid campaign, on the founder's word.

[LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [DISCLOSURES.md](../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
