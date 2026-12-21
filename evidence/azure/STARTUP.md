> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Azure startup time: what the clock counted

**Pod startup time and customer response time use different clocks.** In this benchmark a pod is one application instance. The published “pods started” count includes creations that never reached Ready in the observation window. The startup score counts time from creation until first readiness or window end, even after a pod disappears. Concurrent waits add together. They are neither elapsed test duration nor time added to a customer's request.

[Counted v26 requests](RECOUNT.md) · [Official v26 results](../../source/results/live/V26_AKS_WORK_METER.md) · [v27 tuning pair](../../source/results/live/AZURE_RECORD.md#run-45500458659) · [Calculation at the trial commit](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/blob/c2a47aae19fd327a31253c08f040403146b8323c/pilot/bench_report.py#L68-L115)

## Counted Azure comparison: v26, 30 pairs

| Arm | Created | Observed ready | No Ready by cutoff | Seconds to Ready, ready subset | Seconds assigned to others | Published clock, seconds summed |
|---|---:|---:|---:|---:|---:|---:|
| Native | 242 | 242 | 0 | 7,396 | 0 | 7,396 |
| Omni on native | 835 | 701 | 134 | 22,540 | 8,768 | 31,308 |

These are pooled counts. **The official changes use equal weights for A, B and C**, not a ratio of these totals. Pod creations rose 245.0%, total startup wait rose 323.3% (LOSS) and mean wait per creation rose 19.1% (observed LOSS; the three paired intervals for mean wait each include zero). Among pods actually observed ready, pooled startup time averaged 30.56 seconds for native and 32.15 seconds with Omni. That subset omits 134 Omni creations and is not the primary comparison.

The [request recount](RECOUNT.md) answers a different question: at the same 351,000 requests sent per arm, 196,986 native and 319,455 Omni requests succeeded within 500 ms. Work per list-price compute dollar rose 30.4%; estimated compute spending rose 24.7%. Neither conclusion cancels the startup costs. [Scheduling, latency and uncertainty](../../EVIDENCE.md#what-moved-together).

## The clock fixed on 21 December 2026

The diagnostic below found the fault: the scoring rule counted a pod deleted before readiness as waiting to the end of the window. The rule now ends that pod's wait at its deletion stamp (`source/pilot/bench_report.py`, `pod_starts`; tested in `source/tests/test_pod_starts.py`). [Every kept run read both ways](../../source/results/live/POD_START_RESCORE.md), from the same signed raw files: the v26 sets A, B and C move by −1.7%, 0 and 0 of Omni's mean wait, because their pods without readiness were still waiting at the cutoff, not deleted; the v27 tuning case reads 518 seconds (327 for the ready pods and 191 to the thirteen deletion stamps) where it read 2,085, against native's 211; the KEDA runs do not move. The counted v26 changes above stand as published. The v27 reruns are scored by the rule now.

## Separate diagnostic: v27, one excluded pair

[Run 45500458659](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/45500458659) used an [explicit interval override](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/commit/c2a47aae19fd327a31253c08f040403146b8323c). The [interval file](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/blob/31cd48b2a2f29367781c9819fcc4307879abb691/run-45500458659/aks-1/bench-compass10-1/omni_interval.txt) reads 10 seconds. The [controller log](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/blob/31cd48b2a2f29367781c9819fcc4307879abb691/run-45500458659/aks-1/bench-compass10-1/audit.jsonl) contains 120 decisions spaced 9.999 seconds apart on average. That is the Omni decision interval, not a measurement of Azure’s own clock. The 30 counted v26 pairs used a 60-second Omni interval.

| Gauge | [Native](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-45500458659/aks-1/bench-native-1) | [Omni on native](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-45500458659/aks-1/bench-compass10-1) |
|---|---:|---:|
| Pods created | 8 | 32 |
| Ready by cutoff | 8 | 19 |
| Deleted without recorded readiness | 0 | 13 |
| Score for ready pods | 211 s | 327 s |
| Score for the other creations | 0 s | 1,758 s |
| All creations, scored total | 211 s | 2,085 s |
| All creations, scored mean | 26.375 s | 65.15625 s |
| Time to readiness among ready pods only | 26.375 s | 17.21 s |
| Successful requests within 500 ms | 6,490 | 10,074 |
| Late / failed requests | 2,112 / 3,098 | 1,626 / 0 |

**Why 2,085 seconds?** The 19 ready pods contributed 327 seconds. Thirteen more never showed Ready. Their recorded deletion timestamps were 14–15 seconds after creation, totaling 191 seconds to those timestamps. The [original rule](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/blob/c2a47aae19fd327a31253c08f040403146b8323c/pilot/bench_report.py#L108-L115) charged those 13 through window end, totaling 1,758 seconds. The difference, 1,567 seconds, is the part of the score after the deletion timestamps. Those timestamps do not measure physical resource release. The published total remains 327 + 1,758 = **2,085 seconds**.

This is a **post hoc diagnostic**. The faster ready-only mean excludes unsuccessful starts. Neither that subset nor the accounting difference shows that a new tune resolved the scheduling problem. The published total and mean are LOSS (+888.2% and +147.0%). Unschedulable pods rose from 3 to 16 and unscheduled pod-minutes rose 1,151.6%. Compute spending rose 6.3%, useful responses per dollar rose 46.1% and probe P99 fell 46.4%. One pair, no paired interval. Neither engine changes nor timing changes were isolated. No comparison at five seconds is established here.

The metered workflow completed. The separate [verification workflow](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/runs/45498484120) on that branch failed, including the changed launch script's release-manifest check, page and glossary checks. This is not a release qualification. The run was already classified as tuning and is not included in v26’s estimate.

## Reproduce the accounting offline

From the repository root, run `python3 evidence/azure/startup.py /path/to/archive` with the four [archived run folders](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691) for [A](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43005182097), [B](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43177138720), [C](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43364393684) and [the v27 tuning pair](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-45500458659). The [reader](startup.py) checks input hashes, counts distinct pod IDs created within the measured window and checks the three published gauges against the matched arms. A death or deletion without Ready is not a successful start. The class L evidence is company-produced live software. This recount does not rerun the workload.

[README](../../README.md) · [LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [DISCLOSURES.md](../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
