# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.518 | 1.516 | 1.508 | 1.512 |
| energy, parked workers still on at idle power (Wh, declared model) | 159.2 | 160 | 158.3 | 159.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.2 | 160 | 158.3 | 159.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 132.2 | 136.3 | 131.7 | 136.9 |
| response time (ms), 95th percentile | 269.4 | 279.5 | 265.5 | 275.6 |
| response time (ms), 99th percentile | 382.9 | 378 | 370.2 | 367.1 |
| time over the response line (% of samples) | 0.3555 | 0.2308 | 0.3429 | 0.2184 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0 | 0.1 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 5.9 | 5.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.24 | 0.05333 | 0.4883 | 0.215 |
| utilisation (used / allocatable) | 0.03727 | 0.04159 | 0.0381 | 0.04249 |
| CPU used (cores), mean | 0.8944 | 0.9982 | 0.9144 | 1.02 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.0298 | 0.04713 |
| CPU used with Omni's own (cores), mean | 0.8944 | 0.9982 | 0.9442 | 1.067 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 704 | 635.3 | 690.2 | 623.7 |
| HPA replicas, mean | 8.973 | 8.906 | 9.946 | 9.811 |
| pods started | 4.9 | 4.8 | 6.6 | 6.9 |
| pod start wait, total (s) | 6.8 | 6.8 | 9.5 | 11.1 |
| pod start wait, mean (s) | 1.395 | 1.415 | 1.383 | 1.552 |
| host CPU busy, the real machine under kind (%) | 27.26 | 31.04 | 28.74 | 33.23 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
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
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.512 | −0.3% | −0.0124 to +0.0037 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 160 | 159.7 | −0.2% | −1.1185 to +0.5887 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160 | 159.7 | −0.2% | −1.1185 to +0.5887 | no |
| response time (ms), mean | 136.3 | 136.9 | +0.4% | −3.4324 to +4.6011 | no |
| response time (ms), 95th percentile | 279.5 | 275.6 | −1.4% | −12.3269 to +4.4949 | no |
| response time (ms), 99th percentile | 378 | 367.1 | −2.9% | −32.3294 to +10.4616 | no |
| time over the response line (% of samples) | 0.2308 | 0.2184 | −5.4% | −0.0642 to +0.0394 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.3023 to +7.4977 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.215 | +303.1% | −0.0801 to +0.4034 | no |
| utilisation (used / allocatable) | 0.04159 | 0.04249 | +2.2% | +0.0002 to +0.0016 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.9982 | 1.02 | +2.2% | +0.0055 to +0.0376 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04713 | +0.047 (native is 0) | +0.0413 to +0.0530 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9982 | 1.067 | +6.9% | +0.0474 to +0.0900 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 635.3 | 623.7 | −1.8% | −20.2270 to −3.0777 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.906 | 9.811 | +10.2% | +0.0230 to +1.7889 | yes: power given |
| pods started | 4.8 | 6.9 | +43.8% | +0.5751 to +3.6249 | yes: power given |
| pod start wait, total (s) | 6.8 | 11.1 | +63.2% | +0.2529 to +8.3471 | yes: LOSS |
| pod start wait, mean (s) | 1.415 | 1.552 | +9.7% | −0.1415 to +0.4155 | no |
| host CPU busy, the real machine under kind (%) | 31.04 | 33.23 | +7.0% | +1.4939 to +2.8800 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw +0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.518 | 1.516 | −0.1% | −0.0116 to +0.0072 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.2 | 160 | +0.5% | −0.1594 to +1.6792 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.2 | 160 | +0.5% | −0.1594 to +1.6792 | no |
| response time (ms), mean | 132.2 | 136.3 | +3.1% | +0.2966 to +7.9598 | yes: LOSS |
| response time (ms), 95th percentile | 269.4 | 279.5 | +3.8% | +0.8696 to +19.4064 | yes: LOSS |
| response time (ms), 99th percentile | 382.9 | 378 | −1.3% | −27.3775 to +17.6689 | no |
| time over the response line (% of samples) | 0.3555 | 0.2308 | −35.1% | −0.2779 to +0.0286 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.24 | 0.05333 | −77.8% | −0.4572 to +0.0838 | no |
| utilisation (used / allocatable) | 0.03727 | 0.04159 | +11.6% | +0.0035 to +0.0051 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8944 | 0.9982 | +11.6% | +0.0852 to +0.1224 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.8944 | 0.9982 | +11.6% | +0.0852 to +0.1224 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 704 | 635.3 | −9.7% | −78.2566 to −59.0174 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.973 | 8.906 | −0.7% | −0.2342 to +0.1002 | no |
| pods started | 4.9 | 4.8 | −2.0% | −1.0204 to +0.8204 | no |
| pod start wait, total (s) | 6.8 | 6.8 | ±0.0% | −2.0511 to +2.0511 | no |
| pod start wait, mean (s) | 1.395 | 1.415 | +1.4% | −0.2563 to +0.2963 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 31.04 | +13.9% | +3.3089 to +4.2575 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.518 | 1.508 | −0.7% | −0.0201 to −0.0003 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 159.2 | 158.3 | −0.6% | −1.7406 to −0.0223 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.2 | 158.3 | −0.6% | −1.7406 to −0.0223 | yes: GAIN |
| response time (ms), mean | 132.2 | 131.7 | −0.4% | −2.6452 to +1.6037 | no |
| response time (ms), 95th percentile | 269.4 | 265.5 | −1.5% | −15.1724 to +7.3144 | no |
| response time (ms), 99th percentile | 382.9 | 370.2 | −3.3% | −30.5279 to +5.1109 | no |
| time over the response line (% of samples) | 0.3555 | 0.3429 | −3.5% | −0.1209 to +0.0959 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.0393 to +7.7607 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.24 | 0.4883 | +103.5% | +0.0200 to +0.4766 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03727 | 0.0381 | +2.2% | −0.0001 to +0.0018 | no |
| CPU used (cores), mean | 0.8944 | 0.9144 | +2.2% | −0.0020 to +0.0420 | no |
| Omni's own CPU (cores), mean | 0 | 0.0298 | +0.030 (native is 0) | +0.0266 to +0.0330 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8944 | 0.9442 | +5.6% | +0.0256 to +0.0740 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 704 | 690.2 | −2.0% | −29.2393 to +1.6160 | no |
| HPA replicas, mean | 8.973 | 9.946 | +10.8% | +0.0189 to +1.9277 | yes: power given |
| pods started | 4.9 | 6.6 | +34.7% | −0.4072 to +3.8072 | no |
| pod start wait, total (s) | 6.8 | 9.5 | +39.7% | −0.5875 to +5.9875 | no |
| pod start wait, mean (s) | 1.395 | 1.383 | −0.9% | −0.2660 to +0.2419 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 28.74 | +5.4% | +0.8601 to +2.1071 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.508 | −0.5% | −0.0139 to −0.0021 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 160 | 158.3 | −1.0% | −2.2409 to −1.0419 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160 | 158.3 | −1.0% | −2.2409 to −1.0419 | yes: GAIN |
| response time (ms), mean | 136.3 | 131.7 | −3.4% | −7.6292 to −1.6687 | yes: GAIN |
| response time (ms), 95th percentile | 279.5 | 265.5 | −5.0% | −25.0550 to −3.0790 | yes: GAIN |
| response time (ms), 99th percentile | 378 | 370.2 | −2.1% | −32.6699 to +16.9615 | no |
| time over the response line (% of samples) | 0.2308 | 0.3429 | +48.6% | −0.0323 to +0.2566 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.0393 to +7.7607 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.4883 | +815.6% | +0.2028 to +0.6672 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.04159 | 0.0381 | −8.4% | −0.0041 to −0.0029 | yes, down (shown, not judged) |
| CPU used (cores), mean | 0.9982 | 0.9144 | −8.4% | −0.0977 to −0.0698 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0298 | +0.030 (native is 0) | +0.0266 to +0.0330 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9982 | 0.9442 | −5.4% | −0.0685 to −0.0395 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 635.3 | 690.2 | +8.6% | +45.0752 to +64.5754 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.906 | 9.946 | +11.7% | +0.0537 to +2.0270 | yes: power given |
| pods started | 4.8 | 6.6 | +37.5% | −0.1604 to +3.7604 | no |
| pod start wait, total (s) | 6.8 | 9.5 | +39.7% | −0.8051 to +6.2051 | no |
| pod start wait, mean (s) | 1.415 | 1.383 | −2.3% | −0.2853 to +0.2212 | no |
| host CPU busy, the real machine under kind (%) | 31.04 | 28.74 | −7.4% | −2.5134 to −2.0858 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw +0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.518 | 1.512 | −0.4% | −0.0139 to +0.0009 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.2 | 159.7 | +0.3% | −0.1880 to +1.1780 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.2 | 159.7 | +0.3% | −0.1880 to +1.1780 | no |
| response time (ms), mean | 132.2 | 136.9 | +3.6% | +2.6801 to +6.7450 | yes: LOSS |
| response time (ms), 95th percentile | 269.4 | 275.6 | +2.3% | −0.1968 to +12.6408 | no |
| response time (ms), 99th percentile | 382.9 | 367.1 | −4.1% | −36.1159 to +4.5395 | no |
| time over the response line (% of samples) | 0.3555 | 0.2184 | −38.6% | −0.2942 to +0.0200 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.3023 to +7.4977 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.24 | 0.215 | −10.4% | −0.4120 to +0.3620 | no |
| utilisation (used / allocatable) | 0.03727 | 0.04249 | +14.0% | +0.0039 to +0.0066 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8944 | 1.02 | +14.0% | +0.0934 to +0.1573 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04713 | +0.047 (native is 0) | +0.0413 to +0.0530 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8944 | 1.067 | +19.3% | +0.1355 to +0.2094 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 704 | 623.7 | −11.4% | −96.1673 to −64.4114 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.973 | 9.811 | +9.4% | +0.0140 to +1.6639 | yes: power given |
| pods started | 4.9 | 6.9 | +40.8% | +0.0925 to +3.9075 | yes: power given |
| pod start wait, total (s) | 6.8 | 11.1 | +63.2% | −0.2622 to +8.8622 | no |
| pod start wait, mean (s) | 1.395 | 1.552 | +11.3% | −0.1323 to +0.4463 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 33.23 | +21.9% | +4.9715 to +6.9687 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*