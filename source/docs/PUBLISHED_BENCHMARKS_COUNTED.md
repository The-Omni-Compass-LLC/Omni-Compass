# Other people's benchmarks, counted: what ran, what was moved, what was measured

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Read 27 December 2026 from each project's own published report, paper and source code (their code cloned and read, none of
it run), on the founder's order of the same day: look at each engine, take its benchmark apart down to what it counted, set
it beside what Omni-Compass has done, and say what Omni-Compass would have done on that test. Every number about another
project is that project's own; what Omni-Compass would have done is reasoning, marked as such, never a result.

## The six counts

A headline number answers one of six different questions, so each benchmark is counted on all six: how many machines, and
were they real computers or emulated records; did the pods compute; how many different managers were present; how many
settings an engine changed while the system ran; what was measured, against which native, and whether that native was well
set; and whether the engine, the harness and the raw data are public.

| Benchmark | Machines | Real or emulated | Work in the pods | Managers | Settings moved live by an engine | Gain over native | Engine, harness, raw data public |
|---|---|---|---|---|---|---|---|
| Karmada, 100 clusters (2022) | 500,000 (100 x 5,000) | emulated: an emulator keeping node and pod records only; each member cluster one single-master kind cluster | none (2 million pod records) | Karmada's 3, plus each cluster's scheduler and controller manager | 0 (flags set by hand) | none measured: a does-it-keep-up test ("not designed for stress testing") | engine yes (Apache-2.0), load by ClusterLoader2; raw data no |
| Google GKE, 65,000 nodes (April 2025) | 65,000 | real VMs, CPU only, type not named | sleep containers | 1 (kube-scheduler) | 0; fixed fleet ("would not need to autoscale on the node level") | none against a native; one before/after of their own tuning (12 min to 2.5 min) | ClusterLoader2 and Terraform yes; raw data no |
| Google GKE, 130,000 nodes (November 2025) | 130,000 | not stated ("experimental mode") | not stated | 4 (kube-scheduler, Kueue, JobSet, a Spanner-based store) | 0 | none against a native | no tool named; the store is Google's own, so it cannot be rerun outside Google; raw data no |
| Apache YuniKorn on KWOK (its docs) | 5,000 | emulated (KWOK, as the organism's) | none | 2, compared one at a time | 0 | 2.4x to 16.5x pods a second | yes, all (Apache-2.0) |
| Microsoft SelfTune (NSDI 2023) | up to 1,950 + 1,950 (control and treatment) | real, production | real | 1 a test | 1 in production (RefreshCycle); 4 (VPA) and 85 (DeathStar) in the lab | grant ratio +178%, +37%, +18% (medians); healthy use +1% in one cluster, no difference beyond the noise in two | engine yes (MIT); production harness and data no |
| Microsoft Autothrottle (NSDI 2024) | 5 Azure VMs of 32 cores (160) | real | real (Train-Ticket, Social-Network, Hotel-Reservation) | 1 (its own two levels) | 1 kind: each container's CPU limit (about 68, 30 and 17 containers) | up to 26.21%, 25.93% and 7.34% fewer cores than the best rival, every 99th-percentile target held | yes, all (MIT): 72 runs of about 70 minutes, scripted |
| **Omni-Compass, GitHub run 52017267223 (v28 tenth stamp, full stack, 3 runs)** | up to 81 machines of 8 cores | emulated (KWOK) | modelled (class S); the managers are real programs | 11 managers running and 13 more software bodies; 26 silos in the together stack | the wired settings of the stack (303 across 26 silos in the together proof) | work per machine-hour +1.30% ± 4.06 (the runs disagree); useful work -0.09% ± 0.39 (no difference beyond the noise) | engine, harness, raw data and every row |

## What each one shows, taken apart

**YuniKorn's 16 times.** The Kubernetes scheduler ran every case at exactly 5,000 pods in 99 seconds, 50.5 a second, and
YuniKorn's plugin mode, which runs inside that scheduler, ran the same. That is the scheduler's own default limit of 50
requests a second to the API server (`clientConnection.qps`), which the published tuning left as it was while raising the
API server's own limits to 3,000. Google's tuned scheduler bound 500 pods a second (the 65,000-node post). Most of the 16
times is a native left at its default limit.

**SelfTune.** The production result tunes one setting of one scheduler; its largest gain is in a cluster whose setting the
paper calls "sub-optimal and obsolete". In the laboratory, tuning four VPA settings gave 75% more throughput than VPA's
defaults on a two-machine test ramped to 10,000 requests a second, at margin 1.5 (default 0.15) and a minimum of 850
millicores; Bluefin beat Bayesian optimization by 2.2 points (86.1% against 83.9%). Bluefin moves every setting at once
along one random direction and steps by the measured reward (read in its source, `bluefin.py`). Always one manager.

**Karmada and Google.** Counts of records and sleep containers on fixed fleets: nothing governed, nothing saved, no native to
beat. They measure how many objects one control plane can hold.

**Autothrottle.** Real machines, real applications, rivals tuned for each traffic pattern, everything published: the most
honest of the set, and the closest published design to Omni-Compass's two layers. Both of its levels drive one kind of
setting in one application; Omni-Compass's two layers move many kinds across every silo and judge the whole body.

## What Omni-Compass would have done on each test (reasoning, not a result)

| Test | What Omni-Compass would most likely do |
|---|---|
| YuniKorn | It wires that very limit (V28-0279, native 50, range 20 to 300; V28-0280, burst 100, 40 to 600): up to 6 times native's rate, a rough 100 to 300 pods a second, past YuniKorn in four of its six cases. But the test lasts 99 seconds and an Omni-Compass trial measures for minutes, so on that exact test Omni-Compass would not finish its first trial; the gain shows on a cluster that keeps running. |
| SelfTune's VPA test | It wires the same VPA settings (V28-0118 margin, native 0.15, range 0 to 0.5; V28-0121 minimum CPU, native 25 m, range 10 to 200 m), whose tops stop short of SelfTune's winning settings: the right way, part of the gain. Widening those ranges is an engine change, the founder's to make. |
| SelfTune's production scheduler | Wired as a muscle, the law and the trial would move it the same way; the size of the gain belongs to how badly the setting was set. |
| Autothrottle | Its three applications are in the organism already. In run 52017267223 their work moved -0.07%, -0.18% and -0.34% and their responses 3.7, 4.8 and 14.2 ms slower: no saving there today. The measures differ, but on those applications Autothrottle's published result is far ahead. The fair test is Autothrottle as the native with Omni-Compass on top. |
| Karmada and Google | Nothing to govern on a fixed fleet of records. |

## What comes into the organism

SelfTune and OPPerTune, Autothrottle and MLOS (all MIT), Apache YuniKorn and Karmada (Apache-2.0) and ClusterLoader2
(Apache-2.0), licences read in each repository. Each pair stays native against omni: where an optimizer runs, it is part of
native, and Omni-Compass sits on top of it. The 75 published methods built on 27 December (`standard/methods`) already run
that way (`docs/OMNI_V28.md`, section 3e).

## Sources

Karmada test report (karmada.io/blog/2022/10/26/test-report, read from its source repository karmada-io/website); GKE
65,000 nodes (cloud.google.com/blog/products/containers-kubernetes/benchmarking-a-65000-node-gke-cluster-with-ai-workloads);
GKE 130,000 nodes (cloud.google.com/blog/products/containers-kubernetes/how-we-built-a-130000-node-gke-cluster); YuniKorn
KWOK test (yunikorn.apache.org/docs/performance/evaluate_perf_function_with_kwok, from apache/yunikorn-site); SelfTune
(NSDI 2023 camera-ready, microsoft.com/en-us/research/publication/selftune-tuning-cluster-managers; github.com/microsoft/SelfTune);
OPPerTune (github.com/microsoft/OPPerTune); Autothrottle (NSDI 2024, arxiv.org/abs/2212.12180; github.com/microsoft/autothrottle);
MLOS (github.com/microsoft/MLOS).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
