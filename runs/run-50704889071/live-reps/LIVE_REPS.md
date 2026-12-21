# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.613 | 4.375 |
| node-hours | 2.513 | 2.515 | 1.935 | 1.832 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.3 | 272.9 | 271.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 272.3 | 229.2 | 220.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 301.5 | 321.2 | 332.8 | 293.1 |
| response time (ms), 95th percentile | 991 | 1083 | 1280 | 1124 |
| response time (ms), 99th percentile | 1312 | 1384 | 1650 | 1419 |
| time over the response line (% of samples) | 11 | 11.53 | 14.6 | 11.28 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6 | 7.6 | 6.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 145.4 | 136.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 75 | 70 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.3 | 10.26 | 14.56 | 11.17 |
| utilisation (used / allocatable) | 0.05973 | 0.05962 | 0.08065 | 0.08147 |
| CPU used (cores), mean | 1.433 | 1.431 | 1.448 | 1.4 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07554 | 0.0789 |
| CPU used with Omni's own (cores), mean | 1.433 | 1.431 | 1.523 | 1.479 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 463.2 | 466.1 | 380.9 | 379 |
| HPA replicas, mean | 2.012 | 1.949 | 2.184 | 2.256 |
| pods started | 0.1 | 0.1 | 1.1 | 1.1 |
| pod start wait, total (s) | 0.2 | 0.2 | 2.3 | 2 |
| pod start wait, mean (s) | 0.2 | 0.2 | 1.017 | 1.3 |
| host CPU busy, the real machine under kind (%) | 41.42 | 42.23 | 45.61 | 45.22 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 781.9 | 788 | 808.6 | 792 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.801 | 3.374 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2875 | 1.117 | 0.3042 | 1.596 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.6 | 6.1 | 1.8 | 8.5 |
| queue: job turnaround, submitted to done, mean (s) | 84.77 | 91.13 | 112.1 | 92.53 |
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
| worker nodes in service, mean | 6 | 4.375 | −27.1% | −2.4102 to −0.8403 | yes: GAIN |
| node-hours | 2.515 | 1.832 | −27.2% | −1.0142 to −0.3515 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.7 | −0.2% | −1.6816 to +0.5069 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 220.7 | −18.9% | −76.6988 to −26.4801 | yes: GAIN |
| response time (ms), mean | 321.2 | 293.1 | −8.7% | −37.9455 to −18.1619 | yes: GAIN |
| response time (ms), 95th percentile | 1083 | 1124 | +3.8% | −10.3169 to +93.2379 | no |
| response time (ms), 99th percentile | 1384 | 1419 | +2.5% | −25.5596 to +94.9210 | no |
| time over the response line (% of samples) | 11.53 | 11.28 | −2.1% | −1.1220 to +0.6341 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6 | 6.3 | +5.0% | −0.3786 to +0.9786 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 136.9 | +136.900 (native is 0) | +50.5840 to +223.2160 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.26 | 11.17 | +8.9% | −0.7936 to +2.6136 | no |
| utilisation (used / allocatable) | 0.05962 | 0.08147 | +36.6% | +0.0099 to +0.0338 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.431 | 1.4 | −2.2% | −0.0622 to −0.0001 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0789 | +0.079 (native is 0) | +0.0725 to +0.0853 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.431 | 1.479 | +3.3% | +0.0151 to +0.0805 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 466.1 | 379 | −18.7% | −136.4668 to −37.6771 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.949 | 2.256 | +15.8% | +0.0132 to +0.6017 | yes: power given |
| pods started | 0.1 | 1.1 | +1000.0% | +0.3256 to +1.6744 | yes: power given |
| pod start wait, total (s) | 0.2 | 2 | +900.0% | +0.3379 to +3.2621 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.3 | +550.0% | +0.1796 to +2.0204 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.23 | 45.22 | +7.1% | +2.5685 to +3.4072 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 788 | 792 | +0.5% | −1.8502 to +9.8502 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.374 | −43.8% | −3.7129 to −1.5395 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1.117 | 1.596 | +42.9% | −0.5384 to +1.4967 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 6.1 | 8.5 | +39.3% | −2.7933 to +7.5933 | no |
| queue: job turnaround, submitted to done, mean (s) | 91.13 | 92.53 | +1.5% | −4.2005 to +7.0005 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw +0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.513 | 2.515 | +0.1% | −0.0074 to +0.0101 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.3 | +0.1% | −0.7295 to +1.0280 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 272.3 | +0.1% | −0.7295 to +1.0280 | no |
| response time (ms), mean | 301.5 | 321.2 | +6.5% | −1.8223 to +41.2904 | no |
| response time (ms), 95th percentile | 991 | 1083 | +9.3% | −1.0114 to +184.5544 | no |
| response time (ms), 99th percentile | 1312 | 1384 | +5.5% | −67.6131 to +212.2527 | no |
| time over the response line (% of samples) | 11 | 11.53 | +4.8% | −0.6436 to +1.6998 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6 | +9.1% | −1.1259 to +2.1259 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.3 | 10.26 | −9.3% | −4.5274 to +2.4340 | no |
| utilisation (used / allocatable) | 0.05973 | 0.05962 | −0.2% | −0.0013 to +0.0011 | no |
| CPU used (cores), mean | 1.433 | 1.431 | −0.2% | −0.0320 to +0.0269 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.433 | 1.431 | −0.2% | −0.0320 to +0.0269 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 463.2 | 466.1 | +0.6% | −7.6540 to +13.3598 | no |
| HPA replicas, mean | 2.012 | 1.949 | −3.1% | −0.2108 to +0.0853 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.2 | 0.2 | ±0.0% | −0.6744 to +0.6744 | no |
| pod start wait, mean (s) | 0.2 | 0.2 | ±0.0% | −0.6744 to +0.6744 | no |
| host CPU busy, the real machine under kind (%) | 41.42 | 42.23 | +2.0% | +0.2894 to +1.3372 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 781.9 | 788 | +0.8% | −1.2911 to +13.4911 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2875 | 1.117 | +288.4% | −0.6749 to +2.3332 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.6 | 6.1 | +134.6% | −3.9203 to +10.9203 | no |
| queue: job turnaround, submitted to done, mean (s) | 84.77 | 91.13 | +7.5% | +0.3417 to +12.3749 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.613 | −23.1% | −2.2971 to −0.4778 | yes: GAIN |
| node-hours | 2.513 | 1.935 | −23.0% | −0.9600 to −0.1968 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.9 | +0.2% | −1.3362 to +2.6920 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 229.2 | −15.8% | −72.2240 to −13.6328 | yes: GAIN |
| response time (ms), mean | 301.5 | 332.8 | +10.4% | −74.0555 to +136.7673 | no |
| response time (ms), 95th percentile | 991 | 1280 | +29.1% | −115.5384 to +693.2534 | no |
| response time (ms), 99th percentile | 1312 | 1650 | +25.8% | −171.7297 to +847.4731 | no |
| time over the response line (% of samples) | 11 | 14.6 | +32.7% | −4.2555 to +11.4543 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 7.6 | +38.2% | −0.4558 to +4.6558 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.4 | +145.400 (native is 0) | +59.8038 to +230.9962 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.3 | 14.56 | +28.8% | −2.8305 to +9.3438 | no |
| utilisation (used / allocatable) | 0.05973 | 0.08065 | +35.0% | +0.0078 to +0.0340 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.433 | 1.448 | +1.0% | −0.0900 to +0.1180 | no |
| Omni's own CPU (cores), mean | 0 | 0.07554 | +0.076 (native is 0) | +0.0684 to +0.0827 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.433 | 1.523 | +6.2% | −0.0141 to +0.1932 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 463.2 | 380.9 | −17.8% | −131.8110 to −32.9581 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.012 | 2.184 | +8.6% | −0.0227 to +0.3678 | no |
| pods started | 0.1 | 1.1 | +1000.0% | +0.0463 to +1.9537 | yes: power given |
| pod start wait, total (s) | 0.2 | 2.3 | +1050.0% | −0.0446 to +4.2446 | no |
| pod start wait, mean (s) | 0.2 | 1.017 | +408.3% | −0.2142 to +1.8475 | no |
| host CPU busy, the real machine under kind (%) | 41.42 | 45.61 | +10.1% | +1.7828 to +6.5981 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 781.9 | 808.6 | +3.4% | −21.9608 to +75.3608 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.801 | −36.7% | −3.5057 to −0.8933 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2875 | 0.3042 | +5.8% | −0.2751 to +0.3084 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.6 | 1.8 | −30.8% | −4.1855 to +2.5855 | no |
| queue: job turnaround, submitted to done, mean (s) | 84.77 | 112.1 | +32.2% | −19.8872 to +74.4788 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.613 | −23.1% | −2.2971 to −0.4778 | yes: GAIN |
| node-hours | 2.515 | 1.935 | −23.1% | −0.9629 to −0.1966 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.9 | +0.2% | −1.1248 to +2.1821 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 229.2 | −15.8% | −72.3386 to −13.8166 | yes: GAIN |
| response time (ms), mean | 321.2 | 332.8 | +3.6% | −88.3032 to +111.5469 | no |
| response time (ms), 95th percentile | 1083 | 1280 | +18.2% | −177.3179 to +571.4899 | no |
| response time (ms), 99th percentile | 1384 | 1650 | +19.2% | −175.5087 to +706.6125 | no |
| time over the response line (% of samples) | 11.53 | 14.6 | +26.6% | −3.7150 to +9.8576 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6 | 7.6 | +26.7% | +0.2854 to +2.9146 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.4 | +145.400 (native is 0) | +59.8038 to +230.9962 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.26 | 14.56 | +41.9% | −1.2424 to +9.8490 | no |
| utilisation (used / allocatable) | 0.05962 | 0.08065 | +35.3% | +0.0073 to +0.0347 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.431 | 1.448 | +1.2% | −0.0744 to +0.1075 | no |
| Omni's own CPU (cores), mean | 0 | 0.07554 | +0.076 (native is 0) | +0.0684 to +0.0827 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.431 | 1.523 | +6.4% | +0.0021 to +0.1822 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 466.1 | 380.9 | −18.3% | −139.5363 to −30.9387 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.949 | 2.184 | +12.1% | +0.0253 to +0.4452 | yes: power given |
| pods started | 0.1 | 1.1 | +1000.0% | +0.0463 to +1.9537 | yes: power given |
| pod start wait, total (s) | 0.2 | 2.3 | +1050.0% | −0.0446 to +4.2446 | no |
| pod start wait, mean (s) | 0.2 | 1.017 | +408.3% | −0.2142 to +1.8475 | no |
| host CPU busy, the real machine under kind (%) | 42.23 | 45.61 | +8.0% | +1.0517 to +5.7025 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 788 | 808.6 | +2.6% | −25.2990 to +66.4990 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.801 | −36.7% | −3.5057 to −0.8933 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1.117 | 0.3042 | −72.8% | −2.5173 to +0.8923 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 6.1 | 1.8 | −70.5% | −14.8885 to +6.2885 | no |
| queue: job turnaround, submitted to done, mean (s) | 91.13 | 112.1 | +23.0% | −22.7971 to +64.6721 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.375 | −27.1% | −2.4102 to −0.8403 | yes: GAIN |
| node-hours | 2.513 | 1.832 | −27.1% | −1.0099 to −0.3532 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 271.7 | −0.2% | −1.1681 to +0.2919 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 220.7 | −18.9% | −76.4620 to −26.4184 | yes: GAIN |
| response time (ms), mean | 301.5 | 293.1 | −2.8% | −23.6247 to +6.9854 | no |
| response time (ms), 95th percentile | 991 | 1124 | +13.4% | +17.2890 to +249.1750 | yes: LOSS |
| response time (ms), 99th percentile | 1312 | 1419 | +8.2% | −49.2902 to +263.2912 | no |
| time over the response line (% of samples) | 11 | 11.28 | +2.6% | −0.2606 to +0.8289 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6.3 | +14.5% | −0.2556 to +1.8556 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 136.9 | +136.900 (native is 0) | +50.5840 to +223.2160 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.3 | 11.17 | −1.2% | −3.4918 to +3.2185 | no |
| utilisation (used / allocatable) | 0.05973 | 0.08147 | +36.4% | +0.0107 to +0.0328 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.433 | 1.4 | −2.4% | −0.0692 to +0.0018 | no |
| Omni's own CPU (cores), mean | 0 | 0.0789 | +0.079 (native is 0) | +0.0725 to +0.0853 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.433 | 1.479 | +3.2% | +0.0072 to +0.0832 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 463.2 | 379 | −18.2% | −125.8891 to −42.5490 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.012 | 2.256 | +12.2% | +0.0288 to +0.4606 | yes: power given |
| pods started | 0.1 | 1.1 | +1000.0% | +0.4160 to +1.5840 | yes: power given |
| pod start wait, total (s) | 0.2 | 2 | +900.0% | +0.6919 to +2.9081 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.3 | +550.0% | +0.3128 to +1.8872 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.42 | 45.22 | +9.2% | +3.3176 to +4.2847 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 781.9 | 792 | +1.3% | +0.6317 to +19.5683 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.374 | −43.8% | −3.7129 to −1.5395 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2875 | 1.596 | +455.1% | −1.2094 to +3.8261 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.6 | 8.5 | +226.9% | −6.6963 to +18.4963 | no |
| queue: job turnaround, submitted to done, mean (s) | 84.77 | 92.53 | +9.2% | +0.0860 to +15.4307 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*