# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.68 | 9.397 |
| node-hours | 5.031 | 5.029 | 4.061 | 3.939 |
| energy, parked workers still on at idle power (Wh, declared model) | 524.4 | 525.3 | 525.4 | 526.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.4 | 525.3 | 452.4 | 444.5 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 377.6 | 506.9 | 447.7 | 615.4 |
| response time (ms), 95th percentile | 1284 | 1879 | 1663 | 2464 |
| response time (ms), 99th percentile | 1765 | 2624 | 2175 | 3198 |
| time over the response line (% of samples) | 15.13 | 16.39 | 20.54 | 20.29 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 12.9 | 12.1 | 14.4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 237.5 | 43.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 29.54 | 55.36 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.66 | 11.5 | 11.97 | 12.32 |
| utilisation (used / allocatable) | 0.03244 | 0.03375 | 0.04094 | 0.04441 |
| CPU used (cores), mean | 1.557 | 1.62 | 1.578 | 1.665 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05719 | 0.0409 |
| CPU used with Omni's own (cores), mean | 1.557 | 1.62 | 1.635 | 1.706 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 817.6 | 797.1 | 691.7 | 646.1 |
| HPA replicas, mean | 4.048 | 4.046 | 4.496 | 4.366 |
| pods started | 0 | 0.3 | 2.2 | 1.9 |
| pod start wait, total (s) | 0 | 0.6 | 6.9 | 5.7 |
| pod start wait, mean (s) | 0 | 0.4 | 1.867 | 2.063 |
| host CPU busy, the real machine under kind (%) | 48.4 | 53.99 | 54.03 | 60.23 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 808.8 | 894.4 | 842.5 | 954.9 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 7.726 | 7.437 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.7958 | 0.1333 | 6.229 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1.7 | 0.9 | 64.9 |
| queue: job turnaround, submitted to done, mean (s) | 119.1 | 198.2 | 152.3 | 254.4 |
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
| worker nodes in service, mean | 12 | 9.397 | −21.7% | −4.1146 to −1.0908 | yes: GAIN |
| node-hours | 5.029 | 3.939 | −21.7% | −1.7205 to −0.4602 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.3 | 526.2 | +0.2% | −1.2519 to +3.1177 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.3 | 444.5 | −15.4% | −128.6375 to −32.9509 | yes: GAIN |
| response time (ms), mean | 506.9 | 615.4 | +21.4% | +8.2991 to +208.7931 | yes: LOSS |
| response time (ms), 95th percentile | 1879 | 2464 | +31.1% | +190.1194 to +978.9436 | yes: LOSS |
| response time (ms), 99th percentile | 2624 | 3198 | +21.9% | +206.1637 to +940.6385 | yes: LOSS |
| time over the response line (% of samples) | 16.39 | 20.29 | +23.8% | +1.0600 to +6.7316 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.9 | 14.4 | +11.6% | −0.0174 to +3.0174 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 43.4 | +43.400 (native is 0) | +34.1396 to +52.6604 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.5 | 12.31 | +7.1% | −1.3289 to +2.9556 | no |
| utilisation (used / allocatable) | 0.03375 | 0.04441 | +31.6% | +0.0060 to +0.0153 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.62 | 1.665 | +2.8% | −0.0211 to +0.1108 | no |
| Omni's own CPU (cores), mean | 0 | 0.0409 | +0.041 (native is 0) | +0.0339 to +0.0479 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.62 | 1.706 | +5.3% | +0.0150 to +0.1565 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 797.1 | 646.1 | −18.9% | −216.0683 to −85.8550 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.046 | 4.366 | +7.9% | +0.0963 to +0.5434 | yes: power given |
| pods started | 0.3 | 1.9 | +533.3% | +0.3749 to +2.8251 | yes: power given |
| pod start wait, total (s) | 0.6 | 5.7 | +850.0% | +1.4926 to +8.7074 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 2.063 | +415.8% | +0.3458 to +2.9809 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.99 | 60.23 | +11.6% | +4.7852 to +7.6888 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 894.4 | 954.9 | +6.8% | +23.9030 to +97.0970 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 7.437 | −38.0% | −6.9353 to −2.1897 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7958 | 6.229 | +682.7% | −2.5112 to +13.3778 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 64.9 | +3717.6% | −31.5420 to +157.9420 | no |
| queue: job turnaround, submitted to done, mean (s) | 198.2 | 254.4 | +28.3% | +20.1735 to +92.1598 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.031 | 5.029 | −0.0% | −0.0155 to +0.0122 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 524.4 | 525.3 | +0.2% | −1.1208 to +2.9203 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.4 | 525.3 | +0.2% | −1.1208 to +2.9203 | no |
| response time (ms), mean | 377.6 | 506.9 | +34.2% | −5.7289 to +264.2874 | no |
| response time (ms), 95th percentile | 1284 | 1879 | +46.4% | +134.1479 to +1057.5691 | yes: LOSS |
| response time (ms), 99th percentile | 1765 | 2624 | +48.7% | +315.8583 to +1402.6991 | yes: LOSS |
| time over the response line (% of samples) | 15.13 | 16.39 | +8.4% | −1.4639 to +3.9927 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 12.9 | +40.2% | +1.9790 to +5.4210 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.66 | 11.5 | +19.1% | −1.0158 to +4.6991 | no |
| utilisation (used / allocatable) | 0.03244 | 0.03375 | +4.0% | −0.0000 to +0.0026 | no |
| CPU used (cores), mean | 1.557 | 1.62 | +4.0% | −0.0010 to +0.1267 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.557 | 1.62 | +4.0% | −0.0010 to +0.1267 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 817.6 | 797.1 | −2.5% | −44.1424 to +3.1501 | no |
| HPA replicas, mean | 4.048 | 4.046 | −0.0% | −0.1826 to +0.1800 | no |
| pods started | 0 | 0.3 | +0.300 (native is 0) | −0.1828 to +0.7828 | no |
| pod start wait, total (s) | 0 | 0.6 | +0.600 (native is 0) | −0.3656 to +1.5656 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| host CPU busy, the real machine under kind (%) | 48.4 | 53.99 | +11.5% | +3.3710 to +7.8095 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 808.8 | 894.4 | +10.6% | +23.7194 to +147.4806 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.7958 | +607.4% | +0.3124 to +1.0543 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1.7 | +183.3% | +0.5722 to +1.6278 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 119.1 | 198.2 | +66.4% | +24.6382 to +133.5618 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.68 | −19.3% | −3.6427 to −0.9969 | yes: GAIN |
| node-hours | 5.031 | 4.061 | −19.3% | −1.5229 to −0.4163 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.4 | 525.4 | +0.2% | −0.4355 to +2.5305 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.4 | 452.4 | −13.7% | −114.1778 to −29.8106 | yes: GAIN |
| response time (ms), mean | 377.6 | 447.7 | +18.6% | −9.2711 to +149.4039 | no |
| response time (ms), 95th percentile | 1284 | 1663 | +29.6% | +128.0983 to +631.2727 | yes: LOSS |
| response time (ms), 99th percentile | 1765 | 2175 | +23.2% | +96.4359 to +723.2177 | yes: LOSS |
| time over the response line (% of samples) | 15.13 | 20.54 | +35.8% | +1.9463 to +8.8717 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 12.1 | +31.5% | +1.1658 to +4.6342 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 237.5 | +237.500 (native is 0) | +104.6717 to +370.3283 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.66 | 11.97 | +23.9% | −0.9934 to +5.6100 | no |
| utilisation (used / allocatable) | 0.03244 | 0.04094 | +26.2% | +0.0045 to +0.0125 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.557 | 1.578 | +1.3% | −0.0497 to +0.0904 | no |
| Omni's own CPU (cores), mean | 0 | 0.05719 | +0.057 (native is 0) | +0.0528 to +0.0616 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.557 | 1.635 | +5.0% | +0.0067 to +0.1483 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 817.6 | 691.7 | −15.4% | −178.5345 to −73.2411 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.048 | 4.496 | +11.1% | +0.1767 to +0.7200 | yes: power given |
| pods started | 0 | 2.2 | +2.200 (native is 0) | +0.6256 to +3.7744 | yes: power given |
| pod start wait, total (s) | 0 | 6.9 | +6.900 (native is 0) | +1.7479 to +12.0521 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.867 | +1.867 (native is 0) | +0.6708 to +3.0625 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.4 | 54.03 | +11.6% | +4.0688 to +7.1957 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 808.8 | 842.5 | +4.2% | −0.3689 to +67.7689 | no |
| batch: worker machines in service after the queue finished, mean | 12 | 7.726 | −35.6% | −6.3667 to −2.1805 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.1333 | +18.5% | −0.0114 to +0.0530 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.9 | +50.0% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 119.1 | 152.3 | +27.8% | +6.0671 to +60.2496 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.68 | −19.3% | −3.6427 to −0.9969 | yes: GAIN |
| node-hours | 5.029 | 4.061 | −19.2% | −1.5173 to −0.4184 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.3 | 525.4 | +0.0% | −2.0067 to +2.3021 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.3 | 452.4 | −13.9% | −113.8744 to −31.9136 | yes: GAIN |
| response time (ms), mean | 506.9 | 447.7 | −11.7% | −129.1939 to +10.7682 | no |
| response time (ms), 95th percentile | 1879 | 1663 | −11.5% | −509.8701 to +77.5241 | no |
| response time (ms), 99th percentile | 2624 | 2175 | −17.1% | −851.6392 to −47.2646 | yes: GAIN |
| time over the response line (% of samples) | 16.39 | 20.54 | +25.3% | +0.6623 to +7.6268 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.9 | 12.1 | −6.2% | −2.3744 to +0.7744 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 237.5 | +237.500 (native is 0) | +104.6717 to +370.3283 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.5 | 11.97 | +4.1% | −0.9492 to +1.8825 | no |
| utilisation (used / allocatable) | 0.03375 | 0.04094 | +21.3% | +0.0021 to +0.0122 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.62 | 1.578 | −2.6% | −0.0649 to −0.0201 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05719 | +0.057 (native is 0) | +0.0528 to +0.0616 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.62 | 1.635 | +0.9% | −0.0079 to +0.0373 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 797.1 | 691.7 | −13.2% | −178.1242 to −32.6591 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.046 | 4.496 | +11.1% | +0.1801 to +0.7192 | yes: power given |
| pods started | 0.3 | 2.2 | +633.3% | +0.1333 to +3.6667 | yes: power given |
| pod start wait, total (s) | 0.6 | 6.9 | +1050.0% | +0.8103 to +11.7897 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 1.867 | +366.7% | +0.0664 to +2.8669 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.99 | 54.03 | +0.1% | −1.2472 to +1.3312 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 894.4 | 842.5 | −5.8% | −86.3611 to −17.4389 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 7.726 | −35.6% | −6.3667 to −2.1805 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7958 | 0.1333 | −83.2% | −1.0314 to −0.2936 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 0.9 | −47.1% | −1.4573 to −0.1427 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 198.2 | 152.3 | −23.2% | −79.3183 to −12.5650 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.397 | −21.7% | −4.1146 to −1.0908 | yes: GAIN |
| node-hours | 5.031 | 3.939 | −21.7% | −1.7268 to −0.4573 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.4 | 526.2 | +0.3% | −0.9525 to +4.6179 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.4 | 444.5 | −15.2% | −129.0331 to −30.7556 | yes: GAIN |
| response time (ms), mean | 377.6 | 615.4 | +63.0% | +25.1610 to +450.4897 | yes: LOSS |
| response time (ms), 95th percentile | 1284 | 2464 | +92.0% | +484.7518 to +1876.0282 | yes: LOSS |
| response time (ms), 99th percentile | 1765 | 3198 | +81.2% | +624.9831 to +2240.3765 | yes: LOSS |
| time over the response line (% of samples) | 15.13 | 20.29 | +34.1% | +1.6420 to +8.6784 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 14.4 | +56.5% | +3.1824 to +7.2176 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 43.4 | +43.400 (native is 0) | +34.1396 to +52.6604 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.66 | 12.32 | +27.5% | +0.8841 to +4.4259 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03244 | 0.04441 | +36.9% | +0.0085 to +0.0154 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.557 | 1.665 | +6.9% | −0.0123 to +0.2278 | no |
| Omni's own CPU (cores), mean | 0 | 0.0409 | +0.041 (native is 0) | +0.0339 to +0.0479 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.557 | 1.706 | +9.5% | +0.0224 to +0.2748 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 817.6 | 646.1 | −21.0% | −216.2580 to −126.6576 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.048 | 4.366 | +7.9% | +0.0839 to +0.5532 | yes: power given |
| pods started | 0 | 1.9 | +1.900 (native is 0) | +0.6633 to +3.1367 | yes: power given |
| pod start wait, total (s) | 0 | 5.7 | +5.700 (native is 0) | +2.0054 to +9.3946 | yes: LOSS |
| pod start wait, mean (s) | 0 | 2.063 | +2.063 (native is 0) | +1.0070 to +3.1197 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.4 | 60.23 | +24.4% | +8.5913 to +15.0632 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 808.8 | 954.9 | +18.1% | +60.4744 to +231.7256 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 7.437 | −38.0% | −6.9353 to −2.1897 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 6.229 | +5437.0% | −2.1382 to +14.3715 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 64.9 | +10716.7% | −30.7806 to +159.3806 | no |
| queue: job turnaround, submitted to done, mean (s) | 119.1 | 254.4 | +113.6% | +55.2966 to +215.2368 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*