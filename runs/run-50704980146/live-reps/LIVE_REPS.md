# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.257 | 5.857 |
| node-hours | 2.51 | 2.513 | 1.784 | 2.456 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.9 | 270.8 | 270.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 270.9 | 216 | 266.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 261.6 | 122.3 | 259.5 | 121.7 |
| response time (ms), 95th percentile | 834.1 | 200.6 | 977.9 | 207.4 |
| response time (ms), 99th percentile | 1123 | 262.3 | 1317 | 265.4 |
| time over the response line (% of samples) | 12.19 | 0.007692 | 13 | 0.01547 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 0 | 6 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 160.3 | 67 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 50 | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.385 | 1021 | 9.338 | 1071 |
| utilisation (used / allocatable) | 0.05612 | 0.05699 | 0.07862 | 0.05614 |
| CPU used (cores), mean | 1.347 | 1.368 | 1.311 | 1.317 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.0705 | 0.06652 |
| CPU used with Omni's own (cores), mean | 1.347 | 1.368 | 1.382 | 1.384 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 497.2 | 478.4 | 397 | 484.2 |
| HPA replicas, mean | 1.969 | 1.995 | 2.222 | 2.012 |
| pods started | 0 | 0.2 | 0.6 | 0.5 |
| pod start wait, total (s) | 0 | 0.4 | 1.6 | 1.3 |
| pod start wait, mean (s) | 0 | 0.2 | 1.05 | 0.7 |
| host CPU busy, the real machine under kind (%) | 38.63 | 43.09 | 41.62 | 44.47 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 765.7 | 1382 | 773.8 | 1388 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.432 | 4.387 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 115.6 | 0.05 | 143.4 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 562.9 | 0.4 | 563.2 |
| queue: job turnaround, submitted to done, mean (s) | 70.03 | 747 | 79.9 | 779.8 |
| queue: jobs unfinished at the window's end | 0 | 9.6 | 0 | 11.3 |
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
| worker nodes in service, mean | 6 | 5.857 | −2.4% | −0.3562 to +0.0698 | no |
| node-hours | 2.513 | 2.456 | −2.3% | −0.1458 to +0.0313 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.9 | 270.5 | −0.1% | −1.5184 to +0.8086 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.9 | 266.1 | −1.8% | −11.1246 to +1.4273 | no |
| response time (ms), mean | 122.3 | 121.7 | −0.5% | −4.5600 to +3.4015 | no |
| response time (ms), 95th percentile | 200.6 | 207.4 | +3.4% | +1.7991 to +11.6569 | yes: LOSS |
| response time (ms), 99th percentile | 262.3 | 265.4 | +1.2% | −8.2608 to +14.4418 | no |
| time over the response line (% of samples) | 0.007692 | 0.01547 | +101.2% | −0.0097 to +0.0252 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 67 | +67.000 (native is 0) | +10.8070 to +123.1930 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1021 | 1071 | +4.8% | +3.5712 to +95.4288 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05699 | 0.05614 | −1.5% | −0.0039 to +0.0022 | no |
| CPU used (cores), mean | 1.368 | 1.317 | −3.7% | −0.0910 to −0.0097 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06652 | +0.067 (native is 0) | +0.0602 to +0.0729 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.368 | 1.384 | +1.2% | −0.0199 to +0.0522 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 478.4 | 484.2 | +1.2% | −18.0462 to +29.6386 | no |
| HPA replicas, mean | 1.995 | 2.012 | +0.9% | −0.1999 to +0.2343 | no |
| pods started | 0.2 | 0.5 | +150.0% | −0.5953 to +1.1953 | no |
| pod start wait, total (s) | 0.4 | 1.3 | +225.0% | −1.4712 to +3.2712 | no |
| pod start wait, mean (s) | 0.2 | 0.7 | +250.0% | −0.5796 to +1.5796 | no |
| host CPU busy, the real machine under kind (%) | 43.09 | 44.47 | +3.2% | +0.7666 to +1.9983 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1382 | 1388 | +0.4% | −12.5604 to +24.7604 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.387 | −26.9% | −3.5159 to +0.2903 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 115.6 | 143.4 | +24.0% | +8.0944 to +47.3640 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 562.9 | 563.2 | +0.1% | −116.2714 to +116.8714 | no |
| queue: job turnaround, submitted to done, mean (s) | 747 | 779.8 | +4.4% | −24.3388 to +89.7638 | no |
| queue: jobs unfinished at the window's end | 9.6 | 11.3 | +17.7% | −0.3246 to +3.7246 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.51 | 2.514 | +0.2% | +0.0004 to +0.0073 | yes: power given |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.9 | +0.2% | −1.1972 to +2.0215 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 270.9 | +0.2% | −1.1972 to +2.0215 | no |
| response time (ms), mean | 261.6 | 122.3 | −53.2% | −250.5435 to −27.9892 | yes: GAIN |
| response time (ms), 95th percentile | 834.1 | 200.6 | −75.9% | −1145.0988 to −121.8342 | yes: GAIN |
| response time (ms), 99th percentile | 1123 | 262.3 | −76.6% | −1518.9322 to −202.3212 | yes: GAIN |
| time over the response line (% of samples) | 12.19 | 0.007692 | −99.9% | −23.2678 to −1.0887 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 0 | −100.0% | −10.8144 to −0.5856 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.385 | 1021 | +12076.6% | +673.4219 to +1351.8281 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05612 | 0.05699 | +1.6% | −0.0040 to +0.0057 | no |
| CPU used (cores), mean | 1.347 | 1.368 | +1.6% | −0.0954 to +0.1375 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.347 | 1.368 | +1.6% | −0.0954 to +0.1375 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 497.2 | 478.4 | −3.8% | −58.2266 to +20.4720 | no |
| HPA replicas, mean | 1.969 | 1.995 | +1.3% | −0.1545 to +0.2069 | no |
| pods started | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| pod start wait, total (s) | 0 | 0.4 | +0.400 (native is 0) | −0.5048 to +1.3048 | no |
| pod start wait, mean (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| host CPU busy, the real machine under kind (%) | 38.63 | 43.09 | +11.5% | +1.7364 to +7.1825 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 765.7 | 1382 | +80.5% | +481.8539 to +750.7461 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 115.6 | +252200.0% | +71.1215 to +160.0618 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 562.9 | +187533.3% | +344.1566 to +781.0434 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 70.03 | 747 | +966.8% | +495.4627 to +858.5789 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 9.6 | +9.600 (native is 0) | +3.8756 to +15.3244 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.257 | −29.0% | −2.7091 to −0.7768 | yes: GAIN |
| node-hours | 2.51 | 1.784 | −28.9% | −1.1301 to −0.3208 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.8 | +0.1% | −0.4610 to +1.0489 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 216 | −20.1% | −85.3538 to −23.6249 | yes: GAIN |
| response time (ms), mean | 261.6 | 259.5 | −0.8% | −19.8595 to +15.6470 | no |
| response time (ms), 95th percentile | 834.1 | 977.9 | +17.2% | +47.8120 to +239.8970 | yes: LOSS |
| response time (ms), 99th percentile | 1123 | 1317 | +17.3% | +13.4454 to +374.2106 | yes: LOSS |
| time over the response line (% of samples) | 12.19 | 13 | +6.7% | +0.1782 to +1.4476 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 6 | +5.3% | −0.0455 to +0.6455 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 160.3 | +160.300 (native is 0) | +67.6193 to +252.9807 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.385 | 9.338 | +11.4% | −1.1770 to +3.0837 | no |
| utilisation (used / allocatable) | 0.05612 | 0.07862 | +40.1% | +0.0106 to +0.0344 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.347 | 1.311 | −2.6% | −0.0832 to +0.0125 | no |
| Omni's own CPU (cores), mean | 0 | 0.0705 | +0.071 (native is 0) | +0.0615 to +0.0795 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.347 | 1.382 | +2.6% | −0.0181 to +0.0884 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 497.2 | 397 | −20.2% | −155.1284 to −45.3987 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.969 | 2.222 | +12.8% | +0.0413 to +0.4642 | yes: power given |
| pods started | 0 | 0.6 | +0.600 (native is 0) | −0.0032 to +1.2032 | no |
| pod start wait, total (s) | 0 | 1.6 | +1.600 (native is 0) | −0.1260 to +3.3260 | no |
| pod start wait, mean (s) | 0 | 1.05 | +1.050 (native is 0) | +0.0321 to +2.0679 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 38.63 | 41.62 | +7.7% | +2.3126 to +3.6665 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 765.7 | 773.8 | +1.1% | −3.9897 to +20.1897 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.432 | −42.8% | −3.8946 to −1.2423 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 0.05 | +9.1% | −0.0286 to +0.0370 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.4 | +33.3% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 70.03 | 79.9 | +14.1% | +0.0975 to +19.6441 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.257 | −29.0% | −2.7091 to −0.7768 | yes: GAIN |
| node-hours | 2.513 | 1.784 | −29.0% | −1.1334 to −0.3252 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.9 | 270.8 | −0.0% | −2.2358 to +1.9995 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.9 | 216 | −20.3% | −87.1397 to −22.6633 | yes: GAIN |
| response time (ms), mean | 122.3 | 259.5 | +112.1% | +10.6000 to +263.7202 | yes: LOSS |
| response time (ms), 95th percentile | 200.6 | 977.9 | +387.4% | +174.9711 to +1379.6709 | yes: LOSS |
| response time (ms), 99th percentile | 262.3 | 1317 | +402.0% | +228.1259 to +1880.7835 | yes: LOSS |
| time over the response line (% of samples) | 0.007692 | 13 | +168885.8% | +1.3910 to +24.5914 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 6 | +6.000 (native is 0) | +0.8973 to +11.1027 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 160.3 | +160.300 (native is 0) | +67.6193 to +252.9807 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1021 | 9.338 | −99.1% | −1350.7435 to −672.5998 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05699 | 0.07862 | +37.9% | +0.0138 to +0.0294 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.368 | 1.311 | −4.1% | −0.2144 to +0.1017 | no |
| Omni's own CPU (cores), mean | 0 | 0.0705 | +0.071 (native is 0) | +0.0615 to +0.0795 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.368 | 1.382 | +1.0% | −0.1488 to +0.1770 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 478.4 | 397 | −17.0% | −110.2700 to −52.5026 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.995 | 2.222 | +11.4% | −0.0121 to +0.4651 | no |
| pods started | 0.2 | 0.6 | +200.0% | −0.4396 to +1.2396 | no |
| pod start wait, total (s) | 0.4 | 1.6 | +300.0% | −0.9273 to +3.3273 | no |
| pod start wait, mean (s) | 0.2 | 1.05 | +425.0% | −0.3664 to +2.0664 | no |
| host CPU busy, the real machine under kind (%) | 43.09 | 41.62 | −3.4% | −4.5129 to +1.5731 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1382 | 773.8 | −44.0% | −741.7103 to −474.6897 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | −4.0000 to −4.0000 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 115.6 | 0.05 | −100.0% | −160.0454 to −71.1296 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 562.9 | 0.4 | −99.9% | −780.8137 to −344.1863 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 747 | 79.9 | −89.3% | −843.2741 to −491.0259 | yes: GAIN |
| queue: jobs unfinished at the window's end | 9.6 | 0 | −100.0% | −15.3244 to −3.8756 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.857 | −2.4% | −0.3562 to +0.0698 | no |
| node-hours | 2.51 | 2.456 | −2.1% | −0.1440 to +0.0371 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.5 | +0.0% | −2.0502 to +2.1646 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 266.1 | −1.6% | −10.9576 to +2.0845 | no |
| response time (ms), mean | 261.6 | 121.7 | −53.5% | −249.0288 to −30.6624 | yes: GAIN |
| response time (ms), 95th percentile | 834.1 | 207.4 | −75.1% | −1137.1430 to −116.3340 | yes: GAIN |
| response time (ms), 99th percentile | 1123 | 265.4 | −76.4% | −1515.4796 to −199.5928 | yes: GAIN |
| time over the response line (% of samples) | 12.19 | 0.01547 | −99.9% | −23.2529 to −1.0881 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 0 | −100.0% | −10.8144 to −0.5856 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 67 | +67.000 (native is 0) | +10.8070 to +123.1930 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.385 | 1071 | +12667.0% | +716.1221 to +1408.1279 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05612 | 0.05614 | +0.0% | −0.0070 to +0.0070 | no |
| CPU used (cores), mean | 1.347 | 1.317 | −2.2% | −0.1782 to +0.1195 | no |
| Omni's own CPU (cores), mean | 0 | 0.06652 | +0.067 (native is 0) | +0.0602 to +0.0729 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.347 | 1.384 | +2.8% | −0.1062 to +0.1805 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 497.2 | 484.2 | −2.6% | −67.8106 to +41.6484 | no |
| HPA replicas, mean | 1.969 | 2.012 | +2.2% | −0.2086 to +0.2955 | no |
| pods started | 0 | 0.5 | +0.500 (native is 0) | −0.1952 to +1.1952 | no |
| pod start wait, total (s) | 0 | 1.3 | +1.300 (native is 0) | −0.7525 to +3.3525 | no |
| pod start wait, mean (s) | 0 | 0.7 | +0.700 (native is 0) | −0.1953 to +1.5953 | no |
| host CPU busy, the real machine under kind (%) | 38.63 | 44.47 | +15.1% | +2.6480 to +9.0359 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 765.7 | 1388 | +81.3% | +490.3448 to +754.4552 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.387 | −26.9% | −3.5159 to +0.2903 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 143.4 | +312700.0% | +97.5513 to +189.0904 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 563.2 | +187633.3% | +392.6504 to +733.1496 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 70.03 | 779.8 | +1013.5% | +517.6372 to +901.8295 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 11.3 | +11.300 (native is 0) | +4.6918 to +17.9082 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*