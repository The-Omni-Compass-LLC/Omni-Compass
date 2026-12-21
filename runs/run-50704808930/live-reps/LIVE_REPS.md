# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.338 | 5.91 |
| node-hours | 2.514 | 2.515 | 1.816 | 2.476 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 285.5 | 271.3 | 285.6 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 285.5 | 219.1 | 282.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 237.6 | 456.3 | 238.9 | 446.4 |
| response time (ms), 95th percentile | 734.4 | 784.1 | 863.9 | 775.4 |
| response time (ms), 99th percentile | 962.7 | 951.5 | 1160 | 946.1 |
| time over the response line (% of samples) | 9.498 | 39.23 | 11.45 | 35.05 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.8 | 23.3 | 6.2 | 19.7 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 124.1 | 43.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 85 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.315 | 2.26 | 8.517 | 2.427 |
| utilisation (used / allocatable) | 0.05797 | 0.09514 | 0.08163 | 0.09696 |
| CPU used (cores), mean | 1.391 | 2.283 | 1.37 | 2.293 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07064 | 0.04164 |
| CPU used with Omni's own (cores), mean | 1.391 | 2.283 | 1.441 | 2.334 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.7 | 299.2 | 381.8 | 294.8 |
| HPA replicas, mean | 1.982 | 2.01 | 2.067 | 2.277 |
| pods started | 0 | 0.1 | 0.6 | 0.6 |
| pod start wait, total (s) | 0 | 0.4 | 1.4 | 2.7 |
| pod start wait, mean (s) | 0 | 0.4 | 0.95 | 2.7 |
| host CPU busy, the real machine under kind (%) | 39.99 | 73.62 | 43.3 | 75.2 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 760.9 | 1427 | 770 | 1436 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.456 | 4.044 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 437.1 | 0.07917 | 393.3 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 979.5 | 0.5 | 911.5 |
| queue: job turnaround, submitted to done, mean (s) | 65.41 | 860.7 | 76.12 | 848.7 |
| queue: jobs unfinished at the window's end | 0 | 11.8 | 0 | 11 |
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
| worker nodes in service, mean | 6 | 5.91 | −1.5% | −0.2254 to +0.0457 | no |
| node-hours | 2.515 | 2.476 | −1.5% | −0.0985 to +0.0210 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 285.5 | 285.6 | +0.0% | −1.4256 to +1.5225 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 285.5 | 282.8 | −1.0% | −7.4228 to +1.8864 | no |
| response time (ms), mean | 456.3 | 446.4 | −2.2% | −87.9164 to +68.1299 | no |
| response time (ms), 95th percentile | 784.1 | 775.4 | −1.1% | −160.6950 to +143.2480 | no |
| response time (ms), 99th percentile | 951.5 | 946.1 | −0.6% | −144.2614 to +133.4658 | no |
| time over the response line (% of samples) | 39.23 | 35.05 | −10.7% | −20.1863 to +11.8148 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 23.3 | 19.7 | −15.5% | −8.2504 to +1.0504 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 43.1 | +43.100 (native is 0) | +38.8287 to +47.3713 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.26 | 2.427 | +7.4% | −0.0579 to +0.3913 | no |
| utilisation (used / allocatable) | 0.09514 | 0.09696 | +1.9% | −0.0005 to +0.0042 | no |
| CPU used (cores), mean | 2.283 | 2.293 | +0.4% | −0.0073 to +0.0261 | no |
| Omni's own CPU (cores), mean | 0 | 0.04164 | +0.042 (native is 0) | +0.0376 to +0.0457 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.283 | 2.334 | +2.2% | +0.0365 to +0.0656 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 299.2 | 294.8 | −1.5% | −9.8317 to +1.0422 | no |
| HPA replicas, mean | 2.01 | 2.277 | +13.2% | +0.0758 to +0.4565 | yes: power given |
| pods started | 0.1 | 0.6 | +500.0% | +0.1230 to +0.8770 | yes: power given |
| pod start wait, total (s) | 0.4 | 2.7 | +575.0% | −0.0616 to +4.6616 | no |
| pod start wait, mean (s) | 0.4 | 2.7 | +575.0% | −0.0616 to +4.6616 | no |
| host CPU busy, the real machine under kind (%) | 73.62 | 75.2 | +2.1% | +0.7960 to +2.3678 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1427 | 1436 | +0.6% | −7.0180 to +24.8180 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.044 | −32.6% | −6.1629 to +2.2518 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 437.1 | 393.3 | −10.0% | −105.1858 to +17.6139 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 979.5 | 911.5 | −6.9% | −254.3633 to +118.4324 | no |
| queue: job turnaround, submitted to done, mean (s) | 860.7 | 848.7 | −1.4% | −41.4913 to +17.4913 | no |
| queue: jobs unfinished at the window's end | 11.8 | 11 | −6.8% | −1.6793 to +0.0793 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.515 | +0.0% | −0.0097 to +0.0104 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 285.5 | +5.1% | +12.7186 to +14.9596 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 285.5 | +5.1% | +12.7186 to +14.9596 | yes: power given |
| response time (ms), mean | 237.6 | 456.3 | +92.1% | +106.7100 to +330.8151 | yes: LOSS |
| response time (ms), 95th percentile | 734.4 | 784.1 | +6.8% | −456.6325 to +556.0275 | no |
| response time (ms), 99th percentile | 962.7 | 951.5 | −1.2% | −635.2607 to +612.8581 | no |
| time over the response line (% of samples) | 9.498 | 39.23 | +313.1% | +15.7388 to +43.7312 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.8 | 23.3 | +301.7% | +13.6369 to +21.3631 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.315 | 2.26 | −72.8% | −7.0297 to −5.0803 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05797 | 0.09514 | +64.1% | +0.0325 to +0.0419 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 2.283 | +64.1% | +0.7793 to +1.0048 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.391 | 2.283 | +64.1% | +0.7793 to +1.0048 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.7 | 299.2 | −36.7% | −206.7269 to −140.3661 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.982 | 2.01 | +1.4% | −0.0809 to +0.1371 | no |
| pods started | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0 | 0.4 | +0.400 (native is 0) | −0.5048 to +1.3048 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.5048 to +1.3048 | no |
| host CPU busy, the real machine under kind (%) | 39.99 | 73.62 | +84.1% | +30.4292 to +36.8340 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 760.9 | 1427 | +87.6% | +581.9935 to +750.6065 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 437.1 | +806839.1% | +198.0678 to +676.0080 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 979.5 | +326394.3% | +572.4892 to +1385.8765 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 65.41 | 860.7 | +1215.8% | +637.6888 to +952.8362 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 11.8 | +11.800 (native is 0) | +5.4754 to +18.1246 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.338 | −27.7% | −2.5492 to −0.7741 | yes: GAIN |
| node-hours | 2.514 | 1.816 | −27.8% | −1.0679 to −0.3292 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.3 | −0.2% | −1.2904 to +0.4299 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 219.1 | −19.4% | −80.7946 to −24.3701 | yes: GAIN |
| response time (ms), mean | 237.6 | 238.9 | +0.5% | −22.2881 to +24.8685 | no |
| response time (ms), 95th percentile | 734.4 | 863.9 | +17.6% | +7.7004 to +251.2616 | yes: LOSS |
| response time (ms), 99th percentile | 962.7 | 1160 | +20.5% | +13.2266 to +381.4186 | yes: LOSS |
| time over the response line (% of samples) | 9.498 | 11.45 | +20.5% | −1.7254 to +5.6221 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.8 | 6.2 | +6.9% | −0.2911 to +1.0911 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 124.1 | +124.100 (native is 0) | +53.6484 to +194.5516 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.315 | 8.517 | +2.4% | −1.5400 to +1.9433 | no |
| utilisation (used / allocatable) | 0.05797 | 0.08163 | +40.8% | +0.0114 to +0.0360 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 1.37 | −1.5% | −0.0759 to +0.0336 | no |
| Omni's own CPU (cores), mean | 0 | 0.07064 | +0.071 (native is 0) | +0.0640 to +0.0773 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.391 | 1.441 | +3.6% | −0.0086 to +0.1077 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.7 | 381.8 | −19.2% | −134.9548 to −46.8882 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.982 | 2.067 | +4.2% | −0.1365 to +0.3049 | no |
| pods started | 0 | 0.6 | +0.600 (native is 0) | −0.0032 to +1.2032 | no |
| pod start wait, total (s) | 0 | 1.4 | +1.400 (native is 0) | +0.0015 to +2.7985 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.95 | +0.950 (native is 0) | +0.0507 to +1.8493 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.99 | 43.3 | +8.3% | +2.6169 to +4.0014 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 760.9 | 770 | +1.2% | +0.0617 to +18.1383 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.456 | −42.4% | −3.7662 to −1.3225 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.07917 | +46.2% | −0.0100 to +0.0600 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.5 | +66.7% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 65.41 | 76.12 | +16.4% | +0.5693 to +20.8557 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.338 | −27.7% | −2.5492 to −0.7741 | yes: GAIN |
| node-hours | 2.515 | 1.816 | −27.8% | −1.0670 to −0.3307 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 285.5 | 271.3 | −5.0% | −15.8414 to −12.6973 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 285.5 | 219.1 | −23.3% | −95.2330 to −37.6099 | yes: GAIN |
| response time (ms), mean | 456.3 | 238.9 | −47.7% | −334.9785 to −99.9662 | yes: GAIN |
| response time (ms), 95th percentile | 784.1 | 863.9 | +10.2% | −506.7857 to +666.3527 | no |
| response time (ms), 99th percentile | 951.5 | 1160 | +21.9% | −555.3050 to +972.3528 | no |
| time over the response line (% of samples) | 39.23 | 11.45 | −70.8% | −40.0217 to −15.5516 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 23.3 | 6.2 | −73.4% | −21.0099 to −13.1901 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 124.1 | +124.100 (native is 0) | +53.6484 to +194.5516 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.26 | 8.517 | +276.8% | +4.1686 to +8.3447 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.09514 | 0.08163 | −14.2% | −0.0247 to −0.0023 | yes, down (shown, not judged) |
| CPU used (cores), mean | 2.283 | 1.37 | −40.0% | −1.0429 to −0.7834 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07064 | +0.071 (native is 0) | +0.0640 to +0.0773 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.283 | 1.441 | −36.9% | −0.9735 to −0.7116 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 299.2 | 381.8 | +27.6% | +56.1588 to +109.0913 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.067 | +2.8% | −0.1494 to +0.2617 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.1952 to +1.1952 | no |
| pod start wait, total (s) | 0.4 | 1.4 | +250.0% | −0.8469 to +2.8469 | no |
| pod start wait, mean (s) | 0.4 | 0.95 | +137.5% | −0.8851 to +1.9851 | no |
| host CPU busy, the real machine under kind (%) | 73.62 | 43.3 | −41.2% | −33.3962 to −27.2487 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1427 | 770 | −46.0% | −740.3288 to −574.0712 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | −4.0000 to −4.0000 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 437.1 | 0.07917 | −100.0% | −675.9854 to −198.0403 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 979.5 | 0.5 | −99.9% | −1385.5967 to −572.3690 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 860.7 | 76.12 | −91.2% | −937.3363 to −631.7637 | yes: GAIN |
| queue: jobs unfinished at the window's end | 11.8 | 0 | −100.0% | −18.1246 to −5.4754 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.91 | −1.5% | −0.2254 to +0.0457 | no |
| node-hours | 2.514 | 2.476 | −1.5% | −0.0939 to +0.0171 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 285.6 | +5.1% | +11.5519 to +16.2232 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 282.8 | +4.1% | +6.2618 to +15.8800 | yes: power given |
| response time (ms), mean | 237.6 | 446.4 | +87.9% | +103.8065 to +313.9321 | yes: LOSS |
| response time (ms), 95th percentile | 734.4 | 775.4 | +5.6% | −417.6215 to +499.5695 | no |
| response time (ms), 99th percentile | 962.7 | 946.1 | −1.7% | −610.6496 to +577.4514 | no |
| time over the response line (% of samples) | 9.498 | 35.05 | +269.0% | +8.0589 to +43.0397 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.8 | 19.7 | +239.7% | +7.9491 to +19.8509 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 43.1 | +43.100 (native is 0) | +38.8287 to +47.3713 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.315 | 2.427 | −70.8% | −6.8455 to −4.9311 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05797 | 0.09696 | +67.3% | +0.0339 to +0.0441 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 2.293 | +64.8% | +0.7883 to +1.0147 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04164 | +0.042 (native is 0) | +0.0376 to +0.0457 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.391 | 2.334 | +67.8% | +0.8319 to +1.0543 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.7 | 294.8 | −37.6% | −213.5967 to −142.2859 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.982 | 2.277 | +14.8% | +0.0320 to +0.5565 | yes: power given |
| pods started | 0 | 0.6 | +0.600 (native is 0) | +0.2306 to +0.9694 | yes: power given |
| pod start wait, total (s) | 0 | 2.7 | +2.700 (native is 0) | +0.3871 to +5.0129 | yes: LOSS |
| pod start wait, mean (s) | 0 | 2.7 | +2.700 (native is 0) | +0.3871 to +5.0129 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.99 | 75.2 | +88.1% | +32.2803 to +38.1468 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 760.9 | 1436 | +88.7% | +597.6884 to +752.7116 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.044 | −32.6% | −6.1629 to +2.2518 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 393.3 | +726003.5% | +175.1525 to +611.3514 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 911.5 | +303739.1% | +500.8402 to +1321.5946 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 65.41 | 848.7 | +1197.5% | +636.1412 to +930.3838 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 11 | +11.000 (native is 0) | +4.9869 to +17.0131 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*