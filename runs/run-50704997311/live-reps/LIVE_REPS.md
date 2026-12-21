# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.544 | 4.68 |
| node-hours | 2.516 | 2.511 | 1.905 | 1.967 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 271.8 | 272.1 | 273.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 271.8 | 226.4 | 231.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 352.8 | 233.8 | 290.9 | 246.4 |
| response time (ms), 95th percentile | 1195 | 890.3 | 1123 | 1167 |
| response time (ms), 99th percentile | 1574 | 1224 | 1506 | 1626 |
| time over the response line (% of samples) | 15.56 | 6.629 | 14.53 | 8.763 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.8 | 4.1 | 7.9 | 5.8 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 139.7 | 108.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 0 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.23 | 12.39 | 9.405 | 15.24 |
| utilisation (used / allocatable) | 0.06082 | 0.05938 | 0.07945 | 0.07848 |
| CPU used (cores), mean | 1.46 | 1.425 | 1.412 | 1.435 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07002 | 0.07294 |
| CPU used with Omni's own (cores), mean | 1.46 | 1.425 | 1.482 | 1.508 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 458.8 | 465.8 | 383.3 | 386.7 |
| HPA replicas, mean | 1.923 | 2.085 | 2.377 | 2.033 |
| pods started | 0.1 | 0 | 1.7 | 0.1 |
| pod start wait, total (s) | 0.2 | 0 | 4.7 | 0.5 |
| pod start wait, mean (s) | 0.2 | 0 | 1.573 | 0.5 |
| host CPU busy, the real machine under kind (%) | 42.05 | 41.7 | 44.09 | 45.47 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 795.3 | 783.6 | 783.8 | 810.9 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.646 | 3.869 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3083 | 0.7083 | 0.05 | 0.9458 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 1.3 | 0.4 | 2 |
| queue: job turnaround, submitted to done, mean (s) | 100.1 | 92.67 | 89.81 | 119 |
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
| worker nodes in service, mean | 6 | 4.68 | −22.0% | −2.1893 to −0.4515 | yes: GAIN |
| node-hours | 2.511 | 1.967 | −21.7% | −0.9117 to −0.1778 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 273.3 | +0.5% | −0.0690 to +2.9938 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 231.7 | −14.8% | −68.4113 to −11.8264 | yes: GAIN |
| response time (ms), mean | 233.8 | 246.4 | +5.4% | −52.1078 to +77.4388 | no |
| response time (ms), 95th percentile | 890.3 | 1167 | +31.1% | −153.1552 to +706.4892 | no |
| response time (ms), 99th percentile | 1224 | 1626 | +32.9% | −275.0690 to +1079.6526 | no |
| time over the response line (% of samples) | 6.629 | 8.763 | +32.2% | −2.3865 to +6.6540 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.1 | 5.8 | +41.5% | −1.2980 to +4.6980 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 108.6 | +108.600 (native is 0) | +44.7195 to +172.4805 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.39 | 15.24 | +22.9% | −0.8642 to +6.5509 | no |
| utilisation (used / allocatable) | 0.05938 | 0.07848 | +32.2% | +0.0075 to +0.0307 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.425 | 1.435 | +0.7% | −0.0713 to +0.0913 | no |
| Omni's own CPU (cores), mean | 0 | 0.07294 | +0.073 (native is 0) | +0.0640 to +0.0819 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.425 | 1.508 | +5.8% | −0.0033 to +0.1692 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 465.8 | 386.7 | −17.0% | −124.0742 to −34.0219 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.085 | 2.033 | −2.5% | −0.2333 to +0.1285 | no |
| pods started | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0 | 0.5 | +0.500 (native is 0) | −0.6310 to +1.6310 | no |
| pod start wait, mean (s) | 0 | 0.5 | +0.500 (native is 0) | −0.6310 to +1.6310 | no |
| host CPU busy, the real machine under kind (%) | 41.7 | 45.47 | +9.0% | +1.9825 to +5.5514 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.6 | 810.9 | +3.5% | −6.1423 to +60.7423 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.869 | −35.5% | −3.2935 to −0.9691 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7083 | 0.9458 | +33.5% | −0.0227 to +0.4977 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 2 | +53.8% | −0.4209 to +1.8209 | no |
| queue: job turnaround, submitted to done, mean (s) | 92.67 | 119 | +28.5% | −4.7684 to +57.5351 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.516 | 2.511 | −0.2% | −0.0129 to +0.0033 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 271.8 | −0.4% | −2.5124 to +0.2700 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 271.8 | −0.4% | −2.5124 to +0.2700 | no |
| response time (ms), mean | 352.8 | 233.8 | −33.7% | −267.0761 to +28.9185 | no |
| response time (ms), 95th percentile | 1195 | 890.3 | −25.5% | −1007.8423 to +398.8963 | no |
| response time (ms), 99th percentile | 1574 | 1224 | −22.2% | −1199.9199 to +500.7867 | no |
| time over the response line (% of samples) | 15.56 | 6.629 | −57.4% | −17.4782 to −0.3765 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.8 | 4.1 | −47.4% | −7.6619 to +0.2619 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.23 | 12.39 | +1.3% | −8.3396 to +8.6696 | no |
| utilisation (used / allocatable) | 0.06082 | 0.05938 | −2.4% | −0.0059 to +0.0030 | no |
| CPU used (cores), mean | 1.46 | 1.425 | −2.4% | −0.1416 to +0.0725 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.46 | 1.425 | −2.4% | −0.1416 to +0.0725 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 458.8 | 465.8 | +1.5% | −18.3483 to +32.3470 | no |
| HPA replicas, mean | 1.923 | 2.085 | +8.4% | +0.0428 to +0.2821 | yes: power given |
| pods started | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| pod start wait, total (s) | 0.2 | 0 | −100.0% | −0.6524 to +0.2524 | no |
| pod start wait, mean (s) | 0.2 | 0 | −100.0% | −0.6524 to +0.2524 | no |
| host CPU busy, the real machine under kind (%) | 42.05 | 41.7 | −0.8% | −3.0217 to +2.3307 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 795.3 | 783.6 | −1.5% | −61.3302 to +37.9302 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3083 | 0.7083 | +129.7% | −0.2853 to +1.0853 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 1.3 | −38.1% | −5.6374 to +4.0374 | no |
| queue: job turnaround, submitted to done, mean (s) | 100.1 | 92.67 | −7.4% | −57.1166 to +42.3083 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.544 | −24.3% | −2.2791 to −0.6321 | yes: GAIN |
| node-hours | 2.516 | 1.905 | −24.3% | −0.9584 to −0.2639 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 272.1 | −0.3% | −2.2148 to +0.5175 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 226.4 | −17.0% | −72.7272 to −20.3243 | yes: GAIN |
| response time (ms), mean | 352.8 | 290.9 | −17.6% | −191.6792 to +67.8183 | no |
| response time (ms), 95th percentile | 1195 | 1123 | −6.0% | −646.9737 to +503.1927 | no |
| response time (ms), 99th percentile | 1574 | 1506 | −4.3% | −753.1623 to +618.5363 | no |
| time over the response line (% of samples) | 15.56 | 14.53 | −6.6% | −4.6167 to +2.5645 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.8 | 7.9 | +1.3% | −1.2676 to +1.4676 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 139.7 | +139.700 (native is 0) | +45.0557 to +234.3443 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.23 | 9.405 | −23.1% | −10.7902 to +5.1402 | no |
| utilisation (used / allocatable) | 0.06082 | 0.07945 | +30.6% | +0.0052 to +0.0321 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.46 | 1.412 | −3.2% | −0.1460 to +0.0512 | no |
| Omni's own CPU (cores), mean | 0 | 0.07002 | +0.070 (native is 0) | +0.0631 to +0.0769 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.46 | 1.482 | +1.6% | −0.0788 to +0.1241 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 458.8 | 383.3 | −16.5% | −132.3009 to −18.7693 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.923 | 2.377 | +23.6% | +0.2049 to +0.7027 | yes: power given |
| pods started | 0.1 | 1.7 | +1600.0% | +0.2428 to +2.9572 | yes: power given |
| pod start wait, total (s) | 0.2 | 4.7 | +2250.0% | +0.3943 to +8.6057 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.573 | +686.7% | +0.3165 to +2.4301 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.05 | 44.09 | +4.9% | −0.8465 to +4.9251 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 795.3 | 783.8 | −1.4% | −63.4979 to +40.4979 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.646 | −39.2% | −3.4464 to −1.2617 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3083 | 0.05 | −83.8% | −0.9070 to +0.3904 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 0.4 | −81.0% | −6.3117 to +2.9117 | no |
| queue: job turnaround, submitted to done, mean (s) | 100.1 | 89.81 | −10.3% | −55.5100 to +34.9850 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.544 | −24.3% | −2.2791 to −0.6321 | yes: GAIN |
| node-hours | 2.511 | 1.905 | −24.1% | −0.9552 to −0.2576 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272.1 | +0.1% | −0.6453 to +1.1904 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 226.4 | −16.7% | −71.9364 to −18.8727 | yes: GAIN |
| response time (ms), mean | 233.8 | 290.9 | +24.4% | +12.0318 to +102.2649 | yes: LOSS |
| response time (ms), 95th percentile | 890.3 | 1123 | +26.1% | +68.4129 to +396.7521 | yes: LOSS |
| response time (ms), 99th percentile | 1224 | 1506 | +23.1% | +96.8843 to +467.6229 | yes: LOSS |
| time over the response line (% of samples) | 6.629 | 14.53 | +119.2% | +1.8874 to +13.9152 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.1 | 7.9 | +92.7% | +0.6224 to +6.9776 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 139.7 | +139.700 (native is 0) | +45.0557 to +234.3443 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.39 | 9.405 | −24.1% | −4.4870 to −1.4930 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05938 | 0.07945 | +33.8% | +0.0079 to +0.0322 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.425 | 1.412 | −0.9% | −0.0407 to +0.0150 | no |
| Omni's own CPU (cores), mean | 0 | 0.07002 | +0.070 (native is 0) | +0.0631 to +0.0769 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.425 | 1.482 | +4.0% | +0.0251 to +0.0893 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 465.8 | 383.3 | −17.7% | −130.7214 to −34.3475 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.085 | 2.377 | +14.0% | +0.0709 to +0.5118 | yes: power given |
| pods started | 0 | 1.7 | +1.700 (native is 0) | +0.3919 to +3.0081 | yes: power given |
| pod start wait, total (s) | 0 | 4.7 | +4.700 (native is 0) | +0.6953 to +8.7047 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.573 | +1.573 (native is 0) | +0.5688 to +2.5779 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.7 | 44.09 | +5.7% | +1.8788 to +2.8908 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.6 | 783.8 | +0.0% | −4.3089 to +4.7089 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.646 | −39.2% | −3.4464 to −1.2617 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7083 | 0.05 | −92.9% | −0.7585 to −0.5582 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 0.4 | −69.2% | −1.4278 to −0.3722 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 92.67 | 89.81 | −3.1% | −9.0811 to +3.3645 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.68 | −22.0% | −2.1893 to −0.4515 | yes: GAIN |
| node-hours | 2.516 | 1.967 | −21.8% | −0.9166 to −0.1825 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 273.3 | +0.1% | −0.6570 to +1.3394 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 231.7 | −15.1% | −69.0761 to −13.4039 | yes: GAIN |
| response time (ms), mean | 352.8 | 246.4 | −30.2% | −196.3142 to −16.5124 | yes: GAIN |
| response time (ms), 95th percentile | 1195 | 1167 | −2.3% | −385.0489 to +329.4369 | no |
| response time (ms), 99th percentile | 1574 | 1626 | +3.4% | −268.0832 to +373.5336 | no |
| time over the response line (% of samples) | 15.56 | 8.763 | −43.7% | −12.2745 to −1.3127 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.8 | 5.8 | −25.6% | −3.5816 to −0.4184 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 108.6 | +108.600 (native is 0) | +44.7195 to +172.4805 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.23 | 15.24 | +24.6% | −4.9645 to +10.9812 | no |
| utilisation (used / allocatable) | 0.06082 | 0.07848 | +29.1% | +0.0049 to +0.0304 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.46 | 1.435 | −1.7% | −0.0786 to +0.0295 | no |
| Omni's own CPU (cores), mean | 0 | 0.07294 | +0.073 (native is 0) | +0.0640 to +0.0819 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.46 | 1.508 | +3.3% | −0.0108 to +0.1076 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 458.8 | 386.7 | −15.7% | −123.8672 to −20.2301 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.923 | 2.033 | +5.7% | −0.0115 to +0.2317 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.2 | 0.5 | +150.0% | −0.9639 to +1.5639 | no |
| pod start wait, mean (s) | 0.2 | 0.5 | +150.0% | −0.9639 to +1.5639 | no |
| host CPU busy, the real machine under kind (%) | 42.05 | 45.47 | +8.1% | +1.9141 to +4.9289 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 795.3 | 810.9 | +2.0% | −8.8956 to +40.0956 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.869 | −35.5% | −3.2935 to −0.9691 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.3083 | 0.9458 | +206.8% | −0.1199 to +1.3949 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 2 | −4.8% | −5.0265 to +4.8265 | no |
| queue: job turnaround, submitted to done, mean (s) | 100.1 | 119.1 | +19.0% | −9.8058 to +47.7641 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*