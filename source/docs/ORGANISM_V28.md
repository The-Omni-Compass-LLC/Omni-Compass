# The omni-v28 organism: one body of 1,358 muscles

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Status: built, not run as a benchmark. Nothing on this page is a result.** The engine is still omni-v27 (its 65
fingerprinted files are untouched). This page describes the organism omni-v28 will be run on, the rule that fixed its
muscles, and the self-wiring steps that are built and tested. Built 24 December 2026 on the founder's order: "Put it all
into one big organism ... 1,358 ... stack it all and wire it all and build it all."

## 1. What is in it

| Part | Muscles | What they are | Class when run |
|---|---:|---|---|
| The tower | 1,107 | every muscle of `realms/catalog_v5.csv` once, carried byte for byte | S (modelled bodies) |
| The standard stack's scaled services | 103 | every service the stack scales with a native scaler: 99 under the Kubernetes pod scaler, 4 under KEDA, from the makers' own files (`standard/render.py`) | real software on KWOK nodes on GitHub; real machines on the clouds |
| The managers' settings | 148 | documented settings of the public managers in the maxed stack (`docs/OMNI_V28_PLAN.md` section 6), by the rule in section 2 | real software |
| **The organism** | **1,358** | one body, one clock | |

A muscle is one knob on one body that a native controller already moves, which Omni-Compass may move on top of it within a
safe range and always hand back. The tower holds each kind of knob once, on a modelled body. The 251 added muscles sit on
the stack's real software: each of the 103 services is its own body, and a manager's setting is a knob on that manager.
Where a tower muscle is the same kind of knob, the added row names it (`kin_in_tower` in `realms/wires_v28.csv`), so a
reader sees every pairing.

The 103 services, by application: Online Boutique 10, TeaStore 5, Sock Shop 8, DeathStarBench hotel 8, DeathStarBench
social network 13, DeathStarBench media 14, Train-Ticket 41, and the KEDA layer 4 (the OpenMessaging consumers and three
functions).

The 148 settings, by manager:

| Manager | Settings | In the stack today |
|---|---:|---|
| Kubernetes scheduler | 9 | yes |
| Kubernetes pod scaler controller | 3 | yes |
| metrics-server | 1 | yes |
| Vertical Pod Autoscaler (recommend mode) | 8 | yes |
| KEDA | 7 | yes |
| Karpenter | 9 | no |
| cluster autoscaler | 14 | yes |
| Kueue | 4 | yes |
| Volcano | 8 | no |
| NVIDIA KAI scheduler | 7 | no |
| Koordinator | 12 | no |
| Crane | 1 | no |
| KubeRay | 4 | no |
| the card and the GPU Operator (NVML, time-slicing, MIG) | 5 | no (on the chip machines) |
| descheduler | 7 | yes |
| Knative autoscaler | 13 | no |
| Apache YuniKorn | 5 | no |
| JobSet and LeaderWorkerSet | 6 | no |
| vLLM | 6 | no |
| llm-d inference scheduler | 3 | no |
| NVIDIA Dynamo planner | 3 | no |
| HAMi | 4 | no |
| Intel Kubernetes Power Manager | 7 | no |
| cluster-proportional-autoscaler | 2 | no |
| Karmada, kube-green, Linux cpufreq | 0 | out by the rule (section 2) |

## 2. The rule for the managers' settings (written before the count)

- **In:** a documented field or flag of a public manager in the maxed stack that, in normal running, moves capacity, pace,
  placement or admission.
