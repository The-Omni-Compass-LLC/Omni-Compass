# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 8.833 | 6.133 |
| node-hours | 5.023 | 5.029 | 3.695 | 2.569 |
| energy, parked workers still on at idle power (Wh, declared model) | 522.3 | 504.5 | 522.7 | 504.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 522.3 | 504.5 | 423.4 | 320 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 334.4 | 105.4 | 409.7 | 63.22 |
| response time (ms), 95th percentile | 1119 | 147.9 | 1524 | 82.3 |
| response time (ms), 99th percentile | 1527 | 172.5 | 1998 | 109.3 |
| time over the response line (% of samples) | 11.8 | 0 | 16.18 | 0 |
| failed requests (%) | 0 | 0 | 0.007547 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.1 | 0 | 9.3 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 220.7 | 31.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 56.05 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.067 | 0 | 11.54 | 0.025 |
| utilisation (used / allocatable) | 0.03053 | 0.005578 | 0.04188 | 0.008928 |
| CPU used (cores), mean | 1.466 | 0.2678 | 1.484 | 0.2192 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05756 | 0.02937 |
| CPU used with Omni's own (cores), mean | 1.466 | 0.2678 | 1.541 | 0.2485 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 881.4 | 4596 | 698.7 | 3574 |
| HPA replicas, mean | 3.974 | 4.056 | 4.386 | 4.319 |
| pods started | 0 | 0.1 | 2 | 0.9 |
| pod start wait, total (s) | 0 | 0.2 | 6.1 | 1.3 |
| pod start wait, mean (s) | 0 | 0.2 | 1.847 | 0.48 |
| host CPU busy, the real machine under kind (%) | 45.48 | 14.81 | 51.45 | 17.33 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 794 | 1506 | 831.9 | 1505 |
| batch: worker machines in service after the queue finished, mean | 12 | nan | 6.735 | nan |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 1160 | 0.1 | 1159 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1476 | 0.4 | 1475 |
| queue: job turnaround, submitted to done, mean (s) | 103.3 | 1160 | 138.1 | 1159 |
| queue: jobs unfinished at the window's end | 0 | 24 | 0 | 24 |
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
| worker nodes in service, mean | 12 | 6.133 | −48.9% | −5.8983 to −5.8353 | yes: GAIN |
| node-hours | 5.029 | 2.569 | −48.9% | −2.4731 to −2.4477 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.5 | 504.3 | −0.0% | −1.5521 to +1.1860 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.5 | 320 | −36.6% | −185.6169 to −183.3075 | yes: GAIN |
| response time (ms), mean | 105.4 | 63.22 | −40.0% | −51.8824 to −32.4316 | yes: GAIN |
| response time (ms), 95th percentile | 147.9 | 82.3 | −44.4% | −78.0082 to −53.2638 | yes: GAIN |
| response time (ms), 99th percentile | 172.5 | 109.3 | −36.6% | −72.3006 to −54.0516 | yes: GAIN |
| time over the response line (% of samples) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 31.4 | +31.400 (native is 0) | +29.6093 to +33.1907 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0 | 0.025 | +0.025 (native is 0) | −0.0315 to +0.0815 | no |
| utilisation (used / allocatable) | 0.005578 | 0.008928 | +60.1% | +0.0029 to +0.0038 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2678 | 0.2192 | −18.2% | −0.0541 to −0.0431 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02937 | +0.029 (native is 0) | +0.0261 to +0.0327 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2678 | 0.2485 | −7.2% | −0.0230 to −0.0154 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4596 | 3574 | −22.2% | −1130.8007 to −913.2786 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.056 | 4.319 | +6.5% | −0.0492 to +0.5758 | no |
| pods started | 0.1 | 0.9 | +800.0% | −0.3583 to +1.9583 | no |
| pod start wait, total (s) | 0.2 | 1.3 | +550.0% | −0.9635 to +3.1635 | no |
| pod start wait, mean (s) | 0.2 | 0.48 | +140.0% | −0.2769 to +0.8369 | no |
| host CPU busy, the real machine under kind (%) | 14.81 | 17.33 | +17.0% | +2.2349 to +2.8025 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1506 | 1505 | −0.1% | −6.0374 to +3.6374 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 1159 | −0.1% | −6.1060 to +3.3226 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 1475 | −0.1% | −6.0748 to +3.2748 | no |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 1159 | −0.1% | −6.1060 to +3.3226 | no |
| queue: jobs unfinished at the window's end | 24 | 24 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.023 | 5.029 | +0.1% | −0.0091 to +0.0211 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 522.3 | 504.5 | −3.4% | −20.9989 to −14.5446 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 522.3 | 504.5 | −3.4% | −20.9989 to −14.5446 | yes: GAIN |
| response time (ms), mean | 334.4 | 105.4 | −68.5% | −462.1771 to +4.1498 | no |
| response time (ms), 95th percentile | 1119 | 147.9 | −86.8% | −1980.8631 to +37.8961 | no |
| response time (ms), 99th percentile | 1527 | 172.5 | −88.7% | −2649.4633 to −59.9179 | yes: GAIN |
| time over the response line (% of samples) | 11.8 | 0 | −100.0% | −22.5297 to −1.0759 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.1 | 0 | −100.0% | −12.1518 to −2.0482 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.067 | 0 | −100.0% | −12.4876 to −3.6458 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03053 | 0.005578 | −81.7% | −0.0289 to −0.0210 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.466 | 0.2678 | −81.7% | −1.3880 to −1.0078 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.466 | 0.2678 | −81.7% | −1.3880 to −1.0078 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 881.4 | 4596 | +421.5% | +3311.6980 to +4118.4857 | yes, up (shown, not judged) |
| HPA replicas, mean | 3.974 | 4.056 | +2.0% | −0.1164 to +0.2785 | no |
| pods started | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| pod start wait, mean (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| host CPU busy, the real machine under kind (%) | 45.48 | 14.81 | −67.4% | −35.7481 to −25.5881 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794 | 1506 | +89.7% | +624.9793 to +800.0207 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 1160 | +1856120.0% | +1156.9636 to +1163.1864 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1476 | +368950.0% | +1472.4653 to +1479.1347 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 103.3 | 1160 | +1023.2% | +967.9046 to +1145.7954 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 8.833 | −26.4% | −4.7312 to −1.6027 | yes: GAIN |
| node-hours | 5.023 | 3.695 | −26.4% | −1.9842 to −0.6714 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 522.3 | 522.7 | +0.1% | −1.5496 to +2.4806 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 522.3 | 423.4 | −18.9% | −148.9756 to −48.7642 | yes: GAIN |
| response time (ms), mean | 334.4 | 409.7 | +22.5% | −18.2378 to +168.7681 | no |
| response time (ms), 95th percentile | 1119 | 1524 | +36.1% | +93.2082 to +715.5158 | yes: LOSS |
| response time (ms), 99th percentile | 1527 | 1998 | +30.8% | +121.5373 to +819.8169 | yes: LOSS |
| time over the response line (% of samples) | 11.8 | 16.18 | +37.1% | +1.0887 to +7.6733 | yes: LOSS |
| failed requests (%) | 0 | 0.007547 | +0.008 (native is 0) | −0.0095 to +0.0246 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.1 | 9.3 | +31.0% | +0.6256 to +3.7744 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 220.7 | +220.700 (native is 0) | +120.1095 to +321.2905 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.067 | 11.53 | +43.0% | +0.8168 to +6.1199 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03053 | 0.04188 | +37.2% | +0.0071 to +0.0156 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.466 | 1.484 | +1.2% | −0.0582 to +0.0945 | no |
| Omni's own CPU (cores), mean | 0 | 0.05756 | +0.058 (native is 0) | +0.0524 to +0.0628 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.466 | 1.541 | +5.2% | −0.0026 to +0.1540 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 881.4 | 698.7 | −20.7% | −255.8783 to −109.4892 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.974 | 4.386 | +10.4% | +0.1091 to +0.7139 | yes: power given |
| pods started | 0 | 2 | +2.000 (native is 0) | +0.6097 to +3.3903 | yes: power given |
| pod start wait, total (s) | 0 | 6.1 | +6.100 (native is 0) | +1.1162 to +11.0838 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.847 | +1.847 (native is 0) | +0.7486 to +2.9447 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 45.48 | 51.45 | +13.1% | +4.3503 to +7.5935 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794 | 831.9 | +4.8% | +0.1707 to +75.6293 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 6.735 | −43.9% | −7.5041 to −3.0263 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 0.1 | +60.0% | −0.0079 to +0.0829 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.4 | ±0.0% | −0.3372 to +0.3372 | no |
| queue: job turnaround, submitted to done, mean (s) | 103.3 | 138.1 | +33.7% | +3.0613 to +66.5887 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 8.833 | −26.4% | −4.7312 to −1.6027 | yes: GAIN |
| node-hours | 5.029 | 3.695 | −26.5% | −1.9857 to −0.6820 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.5 | 522.7 | +3.6% | +14.1439 to +22.3306 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.5 | 423.4 | −16.1% | −133.6987 to −28.4977 | yes: GAIN |
| response time (ms), mean | 105.4 | 409.7 | +288.8% | −18.3935 to +626.9512 | no |
| response time (ms), 95th percentile | 147.9 | 1524 | +930.0% | +74.9891 to +2676.7019 | yes: LOSS |
| response time (ms), 99th percentile | 172.5 | 1998 | +1058.0% | +216.5521 to +3434.1833 | yes: LOSS |
| time over the response line (% of samples) | 0 | 16.18 | +16.184 (native is 0) | +4.0547 to +28.3128 | yes: LOSS |
| failed requests (%) | 0 | 0.007547 | +0.008 (native is 0) | −0.0095 to +0.0246 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 9.3 | +9.300 (native is 0) | +3.6672 to +14.9328 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 220.7 | +220.700 (native is 0) | +120.1095 to +321.2905 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0 | 11.54 | +11.535 (native is 0) | +7.4123 to +15.6577 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.005578 | 0.04188 | +650.8% | +0.0343 to +0.0383 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2678 | 1.484 | +454.1% | +0.9538 to +1.4783 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05756 | +0.058 (native is 0) | +0.0524 to +0.0628 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2678 | 1.541 | +475.6% | +1.0097 to +1.5375 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4596 | 698.7 | −84.8% | −4368.7968 to −3426.7545 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.056 | 4.386 | +8.1% | −0.0160 to +0.6768 | no |
| pods started | 0.1 | 2 | +1900.0% | +0.4129 to +3.3871 | yes: power given |
| pod start wait, total (s) | 0.2 | 6.1 | +2950.0% | +0.7590 to +11.0410 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.847 | +823.3% | +0.2937 to +2.9996 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 14.81 | 51.45 | +247.3% | +30.1008 to +43.1791 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1506 | 831.9 | −44.8% | −797.1185 to −552.0815 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 0.1 | −100.0% | −1163.1403 to −1156.9347 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 0.4 | −100.0% | −1478.9776 to −1472.6224 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 138.1 | −88.1% | −1138.6953 to −905.3547 | yes: GAIN |
| queue: jobs unfinished at the window's end | 24 | 0 | −100.0% | −24.0000 to −24.0000 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 6.133 | −48.9% | −5.8983 to −5.8353 | yes: GAIN |
| node-hours | 5.023 | 2.569 | −48.9% | −2.4724 to −2.4364 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 522.3 | 504.3 | −3.4% | −21.0565 to −14.8531 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 522.3 | 320 | −38.7% | −205.1442 to −199.3238 | yes: GAIN |
| response time (ms), mean | 334.4 | 63.22 | −81.1% | −512.4839 to −29.8574 | yes: GAIN |
| response time (ms), 95th percentile | 1119 | 82.3 | −92.6% | −2053.9948 to −20.2442 | yes: GAIN |
| response time (ms), 99th percentile | 1527 | 109.3 | −92.8% | −2714.6091 to −121.1243 | yes: GAIN |
| time over the response line (% of samples) | 11.8 | 0 | −100.0% | −22.5297 to −1.0759 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.1 | 0 | −100.0% | −12.1518 to −2.0482 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 31.4 | +31.400 (native is 0) | +29.6093 to +33.1907 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.067 | 0.025 | −99.7% | −12.4810 to −3.6023 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03053 | 0.008928 | −70.8% | −0.0252 to −0.0180 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.466 | 0.2192 | −85.0% | −1.4409 to −1.0521 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02937 | +0.029 (native is 0) | +0.0261 to +0.0327 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.466 | 0.2485 | −83.0% | −1.4085 to −1.0257 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 881.4 | 3574 | +305.5% | +2380.0332 to +3006.0712 | yes, up (shown, not judged) |
| HPA replicas, mean | 3.974 | 4.319 | +8.7% | +0.0374 to +0.6514 | yes: power given |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.2410 to +2.0410 | no |
| pod start wait, total (s) | 0 | 1.3 | +1.300 (native is 0) | −0.6963 to +3.2963 | no |
| pod start wait, mean (s) | 0 | 0.48 | +0.480 (native is 0) | +0.0070 to +0.9530 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 45.48 | 17.33 | −61.9% | −33.0536 to −23.2452 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 794 | 1505 | +89.6% | +625.0587 to +797.5413 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 1159 | +1853893.3% | +1155.1139 to +1162.2528 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1475 | +368600.0% | +1471.0415 to +1477.7585 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 103.3 | 1159 | +1021.9% | +967.6951 to +1143.2216 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*