# Omni v28: the multi-stack governor, the 1,385-piece organism and every wired manager, one engine

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Omni v28 (`OMNI_V28.json`, digest `b367b920bb7d8a82`, 90 files) is the engine that stands, declared by the founder on
25 December 2026: "Everything I built is 28. Why are you talking about 27 anymore". Check it with
`python3 tools/omni_version.py`: a checkout carrying these 90 files byte for byte prints `omni-v28`.

## 1. What is in the fingerprint

| Part | Files | What it holds |
|---|---:|---|
| The compass law, the verdict and the realms, carried byte for byte from omni-v27 | 65 | `omnicompass/`, `omni_controller/`, `omni_orchestrator/`, `realms/`, the store wires' shared rules and the runners: the same 65 files and bytes as `OMNI_V27.json` |
| The v28 brain, Python | 3 | `omni_v28/brain.py` (the compass law, the trials, the 2% verdict and the load-moved check over every wire), `omni_v28/wires.py` (the move within range, the hand-back, the embedded-document writer) |
| The v28 brain and governor, C++ twin | 8 | `cpp/v28/`: `brain.hpp`, `plan.hpp`, `omni_wire.cpp`, `discover.cpp`, `wire.cpp`, `brain_main.cpp`, `jsonv28.hpp`, `sha256.hpp` |
| The tools that hold its rules | 7 | `tools/govern_v28.py`, `wire_v28.py`, `snapshot_v28.py`, `discover_v28.py`, `organism_v28.py`, `install_v28.py`, `feed_prom_v28.py` |
| The organism and wire tables | 7 | `v28/catalog_v28.csv` (the 1,385 pieces), `wires_v28.csv`, `wire_objects_v28.csv`, `wire_tests_v28.csv`, `discovery_v28.csv`, `managers_v28.csv`, `candidates_v28.csv` |
| **Total** | **90** | |

The test stack (`standard/`), the tests and the founder's text and its map (`v28/text_251*.csv`) are the harness and the
record, outside the fingerprint. A version declared before omni-v28 never covered the v28 files: a commit carrying omni-v27's
65 files byte for byte still reads `omni-v27`, so no omni-v27 result is relabelled.

## 2. The organism: 1,385 pieces

| Layer | Pieces |
|---|---:|
| A. The tower: the whole catalog once, 70 families over four realms (compute 444, distribution 277, energy 249, robotics 137), the 267-muscle spine among them once; our own models, class S | 1,107 |
| B. Real application services, one scaling target each: Online Boutique 10, TeaStore 5, Sock Shop 8, DeathStarBench hotel 8, social network 13 and media 14, Train-Ticket 41, the KEDA layer 4 | 103 |
| C. Manager settings, from 26 manager entries (`docs/ORGANISM_V28.md`, section 1): 156 at the declaration, 19 more the same day on the founder's order | 175 |
| **Total** | **1,385** |

Every setting the written rule keeps goes into the organism (the founder's order of 24 December), so the count grows with
every manager added (`docs/MANAGERS_V28.md`: 96 open-source managers found, 18 in the stack, 78 to add).

## 3. Where the wires stand (25 December, after the 19)

| | Pieces |
|---|---:|
| A live wire tested on a real Kubernetes API with KWOK nodes (read, moved where the test's direction allows, handed back, both twins): the 103 services and 76 settings (KEDA 9, Karpenter 7, Kueue 4, Volcano 2, Koordinator 17, KubeRay 4, Knative 15, JobSet and LeaderWorkerSet 6, the cluster-proportional autoscaler 4, scheduler-plugins 4, Argo 4) | 179 |
| The manager runs in the stack, its wire (a flag or a configuration file) not built yet | 58 |
| The manager is not in the stack yet | 41 |
| The tower, class S | 1,107 |
| **Total** | **1,385** |

The 19 of 25 December on the live stack (`results/organism_v28/live_wire_19/`): 17 read live (the scheduler's memory weight
and Volcano's bin-packing memory weight wait for the configuration-file wires), 13 moved and handed back to the byte, 4 read
and left where they stood in that run (3 named choices the direction test does not move, 1 already at the end of its range in
the direction asked); the kill switch and a kill outright each brought all 82 settings of the run back; 0 writes outside a
range. The first run found a fault and is kept beside it (`LIVE_WIRE_TEST_FIRST_RUN_REFUSED.json`): a ConfigMap key the
document did not hold was written as a number, the API server refused it and native stood; such keys are now written as
text (`tools/organism_v28.py`, `write_as`), for both twins.

## 3a. Self-wiring: nobody wires it

The engine wires itself, in Python and in C++, the same way the industry's own controllers find what a cluster runs: by
reading the Kubernetes API, read only.

1. **Discovery** (`tools/discover_v28.py`, its twin `cpp/v28/discover.cpp`) reads every manager's sign of life: a
   Deployment with a ready replica, a leader-election lease its holder is renewing (renewed within twice its duration,
   at least 60 s), a registered API that answers. A crashed controller leaves its lease and its Deployment behind, so
   neither counts unless it is alive.
2. **The decision** is part of discovery's report (`selfwire`): every manager running with a v28 wire built and
   live-tested is wired, and the scaled services under a running scaler; every other manager found stays native, with
   its reason. Both twins write the same bytes (the discovery twin check covers it, 502 of 502).
3. **The governor** (`--managers auto`, the default) wires what the report names, and reads the cluster again every 5
   minutes: a manager that appeared is wired, one that went is dropped, and any change hands every written setting back
   first, then every setting is read again and a new brain starts.
4. **The gauges**: the reader (`tools/feed_prom_v28.py --prometheus auto`, the default) finds the cluster's own
   Prometheus (the Prometheus Operator's, kube-prometheus-stack's, the community chart's, OpenShift's), never an
   Alertmanager or an exporter.
5. **The install** (`tools/install_v28.py`, defaults `--managers auto --prometheus auto`) grants exactly what that needs:
   reads for discovery and for finding Prometheus, patch only on the object kinds the engine can wire. The image ships
   the discovery program beside the governor.

Proved live on the KWOK stack (`results/organism_v28/live_selfwire/`), both governors given no manager's name: each chose
the same 11 (the pod scaler's services, KEDA, Karpenter, Kueue, Volcano, Koordinator, KubeRay, Knative, JobSet and
LeaderWorkerSet, scheduler-plugins, Argo), byte for byte the test's own reading; 63 ticks decided identically; the kill
switch, a kill outright and the Python run's own end each put every setting back. A manager stopped mid-run was dropped by
both, its written setting handed back first; started again, it was wired again by both. The cluster-proportional
autoscaler runs outside the test cluster with no lease of its own, so it is not seen there (in a cluster its Deployment
is its sign).

## 4. The twins, proved before the declaration

| Check | Result |
|---|---|
| Planner, Python against C++ | 176,472 of 176,472 decisions identical (the 1,385 tables) |
| Embedded-document patches | 4,000 of 4,000 identical |
| Discovery | 502 of 502 cases identical (the 1,385 tables) |
| Governor feed test | 7 of 7 cases |
| The governor live over every wired manager | 112 of 112 decisions identical; the kill switch 0 failed, 0 not back |

## 5. How the stamp changes

A manager added, a wire built or a setting added changes the fingerprint. While the founder's manager list is worked down the
stamp is written again with `python3 tools/omni_version.py --write v28` on each such change, and the commit it was written in
is the stamp's record: a result counts only on the commit it ran on, read with `python3 tools/omni_version.py --commit <sha>`.
Every result is run again on omni-v28 (the A, B and C runs, `tools/confirm_abc.py`); no omni-v27 result is read as an omni-v28
one.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