- **Out:** (a) acts only when something breaks; (b) has no body in one arm (needs a second cluster, a second node pool, a
  cohort or a second queue, and the stack has one of each); (c) a manager's own on/off switch for one of its features
  (Omni-Compass never switches a manager's feature off; it moves settings inside it); (d) a second copy of a limit another
  kept muscle already holds; (e) acts only once at start-up.
- **Order:** the managers in the plan's section 6 order, each manager's settings in its maker's documented order.
- **Size:** 1,358 is the founder's number. The first pass listed 176 settings and the rule kept 127; 23 more documented
  settings were then added to the list, and the rule keeps 150 of the 199. The first 148 in order are in the organism. The
  other 2 (the cluster-proportional-autoscaler's minimum and maximum) are written out as next in line, and 49 are out with
  their reason. Every one of the 199 is in `realms/candidates_v28.csv`. The list is not every setting these managers have;
  it is every setting written down so far.

## 3. What is built and tested

| Piece | File | Test | What it showed |
|---|---|---|---|
| The organism | `tools/organism_v28.py` writes `realms/catalog_v28.csv`, `wires_v28.csv`, `candidates_v28.csv`, `managers_v28.csv`, `results/organism_v28/ORGANISM_V28.json` | `--check` rebuilds and compares; checks: 1,358 rows, the tower byte for byte, ids unique, added names unique and new, every added muscle has a wire with a range and a hand-back | all checks pass |
| The organism in the harness | `tools/run_organism_v28.py` | all 1,358 as one body in `realms/harness.py`, development seeds 11 to 13 (never reported), three arms | about 97 s a seed; Omni watching wrote nothing and equalled native on every seed; nothing written after the kill switch; every setting handed back |
| Self-wiring step 1: find | `tools/discover_v28.py`; signals in `realms/discovery_v28.csv` | read a live one-copy standard stack (real Kubernetes control plane, KWOK nodes, every manager the stack runs) | found 7 of the 27 managers (5 running, 2 installed only), 103 of 103 services; read only |
| Self-wiring step 2: snapshot | `tools/snapshot_v28.py` | the same live stack | read 119 settings (all 99 pod-scaler targets, KEDA's, Kueue's), 16 the operator never set (recorded as not set), 126 kept in flags or the card and read by their own wire |
| C++ twin of step 1 | `cpp/v28/discover.cpp` (built on its own, no omni-v27 file touched) | `tools/discover_v28_parity.py`: the live cluster's facts, the empty and the full cluster, 500 generated cases | identical bytes on every case; reads the same 439 facts from the live cluster as the Python |

Two things the tests showed that must be read with them:

- **The 103 services do not move in the model.** In the realm harness the engine leaves a pod-scaler-target muscle on a
  modelled server pool native in an organism run; the 17 tower muscles of the same kind stay native too. Their test is the
  real stack, where the pod scaler's target is the omni-v27 engine's main live wire.
- **Discovery sees a manager only by what it leaves in the API.** On the GitHub stack, Kueue, the VPA recommender and the
  descheduler run as local processes with leader election off, so Kueue and the VPA read as installed only and the
  descheduler is not seen. On a buyer's cluster they run as Deployments, which discovery sees.

## 4. What is not built yet

| Step | State |
|---|---|
| Self-wiring step 3, move within range, and step 4, hand back, for the 150 manager settings and the 4 KEDA targets | **not built.** The engine drives 101 of the 251 added muscles today (the 99 pod-scaler targets, the card's power and clock); the rest stay native until their wire is built and passes its test (watch, recommend, then auto; native against Omni on top, three runs) |
| The 20 managers not yet in the stack (Karpenter, Volcano, KAI, Koordinator, Crane, KubeRay, Knative, YuniKorn, JobSet and LeaderWorkerSet, vLLM, llm-d, Dynamo, HAMi, the GPU Operator, the Power Manager, the proportional autoscaler, and the three out by the rule) | **not in the stack.** Each joins native with its maker's recommended settings, one manager per job |
| The live Kubernetes governor in C++ | **not built.** The cluster governor runs in Python; C++ has the chip agent (proved decision for decision) and the 18 sealed twins |
| The engine itself | **omni-v27, unchanged.** The v28 engine changes in the plan (the beat per lever, the batch guard) are not made |
| The paid runs (Azure, Amazon, Google, 8x Hopper, 8x Blackwell) | **not started**; the founder's word and the price come first |

## 5. Running it

```
python3 tools/organism_v28.py --check
python3 tools/run_organism_v28.py                              # development seeds; a look, never reported
python3 tools/discover_v28.py --record facts.txt --json report.json     # on a live cluster, read only
python3 tools/snapshot_v28.py --out snapshot.json                # on a live cluster, read only
python3 tools/discover_v28_parity.py --facts results/organism_v28/facts/standard_1copy_native_live.txt
```

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
