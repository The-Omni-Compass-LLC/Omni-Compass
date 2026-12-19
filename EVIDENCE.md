> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# What the benchmarks establish

**Decision question:** how much useful work did the same workload deliver for each compute dollar, and what happened to service? Our strongest published Azure result is **+30.4% work per list-price compute dollar on v26**. It came with **more spending and more waiting for pods to start**. This is an efficiency result in the tested environment. It does not establish a smaller invoice, a universal improvement, or a combined v27 system result.

[Inspect the software](source/) · [Find results by version](versions/README.md) · [All Azure aggregates](evidence/azure/) · [Recheck the arithmetic](verify_archive.py) · [Raw archive](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691)

## 1. Azure AKS · v26 · live software

In East US, on Standard_D2s_v4 nodes, the workload stepped through 2, 4, 6, 8, 10, 12, 16 and 20 requests per second. Native used the existing Kubernetes and cloud controls. The other arm added Omni-Compass. Work was requests served within the response target. The cost denominator priced recorded machine time at list rates. It is not a customer's total cloud invoice.

**Thirty matched comparisons in total: 10 in A, 10 in B and 10 in C.** The estimates below are from the work-per-dollar row. The paired 95% intervals are for the change in the gauge's own units (useful answers per dollar), not percentages. Values displayed here are rounded; the linked JSON retains precision.

| Set · aggregate | Native | Omni on native | Raw change | Paired 95% difference |
|---|---:|---:|---:|---:|
| [A · 43005182097](evidence/azure/run-43005182097/live-reps-aks/LIVE_REPS.json) | 89779.48 | 115210.35 | +28.33% | +19647.23 to +31214.52 |
| [B · 43177138720](evidence/azure/run-43177138720/live-reps-aks/LIVE_REPS.json) | 90010.25 | 120819.61 | +34.23% | +21493.62 to +40125.11 |
| [C · 43364393684](evidence/azure/run-43364393684/live-reps-aks/LIVE_REPS.json) | 91835.25 | 118245.78 | +28.76% | +9809.42 to +43011.63 |

All three intervals exclude zero. The mean is descriptive; the individual intervals do not supply a pooled interval. [A/B/C table](source/results/live/V26_AKS_WORK_METER.md) · [Full precision](source/results/live/V26_AKS_WORK_METER.json) · [Scoring rule](source/tools/readings.py).

**Workflow exception:** [Run C](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684) ended in failure. [Repetition 2](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684/job/131703832686) exited with code 1; the aggregate has native data but no matching Omni arm for that repetition. The [aggregate job](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684/job/132301896104) succeeded. It used ten matched IDs (1 and 3–11). This describes the exclusion, not a root cause. The published result is conditional on completed pairs.

### What moved together

These are equal means of the three run-level relative changes. For each row the raw change is 100 × (Omni − native) / native. Where native is zero, use an absolute difference. The linked source gives each paired interval. Resource increases are costs or capacity supplied, not evidence that more work was delivered.

| Gauge | Raw change | Interpretation |
|---|---:|---|
| Useful responses per second | +64.1% | GAIN: more answers within the target |
| Compute spend and billed machine-hours | +24.7% each | Extra capacity purchased |
| Useful answers per compute dollar | +30.4% | GAIN after accounting for compute spend |
| Response time: mean / P95 / P99 | −26.0% / −27.0% / −60.6% | GAIN: P99 is the 99th percentile, not average completion time |
| Failed requests | −100% | The measured Omni failure rate was zero in these pairs, not a guarantee |
| Alert minutes | −6.8% | GAIN by mean; 2 of 3 intervals exclude zero |
| Pods without a machine | +338.5% | LOSS: more pods could not immediately be scheduled |
| Pod-minutes without a machine | +351.3% | LOSS: more accumulated scheduling delay |
| Pods started / mean replicas | +245.0% / +67.9% | More instances started and more replicas supplied |
| Total startup waiting | +323.3% | LOSS: more accumulated seconds waiting for instances to start |
| Mean startup wait per pod | +19.1% | Observed LOSS; all three intervals include zero |
| Modelled energy: standby / idle | +17.7% / +45.0% | Extra modelled energy, not a physical Azure meter |

**Why the bill is not deducted again.** In set A, 100 × (115,210.35 − 89,779.48) / 89,779.48 ≈ +28.33%. Both inputs already divide useful answers by cost. Averaging the three unrounded relative changes gives +30.4378%. Subtracting 24.7 points from that would count cost twice.

**Why another file reports +31.68%.** [Work per bill](source/results/WORK_PER_BILL.json) also forms a ratio from each arm's mean work and mean bill, then compares the two arms. The work meter instead aggregates the answers-per-dollar gauge computed within repetitions. A mean of ratios and a ratio of means need not agree. The [formula note](source/docs/WORK_PER_BILL.md) describes the second calculation. Neither gives observed savings at equal work.

### Other Azure evidence stays separate

