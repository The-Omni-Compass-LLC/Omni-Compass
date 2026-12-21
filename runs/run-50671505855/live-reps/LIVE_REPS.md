# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.27 | 4.321 |
| node-hours | 2.51 | 2.512 | 1.789 | 1.813 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 271 | 270.5 | 271 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 271 | 216.2 | 218.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 199 | 189.5 | 205.2 | 219.6 |
| response time (ms), 95th percentile | 586.6 | 590.7 | 612.9 | 723.2 |
| response time (ms), 99th percentile | 770.7 | 812.3 | 833 | 967.4 |
| time over the response line (% of samples) | 4.535 | 4.199 | 5.171 | 5.996 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 2.9 | 3.8 | 3.4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 17.7 | 17.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 73.61 | 92.86 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.805 | 8.698 | 8.213 | 10.79 |
| utilisation (used / allocatable) | 0.05699 | 0.05775 | 0.0792 | 0.07641 |
| CPU used (cores), mean | 1.368 | 1.386 | 1.317 | 1.321 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05926 | 0.06378 |
| CPU used with Omni's own (cores), mean | 1.368 | 1.386 | 1.377 | 1.384 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.3 | 471.6 | 392.3 | 397.8 |
| HPA replicas, mean | 1.934 | 1.937 | 2.238 | 2.035 |
| pods started | 0 | 0 | 1.1 | 0.4 |
| pod start wait, total (s) | 0 | 0 | 2.1 | 0.8 |
| pod start wait, mean (s) | 0 | 0 | 0.825 | 0.4 |
| host CPU busy, the real machine under kind (%) | 39.55 | 40.51 | 41.94 | 43.26 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 750.1 | 753.9 | 754.4 | 764.6 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.2 | 2.887 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1208 | 0.15 | 0.0625 | 0.2083 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.7 | 0.4 | 0.9 |
| queue: job turnaround, submitted to done, mean (s) | 53.33 | 59.38 | 55.41 | 69.83 |
| queue: jobs unfinished at the window's end | 0 | 0 | 0 | 0 |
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
| worker nodes in service, mean | 6 | 4.321 | −28.0% | −2.1297 to −1.2284 | yes: GAIN |
| node-hours | 2.512 | 1.813 | −27.9% | −0.8925 to −0.5071 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271 | 271 | +0.0% | −0.9527 to +1.0463 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271 | 218.2 | −19.5% | −67.7022 to −37.8250 | yes: GAIN |
| response time (ms), mean | 189.5 | 219.6 | +15.9% | −9.6935 to +69.9797 | no |
| response time (ms), 95th percentile | 590.7 | 723.2 | +22.4% | −76.2454 to +341.3404 | no |
| response time (ms), 99th percentile | 812.3 | 967.4 | +19.1% | −96.9186 to +407.0902 | no |
| time over the response line (% of samples) | 4.199 | 5.996 | +42.8% | −1.4373 to +5.0325 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.9 | 3.4 | +17.2% | −0.6802 to +1.6802 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 17.3 | +17.300 (native is 0) | +12.4013 to +22.1987 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.698 | 10.79 | +24.0% | −1.0430 to +5.2196 | no |
| utilisation (used / allocatable) | 0.05775 | 0.07641 | +32.3% | +0.0135 to +0.0239 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.386 | 1.321 | −4.7% | −0.1221 to −0.0087 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06378 | +0.064 (native is 0) | +0.0584 to +0.0692 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.386 | 1.384 | −0.1% | −0.0582 to +0.0550 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 471.6 | 397.8 | −15.7% | −93.2454 to −54.4879 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.937 | 2.035 | +5.1% | −0.0684 to +0.2647 | no |
| pods started | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| pod start wait, total (s) | 0 | 0.8 | +0.800 (native is 0) | −0.4064 to +2.0064 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| host CPU busy, the real machine under kind (%) | 40.51 | 43.26 | +6.8% | +1.9761 to +3.5318 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 753.9 | 764.6 | +1.4% | −5.8504 to +27.2504 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.887 | −51.9% | −3.8789 to −2.3466 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.15 | 0.2083 | +38.9% | −0.0189 to +0.1355 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 0.9 | +28.6% | −0.2524 to +0.6524 | no |
| queue: job turnaround, submitted to done, mean (s) | 59.38 | 69.83 | +17.6% | −8.2728 to +29.1811 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.51 | 2.512 | +0.1% | −0.0077 to +0.0120 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 271 | +0.2% | −0.6405 to +1.5582 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 271 | +0.2% | −0.6405 to +1.5582 | no |
| response time (ms), mean | 199 | 189.5 | −4.8% | −30.4091 to +11.3984 | no |
| response time (ms), 95th percentile | 586.6 | 590.7 | +0.7% | −58.6976 to +66.9406 | no |
| response time (ms), 99th percentile | 770.7 | 812.3 | +5.4% | −98.7497 to +182.0275 | no |
| time over the response line (% of samples) | 4.535 | 4.199 | −7.4% | −2.2309 to +1.5593 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 2.9 | −19.4% | −2.6963 to +1.2963 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.805 | 8.698 | −1.2% | −2.2629 to +2.0495 | no |
| utilisation (used / allocatable) | 0.05699 | 0.05775 | +1.3% | −0.0006 to +0.0021 | no |
| CPU used (cores), mean | 1.368 | 1.386 | +1.3% | −0.0146 to +0.0510 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.368 | 1.386 | +1.3% | −0.0146 to +0.0510 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.3 | 471.6 | −1.2% | −15.3982 to +4.1132 | no |
| HPA replicas, mean | 1.934 | 1.937 | +0.1% | −0.1100 to +0.1148 | no |
| pods started | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, total (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, mean (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| host CPU busy, the real machine under kind (%) | 39.55 | 40.51 | +2.4% | +0.2870 to +1.6178 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 750.1 | 753.9 | +0.5% | −5.0434 to +12.6434 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1208 | 0.15 | +24.1% | −0.1092 to +0.1676 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.7 | −12.5% | −1.4254 to +1.2254 | no |
| queue: job turnaround, submitted to done, mean (s) | 53.33 | 59.38 | +11.3% | −4.2157 to +16.3074 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.27 | −28.8% | −2.4614 to −0.9982 | yes: GAIN |
| node-hours | 2.51 | 1.789 | −28.7% | −1.0290 to −0.4136 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.5 | +0.0% | −0.7346 to +0.7414 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 216.2 | −20.1% | −77.6665 to −30.8975 | yes: GAIN |
| response time (ms), mean | 199 | 205.2 | +3.1% | −7.1364 to +19.5696 | no |
| response time (ms), 95th percentile | 586.6 | 612.9 | +4.5% | −32.4908 to +85.1098 | no |
| response time (ms), 99th percentile | 770.7 | 833 | +8.1% | −46.5639 to +171.3365 | no |
| time over the response line (% of samples) | 4.535 | 5.171 | +14.0% | −0.8620 to +2.1341 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 3.8 | +5.6% | −1.3744 to +1.7744 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 17.7 | +17.700 (native is 0) | +13.8251 to +21.5749 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.805 | 8.213 | −6.7% | −1.8319 to +0.6486 | no |
| utilisation (used / allocatable) | 0.05699 | 0.0792 | +39.0% | +0.0119 to +0.0325 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.368 | 1.317 | −3.7% | −0.0931 to −0.0076 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05926 | +0.059 (native is 0) | +0.0523 to +0.0663 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.368 | 1.377 | +0.7% | −0.0386 to +0.0564 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.3 | 392.3 | −17.8% | −120.1694 to −49.7275 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.934 | 2.238 | +15.7% | +0.0407 to +0.5661 | yes: power given |
| pods started | 0 | 1.1 | +1.100 (native is 0) | +0.0634 to +2.1366 | yes: power given |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.1733 to +4.3733 | no |
| pod start wait, mean (s) | 0 | 0.825 | +0.825 (native is 0) | +0.1399 to +1.5101 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.55 | 41.94 | +6.0% | +1.6791 to +3.1009 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 750.1 | 754.4 | +0.6% | −6.9042 to +15.5042 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.2 | −46.7% | −3.8822 to −1.7176 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1208 | 0.0625 | −48.3% | −0.2294 to +0.1127 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.4 | −50.0% | −1.6707 to +0.8707 | no |
| queue: job turnaround, submitted to done, mean (s) | 53.33 | 55.41 | +3.9% | −1.8668 to +6.0251 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.27 | −28.8% | −2.4614 to −0.9982 | yes: GAIN |
| node-hours | 2.512 | 1.789 | −28.8% | −1.0323 to −0.4146 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271 | 270.5 | −0.2% | −1.4724 to +0.5616 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271 | 216.2 | −20.2% | −78.3288 to −31.1529 | yes: GAIN |
| response time (ms), mean | 189.5 | 205.2 | +8.3% | +2.8238 to +28.6201 | yes: LOSS |
| response time (ms), 95th percentile | 590.7 | 612.9 | +3.8% | −23.2930 to +67.6690 | no |
| response time (ms), 99th percentile | 812.3 | 833 | +2.6% | −25.0753 to +66.5701 | no |
| time over the response line (% of samples) | 4.199 | 5.171 | +23.1% | −0.1733 to +2.1171 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.9 | 3.8 | +31.0% | −0.1366 to +1.9366 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 17.7 | +17.700 (native is 0) | +13.8251 to +21.5749 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.698 | 8.213 | −5.6% | −2.0535 to +1.0835 | no |
| utilisation (used / allocatable) | 0.05775 | 0.0792 | +37.2% | +0.0114 to +0.0315 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.386 | 1.317 | −4.9% | −0.1169 to −0.0203 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05926 | +0.059 (native is 0) | +0.0523 to +0.0663 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.386 | 1.377 | −0.7% | −0.0621 to +0.0435 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 471.6 | 392.3 | −16.8% | −113.7528 to −44.8590 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.937 | 2.238 | +15.5% | +0.0450 to +0.5570 | yes: power given |
| pods started | 0 | 1.1 | +1.100 (native is 0) | +0.0634 to +2.1366 | yes: power given |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.1733 to +4.3733 | no |
| pod start wait, mean (s) | 0 | 0.825 | +0.825 (native is 0) | +0.1399 to +1.5101 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 40.51 | 41.94 | +3.5% | +1.1227 to +1.7525 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 753.9 | 754.4 | +0.1% | −3.1513 to +4.1513 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.2 | −46.7% | −3.8822 to −1.7176 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.15 | 0.0625 | −58.3% | −0.1570 to −0.0180 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 0.4 | −42.9% | −0.6455 to +0.0455 | no |
| queue: job turnaround, submitted to done, mean (s) | 59.38 | 55.41 | −6.7% | −10.5275 to +2.5941 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.321 | −28.0% | −2.1297 to −1.2284 | yes: GAIN |
| node-hours | 2.51 | 1.813 | −27.8% | −0.8862 to −0.5090 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 271 | +0.2% | −0.6275 to +1.6387 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 218.2 | −19.3% | −66.7985 to −37.8111 | yes: GAIN |
| response time (ms), mean | 199 | 219.6 | +10.4% | −29.1270 to +70.4024 | no |
| response time (ms), 95th percentile | 586.6 | 723.2 | +23.3% | −129.9143 to +403.2523 | no |
| response time (ms), 99th percentile | 770.7 | 967.4 | +25.5% | −183.3604 to +576.8098 | no |
| time over the response line (% of samples) | 4.535 | 5.996 | +32.2% | −3.2176 to +6.1413 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 3.4 | −5.6% | −2.5556 to +2.1556 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 17.3 | +17.300 (native is 0) | +12.4013 to +22.1987 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.805 | 10.79 | +22.5% | −1.3790 to +5.3424 | no |
| utilisation (used / allocatable) | 0.05699 | 0.07641 | +34.1% | +0.0136 to +0.0253 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.368 | 1.321 | −3.4% | −0.1215 to +0.0272 | no |
| Omni's own CPU (cores), mean | 0 | 0.06378 | +0.064 (native is 0) | +0.0584 to +0.0692 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.368 | 1.384 | +1.2% | −0.0567 to +0.0900 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.3 | 397.8 | −16.7% | −102.3557 to −56.6627 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.934 | 2.035 | +5.2% | −0.0539 to +0.2551 | no |
| pods started | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| pod start wait, total (s) | 0 | 0.8 | +0.800 (native is 0) | −0.4064 to +2.0064 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| host CPU busy, the real machine under kind (%) | 39.55 | 43.26 | +9.4% | +2.3603 to +5.0525 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 750.1 | 764.6 | +1.9% | −10.0259 to +39.0259 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.887 | −51.9% | −3.8789 to −2.3466 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1208 | 0.2083 | +72.4% | −0.0171 to +0.1921 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.9 | +12.5% | −1.2254 to +1.4254 | no |
| queue: job turnaround, submitted to done, mean (s) | 53.33 | 69.83 | +30.9% | −12.3648 to +45.3648 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*