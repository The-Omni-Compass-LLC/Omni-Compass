# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.867 | 5.033 |
| node-hours | 2.514 | 2.516 | 2.038 | 2.109 |
| energy, parked workers still on at idle power (Wh, declared model) | 273.1 | 273.4 | 273.1 | 273.4 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.1 | 273.4 | 237.5 | 243 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 356.3 | 381.8 | 353.7 | 366.7 |
| response time (ms), 95th percentile | 1227 | 1350 | 1418 | 1468 |
| response time (ms), 99th percentile | 1619 | 1723 | 1895 | 1896 |
| time over the response line (% of samples) | 17.23 | 17.31 | 17.19 | 17.93 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.8 | 8.7 | 9 | 9.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 106.1 | 113.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 87.5 | 66.67 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.988 | 10.35 | 11.04 | 11.85 |
| utilisation (used / allocatable) | 0.06219 | 0.06239 | 0.07866 | 0.07611 |
| CPU used (cores), mean | 1.493 | 1.497 | 1.477 | 1.491 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07483 | 0.07701 |
| CPU used with Omni's own (cores), mean | 1.493 | 1.497 | 1.551 | 1.568 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.7 | 444.2 | 383.2 | 390.7 |
| HPA replicas, mean | 1.928 | 2.057 | 2.296 | 2.326 |
| pods started | 0.1 | 0 | 1.5 | 1.7 |
| pod start wait, total (s) | 0.2 | 0 | 3.7 | 3.7 |
| pod start wait, mean (s) | 0.2 | 0 | 1.433 | 1.783 |
| host CPU busy, the real machine under kind (%) | 43.21 | 44.1 | 46.58 | 47.21 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 794.3 | 804.2 | 806.2 | 814 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 4.312 | 4.421 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07083 | 0.3167 | 0.09583 | 0.7375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.9 | 0.7 | 2.4 |
| queue: job turnaround, submitted to done, mean (s) | 99.17 | 107.2 | 109.8 | 116.5 |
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
| worker nodes in service, mean | 6 | 5.033 | −16.1% | −1.7927 to −0.1413 | yes: GAIN |
| node-hours | 2.516 | 2.109 | −16.2% | −0.7515 to −0.0630 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 273.4 | 273.4 | +0.0% | −0.7590 to +0.7672 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.4 | 243 | −11.1% | −56.1339 to −4.7205 | yes: GAIN |
| response time (ms), mean | 381.8 | 366.7 | −4.0% | −30.2567 to +0.0037 | no |
| response time (ms), 95th percentile | 1350 | 1468 | +8.7% | +19.9610 to +215.8420 | yes: LOSS |
| response time (ms), 99th percentile | 1723 | 1896 | +10.0% | +70.0149 to +275.8921 | yes: LOSS |
| time over the response line (% of samples) | 17.31 | 17.93 | +3.6% | −0.6150 to +1.8669 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.7 | 9.3 | +6.9% | +0.2306 to +0.9694 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 113.9 | +113.900 (native is 0) | +25.7623 to +202.0377 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.35 | 11.85 | +14.5% | −0.8837 to +3.8871 | no |
| utilisation (used / allocatable) | 0.06239 | 0.07611 | +22.0% | +0.0011 to +0.0264 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.497 | 1.491 | −0.4% | −0.0370 to +0.0244 | no |
| Omni's own CPU (cores), mean | 0 | 0.07701 | +0.077 (native is 0) | +0.0716 to +0.0824 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.497 | 1.568 | +4.7% | +0.0365 to +0.1049 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.2 | 390.7 | −12.0% | −100.1132 to −6.8750 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.057 | 2.326 | +13.0% | +0.0118 to +0.5248 | yes: power given |
| pods started | 0 | 1.7 | +1.700 (native is 0) | +0.8706 to +2.5294 | yes: power given |
| pod start wait, total (s) | 0 | 3.7 | +3.700 (native is 0) | +1.8826 to +5.5174 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.783 | +1.783 (native is 0) | +1.0334 to +2.5332 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 44.1 | 47.21 | +7.1% | +2.3141 to +3.9073 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 804.2 | 814 | +1.2% | +0.3536 to +19.2464 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.421 | −26.3% | −2.7582 to −0.4003 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3167 | 0.7375 | +132.9% | −0.2486 to +1.0903 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 2.4 | +166.7% | −1.9263 to +4.9263 | no |
| queue: job turnaround, submitted to done, mean (s) | 107.2 | 116.5 | +8.7% | +1.5528 to +17.1389 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.516 | +0.1% | −0.0051 to +0.0101 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 273.1 | 273.4 | +0.1% | −0.4466 to +1.0323 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.1 | 273.4 | +0.1% | −0.4466 to +1.0323 | no |
| response time (ms), mean | 356.3 | 381.8 | +7.2% | +4.5401 to +46.4724 | yes: LOSS |
| response time (ms), 95th percentile | 1227 | 1350 | +10.0% | +24.4772 to +221.4448 | yes: LOSS |
| response time (ms), 99th percentile | 1619 | 1723 | +6.4% | +7.3480 to +200.3906 | yes: LOSS |
| time over the response line (% of samples) | 17.23 | 17.31 | +0.4% | −0.6111 to +0.7616 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.8 | 8.7 | −1.1% | −0.3262 to +0.1262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.988 | 10.35 | +15.2% | −0.7815 to +3.5082 | no |
| utilisation (used / allocatable) | 0.06219 | 0.06239 | +0.3% | −0.0009 to +0.0013 | no |
| CPU used (cores), mean | 1.493 | 1.497 | +0.3% | −0.0215 to +0.0312 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.493 | 1.497 | +0.3% | −0.0215 to +0.0312 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.7 | 444.2 | −0.1% | −9.1083 to +8.2883 | no |
| HPA replicas, mean | 1.928 | 2.057 | +6.7% | +0.0019 to +0.2560 | yes: power given |
| pods started | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| pod start wait, total (s) | 0.2 | 0 | −100.0% | −0.6524 to +0.2524 | no |
| pod start wait, mean (s) | 0.2 | 0 | −100.0% | −0.6524 to +0.2524 | no |
| host CPU busy, the real machine under kind (%) | 43.21 | 44.1 | +2.1% | +0.5312 to +1.2476 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794.3 | 804.2 | +1.2% | +3.5606 to +16.2394 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07083 | 0.3167 | +347.1% | +0.1115 to +0.3802 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.9 | +125.0% | +0.1230 to +0.8770 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 99.17 | 107.2 | +8.1% | +1.6316 to +14.4101 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.867 | −18.9% | −2.1222 to −0.1445 | yes: GAIN |
| node-hours | 2.514 | 2.038 | −18.9% | −0.8906 to −0.0607 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 273.1 | 273.1 | −0.0% | −0.9718 to +0.9194 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.1 | 237.5 | −13.0% | −67.2346 to −4.0344 | yes: GAIN |
| response time (ms), mean | 356.3 | 353.7 | −0.8% | −19.5127 to +14.1390 | no |
| response time (ms), 95th percentile | 1227 | 1418 | +15.6% | +62.4924 to +319.3916 | yes: LOSS |
| response time (ms), 99th percentile | 1619 | 1895 | +17.1% | +60.4504 to +491.9306 | yes: LOSS |
| time over the response line (% of samples) | 17.23 | 17.19 | −0.2% | −0.6082 to +0.5286 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.8 | 9 | +2.3% | −0.2524 to +0.6524 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 106.1 | +106.100 (native is 0) | +28.9186 to +183.2814 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.988 | 11.04 | +22.8% | −0.6342 to +4.7375 | no |
| utilisation (used / allocatable) | 0.06219 | 0.07866 | +26.5% | +0.0026 to +0.0304 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.493 | 1.477 | −1.1% | −0.0546 to +0.0228 | no |
| Omni's own CPU (cores), mean | 0 | 0.07483 | +0.075 (native is 0) | +0.0703 to +0.0794 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.493 | 1.551 | +3.9% | +0.0171 to +0.1008 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.7 | 383.2 | −13.8% | −111.1674 to −11.6960 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.928 | 2.296 | +19.1% | +0.0963 to +0.6396 | yes: power given |
| pods started | 0.1 | 1.5 | +1400.0% | +0.3231 to +2.4769 | yes: power given |
| pod start wait, total (s) | 0.2 | 3.7 | +1750.0% | +0.7143 to +6.2857 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.433 | +616.7% | +0.3825 to +2.0842 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 43.21 | 46.58 | +7.8% | +2.8656 to +3.8703 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794.3 | 806.2 | +1.5% | +3.9315 to +19.8685 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.312 | −28.1% | −3.1089 to −0.2661 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07083 | 0.09583 | +35.3% | −0.0100 to +0.0600 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.7 | +75.0% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 99.17 | 109.8 | +10.7% | +2.9790 to +18.3376 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.867 | −18.9% | −2.1222 to −0.1445 | yes: GAIN |
| node-hours | 2.516 | 2.038 | −19.0% | −0.8907 to −0.0655 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 273.4 | 273.1 | −0.1% | −0.7563 to +0.1183 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.4 | 237.5 | −13.1% | −67.0578 to −4.7968 | yes: GAIN |
| response time (ms), mean | 381.8 | 353.7 | −7.4% | −44.8256 to −11.5606 | yes: GAIN |
| response time (ms), 95th percentile | 1350 | 1418 | +5.0% | +14.2142 to +121.7478 | yes: LOSS |
| response time (ms), 99th percentile | 1723 | 1895 | +10.0% | +45.7770 to +298.8654 | yes: LOSS |
| time over the response line (% of samples) | 17.31 | 17.19 | −0.7% | −0.7279 to +0.4979 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.7 | 9 | +3.4% | −0.0455 to +0.6455 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 106.1 | +106.100 (native is 0) | +28.9186 to +183.2814 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.35 | 11.04 | +6.6% | −0.8661 to +2.2428 | no |
| utilisation (used / allocatable) | 0.06239 | 0.07866 | +26.1% | +0.0020 to +0.0305 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.497 | 1.477 | −1.4% | −0.0569 to +0.0154 | no |
| Omni's own CPU (cores), mean | 0 | 0.07483 | +0.075 (native is 0) | +0.0703 to +0.0794 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.497 | 1.551 | +3.6% | +0.0159 to +0.0923 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.2 | 383.2 | −13.7% | −113.2246 to −8.8187 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.057 | 2.296 | +11.6% | −0.0943 to +0.5723 | no |
| pods started | 0 | 1.5 | +1.500 (native is 0) | +0.4204 to +2.5796 | yes: power given |
| pod start wait, total (s) | 0 | 3.7 | +3.700 (native is 0) | +0.8577 to +6.5423 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.433 | +1.433 (native is 0) | +0.4976 to +2.3690 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 44.1 | 46.58 | +5.6% | +2.1940 to +2.7631 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 804.2 | 806.2 | +0.2% | −2.0040 to +6.0040 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.312 | −28.1% | −3.1089 to −0.2661 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3167 | 0.09583 | −69.7% | −0.3417 to −0.0999 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 0.7 | −22.2% | −0.6524 to +0.2524 | no |
| queue: job turnaround, submitted to done, mean (s) | 107.2 | 109.8 | +2.5% | −1.4716 to +6.7466 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.033 | −16.1% | −1.7927 to −0.1413 | yes: GAIN |
| node-hours | 2.514 | 2.109 | −16.1% | −0.7515 to −0.0580 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 273.1 | 273.4 | +0.1% | −0.4589 to +1.0528 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.1 | 243 | −11.0% | −56.3852 to −3.8835 | yes: GAIN |
| response time (ms), mean | 356.3 | 366.7 | +2.9% | −14.1220 to +34.8815 | no |
| response time (ms), 95th percentile | 1227 | 1468 | +19.6% | +74.6843 to +407.0407 | yes: LOSS |
| response time (ms), 99th percentile | 1619 | 1896 | +17.1% | +93.0112 to +460.6344 | yes: LOSS |
| time over the response line (% of samples) | 17.23 | 17.93 | +4.1% | −0.2556 to +1.6580 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.8 | 9.3 | +5.7% | +0.1230 to +0.8770 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 113.9 | +113.900 (native is 0) | +25.7623 to +202.0377 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.988 | 11.85 | +31.9% | −0.4916 to +6.2216 | no |
| utilisation (used / allocatable) | 0.06219 | 0.07611 | +22.4% | +0.0016 to +0.0262 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.493 | 1.491 | −0.1% | −0.0321 to +0.0292 | no |
| Omni's own CPU (cores), mean | 0 | 0.07701 | +0.077 (native is 0) | +0.0716 to +0.0824 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.493 | 1.568 | +5.1% | +0.0407 to +0.1105 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.7 | 390.7 | −12.1% | −97.3959 to −10.4123 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.928 | 2.326 | +20.6% | +0.1548 to +0.6396 | yes: power given |
| pods started | 0.1 | 1.7 | +1600.0% | +0.6344 to +2.5656 | yes: power given |
| pod start wait, total (s) | 0.2 | 3.7 | +1750.0% | +1.4145 to +5.5855 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.783 | +791.7% | +0.5005 to +2.6662 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 43.21 | 47.21 | +9.3% | +3.1551 to +4.8452 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794.3 | 814 | +2.5% | +5.5857 to +33.8143 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.421 | −26.3% | −2.7582 to −0.4003 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07083 | 0.7375 | +941.2% | −0.0801 to +1.4134 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 2.4 | +500.0% | −1.2866 to +5.2866 | no |
| queue: job turnaround, submitted to done, mean (s) | 99.17 | 116.5 | +17.5% | +4.9573 to +29.7760 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*