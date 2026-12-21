# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.101 | 4.068 |
| node-hours | 2.517 | 2.513 | 1.719 | 1.705 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.4 | 270.3 | 270.6 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 270.4 | 210.6 | 209.9 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 190.2 | 175.7 | 175.9 | 166.6 |
| response time (ms), 95th percentile | 526.9 | 521.3 | 606.9 | 649.7 |
| response time (ms), 99th percentile | 719 | 697.8 | 792.5 | 896.8 |
| time over the response line (% of samples) | 4.623 | 2.991 | 4.812 | 4.095 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 2.4 | 4.1 | 3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 179.8 | 166.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 44.44 | 93.75 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.375 | 8.172 | 8.223 | 7.813 |
| utilisation (used / allocatable) | 0.05473 | 0.05427 | 0.08131 | 0.08146 |
| CPU used (cores), mean | 1.314 | 1.303 | 1.29 | 1.294 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06984 | 0.06942 |
| CPU used with Omni's own (cores), mean | 1.314 | 1.303 | 1.36 | 1.363 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.8 | 500.6 | 389.1 | 386.6 |
| HPA replicas, mean | 2.018 | 2.079 | 2.097 | 2.222 |
| pods started | 0 | 0 | 0.7 | 0.9 |
| pod start wait, total (s) | 0 | 0 | 1.6 | 2.1 |
| pod start wait, mean (s) | 0 | 0 | 0.8667 | 0.675 |
| host CPU busy, the real machine under kind (%) | 38.09 | 37.77 | 41.22 | 41.29 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 742.4 | 740.2 | 744.7 | 752.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.079 | 2.998 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.03333 | 0.07083 | 0.04167 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.1 | 0.2 | 0.3 |
| queue: job turnaround, submitted to done, mean (s) | 47.31 | 46.01 | 49.82 | 57.34 |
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
| worker nodes in service, mean | 6 | 4.068 | −32.2% | −2.6809 to −1.1833 | yes: GAIN |
| node-hours | 2.513 | 1.705 | −32.2% | −1.1259 to −0.4912 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.6 | +0.1% | −1.2030 to +1.7242 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 209.9 | −22.4% | −84.9616 to −36.0254 | yes: GAIN |
| response time (ms), mean | 175.7 | 166.6 | −5.2% | −43.8530 to +25.6052 | no |
| response time (ms), 95th percentile | 521.3 | 649.7 | +24.6% | −115.3486 to +372.1286 | no |
| response time (ms), 99th percentile | 697.8 | 896.8 | +28.5% | −130.8909 to +528.9321 | no |
| time over the response line (% of samples) | 2.991 | 4.095 | +36.9% | −2.0811 to +4.2885 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.4 | 3 | +25.0% | −1.6163 to +2.8163 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 166.8 | +166.800 (native is 0) | +102.6978 to +230.9022 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.172 | 7.813 | −4.4% | −2.2700 to +1.5533 | no |
| utilisation (used / allocatable) | 0.05427 | 0.08146 | +50.1% | +0.0165 to +0.0379 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.303 | 1.294 | −0.7% | −0.0627 to +0.0449 | no |
| Omni's own CPU (cores), mean | 0 | 0.06942 | +0.069 (native is 0) | +0.0641 to +0.0747 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.303 | 1.363 | +4.6% | +0.0043 to +0.1167 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 500.6 | 386.6 | −22.8% | −154.5783 to −73.3793 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.079 | 2.222 | +6.8% | −0.1657 to +0.4505 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.2898 to +2.0898 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.7702 to +4.9702 | no |
| pod start wait, mean (s) | 0 | 0.675 | +0.675 (native is 0) | −0.1160 to +1.4660 | no |
| host CPU busy, the real machine under kind (%) | 37.77 | 41.29 | +9.3% | +2.3533 to +4.6955 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 740.2 | 752.2 | +1.6% | −7.5866 to +31.5866 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.998 | −50.0% | −3.9808 to −2.0239 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.04167 | +25.0% | −0.0191 to +0.0357 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.3 | +200.0% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 46.01 | 57.34 | +24.6% | −5.7341 to +28.3924 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.513 | −0.1% | −0.0139 to +0.0076 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.4 | −0.1% | −1.3363 to +0.8965 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 270.4 | −0.1% | −1.3363 to +0.8965 | no |
| response time (ms), mean | 190.2 | 175.7 | −7.6% | −28.2040 to −0.7385 | yes: GAIN |
| response time (ms), 95th percentile | 526.9 | 521.3 | −1.1% | −76.7147 to +65.4297 | no |
| response time (ms), 99th percentile | 719 | 697.8 | −2.9% | −93.4285 to +51.0647 | no |
| time over the response line (% of samples) | 4.623 | 2.991 | −35.3% | −3.8992 to +0.6360 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 2.4 | −25.0% | −2.5128 to +0.9128 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.375 | 8.172 | +10.8% | −0.6866 to +2.2799 | no |
| utilisation (used / allocatable) | 0.05473 | 0.05427 | −0.8% | −0.0017 to +0.0008 | no |
| CPU used (cores), mean | 1.314 | 1.303 | −0.8% | −0.0414 to +0.0196 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.314 | 1.303 | −0.8% | −0.0414 to +0.0196 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.8 | 500.6 | +0.8% | −7.2807 to +14.9406 | no |
| HPA replicas, mean | 2.018 | 2.079 | +3.0% | −0.0552 to +0.1772 | no |
| pods started | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, total (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pod start wait, mean (s) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| host CPU busy, the real machine under kind (%) | 38.09 | 37.77 | −0.9% | −0.6690 to +0.0197 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 742.4 | 740.2 | −0.3% | −6.8333 to +2.4333 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.03333 | ±0.0% | −0.0314 to +0.0314 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.1 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.31 | 46.01 | −2.7% | −4.3010 to +1.7093 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.101 | −31.7% | −2.6545 to −1.1441 | yes: GAIN |
| node-hours | 2.517 | 1.719 | −31.7% | −1.1122 to −0.4830 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.3 | −0.1% | −1.1836 to +0.5475 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 210.6 | −22.2% | −83.7436 to −36.2092 | yes: GAIN |
| response time (ms), mean | 190.2 | 175.9 | −7.5% | −34.2035 to +5.5860 | no |
| response time (ms), 95th percentile | 526.9 | 606.9 | +15.2% | −42.7361 to +202.7251 | no |
| response time (ms), 99th percentile | 719 | 792.5 | +10.2% | −37.6824 to +184.7288 | no |
| time over the response line (% of samples) | 4.623 | 4.812 | +4.1% | −0.2910 to +0.6701 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 4.1 | +28.1% | −0.1900 to +1.9900 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 179.8 | +179.800 (native is 0) | +111.3089 to +248.2911 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.375 | 8.223 | +11.5% | −1.3970 to +3.0937 | no |
| utilisation (used / allocatable) | 0.05473 | 0.08131 | +48.6% | +0.0148 to +0.0384 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.314 | 1.29 | −1.8% | −0.0610 to +0.0145 | no |
| Omni's own CPU (cores), mean | 0 | 0.06984 | +0.070 (native is 0) | +0.0645 to +0.0751 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.314 | 1.36 | +3.5% | +0.0074 to +0.0858 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.8 | 389.1 | −21.7% | −150.5096 to −64.8199 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.018 | 2.097 | +3.9% | −0.0737 to +0.2309 | no |
| pods started | 0 | 0.7 | +0.700 (native is 0) | −0.0578 to +1.4578 | no |
| pod start wait, total (s) | 0 | 1.6 | +1.600 (native is 0) | −0.3134 to +3.5134 | no |
| pod start wait, mean (s) | 0 | 0.8667 | +0.867 (native is 0) | −0.0126 to +1.7460 | no |
| host CPU busy, the real machine under kind (%) | 38.09 | 41.22 | +8.2% | +2.6254 to +3.6313 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 742.4 | 744.7 | +0.3% | −4.0179 to +8.6179 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.079 | −48.7% | −3.8449 to −1.9962 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.07083 | +112.5% | −0.0212 to +0.0962 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.2 | +100.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.31 | 49.82 | +5.3% | −4.1816 to +9.2066 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.101 | −31.7% | −2.6545 to −1.1441 | yes: GAIN |
| node-hours | 2.513 | 1.719 | −31.6% | −1.1176 to −0.4713 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.3 | −0.0% | −1.1640 to +0.9678 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 210.6 | −22.1% | −84.3592 to −35.1538 | yes: GAIN |
| response time (ms), mean | 175.7 | 175.9 | +0.1% | −26.0402 to +26.3652 | no |
| response time (ms), 95th percentile | 521.3 | 606.9 | +16.4% | +12.0385 to +159.2355 | yes: LOSS |
| response time (ms), 99th percentile | 697.8 | 792.5 | +13.6% | +38.4700 to +150.9402 | yes: LOSS |
| time over the response line (% of samples) | 2.991 | 4.812 | +60.9% | −0.2701 to +3.9124 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.4 | 4.1 | +70.8% | +0.1166 to +3.2834 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 179.8 | +179.800 (native is 0) | +111.3089 to +248.2911 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.172 | 8.223 | +0.6% | −1.8971 to +2.0004 | no |
| utilisation (used / allocatable) | 0.05427 | 0.08131 | +49.8% | +0.0149 to +0.0391 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.303 | 1.29 | −0.9% | −0.0415 to +0.0168 | no |
| Omni's own CPU (cores), mean | 0 | 0.06984 | +0.070 (native is 0) | +0.0645 to +0.0751 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.303 | 1.36 | +4.4% | +0.0248 to +0.0902 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 500.6 | 389.1 | −22.3% | −157.2276 to −65.7618 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.079 | 2.097 | +0.8% | −0.1881 to +0.2234 | no |
| pods started | 0 | 0.7 | +0.700 (native is 0) | −0.0578 to +1.4578 | no |
| pod start wait, total (s) | 0 | 1.6 | +1.600 (native is 0) | −0.3134 to +3.5134 | no |
| pod start wait, mean (s) | 0 | 0.8667 | +0.867 (native is 0) | −0.0126 to +1.7460 | no |
| host CPU busy, the real machine under kind (%) | 37.77 | 41.22 | +9.1% | +2.8954 to +4.0106 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 740.2 | 744.7 | +0.6% | −5.0865 to +14.0865 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.079 | −48.7% | −3.8449 to −1.9962 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.07083 | +112.5% | −0.0400 to +0.1150 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.2 | +100.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 46.01 | 49.82 | +8.3% | −4.5261 to +12.1428 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.068 | −32.2% | −2.6809 to −1.1833 | yes: GAIN |
| node-hours | 2.517 | 1.705 | −32.3% | −1.1210 to −0.5024 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.6 | +0.0% | −0.7576 to +0.8390 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 209.9 | −22.4% | −84.2323 to −37.1947 | yes: GAIN |
| response time (ms), mean | 190.2 | 166.6 | −12.4% | −48.7132 to +1.5229 | no |
| response time (ms), 95th percentile | 526.9 | 649.7 | +23.3% | −108.1193 to +353.6143 | no |
| response time (ms), 99th percentile | 719 | 896.8 | +24.7% | −142.6589 to +498.3363 | no |
| time over the response line (% of samples) | 4.623 | 4.095 | −11.4% | −3.7332 to +2.6774 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 3 | −6.3% | −1.0121 to +0.6121 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 166.8 | +166.800 (native is 0) | +102.6978 to +230.9022 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.375 | 7.813 | +5.9% | −1.8058 to +2.6824 | no |
| utilisation (used / allocatable) | 0.05473 | 0.08146 | +48.8% | +0.0160 to +0.0375 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.314 | 1.294 | −1.5% | −0.0724 to +0.0328 | no |
| Omni's own CPU (cores), mean | 0 | 0.06942 | +0.069 (native is 0) | +0.0641 to +0.0747 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.314 | 1.363 | +3.8% | −0.0051 to +0.1044 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.8 | 386.6 | −22.2% | −149.9576 to −70.3400 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.018 | 2.222 | +10.1% | −0.0527 to +0.4594 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.2898 to +2.0898 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.7702 to +4.9702 | no |
| pod start wait, mean (s) | 0 | 0.675 | +0.675 (native is 0) | −0.1160 to +1.4660 | no |
| host CPU busy, the real machine under kind (%) | 38.09 | 41.29 | +8.4% | +2.1774 to +4.2221 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 742.4 | 752.2 | +1.3% | −6.2083 to +25.8083 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.998 | −50.0% | −3.9808 to −2.0239 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.04167 | +25.0% | −0.0255 to +0.0422 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.3 | +200.0% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.31 | 57.34 | +21.2% | −4.2648 to +24.3315 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*