> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# What the benchmarks establish

**Decision question:** how much useful work did the same workload deliver for each compute dollar, and what happened to service? Our strongest published Azure result is **+30.4% work per list-price compute dollar on v26**. It came with **more spending and more waiting for pods to start**. This is an efficiency result in the tested environment. It does not establish a smaller invoice, a universal improvement, or a combined v27 system result.

[Inspect the software](source/) · [Find results by version](versions/README.md) · [All Azure aggregates](evidence/azure/) · [Recheck the arithmetic](verify_archive.py) · [Raw archive](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691)

**Owner-controlled next evidence:** [technical evidence program](OWNER_EVIDENCE_PROGRAM.md) · [machine-readable readiness register](OWNER_EVIDENCE_PROGRAM.json). This planning register introduces no new measured results.

## 1. Azure AKS · v26 · live software

In East US, on Standard_D2s_v4 nodes, the workload stepped through 2, 4, 6, 8, 10, 12, 16 and 20 requests per second. Native used the existing Kubernetes and cloud controls. The other arm added Omni-Compass. A useful answer was a successful response within 500 ms. The cost denominator priced recorded machine time at list rates. It is not a customer's total cloud invoice.

**Thirty matched comparisons in total: 10 in A, 10 in B and 10 in C.** The estimates below are from the work-per-dollar row. The paired 95% intervals are for the change in the gauge's own units (useful answers per dollar), not percentages. Values displayed here are rounded; the linked JSON retains precision.

| Set · aggregate | Native | Omni on native | Raw change | Paired 95% difference |
|---|---:|---:|---:|---:|
| [A · 43005182097](evidence/azure/run-43005182097/live-reps-aks/LIVE_REPS.json) | 89779.48 | 115210.35 | +28.33% | +19647.23 to +31214.52 |
| [B · 43177138720](evidence/azure/run-43177138720/live-reps-aks/LIVE_REPS.json) | 90010.25 | 120819.61 | +34.23% | +21493.62 to +40125.11 |
| [C · 43364393684](evidence/azure/run-43364393684/live-reps-aks/LIVE_REPS.json) | 91835.25 | 118245.78 | +28.76% | +9809.42 to +43011.63 |

All three intervals exclude zero. The mean is descriptive; the individual intervals do not supply a pooled interval. [A/B/C table](source/results/live/V26_AKS_WORK_METER.md) · [Full precision](source/results/live/V26_AKS_WORK_METER.json) · [Scoring rule](source/tools/readings.py).

### Which repetitions counted?

Thirty pairs qualified out of 33 attempted repetitions. An unmatched arm is excluded, not scored as zero. All three aggregate jobs completed. Only B's parent workflow passed.

| Set | Matched IDs | What the archive shows |
|---|---|---|
| [A](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43005182097) | 3–12 | [Omni 1](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43005182097/job/130472484321) and [native 2](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43005182097/job/130472484246) were marked invalid. The parent failed. |
| [B](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43177138720) | 1–10 | Every repetition had both arms. |
| [C](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684) | 1, 3–11 | [Repetition 2](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684/job/131703832686) exited with code 1. Only native data were available. The parent failed; the [aggregate](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/43364393684/job/132301896104) succeeded. |

The estimates describe completed pairs. These records do not establish a common cause for the three exclusions or what the missing comparisons would have shown. [Full Azure register](source/results/live/AZURE_RECORD.md).

**What happened to the requests?** Both arms received 351,000. Native served 196,986 within 500 ms; Omni on native served 319,455. That is 122,469 additional responses within target. The meter also recorded 68,140 vs 31,545 late responses and 85,874 vs 0 failures. [Recount by set, source files and offline verification](evidence/azure/RECOUNT.md).

**Where the extra work came from.** Pooled over the 30 pairs, two factors multiply. Successful responses per billed machine-hour rose **6.22%** (265,126 in 22.842 machine-hours against 351,000 in 28.469: 11,607 against 12,329), and the share of successful responses inside 500 ms rose from **74.30% to 91.01%** (×1.2250). Together: 8,624 against 11,221 on-time responses per machine-hour, **+30.11%** (1.0622 × 1.2250 = 1.3011). The published +30.4% weighs A, B and C equally; the pooled figure weighs each machine-hour equally. A fixed hourly price cancels in either ratio. Each worker is a two-vCPU virtual machine: neither figure measures a physical processor. `python3 verify_archive.py` recomputes every number in this paragraph from the recount and the three signed aggregates.

The load generator counts every request it sends. A separate latency probe supplies the latency percentiles and sampled failure percentages below. The denominators differ. Logged windows lasted 1,202–1,244 seconds, so the change in total counts differs from the change in requests per second.