- [v27 tuning pair](source/results/live/AZURE_RECORD.md#run-45500458659): work per dollar +46.1%, bill +6.3%; unschedulable pods +433.3%, unscheduled pod-minutes +1,151.6%, total startup wait +888.2%, mean startup wait +147.0%. One pair, no interval, excluded. [Raw aggregate](evidence/azure/run-45500458659/live-reps-aks/LIVE_REPS.json).
- [v26 tuning pair](source/results/live/AZURE_RECORD.md#run-42400923213) and [v25 tuning pair](source/results/live/AZURE_RECORD.md#run-41745105583): work per dollar fell 40.1% and 83.9% respectively. Both read LOSS; neither is counted. Their bills rose 42.7% and 14.9%.
- [v25 full-control burst](source/results/live/V25_AKS_FULL_BURST.md): three sets of three pairs. Losses include mean and P95 response time, unschedulable pods and pod-minutes, and total and per-pod startup waits. [v26 burst](source/results/live/V26_AKS_FULL_BURST.md) is also a separate workload.
- [v18 machine-only](source/results/live/AKS_STEADY_100_OMNI_V18.md): 97 completed pairs; repetitions 82, 90 and 93 failed. P99 fell 11.0%; compute spend rose 1.2% and failed requests rose 3.9% with intervals including zero. No work-per-dollar measurement.

## 2. GitHub software runs · v26 · live software, not bare metal

[Omni index](source/results/OMNI_INDEX.md) · [JSON](source/results/OMNI_INDEX.json) · [Kubernetes comparison](source/docs/audits/K8S_V21_V25_DECLINE_2026-11-11.md)

The **+20.0%** Omni index combines work, speed and resources. The **+96.5%** service-only index uses work and speed. Each is a geometric mean of six category ratios, not a raw throughput measurement, a cost reduction, or a measured deployment. The large Kafka category materially affects both.

| Category | Work, speed and resources | Service only |
|---|---:|---:|
| Kubernetes | +22.23% | +68.35% |
| PostgreSQL | −1.77% | +0.53% |
| Kafka | +221.07% | +1,524.35% |
| Redis | −4.92% | +93.71% |
| MongoDB | −7.09% | +0.04% |
| MySQL | −12.45% | +7.94% |

The **+22.2%** Kubernetes value is a nine-test subindex. The [fairness test](source/results/live/V26_FAIRNESS.md) contributes a negative score (−2.6%). The older v21 Kubernetes reading was +28.0%. The [current v27 register](source/results/THE_BENCHMARK.md) distinguishes 11 scenarios measured on the standing engine, 18 carried under the project's rules and 89 requiring a rerun. That is not 118 new v27 measurements.

## 3. GPU · physical telemetry and software outcomes

[Full-load A10 v23](source/results/gpu/V23_A10_CAP_FULL_ABC.md) · [JSON](source/results/gpu/V23_A10_CAP_FULL_ABC.json) · [GPU stacks](source/results/gpu/V23_A10_STACKS_FULL_ABC.md) · [Eight A100s](source/results/gpu/V23_A100_8CARD_STACKS_ABC.md) · [v21 GPU results](versions/v21/)

The physical result was on one NVIDIA A10 at a 70% power cap. Energy per served request fell in each run (−1.79%, −1.35%, −0.78%), about **−1.3%** on average. The meter was on the card. It did not meter a data center or the Azure workload.

| Raw change | A | B | C |
|---|---:|---:|---:|
| Requests served | +1.51% | +0.73% | −0.70% |
| Requests not served | −6.00% | −3.04% | +2.81% |
| Mean response time | −2.38% | −1.89% | +2.18% |
| P95 response time | −3.68% | −1.38% | +2.25% |
| P99 response time | −4.07% | −1.86% | +1.70% |

Run C traded lower energy per served request for fewer served requests and slower service. [Work per rental dollar](source/results/TWO_BILLS.md) changed by +1.46%, +0.73%, −0.69%: the runs disagree. No embedded firmware improvement, guaranteed cooler chip, or financial return follows from the energy reading.

## 4. Public wording and evidence boundaries

[Published data contract](source/results/WEBSITE_SURFACE_CONTRACT.json) · [Source numbers](source/results/SITE_NUMBERS.json) · [Website](https://www.omni-compass.com/) · [Cloud overview](https://omni-compass.com/domains/cloud)

| Use this description | Avoid this inference |
|---|---|
| Azure v26, 30 pairs **total**, +30.4% work per compute dollar with +24.7% compute spend. | 30 pairs per run, a 5.7% remainder, or a guaranteed invoice cut. |
| Software v26, +20.0% composite on GitHub machines. | A bare-metal gain derived by deducting a 10% cloud overhead; there is no such paired attribution. |
| Kubernetes v26, +22.2% index. | A measured 22.2% throughput gain for every workload. |
| [v27 alert minutes](source/results/OVERSIGHT.md) −23.1% and [estimated page count](source/results/OVERSIGHT_PAGES.md) −15.8%. | Pod scheduling, fewer paid employees, or direct saved payroll. |
| A10 v23, −1.3% physical energy per served request. | Energy saved by Azure v26 or a second improvement to add to cloud efficiency. |
| [Modelled coverage](source/results/realms_v5/) of 1,107 muscles and seven organisms. | 1,107 measured physical servers or simultaneous fleet performance. |

**Evidence key:** P means a physical meter; L means running software, including the authorization and pricing boundary of that run; S means a model. A browser replay is a reproduction of stored data, not a fresh measurement. A matching fingerprint establishes identity, not effectiveness. Mathematical arguments and [Python/C++ parity checks](source/results/SEAL.json) do not establish performance outside their assumptions or tested cases.

The numbers are company-produced. Independent reproduction and a paired, same-version customer deployment remain separate questions. A prospective test should predeclare useful work, capacity or total bill, response time, failures, scheduling delays and safety limits. Report concurrent losses rather than adding unrelated percentage gains.

[README](README.md) · [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
