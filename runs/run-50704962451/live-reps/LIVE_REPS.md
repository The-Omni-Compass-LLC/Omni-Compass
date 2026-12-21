# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.545 | 4.437 |
| node-hours | 2.514 | 2.515 | 1.906 | 1.859 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.3 | 272.4 | 271.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 272.3 | 226.6 | 222.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 288 | 290.8 | 314.1 | 311.8 |
| response time (ms), 95th percentile | 950.4 | 1060 | 1070 | 1101 |
| response time (ms), 99th percentile | 1249 | 1379 | 1367 | 1449 |
| time over the response line (% of samples) | 10.17 | 8.821 | 11.14 | 10.13 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 5.2 | 5.9 | 5.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 14.4 | 16.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 74.29 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.212 | 12.66 | 10.93 | 12.73 |
| utilisation (used / allocatable) | 0.06068 | 0.06033 | 0.07807 | 0.07889 |
| CPU used (cores), mean | 1.456 | 1.448 | 1.417 | 1.4 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06039 | 0.06858 |
| CPU used with Omni's own (cores), mean | 1.456 | 1.448 | 1.477 | 1.469 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 456.7 | 385.3 | 384.5 |
| HPA replicas, mean | 2.02 | 2.025 | 2.227 | 2.221 |
| pods started | 0 | 0 | 1 | 1 |
| pod start wait, total (s) | 0 | 0 | 1.7 | 1.9 |
| pod start wait, mean (s) | 0 | 0 | 1.067 | 0.975 |
| host CPU busy, the real machine under kind (%) | 42.07 | 42.8 | 44.34 | 45.43 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 777.1 | 783.4 | 786.9 | 788.5 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.231 | 3.067 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.2625 | 0.2167 | 0.275 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.8 | 2 | 0.8 |
| queue: job turnaround, submitted to done, mean (s) | 77.75 | 90.63 | 87.15 | 95.12 |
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
| worker nodes in service, mean | 6 | 4.437 | −26.1% | −2.1821 to −0.9441 | yes: GAIN |
| node-hours | 2.515 | 1.859 | −26.1% | −0.9180 to −0.3951 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.8 | −0.2% | −1.0749 to +0.1469 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 222.8 | −18.2% | −69.4070 to −29.6252 | yes: GAIN |
| response time (ms), mean | 290.8 | 311.8 | +7.2% | −14.9164 to +56.9825 | no |
| response time (ms), 95th percentile | 1060 | 1101 | +3.9% | −128.6258 to +210.6318 | no |
| response time (ms), 99th percentile | 1379 | 1449 | +5.1% | −123.8630 to +265.0590 | no |
| time over the response line (% of samples) | 8.821 | 10.13 | +14.9% | −0.3223 to +2.9495 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.2 | 5.6 | +7.7% | −0.4396 to +1.2396 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 16.4 | +16.400 (native is 0) | +13.1273 to +19.6727 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.66 | 12.73 | +0.6% | −2.8650 to +3.0050 | no |
| utilisation (used / allocatable) | 0.06033 | 0.07889 | +30.8% | +0.0118 to +0.0254 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.448 | 1.4 | −3.3% | −0.1066 to +0.0115 | no |
| Omni's own CPU (cores), mean | 0 | 0.06858 | +0.069 (native is 0) | +0.0624 to +0.0748 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.448 | 1.469 | +1.5% | −0.0413 to +0.0834 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 456.7 | 384.5 | −15.8% | −99.9834 to −44.3264 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.025 | 2.221 | +9.7% | −0.0523 to +0.4445 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | −0.0116 to +2.0116 | no |
| pod start wait, total (s) | 0 | 1.9 | +1.900 (native is 0) | +0.0393 to +3.7607 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.975 | +0.975 (native is 0) | +0.2379 to +1.7121 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.8 | 45.43 | +6.1% | +2.1532 to +3.0946 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.4 | 788.5 | +0.7% | −3.9383 to +14.1383 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.067 | −48.9% | −4.0028 to −1.8634 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2625 | 0.275 | +4.8% | −0.0839 to +0.1089 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.8 | ±0.0% | −0.4769 to +0.4769 | no |
| queue: job turnaround, submitted to done, mean (s) | 90.63 | 95.12 | +5.0% | −3.0871 to +12.0705 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.515 | +0.0% | −0.0086 to +0.0106 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.3 | −0.0% | −1.0980 to +1.0220 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 272.3 | −0.0% | −1.0980 to +1.0220 | no |
| response time (ms), mean | 288 | 290.8 | +1.0% | −10.5936 to +16.1187 | no |
| response time (ms), 95th percentile | 950.4 | 1060 | +11.6% | −82.9909 to +302.5789 | no |
| response time (ms), 99th percentile | 1249 | 1379 | +10.4% | −32.7014 to +291.4864 | no |
| time over the response line (% of samples) | 10.17 | 8.821 | −13.2% | −3.1090 to +0.4189 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 5.2 | −5.5% | −0.8889 to +0.2889 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.212 | 12.66 | +37.4% | −1.0777 to +7.9711 | no |
| utilisation (used / allocatable) | 0.06068 | 0.06033 | −0.6% | −0.0012 to +0.0005 | no |
| CPU used (cores), mean | 1.456 | 1.448 | −0.6% | −0.0292 to +0.0124 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.456 | 1.448 | −0.6% | −0.0292 to +0.0124 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 456.7 | +0.6% | −3.1397 to +8.7923 | no |
| HPA replicas, mean | 2.02 | 2.025 | +0.3% | −0.1270 to +0.1374 | no |
| pods started | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, total (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, mean (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| host CPU busy, the real machine under kind (%) | 42.07 | 42.8 | +1.7% | +0.2647 to +1.2022 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.1 | 783.4 | +0.8% | −1.5868 to +14.1868 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.2625 | +57.5% | −0.1648 to +0.3564 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.8 | +100.0% | +0.0306 to +0.7694 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 77.75 | 90.63 | +16.6% | −2.5693 to +28.3276 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.545 | −24.2% | −1.9701 to −0.9391 | yes: GAIN |
| node-hours | 2.514 | 1.906 | −24.2% | −0.8276 to −0.3884 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.4 | +0.0% | −1.1446 to +1.2348 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 226.6 | −16.8% | −62.6496 to −28.7311 | yes: GAIN |
| response time (ms), mean | 288 | 314.1 | +9.0% | −18.0647 to +70.1139 | no |
| response time (ms), 95th percentile | 950.4 | 1070 | +12.6% | −47.7364 to +286.6974 | no |
| response time (ms), 99th percentile | 1249 | 1367 | +9.5% | −75.4704 to +311.7926 | no |
| time over the response line (% of samples) | 10.17 | 11.14 | +9.6% | −0.5571 to +2.5137 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 5.9 | +7.3% | −0.8251 to +1.6251 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 14.4 | +14.400 (native is 0) | +13.2715 to +15.5285 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.212 | 10.93 | +18.6% | −0.5245 to +3.9578 | no |
| utilisation (used / allocatable) | 0.06068 | 0.07807 | +28.7% | +0.0109 to +0.0239 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.456 | 1.417 | −2.7% | −0.0857 to +0.0071 | no |
| Omni's own CPU (cores), mean | 0 | 0.06039 | +0.060 (native is 0) | +0.0547 to +0.0661 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.456 | 1.477 | +1.4% | −0.0278 to +0.0700 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 385.3 | −15.1% | −93.7887 to −43.3652 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.02 | 2.227 | +10.3% | −0.0049 to +0.4195 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | +0.2460 to +1.7540 | yes: power given |
| pod start wait, total (s) | 0 | 1.7 | +1.700 (native is 0) | +0.4361 to +2.9639 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.067 | +1.067 (native is 0) | +0.3756 to +1.7577 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.07 | 44.34 | +5.4% | +1.3932 to +3.1387 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.1 | 786.9 | +1.3% | −6.0512 to +25.6512 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.231 | −46.1% | −3.4679 to −2.0692 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.2167 | +30.0% | −0.0904 to +0.1904 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 2 | +400.0% | −0.5112 to +3.7112 | no |
| queue: job turnaround, submitted to done, mean (s) | 77.75 | 87.15 | +12.1% | −7.9079 to +26.7079 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.545 | −24.2% | −1.9701 to −0.9391 | yes: GAIN |
| node-hours | 2.515 | 1.906 | −24.2% | −0.8244 to −0.3936 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.4 | +0.0% | −0.9268 to +1.0930 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 226.6 | −16.8% | −62.1066 to −29.1980 | yes: GAIN |
| response time (ms), mean | 290.8 | 314.1 | +8.0% | −16.0507 to +62.5748 | no |
| response time (ms), 95th percentile | 1060 | 1070 | +0.9% | −187.7207 to +207.0937 | no |
| response time (ms), 99th percentile | 1379 | 1367 | −0.8% | −189.3863 to +166.9235 | no |
| time over the response line (% of samples) | 8.821 | 11.14 | +26.3% | −0.2731 to +4.9198 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.2 | 5.9 | +13.5% | −0.2567 to +1.6567 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 14.4 | +14.400 (native is 0) | +13.2715 to +15.5285 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.66 | 10.93 | −13.7% | −5.4335 to +1.9735 | no |
| utilisation (used / allocatable) | 0.06033 | 0.07807 | +29.4% | +0.0113 to +0.0241 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.448 | 1.417 | −2.1% | −0.0738 to +0.0119 | no |
| Omni's own CPU (cores), mean | 0 | 0.06039 | +0.060 (native is 0) | +0.0547 to +0.0661 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.448 | 1.477 | +2.0% | −0.0149 to +0.0738 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 456.7 | 385.3 | −15.6% | −96.8461 to −45.9603 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.025 | 2.227 | +10.0% | +0.0040 to +0.4003 | yes: power given |
| pods started | 0 | 1 | +1.000 (native is 0) | +0.2460 to +1.7540 | yes: power given |
| pod start wait, total (s) | 0 | 1.7 | +1.700 (native is 0) | +0.4361 to +2.9639 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.067 | +1.067 (native is 0) | +0.3756 to +1.7577 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.8 | 44.34 | +3.6% | +0.9843 to +2.0807 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.4 | 786.9 | +0.4% | −7.1378 to +14.1378 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.231 | −46.1% | −3.4679 to −2.0692 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2625 | 0.2167 | −17.5% | −0.2087 to +0.1171 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 2 | +150.0% | −1.0570 to +3.4570 | no |
| queue: job turnaround, submitted to done, mean (s) | 90.63 | 87.15 | −3.8% | −11.8551 to +4.8968 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.437 | −26.1% | −2.1821 to −0.9441 | yes: GAIN |
| node-hours | 2.514 | 1.859 | −26.1% | −0.9183 to −0.3927 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.8 | −0.2% | −1.6327 to +0.6287 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 222.8 | −18.2% | −69.7229 to −29.3852 | yes: GAIN |
| response time (ms), mean | 288 | 311.8 | +8.3% | −21.1457 to +68.7368 | no |
| response time (ms), 95th percentile | 950.4 | 1101 | +15.9% | −79.6832 to +381.2772 | no |
| response time (ms), 99th percentile | 1249 | 1449 | +16.0% | −64.8075 to +464.7885 | no |
| time over the response line (% of samples) | 10.17 | 10.13 | −0.3% | −1.4820 to +1.4191 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 5.6 | +1.8% | −0.9900 to +1.1900 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 16.4 | +16.400 (native is 0) | +13.1273 to +19.6727 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.212 | 12.73 | +38.2% | −0.9258 to +7.9591 | no |
| utilisation (used / allocatable) | 0.06068 | 0.07889 | +30.0% | +0.0114 to +0.0250 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.456 | 1.4 | −3.8% | −0.1237 to +0.0118 | no |
| Omni's own CPU (cores), mean | 0 | 0.06858 | +0.069 (native is 0) | +0.0624 to +0.0748 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.456 | 1.469 | +0.9% | −0.0588 to +0.0841 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 384.5 | −15.3% | −96.8734 to −41.7839 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.02 | 2.221 | +10.0% | −0.0157 to +0.4182 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | −0.0116 to +2.0116 | no |
| pod start wait, total (s) | 0 | 1.9 | +1.900 (native is 0) | +0.0393 to +3.7607 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.975 | +0.975 (native is 0) | +0.2379 to +1.7121 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.07 | 45.43 | +8.0% | +2.6543 to +4.0605 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.1 | 788.5 | +1.5% | −4.1046 to +26.9046 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.067 | −48.9% | −4.0028 to −1.8634 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.275 | +65.0% | −0.1790 to +0.3957 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.8 | +100.0% | +0.0306 to +0.7694 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 77.75 | 95.12 | +22.3% | −3.7303 to +38.4720 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*