### What moved together

These are equal means of the three run-level relative changes. For each row the raw change is 100 × (Omni − native) / native. Where native is zero, use an absolute difference. The linked source gives each paired interval. Resource increases are costs or capacity supplied, not evidence that more work was delivered.

| Gauge | Raw change | Interpretation |
|---|---:|---|
| Useful responses per second | +64.1% | GAIN: more answers within the target |
| Compute spend and billed machine-hours | +24.7% each | Extra capacity purchased |
| Useful answers per compute dollar | +30.4% | GAIN after accounting for compute spend |
| Response time: mean / P95 / P99 | −26.0% / −27.0% / −60.6% | GAIN: P99 is the 99th percentile, not average completion time |
| Probe samples over target or failed | −41.9% | GAIN: smaller share of samples |
| Failed probe requests | −100% | No failed probes in the matched Omni arms |
| Alert minutes | −6.8% | GAIN by mean; 2 of 3 intervals exclude zero |
| Pods without a machine | +338.5% | LOSS: more pods could not immediately be scheduled |
| Pod-minutes without a machine | +351.3% | LOSS: more accumulated scheduling delay |
| Pending pod-minutes | +274.8% | More total time pending; reported without a score |
| Pods created / mean replicas | +245.0% / +67.9% | More instances requested and more replicas supplied |
| Total startup waiting | +323.3% | LOSS: more accumulated seconds waiting for instances to start |
| Mean scored wait per creation | +19.1% | Observed LOSS; all three intervals include zero |
| Workers in service / node-hours | +20.1% / +20.1% | More capacity in service |
| CPU including Omni / utilisation | −2.1% / −18.6% | Observations, not conversion to electricity |
| Modelled energy / alternative including parked workers | +17.7% / +45.0% | Two estimates, not additive and not physical meter readings |
| Modelled Wh per core-hour | +21.3% | Higher estimated energy intensity |

