# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.263 | 5.985 |
| node-hours | 2.516 | 2.522 | 1.786 | 2.505 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 287.1 | 271.7 | 285.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 287.1 | 217.1 | 285.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 232.6 | 586.7 | 227.6 | 558.4 |
| response time (ms), 95th percentile | 703.7 | 968.1 | 812.9 | 923.1 |
| response time (ms), 99th percentile | 938.7 | 1106 | 1099 | 1081 |
| time over the response line (% of samples) | 8.978 | 60.28 | 11.09 | 55.5 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 24.3 | 7 | 24.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 109.8 | 44.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 94.44 | 90 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.38 | 2.51 | 9.428 | 2.332 |
| utilisation (used / allocatable) | 0.05797 | 0.09715 | 0.0822 | 0.09723 |
| CPU used (cores), mean | 1.391 | 2.332 | 1.37 | 2.328 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07759 | 0.0444 |
| CPU used with Omni's own (cores), mean | 1.391 | 2.332 | 1.448 | 2.373 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 470.8 | 293.4 | 377.9 | 293.3 |
| HPA replicas, mean | 2.01 | 2.052 | 2.043 | 2.2 |
| pods started | 0.5 | 0.3 | 0.4 | 0.5 |
| pod start wait, total (s) | 1.6 | 1.1 | 1.3 | 1.8 |
| pod start wait, mean (s) | 0.95 | 1.1 | 1.3 | 1.8 |
| host CPU busy, the real machine under kind (%) | 40.83 | 76.24 | 44.1 | 77.41 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 752.4 | 1485 | 764 | 1478 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.146 | 5.167 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 617.9 | 0.1167 | 624.4 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1174 | 0.5 | 1152 |
| queue: job turnaround, submitted to done, mean (s) | 58.35 | 989.7 | 67.62 | 978.6 |
| queue: jobs unfinished at the window's end | 0 | 16 | 0 | 16.2 |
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
| worker nodes in service, mean | 6 | 5.985 | −0.3% | −0.0493 to +0.0191 | no |
| node-hours | 2.522 | 2.505 | −0.7% | −0.0360 to +0.0017 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 287.1 | 285.9 | −0.4% | −2.3361 to −0.1104 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 287.1 | 285.4 | −0.6% | −3.4379 to +0.0456 | no |
| response time (ms), mean | 586.7 | 558.4 | −4.8% | −81.7188 to +25.1237 | no |
| response time (ms), 95th percentile | 968.1 | 923.1 | −4.7% | −130.3124 to +40.2724 | no |
| response time (ms), 99th percentile | 1106 | 1081 | −2.3% | −95.1574 to +43.4820 | no |
| time over the response line (% of samples) | 60.28 | 55.5 | −7.9% | −13.8229 to +4.2644 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 24.3 | 24.3 | ±0.0% | −0.5840 to +0.5840 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 44.3 | +44.300 (native is 0) | +41.1359 to +47.4641 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.51 | 2.332 | −7.1% | −0.6092 to +0.2525 | no |
| utilisation (used / allocatable) | 0.09715 | 0.09723 | +0.1% | −0.0005 to +0.0007 | no |
| CPU used (cores), mean | 2.332 | 2.328 | −0.1% | −0.0157 to +0.0088 | no |
| Omni's own CPU (cores), mean | 0 | 0.0444 | +0.044 (native is 0) | +0.0407 to +0.0481 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.332 | 2.373 | +1.8% | +0.0275 to +0.0543 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 293.4 | 293.3 | −0.0% | −1.4476 to +1.3522 | no |
| HPA replicas, mean | 2.052 | 2.2 | +7.2% | −0.0793 to +0.3756 | no |
| pods started | 0.3 | 0.5 | +66.7% | −0.2524 to +0.6524 | no |
| pod start wait, total (s) | 1.1 | 1.8 | +63.6% | −1.2385 to +2.6385 | no |
| pod start wait, mean (s) | 1.1 | 1.8 | +63.6% | −1.2385 to +2.6385 | no |
| host CPU busy, the real machine under kind (%) | 76.24 | 77.41 | +1.5% | +0.8807 to +1.4555 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1485 | 1478 | −0.5% | −13.3461 to −0.4539 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 5.167 | −13.9% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 617.9 | 624.4 | +1.1% | −44.5682 to +57.5889 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1174 | 1152 | −1.8% | −61.6200 to +18.4661 | no |
| queue: job turnaround, submitted to done, mean (s) | 989.7 | 978.6 | −1.1% | −55.9603 to +33.7603 | no |
| queue: jobs unfinished at the window's end | 16 | 16.2 | +1.2% | −1.7892 to +2.1892 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.516 | 2.522 | +0.2% | −0.0030 to +0.0137 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 287.1 | +5.6% | +13.7851 to +16.7416 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 287.1 | +5.6% | +13.7851 to +16.7416 | yes: power given |
| response time (ms), mean | 232.6 | 586.7 | +152.2% | +275.7334 to +432.3997 | yes: LOSS |
| response time (ms), 95th percentile | 703.7 | 968.1 | +37.6% | −162.5770 to +691.4330 | no |
| response time (ms), 99th percentile | 938.7 | 1106 | +17.9% | −395.7103 to +731.2519 | no |
| time over the response line (% of samples) | 8.978 | 60.28 | +571.4% | +41.2129 to +61.3933 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 24.3 | +326.3% | +14.1240 to +23.0760 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.38 | 2.51 | −70.0% | −7.5463 to −4.1937 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05797 | 0.09715 | +67.6% | +0.0343 to +0.0441 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 2.332 | +67.6% | +0.8231 to +1.0576 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.391 | 2.332 | +67.6% | +0.8231 to +1.0576 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 470.8 | 293.4 | −37.7% | −208.6724 to −146.1703 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.052 | +2.1% | −0.0706 to +0.1546 | no |
| pods started | 0.5 | 0.3 | −40.0% | −0.7642 to +0.3642 | no |
| pod start wait, total (s) | 1.6 | 1.1 | −31.2% | −2.3546 to +1.3546 | no |
| pod start wait, mean (s) | 0.95 | 1.1 | +15.8% | −0.9941 to +1.2941 | no |
| host CPU busy, the real machine under kind (%) | 40.83 | 76.24 | +86.7% | +32.2433 to +38.5865 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 752.4 | 1485 | +97.4% | +665.2347 to +799.7653 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 617.9 | +1059087.3% | +406.4906 to +829.1112 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1174 | +195503.3% | +816.8662 to +1529.1735 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 58.35 | 989.7 | +1596.1% | +791.0524 to +1071.5893 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 16 | +16.000 (native is 0) | +10.2974 to +21.7026 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.263 | −29.0% | −2.5089 to −0.9661 | yes: GAIN |
| node-hours | 2.516 | 1.786 | −29.0% | −1.0562 to −0.4047 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 271.7 | −0.1% | −1.0690 to +0.7298 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 217.1 | −20.1% | −79.6404 to −29.8655 | yes: GAIN |
| response time (ms), mean | 232.6 | 227.6 | −2.2% | −25.2026 to +15.1504 | no |
| response time (ms), 95th percentile | 703.7 | 812.9 | +15.5% | +12.0316 to +206.4924 | yes: LOSS |
| response time (ms), 99th percentile | 938.7 | 1099 | +17.0% | −1.1485 to +320.9037 | no |
| time over the response line (% of samples) | 8.978 | 11.09 | +23.5% | −0.7757 to +4.9948 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 7 | +22.8% | −0.7800 to +3.3800 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 109.8 | +109.800 (native is 0) | +42.4354 to +177.1646 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.38 | 9.428 | +12.5% | −0.5705 to +2.6672 | no |
| utilisation (used / allocatable) | 0.05797 | 0.0822 | +41.8% | +0.0139 to +0.0346 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 1.37 | −1.5% | −0.0722 to +0.0297 | no |
| Omni's own CPU (cores), mean | 0 | 0.07759 | +0.078 (native is 0) | +0.0709 to +0.0843 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.391 | 1.448 | +4.0% | +0.0046 to +0.1081 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 470.8 | 377.9 | −19.7% | −130.5701 to −55.1205 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.043 | +1.6% | −0.1280 to +0.1942 | no |
| pods started | 0.5 | 0.4 | −20.0% | −0.7263 to +0.5263 | no |
| pod start wait, total (s) | 1.6 | 1.3 | −18.8% | −2.1790 to +1.5790 | no |
| pod start wait, mean (s) | 0.95 | 1.3 | +36.8% | −0.8664 to +1.5664 | no |
| host CPU busy, the real machine under kind (%) | 40.83 | 44.1 | +8.0% | +2.5362 to +4.0100 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 752.4 | 764 | +1.5% | +0.6517 to +22.5483 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.146 | −47.6% | −3.9950 to −1.7135 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.1167 | +100.0% | −0.1026 to +0.2193 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.5 | −16.7% | −0.8113 to +0.6113 | no |
| queue: job turnaround, submitted to done, mean (s) | 58.35 | 67.62 | +15.9% | −0.4916 to +19.0416 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.263 | −29.0% | −2.5089 to −0.9661 | yes: GAIN |
| node-hours | 2.522 | 1.786 | −29.2% | −1.0579 to −0.4137 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 287.1 | 271.7 | −5.4% | −17.4221 to −13.4438 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 287.1 | 217.1 | −24.4% | −95.8584 to −44.1742 | yes: GAIN |
| response time (ms), mean | 586.7 | 227.6 | −61.2% | −443.2171 to −274.9683 | yes: GAIN |
| response time (ms), 95th percentile | 968.1 | 812.9 | −16.0% | −628.9156 to +318.5836 | no |
| response time (ms), 99th percentile | 1106 | 1099 | −0.7% | −646.8386 to +631.0522 | no |
| time over the response line (% of samples) | 60.28 | 11.09 | −81.6% | −60.3997 to −37.9873 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 24.3 | 7 | −71.2% | −21.6189 to −12.9811 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 109.8 | +109.800 (native is 0) | +42.4354 to +177.1646 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.51 | 9.428 | +275.6% | +4.8067 to +9.0300 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.09715 | 0.0822 | −15.4% | −0.0221 to −0.0078 | yes, down (shown, not judged) |
| CPU used (cores), mean | 2.332 | 1.37 | −41.2% | −1.0978 to −0.8254 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07759 | +0.078 (native is 0) | +0.0709 to +0.0843 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.332 | 1.448 | −37.9% | −1.0194 to −0.7486 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 293.4 | 377.9 | +28.8% | +70.6855 to +98.4665 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.052 | 2.043 | −0.4% | −0.1059 to +0.0881 | no |
| pods started | 0.3 | 0.4 | +33.3% | −0.4278 to +0.6278 | no |
| pod start wait, total (s) | 1.1 | 1.3 | +18.2% | −1.6407 to +2.0407 | no |
| pod start wait, mean (s) | 1.1 | 1.3 | +18.2% | −1.6407 to +2.0407 | no |
| host CPU busy, the real machine under kind (%) | 76.24 | 44.1 | −42.2% | −35.1608 to −29.1228 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1485 | 764 | −48.5% | −788.7780 to −653.0220 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 617.9 | 0.1167 | −100.0% | −829.0671 to −406.4180 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1174 | 0.5 | −100.0% | −1529.4795 to −816.7603 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 989.7 | 67.62 | −93.2% | −1065.7527 to −778.3390 | yes: GAIN |
| queue: jobs unfinished at the window's end | 16 | 0 | −100.0% | −21.7026 to −10.2974 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.985 | −0.3% | −0.0493 to +0.0191 | no |
| node-hours | 2.516 | 2.505 | −0.5% | −0.0286 to +0.0050 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 285.9 | +5.2% | +11.9558 to +16.1244 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 285.4 | +5.0% | +11.0372 to +16.0971 | yes: power given |
| response time (ms), mean | 232.6 | 558.4 | +140.0% | +248.9685 to +402.5696 | yes: LOSS |
| response time (ms), 95th percentile | 703.7 | 923.1 | +31.2% | −199.7226 to +638.5386 | no |
| response time (ms), 99th percentile | 938.7 | 1081 | +15.1% | −411.3828 to +695.2490 | no |
| time over the response line (% of samples) | 8.978 | 55.5 | +518.2% | +34.8861 to +58.1616 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 24.3 | +326.3% | +14.2268 to +22.9732 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 44.3 | +44.300 (native is 0) | +41.1359 to +47.4641 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.38 | 2.332 | −72.2% | −7.6099 to −4.4868 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05797 | 0.09723 | +67.7% | +0.0342 to +0.0443 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.391 | 2.328 | +67.3% | +0.8140 to +1.0598 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0444 | +0.044 (native is 0) | +0.0407 to +0.0481 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.391 | 2.373 | +70.5% | +0.8596 to +1.1029 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 470.8 | 293.3 | −37.7% | −209.5342 to −145.4040 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.2 | +9.5% | −0.0615 to +0.4417 | no |
| pods started | 0.5 | 0.5 | ±0.0% | −0.8260 to +0.8260 | no |
| pod start wait, total (s) | 1.6 | 1.8 | +12.5% | −2.7358 to +3.1358 | no |
| pod start wait, mean (s) | 0.95 | 1.8 | +89.5% | −1.2963 to +2.9963 | no |
| host CPU busy, the real machine under kind (%) | 40.83 | 77.41 | +89.6% | +33.3847 to +39.7813 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 752.4 | 1478 | +96.4% | +654.3151 to +796.8849 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 5.167 | −13.9% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 624.4 | +1070247.9% | +418.6315 to +829.9910 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1152 | +191907.2% | +801.0002 to +1501.8857 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 58.35 | 978.6 | +1577.1% | +792.4862 to +1047.9555 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 16.2 | +16.200 (native is 0) | +11.1106 to +21.2894 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*