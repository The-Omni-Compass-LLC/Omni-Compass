# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.46 | 11.38 |
| node-hours | 5.021 | 5.03 | 4.39 | 4.767 |
| energy, parked workers still on at idle power (Wh, declared model) | 525.6 | 528.1 | 528.3 | 529.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.6 | 528.1 | 480 | 510.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 569.1 | 844.5 | 712.8 | 1124 |
| response time (ms), 95th percentile | 2077 | 2730 | 2589 | 3747 |
| response time (ms), 99th percentile | 2673 | 3489 | 3292 | 4871 |
| time over the response line (% of samples) | 23.85 | 35.09 | 29.97 | 43.1 |
| failed requests (%) | 0 | 0 | 0 | 0.009615 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 15.7 | 14.6 | 18.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 104.2 | 67.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 26.67 | 23.33 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.02 | 21.13 | 14.38 | 21.83 |
| utilisation (used / allocatable) | 0.03542 | 0.0378 | 0.04248 | 0.04312 |
| CPU used (cores), mean | 1.7 | 1.814 | 1.772 | 1.965 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05496 | 0.05623 |
| CPU used with Omni's own (cores), mean | 1.7 | 1.814 | 1.827 | 2.022 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 756.3 | 715.2 | 654.8 | 626.8 |
| HPA replicas, mean | 3.989 | 4.042 | 4.637 | 4.554 |
| pods started | 0.1 | 0.2 | 2.2 | 2.2 |
| pod start wait, total (s) | 0.2 | 0.7 | 7 | 6.9 |
| pod start wait, mean (s) | 0.2 | 0.7 | 2.065 | 2.423 |
| host CPU busy, the real machine under kind (%) | 52.15 | 59.43 | 58.88 | 67.82 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 877.4 | 1002 | 939.9 | 1142 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 9.091 | 10.22 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1542 | 7.004 | 0.1917 | 21.86 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 54.8 | 0.9 | 163.7 |
| queue: job turnaround, submitted to done, mean (s) | 188.3 | 276.5 | 243.7 | 388.7 |
| queue: jobs unfinished at the window's end | 0 | 0 | 0 | 0.1 |
| work inside the response line (requests a second; the capacity test's own gauge) | nan | nan | nan | nan |
| work per dollar of the bill (answers inside the line for each $; the cloud's judged number) | nan | nan | nan | nan |

**Energy on kind is a declared model, not a meter.** Every worker stays powered and Ready in every arm; the first
energy row counts a parked worker at its full idle power, which is what kind does. The second counts it at the
declared standby power, which needs a node autoscaler that really removes the machine; this run has none.

**The babysitting tax.** Omni-Compass runs on autopilot: no person touched a setting in either arm. An alert
minute is a whole minute whose 95th percentile, failed requests counted over, was over the line: a minute an
on-call page would be open. The commands are the settings the governor wrote on its own, each in its audit with
its reason; the share decided inside the line counts its additions (a machine more, or a lower HPA target) made
before the line was crossed. The alert minutes are judged; the commands and the share are shown, not judged.

## omni (compass law): Omni-Compass on top of native, push and pull on the HPA target and the node pool vs native, 10 paired repetitions

| Gauge | native | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 11.38 | −5.1% | −1.3315 to +0.0977 | no |
| node-hours | 5.03 | 4.767 | −5.2% | −0.5714 to +0.0453 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 528.1 | 529.9 | +0.3% | +0.1872 to +3.4363 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 528.1 | 510.6 | −3.3% | −40.2420 to +5.2072 | no |
| response time (ms), mean | 844.5 | 1124 | +33.1% | +88.3285 to +470.1217 | yes: LOSS |
| response time (ms), 95th percentile | 2730 | 3747 | +37.2% | +628.6857 to +1404.8743 | yes: LOSS |
| response time (ms), 99th percentile | 3489 | 4871 | +39.6% | +963.8103 to +1800.7237 | yes: LOSS |
| time over the response line (% of samples) | 35.09 | 43.1 | +22.9% | +2.1309 to +13.9034 | yes: LOSS |
| failed requests (%) | 0 | 0.009615 | +0.010 (native is 0) | −0.0121 to +0.0314 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 15.7 | 18.5 | +17.8% | +0.6199 to +4.9801 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 67.9 | +67.900 (native is 0) | +38.7748 to +97.0252 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 21.13 | 21.83 | +3.3% | −7.8472 to +9.2439 | no |
| utilisation (used / allocatable) | 0.0378 | 0.04312 | +14.1% | +0.0018 to +0.0088 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.814 | 1.965 | +8.3% | +0.0898 to +0.2125 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05623 | +0.056 (native is 0) | +0.0496 to +0.0628 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.814 | 2.022 | +11.4% | +0.1501 to +0.2646 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.2 | 626.8 | −12.4% | −151.4462 to −25.4712 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.042 | 4.554 | +12.7% | +0.1401 to +0.8829 | yes: power given |
| pods started | 0.2 | 2.2 | +1000.0% | +0.7842 to +3.2158 | yes: power given |
| pod start wait, total (s) | 0.7 | 6.9 | +885.7% | +1.7802 to +10.6198 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 2.423 | +246.2% | +0.6413 to +2.8054 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 59.43 | 67.82 | +14.1% | +6.5207 to +10.2504 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1002 | 1142 | +13.9% | +103.1261 to +176.4739 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 10.22 | −14.9% | −3.6757 to +0.1090 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 7.004 | 21.86 | +212.1% | −0.6567 to +30.3650 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 54.8 | 163.7 | +198.7% | −2.9263 to +220.7263 | no |
| queue: job turnaround, submitted to done, mean (s) | 276.5 | 388.7 | +40.6% | +72.8753 to +151.4163 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.021 | 5.03 | +0.2% | −0.0036 to +0.0203 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 525.6 | 528.1 | +0.5% | +1.1362 to +3.9199 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.6 | 528.1 | +0.5% | +1.1362 to +3.9199 | yes: power given |
| response time (ms), mean | 569.1 | 844.5 | +48.4% | +108.5240 to +442.2507 | yes: LOSS |
| response time (ms), 95th percentile | 2077 | 2730 | +31.5% | +411.1882 to +895.4828 | yes: LOSS |
| response time (ms), 99th percentile | 2673 | 3489 | +30.5% | +561.3159 to +1070.0245 | yes: LOSS |
| time over the response line (% of samples) | 23.85 | 35.09 | +47.1% | +7.9026 to +14.5672 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 15.7 | +17.2% | +1.4706 to +3.1294 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.02 | 21.13 | +50.7% | −3.4063 to +17.6330 | no |
| utilisation (used / allocatable) | 0.03542 | 0.0378 | +6.7% | +0.0015 to +0.0033 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.7 | 1.814 | +6.7% | +0.0720 to +0.1563 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.7 | 1.814 | +6.7% | +0.0720 to +0.1563 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 756.3 | 715.2 | −5.4% | −49.6293 to −32.4511 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.989 | 4.042 | +1.3% | −0.2046 to +0.3108 | no |
| pods started | 0.1 | 0.2 | +100.0% | −0.3060 to +0.5060 | no |
| pod start wait, total (s) | 0.2 | 0.7 | +250.0% | −0.7274 to +1.7274 | no |
| pod start wait, mean (s) | 0.2 | 0.7 | +250.0% | −0.7274 to +1.7274 | no |
| host CPU busy, the real machine under kind (%) | 52.15 | 59.43 | +14.0% | +5.3030 to +9.2534 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 877.4 | 1002 | +14.2% | +68.7348 to +180.8652 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1542 | 7.004 | +4443.2% | −3.0610 to +16.7610 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 54.8 | +6750.0% | −27.1340 to +135.1340 | no |
| queue: job turnaround, submitted to done, mean (s) | 188.3 | 276.5 | +46.8% | +46.1512 to +130.2405 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.46 | −12.8% | −2.8229 to −0.2505 | yes: GAIN |
| node-hours | 5.021 | 4.39 | −12.6% | −1.1774 to −0.0843 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.6 | 528.3 | +0.5% | +0.6291 to +4.9013 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.6 | 480 | −8.7% | −87.3950 to −3.7537 | yes: GAIN |
| response time (ms), mean | 569.1 | 712.8 | +25.2% | +12.9198 to +274.3703 | yes: LOSS |
| response time (ms), 95th percentile | 2077 | 2589 | +24.7% | +137.7363 to +887.5517 | yes: LOSS |
| response time (ms), 99th percentile | 2673 | 3292 | +23.2% | +186.2487 to +1051.5763 | yes: LOSS |
| time over the response line (% of samples) | 23.85 | 29.97 | +25.6% | +3.5421 to +8.6900 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 14.6 | +9.0% | +0.3879 to +2.0121 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 104.2 | +104.200 (native is 0) | +34.9905 to +173.4095 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.02 | 14.38 | +2.6% | −2.3052 to +3.0219 | no |
| utilisation (used / allocatable) | 0.03542 | 0.04248 | +19.9% | +0.0025 to +0.0116 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.7 | 1.772 | +4.2% | +0.0099 to +0.1336 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05496 | +0.055 (native is 0) | +0.0493 to +0.0606 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.7 | 1.827 | +7.5% | +0.0597 to +0.1938 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 756.3 | 654.8 | −13.4% | −163.8839 to −39.0402 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.989 | 4.637 | +16.3% | +0.2518 to +1.0447 | yes: power given |
| pods started | 0.1 | 2.2 | +2100.0% | +0.5383 to +3.6617 | yes: power given |
| pod start wait, total (s) | 0.2 | 7 | +3400.0% | +1.0104 to +12.5896 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.065 | +932.5% | +0.7831 to +2.9469 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 52.15 | 58.88 | +12.9% | +4.7144 to +8.7516 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 877.4 | 939.9 | +7.1% | +21.4250 to +103.5750 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.091 | −24.2% | −4.8625 to −0.9563 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1542 | 0.1917 | +24.3% | +0.0047 to +0.0703 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.9 | +12.5% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 188.3 | 243.7 | +29.4% | +21.9080 to +88.8253 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.46 | −12.8% | −2.8229 to −0.2505 | yes: GAIN |
| node-hours | 5.03 | 4.39 | −12.7% | −1.1861 to −0.0923 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 528.1 | 528.3 | +0.0% | −1.7047 to +2.1790 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 528.1 | 480 | −9.1% | −89.2418 to −6.9630 | yes: GAIN |
| response time (ms), mean | 844.5 | 712.8 | −15.6% | −266.3448 to +2.8602 | no |
| response time (ms), 95th percentile | 2730 | 2589 | −5.2% | −520.3112 to +238.9282 | no |
| response time (ms), 99th percentile | 3489 | 3292 | −5.6% | −666.4600 to +272.9446 | no |
| time over the response line (% of samples) | 35.09 | 29.97 | −14.6% | −7.5659 to −2.6718 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 15.7 | 14.6 | −7.0% | −1.7263 to −0.4737 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 104.2 | +104.200 (native is 0) | +34.9905 to +173.4095 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 21.13 | 14.38 | −32.0% | −16.7859 to +3.2759 | no |
| utilisation (used / allocatable) | 0.0378 | 0.04248 | +12.4% | −0.0004 to +0.0098 | no |
| CPU used (cores), mean | 1.814 | 1.772 | −2.3% | −0.0730 to −0.0117 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05496 | +0.055 (native is 0) | +0.0493 to +0.0606 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.814 | 1.827 | +0.7% | −0.0214 to +0.0465 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.2 | 654.8 | −8.4% | −127.0829 to +6.2392 | no |
| HPA replicas, mean | 4.042 | 4.637 | +14.7% | +0.2217 to +0.9685 | yes: power given |
| pods started | 0.2 | 2.2 | +1000.0% | +0.5694 to +3.4306 | yes: power given |
| pod start wait, total (s) | 0.7 | 7 | +900.0% | +1.0865 to +11.5135 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 2.065 | +195.0% | +0.2280 to +2.5020 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 59.43 | 58.88 | −0.9% | −1.9588 to +0.8685 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1002 | 939.9 | −6.2% | −99.3690 to −25.2310 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 9.091 | −24.2% | −4.8625 to −0.9563 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 7.004 | 0.1917 | −97.3% | −16.7115 to +3.0865 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 54.8 | 0.9 | −98.4% | −135.0715 to +27.2715 | no |
| queue: job turnaround, submitted to done, mean (s) | 276.5 | 243.7 | −11.9% | −65.2031 to −0.4552 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 11.38 | −5.1% | −1.3315 to +0.0977 | no |
| node-hours | 5.021 | 4.767 | −5.1% | −0.5609 to +0.0514 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 525.6 | 529.9 | +0.8% | +2.6352 to +6.0444 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.6 | 510.6 | −2.9% | −38.1766 to +8.1978 | no |
| response time (ms), mean | 569.1 | 1124 | +97.5% | +295.5145 to +813.7105 | yes: LOSS |
| response time (ms), 95th percentile | 2077 | 3747 | +80.4% | +1244.5442 to +2095.6868 | yes: LOSS |
| response time (ms), 99th percentile | 2673 | 4871 | +82.2% | +1746.8571 to +2649.0173 | yes: LOSS |
| time over the response line (% of samples) | 23.85 | 43.1 | +80.7% | +13.8188 to +24.6853 | yes: LOSS |
| failed requests (%) | 0 | 0.009615 | +0.010 (native is 0) | −0.0121 to +0.0314 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 18.5 | +38.1% | +3.0365 to +7.1635 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 67.9 | +67.900 (native is 0) | +38.7748 to +97.0252 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.02 | 21.83 | +55.7% | +4.1272 to +11.4962 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03542 | 0.04312 | +21.8% | +0.0049 to +0.0106 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.7 | 1.965 | +15.6% | +0.2239 to +0.3067 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05623 | +0.056 (native is 0) | +0.0496 to +0.0628 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.7 | 2.022 | +18.9% | +0.2798 to +0.3632 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 756.3 | 626.8 | −17.1% | −187.4152 to −71.5827 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.989 | 4.554 | +14.2% | +0.3271 to +0.8021 | yes: power given |
| pods started | 0.1 | 2.2 | +2100.0% | +0.7324 to +3.4676 | yes: power given |
| pod start wait, total (s) | 0.2 | 6.9 | +3350.0% | +1.8363 to +11.5637 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.423 | +1111.7% | +1.1933 to +3.2534 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 52.15 | 67.82 | +30.0% | +14.0069 to +17.3205 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 877.4 | 1142 | +30.2% | +191.6073 to +337.5927 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 10.22 | −14.9% | −3.6757 to +0.1090 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1542 | 21.86 | +14078.4% | +0.8672 to +42.5412 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 163.7 | +20362.5% | −0.3230 to +326.1230 | no |
| queue: job turnaround, submitted to done, mean (s) | 188.3 | 388.7 | +106.4% | +160.9888 to +239.6946 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*