**What the clock counts.** The [startup audit](evidence/azure/STARTUP.md) separates creation from readiness. Among 835 Omni creations, 701 showed Ready before cutoff. The official score includes all 835. The [three original checkouts](VERSIONS_AND_PROOF.md#choose-the-record-for-the-question) retain their own settings and test harnesses.

**Why the bill is not deducted again.** In set A, 100 × (115,210.35 − 89,779.48) / 89,779.48 ≈ +28.33%. Both inputs already divide useful answers by cost. Averaging the three unrounded relative changes gives +30.4378%. Subtracting 24.7 points from that would count cost twice.

**Why another file reports +31.68%.** The [secondary calculation](source/docs/WORK_PER_BILL.md) divides each arm’s average response **rate** by its average window cost. Its units are (requests/second) per window dollar. The primary calculation averages each repetition’s **count** within target divided by its own cost. The operations and units differ. Neither measures a customer bill at equal work.

### Other Azure evidence stays separate

- [v27 tuning pair](source/results/live/AZURE_RECORD.md#run-45500458659) ([ten-second override and deletion records](evidence/azure/STARTUP.md)): work per dollar +46.1%, bill +6.3%; unschedulable pods +433.3%, unscheduled pod-minutes +1,151.6%, total startup wait +888.2%, mean startup wait +147.0%. One pair, no interval, excluded. [Raw aggregate](evidence/azure/run-45500458659/live-reps-aks/LIVE_REPS.json).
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

The **+22.2%** Kubernetes value is a nine-test subindex. The [fairness test](source/results/live/V26_FAIRNESS.md) contributes a negative score (−2.6%). The older v21 Kubernetes reading was +28.0%. The [current v27 register](source/results/THE_BENCHMARK.md) distinguishes 0 scenarios measured on the standing engine, 18 carried under the project's rules and 100 requiring a rerun. That is not 118 new v27 measurements.

### KEDA head-to-head · v27 · live software on GitHub's machines

[CPU target and requests in flight](source/results/live/V27_KEDA_CPU_REQUESTS.md) · [HTTP add-on, requests in flight](source/results/live/V27_KEDA_REQUESTS.md) · [Signed receipts](evidence/keda/)

KEDA owns the autoscaler in both arms; the other arm adds Omni-Compass on top. Three separate runs (A, B, C) on 20 December 2026, ten paired repetitions each, on one commit carrying omni-v27 (digest 34548e45437a05bd). Class L: real Kubernetes (kind) on GitHub's virtual machines, no bill read. Each run's tables and raw files are signed with Sigstore by this repository's workflow; `python3 source/tools/verify_receipt.py evidence/keda/addons-run-<id>` checks them.

| Gauge | CPU and requests (A · B · C) | HTTP add-on (A · B · C) |
|---|---|---|
| 95th-percentile response time | −35.9% · −42.2% · −43.6%, GAIN | −71.0% · −69.0% · −69.4%, GAIN |
| Mean response time | −24.5% · −27.6% · −29.7%, GAIN | −55.9% · −55.8% · −55.9%, GAIN |
| Worker machines | the same in all three runs, STEADY | the same in all three runs, STEADY |
| Energy (a declared model, not a meter) | +1.6% · +1.7% · +1.7%, power given | +1.9% · +2.4% · +1.8%, power given |
| CPU used, Omni-Compass's own included | +54.4% · +54.2% · +51.1%, power given (0.85 → 1.29 to 1.32 cores; Omni-Compass's own 0.18 to 0.21) | +57.5% · +60.5% · +61.8%, power given (0.71 to 0.72 → 1.11 to 1.17 cores; Omni-Compass's own 0.07) |
| Copies of the service (HPA replicas) | +16.3% · +14.9% · +10.5%, power given | −16.7% · −18.7% · −19.6%, GAIN |
| Pod start wait, total | +56.6% · +67.1% · +55.7%, **LOSS** | −10.0% · −14.6% · −28.9%, GAIN by the mean |
| Failed requests | none in any arm, STEADY | 0 · 0 · 0.012 points (run C), **LOSS** by the mean, inside the noise |

The CPU row is the price of the speed, set beside it: the service used more processor, and Omni-Compass's own process is counted in it. The load generator is closed-loop (each client sends its next request when the last one returns), so faster answers bring more requests and more processor with them; this test did not count the requests served, so the extra CPU is not split here between more work and overhead. The machines in service stayed the same.

Every judged row, the losses included, is in each table. These are company-produced results on rented virtual machines, not an outside review.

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

**Read for the same work (post hoc, exploratory).** For the same first 2,000 requests the card used less energy with Omni-Compass in control in **15 of 15 pairs** (−1.61%, −1.40%, −0.74%; mean −1.25%), and took less time in 10 of 15 (run C took longer in all five). An outside reading proposed this after the table was written; it is a lead for a preregistered run, not a result of its own. A second implementation of the v23 clock rule, in C, agrees with all 2,433 decisions the governor logged. [The matched work and the replay](source/results/gpu/a10-v23-replay/MATCHED_WORK.md) · [Intake of the outside reading](source/docs/audits/OUTSIDE_AUDIT_2026-12-20_V27_CHIP_INTAKE.md)

## 4. Public wording and evidence boundaries

[Published data contract](source/results/WEBSITE_SURFACE_CONTRACT.json) · [Source numbers](source/results/SITE_NUMBERS.json) · [Website](https://www.omni-compass.com/) · [Cloud overview](https://omni-compass.com/domains/cloud)

| Use this description | Avoid this inference |
|---|---|
| Azure v26, 30 pairs **total**, +30.4% work per compute dollar with +24.7% compute spend. | 30 pairs per run, a 5.7% remainder, or a guaranteed invoice cut. |
| Software v26, +20.0% composite on GitHub machines. | A bare-metal gain derived by deducting a 10% cloud overhead; there is no such paired attribution. |
| Kubernetes v26, +22.2% index. | A measured 22.2% throughput gain for every workload. |
| [v27 alert minutes](source/results/OVERSIGHT.md) −25.3% and [estimated page count](source/results/OVERSIGHT_PAGES.md) −21.3% (eleven tests, KEDA included). | Pod scheduling, fewer paid employees, or direct saved payroll. |
| A10 v23, −1.3% physical energy per served request. | Energy saved by Azure v26 or a second improvement to add to cloud efficiency. |
| [Modelled coverage](source/results/realms_v5/) of 1,107 muscles and seven organisms. | 1,107 measured physical servers or simultaneous fleet performance. |

**Evidence key:** P means a physical meter; L means running software, including the authorization and pricing boundary of that run; S means a model. A browser replay is a reproduction of stored data, not a fresh measurement. A matching fingerprint establishes identity, not effectiveness. Mathematical arguments and [Python/C++ parity checks](source/results/SEAL.json) do not establish performance outside their assumptions or tested cases.

The numbers are company-produced. Independent reproduction and a paired, same-version customer deployment remain separate questions. A prospective test should predeclare useful work, capacity or total bill, response time, failures, scheduling delays and safety limits. Report concurrent losses rather than adding unrelated percentage gains.

[README](README.md) · [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
