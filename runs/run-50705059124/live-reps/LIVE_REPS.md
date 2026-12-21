# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.552 | 4.606 |
| node-hours | 2.512 | 2.513 | 1.905 | 1.93 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.1 | 272.2 | 271.4 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 272.1 | 226.7 | 227.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 311.6 | 306.2 | 343.6 | 320.6 |
| response time (ms), 95th percentile | 1048 | 1108 | 1174 | 1148 |
| response time (ms), 99th percentile | 1356 | 1399 | 1476 | 1463 |
| time over the response line (% of samples) | 11.44 | 9.938 | 11.83 | 10.16 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 5.4 | 6.7 | 5.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 15.9 | 12.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 73.64 | 87.5 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.09 | 14.32 | 17.23 | 17.22 |
| utilisation (used / allocatable) | 0.06108 | 0.06039 | 0.07975 | 0.0748 |
| CPU used (cores), mean | 1.466 | 1.449 | 1.436 | 1.388 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06131 | 0.06485 |
| CPU used with Omni's own (cores), mean | 1.466 | 1.449 | 1.497 | 1.453 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.3 | 460 | 380.9 | 399.9 |
| HPA replicas, mean | 2.094 | 1.961 | 2.222 | 2.336 |
| pods started | 0.1 | 0 | 1.1 | 1 |
| pod start wait, total (s) | 0.1 | 0 | 2.1 | 2.1 |
| pod start wait, mean (s) | 0.1 | 0 | 0.86 | 0.9667 |
| host CPU busy, the real machine under kind (%) | 42.39 | 42.86 | 44.94 | 45.44 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 786.8 | 791 | 800.3 | 798.9 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.533 | 3.423 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.5542 | 0.4958 | 0.3167 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.8 | 3 | 0.7 |
| queue: job turnaround, submitted to done, mean (s) | 88.4 | 96.52 | 100.6 | 104.4 |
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
| worker nodes in service, mean | 6 | 4.606 | −23.2% | −2.0147 to −0.7728 | yes: GAIN |
| node-hours | 2.513 | 1.93 | −23.2% | −0.8449 to −0.3211 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.4 | −0.3% | −1.9322 to +0.5703 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 227.7 | −16.3% | −64.9212 to −23.9907 | yes: GAIN |
| response time (ms), mean | 306.2 | 320.6 | +4.7% | −14.9264 to +43.7199 | no |
| response time (ms), 95th percentile | 1108 | 1148 | +3.7% | −57.0202 to +137.8972 | no |
| response time (ms), 99th percentile | 1399 | 1463 | +4.6% | −17.2048 to +145.1136 | no |
| time over the response line (% of samples) | 9.938 | 10.16 | +2.2% | −1.1067 to +1.5445 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 5.6 | +3.7% | −0.6793 to +1.0793 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 12.8 | +12.800 (native is 0) | +9.8449 to +15.7551 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.32 | 17.22 | +20.2% | −3.9107 to +9.7007 | no |
| utilisation (used / allocatable) | 0.06039 | 0.0748 | +23.9% | +0.0088 to +0.0200 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.449 | 1.388 | −4.3% | −0.1191 to −0.0041 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06485 | +0.065 (native is 0) | +0.0569 to +0.0728 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.449 | 1.453 | +0.2% | −0.0603 to +0.0668 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 460 | 399.9 | −13.1% | −85.4804 to −34.7424 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.961 | 2.336 | +19.1% | +0.1956 to +0.5546 | yes: power given |
| pods started | 0 | 1 | +1.000 (native is 0) | +0.1740 to +1.8260 | yes: power given |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | +0.0923 to +4.1077 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.9667 | +0.967 (native is 0) | +0.1663 to +1.7670 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.86 | 45.44 | +6.0% | +1.6886 to +3.4734 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791 | 798.9 | +1.0% | −6.3642 to +22.1642 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.423 | −42.9% | −3.5587 to −1.5946 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.5542 | 0.3167 | −42.9% | −0.9013 to +0.4263 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.7 | −12.5% | −0.3262 to +0.1262 | no |
| queue: job turnaround, submitted to done, mean (s) | 96.52 | 104.4 | +8.2% | −3.4258 to +19.2342 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.512 | 2.513 | +0.1% | −0.0075 to +0.0108 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.1 | −0.0% | −1.1278 to +0.9816 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 272.1 | −0.0% | −1.1278 to +0.9816 | no |
| response time (ms), mean | 311.6 | 306.2 | −1.7% | −32.1831 to +21.3487 | no |
| response time (ms), 95th percentile | 1048 | 1108 | +5.7% | −87.4987 to +206.2337 | no |
| response time (ms), 99th percentile | 1356 | 1399 | +3.2% | −68.9913 to +155.2455 | no |
| time over the response line (% of samples) | 11.44 | 9.938 | −13.1% | −2.6645 to −0.3306 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 5.4 | −12.9% | −1.9081 to +0.3081 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.09 | 14.32 | +29.1% | −1.7729 to +8.2296 | no |
| utilisation (used / allocatable) | 0.06108 | 0.06039 | −1.1% | −0.0014 to +0.0000 | no |
| CPU used (cores), mean | 1.466 | 1.449 | −1.1% | −0.0339 to +0.0009 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.466 | 1.449 | −1.1% | −0.0339 to +0.0009 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.3 | 460 | +1.5% | +0.7209 to +12.7234 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.094 | 1.961 | −6.4% | −0.2633 to −0.0031 | yes: GAIN |
| pods started | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| pod start wait, total (s) | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| pod start wait, mean (s) | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| host CPU busy, the real machine under kind (%) | 42.39 | 42.86 | +1.1% | −0.1383 to +1.0857 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 786.8 | 791 | +0.5% | −2.9594 to +11.3594 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.5542 | +638.9% | −0.2775 to +1.2358 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.8 | +60.0% | −0.1828 to +0.7828 | no |
| queue: job turnaround, submitted to done, mean (s) | 88.4 | 96.52 | +9.2% | −1.8940 to +18.1274 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.552 | −24.1% | −2.2294 to −0.6674 | yes: GAIN |
| node-hours | 2.512 | 1.905 | −24.1% | −0.9342 to −0.2780 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.2 | −0.0% | −0.9340 to +0.9275 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 226.7 | −16.7% | −70.7763 to −20.2177 | yes: GAIN |
| response time (ms), mean | 311.6 | 343.6 | +10.3% | −6.9364 to +70.9514 | no |
| response time (ms), 95th percentile | 1048 | 1174 | +12.0% | −25.6036 to +277.6936 | no |
| response time (ms), 99th percentile | 1356 | 1476 | +8.9% | −26.1396 to +266.8110 | no |
| time over the response line (% of samples) | 11.44 | 11.83 | +3.4% | −0.2576 to +1.0466 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 6.7 | +8.1% | −0.6802 to +1.6802 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15.9 | +15.900 (native is 0) | +11.7916 to +20.0084 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.09 | 17.23 | +55.3% | −3.0346 to +15.2979 | no |
| utilisation (used / allocatable) | 0.06108 | 0.07975 | +30.6% | +0.0092 to +0.0282 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.466 | 1.436 | −2.1% | −0.0869 to +0.0267 | no |
| Omni's own CPU (cores), mean | 0 | 0.06131 | +0.061 (native is 0) | +0.0542 to +0.0684 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.466 | 1.497 | +2.1% | −0.0297 to +0.0921 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.3 | 380.9 | −16.0% | −108.9076 to −36.0122 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.094 | 2.222 | +6.1% | −0.0733 to +0.3289 | no |
| pods started | 0.1 | 1.1 | +1000.0% | −0.2617 to +2.2617 | no |
| pod start wait, total (s) | 0.1 | 2.1 | +2000.0% | −0.5234 to +4.5234 | no |
| pod start wait, mean (s) | 0.1 | 0.86 | +760.0% | −0.0925 to +1.6125 | no |
| host CPU busy, the real machine under kind (%) | 42.39 | 44.94 | +6.0% | +1.4014 to +3.7122 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 786.8 | 800.3 | +1.7% | −4.1257 to +31.1257 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.533 | −41.1% | −3.6088 to −1.3245 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.4958 | +561.1% | −0.0406 to +0.8822 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 3 | +500.0% | −0.2857 to +5.2857 | no |
| queue: job turnaround, submitted to done, mean (s) | 88.4 | 100.6 | +13.8% | −3.0888 to +27.5221 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.552 | −24.1% | −2.2294 to −0.6674 | yes: GAIN |
| node-hours | 2.513 | 1.905 | −24.2% | −0.9348 to −0.2807 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 272.2 | +0.0% | −0.7770 to +0.9168 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 226.7 | −16.7% | −70.4110 to −20.4368 | yes: GAIN |
| response time (ms), mean | 306.2 | 343.6 | +12.2% | −9.1272 to +83.9766 | no |
| response time (ms), 95th percentile | 1108 | 1174 | +6.0% | −58.8459 to +192.2009 | no |
| response time (ms), 99th percentile | 1399 | 1476 | +5.5% | −18.4589 to +172.8761 | no |
| time over the response line (% of samples) | 9.938 | 11.83 | +19.0% | +0.3092 to +3.4749 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 6.7 | +24.1% | +0.0819 to +2.5181 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15.9 | +15.900 (native is 0) | +11.7916 to +20.0084 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.32 | 17.23 | +20.3% | −2.8097 to +8.6164 | no |
| utilisation (used / allocatable) | 0.06039 | 0.07975 | +32.1% | +0.0094 to +0.0293 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.449 | 1.436 | −0.9% | −0.0599 to +0.0326 | no |
| Omni's own CPU (cores), mean | 0 | 0.06131 | +0.061 (native is 0) | +0.0542 to +0.0684 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.449 | 1.497 | +3.3% | −0.0018 to +0.0972 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 460 | 380.9 | −17.2% | −120.2909 to −38.0732 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.961 | 2.222 | +13.3% | +0.0157 to +0.5062 | yes: power given |
| pods started | 0 | 1.1 | +1.100 (native is 0) | −0.0898 to +2.2898 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.3652 to +4.5652 | no |
| pod start wait, mean (s) | 0 | 0.86 | +0.860 (native is 0) | +0.0998 to +1.6202 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.86 | 44.94 | +4.9% | +1.2415 to +2.9247 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791 | 800.3 | +1.2% | −4.8143 to +23.4143 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.533 | −41.1% | −3.6088 to −1.3245 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.5542 | 0.4958 | −10.5% | −0.6202 to +0.5035 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 3 | +275.0% | −0.6172 to +5.0172 | no |
| queue: job turnaround, submitted to done, mean (s) | 96.52 | 100.6 | +4.2% | −6.4686 to +14.6686 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.606 | −23.2% | −2.0147 to −0.7728 | yes: GAIN |
| node-hours | 2.512 | 1.93 | −23.1% | −0.8431 to −0.3196 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 271.4 | −0.3% | −2.2961 to +0.7880 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 227.7 | −16.4% | −65.1710 to −23.8872 | yes: GAIN |
| response time (ms), mean | 311.6 | 320.6 | +2.9% | −22.2671 to +40.2262 | no |
| response time (ms), 95th percentile | 1048 | 1148 | +9.5% | −55.2690 to +254.8810 | no |
| response time (ms), 99th percentile | 1356 | 1463 | +7.9% | −43.0326 to +257.1956 | no |
| time over the response line (% of samples) | 11.44 | 10.16 | −11.2% | −2.7296 to +0.1723 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 5.6 | −9.7% | −1.7285 to +0.5285 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 12.8 | +12.800 (native is 0) | +9.8449 to +15.7551 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.09 | 17.22 | +55.2% | −3.3370 to +15.5837 | no |
| utilisation (used / allocatable) | 0.06108 | 0.0748 | +22.5% | +0.0086 to +0.0189 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.466 | 1.388 | −5.3% | −0.1494 to −0.0069 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06485 | +0.065 (native is 0) | +0.0569 to +0.0728 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.466 | 1.453 | −0.9% | −0.0910 to +0.0644 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.3 | 399.9 | −11.8% | −75.0206 to −31.7580 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.094 | 2.336 | +11.6% | +0.0784 to +0.4055 | yes: power given |
| pods started | 0.1 | 1 | +900.0% | −0.0204 to +1.8204 | no |
| pod start wait, total (s) | 0.1 | 2.1 | +2000.0% | −0.0786 to +4.0786 | no |
| pod start wait, mean (s) | 0.1 | 0.9667 | +866.7% | −0.0287 to +1.7620 | no |
| host CPU busy, the real machine under kind (%) | 42.39 | 45.44 | +7.2% | +1.9718 to +4.1376 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 786.8 | 798.9 | +1.5% | −6.1911 to +30.3911 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.423 | −42.9% | −3.5587 to −1.5946 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.3167 | +322.2% | +0.0426 to +0.4408 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.7 | +40.0% | −0.2524 to +0.6524 | no |
| queue: job turnaround, submitted to done, mean (s) | 88.4 | 104.4 | +18.1% | −2.8112 to +34.8529 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*