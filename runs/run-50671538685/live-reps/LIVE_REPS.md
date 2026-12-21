# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.547 | 9.766 |
| node-hours | 5.027 | 5.03 | 3.999 | 4.093 |
| energy, parked workers still on at idle power (Wh, declared model) | 523.9 | 525.1 | 524.7 | 526.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.9 | 525.1 | 447.6 | 456.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 391.7 | 487 | 490.9 | 689.5 |
| response time (ms), 95th percentile | 1300 | 1795 | 1766 | 2796 |
| response time (ms), 99th percentile | 1718 | 2505 | 2319 | 3719 |
| time over the response line (% of samples) | 15.62 | 16.12 | 21.52 | 21.89 |
| failed requests (%) | 0 | 0.008475 | 0 | 0.04356 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 12.1 | 11.8 | 14.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 206.2 | 75.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 45.55 | 60.22 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.68 | 11.29 | 12.56 | 14.01 |
| utilisation (used / allocatable) | 0.03223 | 0.03341 | 0.0414 | 0.04365 |
| CPU used (cores), mean | 1.547 | 1.604 | 1.586 | 1.704 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.0551 | 0.04079 |
| CPU used with Omni's own (cores), mean | 1.547 | 1.604 | 1.641 | 1.745 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 833.3 | 811.4 | 686.8 | 653.8 |
| HPA replicas, mean | 4.04 | 3.934 | 4.547 | 4.554 |
| pods started | 0.4 | 0.3 | 1.9 | 2.4 |
| pod start wait, total (s) | 1.2 | 1 | 5.2 | 7.2 |
| pod start wait, mean (s) | 1.2 | 0.65 | 2.008 | 2.103 |
| host CPU busy, the real machine under kind (%) | 47.71 | 53.35 | 53.67 | 60.54 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 815 | 893.5 | 859.6 | 987.3 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 7.389 | 8.108 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07917 | 3.471 | 0.1333 | 7.721 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 33.9 | 0.7 | 65.9 |
| queue: job turnaround, submitted to done, mean (s) | 125.5 | 195 | 167.5 | 285.4 |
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
| worker nodes in service, mean | 12 | 9.766 | −18.6% | −3.8111 to −0.6569 | yes: GAIN |
| node-hours | 5.03 | 4.093 | −18.6% | −1.6058 to −0.2676 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.1 | 526.7 | +0.3% | −0.8014 to +3.9156 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.1 | 456.6 | −13.1% | −119.8755 to −17.2145 | yes: GAIN |
| response time (ms), mean | 487 | 689.5 | +41.6% | +70.6342 to +334.3813 | yes: LOSS |
| response time (ms), 95th percentile | 1795 | 2796 | +55.8% | +457.7875 to +1544.3975 | yes: LOSS |
| response time (ms), 99th percentile | 2505 | 3719 | +48.5% | +510.6739 to +1917.6115 | yes: LOSS |
| time over the response line (% of samples) | 16.12 | 21.89 | +35.8% | +3.3738 to +8.1547 | yes: LOSS |
| failed requests (%) | 0.008475 | 0.04356 | +414.0% | −0.0213 to +0.0914 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.1 | 14.2 | +17.4% | +1.1198 to +3.0802 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 75.4 | +75.400 (native is 0) | +17.4104 to +133.3896 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.29 | 14.02 | +24.1% | +0.9288 to +4.5212 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03341 | 0.04365 | +30.6% | +0.0057 to +0.0148 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.604 | 1.704 | +6.2% | +0.0109 to +0.1889 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04079 | +0.041 (native is 0) | +0.0329 to +0.0487 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.604 | 1.745 | +8.8% | +0.0458 to +0.2356 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 811.4 | 653.8 | −19.4% | −224.7669 to −90.4263 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.934 | 4.554 | +15.8% | +0.0751 to +1.1648 | yes: power given |
| pods started | 0.3 | 2.4 | +700.0% | +0.4327 to +3.7673 | yes: power given |
| pod start wait, total (s) | 1 | 7.2 | +620.0% | +1.0220 to +11.3780 | yes: LOSS |
| pod start wait, mean (s) | 0.65 | 2.103 | +223.6% | −0.1240 to +3.0306 | no |
| host CPU busy, the real machine under kind (%) | 53.35 | 60.54 | +13.5% | +4.9240 to +9.4498 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 893.5 | 987.3 | +10.5% | +48.5841 to +139.0159 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.108 | −32.4% | −6.0983 to −1.6850 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 3.471 | 7.721 | +122.4% | −2.1876 to +10.6876 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 33.9 | 65.9 | +94.4% | −40.1425 to +104.1425 | no |
| queue: job turnaround, submitted to done, mean (s) | 195 | 285.4 | +46.4% | +46.1711 to +134.7039 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.027 | 5.03 | +0.1% | −0.0163 to +0.0223 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 523.9 | 525.1 | +0.2% | −0.8440 to +3.4030 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.9 | 525.1 | +0.2% | −0.8440 to +3.4030 | no |
| response time (ms), mean | 391.7 | 487 | +24.3% | +6.3854 to +184.2222 | yes: LOSS |
| response time (ms), 95th percentile | 1300 | 1795 | +38.1% | +149.7321 to +840.3099 | yes: LOSS |
| response time (ms), 99th percentile | 1718 | 2505 | +45.8% | +327.3148 to +1245.1110 | yes: LOSS |
| time over the response line (% of samples) | 15.62 | 16.12 | +3.2% | −2.3249 to +3.3186 | no |
| failed requests (%) | 0 | 0.008475 | +0.008 (native is 0) | −0.0107 to +0.0276 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 12.1 | +31.5% | +1.1014 to +4.6986 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.68 | 11.29 | +5.7% | −1.3462 to +2.5729 | no |
| utilisation (used / allocatable) | 0.03223 | 0.03341 | +3.7% | +0.0002 to +0.0021 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.547 | 1.604 | +3.7% | +0.0118 to +0.1020 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.547 | 1.604 | +3.7% | +0.0118 to +0.1020 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 833.3 | 811.4 | −2.6% | −37.0464 to −6.7485 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.04 | 3.934 | −2.6% | −0.3544 to +0.1438 | no |
| pods started | 0.4 | 0.3 | −25.0% | −0.7263 to +0.5263 | no |
| pod start wait, total (s) | 1.2 | 1 | −16.7% | −2.3004 to +1.9004 | no |
| pod start wait, mean (s) | 1.2 | 0.65 | −45.8% | −2.0242 to +0.9242 | no |
| host CPU busy, the real machine under kind (%) | 47.71 | 53.35 | +11.8% | +4.2435 to +7.0370 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 815 | 893.5 | +9.6% | +29.6466 to +127.3534 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07917 | 3.471 | +4284.2% | −3.0183 to +9.8016 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 33.9 | +5550.0% | −39.5147 to +106.1147 | no |
| queue: job turnaround, submitted to done, mean (s) | 125.5 | 195 | +55.4% | +28.2126 to +110.7874 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.547 | −20.4% | −3.7200 to −1.1857 | yes: GAIN |
| node-hours | 5.027 | 3.999 | −20.4% | −1.5633 to −0.4922 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.9 | 524.7 | +0.2% | −1.0592 to +2.6492 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.9 | 447.6 | −14.6% | −117.1827 to −35.2898 | yes: GAIN |
| response time (ms), mean | 391.7 | 490.9 | +25.3% | +7.8273 to +190.6540 | yes: LOSS |
| response time (ms), 95th percentile | 1300 | 1766 | +35.9% | +226.6292 to +705.7958 | yes: LOSS |
| response time (ms), 99th percentile | 1718 | 2319 | +35.0% | +264.4479 to +937.2849 | yes: LOSS |
| time over the response line (% of samples) | 15.62 | 21.52 | +37.8% | +2.3146 to +9.4855 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 11.8 | +28.3% | +0.2590 to +4.9410 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.2 | +206.200 (native is 0) | +113.1882 to +299.2118 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.68 | 12.56 | +17.6% | −0.5760 to +4.3426 | no |
| utilisation (used / allocatable) | 0.03223 | 0.0414 | +28.5% | +0.0054 to +0.0129 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.547 | 1.586 | +2.5% | −0.0146 to +0.0922 | no |
| Omni's own CPU (cores), mean | 0 | 0.0551 | +0.055 (native is 0) | +0.0507 to +0.0595 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.547 | 1.641 | +6.1% | +0.0392 to +0.1486 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 833.3 | 686.8 | −17.6% | −216.5624 to −76.4990 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.04 | 4.547 | +12.6% | +0.2235 to +0.7909 | yes: power given |
| pods started | 0.4 | 1.9 | +375.0% | +0.3690 to +2.6310 | yes: power given |
| pod start wait, total (s) | 1.2 | 5.2 | +333.3% | +0.4155 to +7.5845 | yes: LOSS |
| pod start wait, mean (s) | 1.2 | 2.008 | +67.4% | −0.4640 to +2.0806 | no |
| host CPU busy, the real machine under kind (%) | 47.71 | 53.67 | +12.5% | +4.7294 to +7.1778 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 815 | 859.6 | +5.5% | +15.5124 to +73.6876 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 7.389 | −38.4% | −6.3436 to −2.8790 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07917 | 0.1333 | +68.4% | −0.0325 to +0.1408 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.7 | +16.7% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 125.5 | 167.5 | +33.5% | +16.7545 to +67.3371 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.547 | −20.4% | −3.7200 to −1.1857 | yes: GAIN |
| node-hours | 5.03 | 3.999 | −20.5% | −1.5631 to −0.4984 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.1 | 524.7 | −0.1% | −2.3530 to +1.3840 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.1 | 447.6 | −14.8% | −117.6562 to −37.3753 | yes: GAIN |
| response time (ms), mean | 487 | 490.9 | +0.8% | −52.0134 to +59.8871 | no |
| response time (ms), 95th percentile | 1795 | 1766 | −1.6% | −230.4190 to +172.8020 | no |
| response time (ms), 99th percentile | 2505 | 2319 | −7.4% | −482.4571 to +111.7641 | no |
| time over the response line (% of samples) | 16.12 | 21.52 | +33.5% | +1.8512 to +8.9553 | yes: LOSS |
| failed requests (%) | 0.008475 | 0 | −100.0% | −0.0276 to +0.0107 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.1 | 11.8 | −2.5% | −1.2567 to +0.6567 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.2 | +206.200 (native is 0) | +113.1882 to +299.2118 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.29 | 12.56 | +11.2% | −1.2167 to +3.7567 | no |
| utilisation (used / allocatable) | 0.03341 | 0.0414 | +23.9% | +0.0037 to +0.0123 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.604 | 1.586 | −1.1% | −0.0510 to +0.0148 | no |
| Omni's own CPU (cores), mean | 0 | 0.0551 | +0.055 (native is 0) | +0.0507 to +0.0595 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.604 | 1.641 | +2.3% | +0.0041 to +0.0699 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 811.4 | 686.8 | −15.4% | −200.9088 to −48.3578 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.934 | 4.547 | +15.6% | +0.3900 to +0.8350 | yes: power given |
| pods started | 0.3 | 1.9 | +533.3% | +0.4222 to +2.7778 | yes: power given |
| pod start wait, total (s) | 1 | 5.2 | +420.0% | +0.0729 to +8.3271 | yes: LOSS |
| pod start wait, mean (s) | 0.65 | 2.008 | +209.0% | +0.0786 to +2.6381 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.35 | 53.67 | +0.6% | −0.6561 to +1.2828 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 893.5 | 859.6 | −3.8% | −60.7798 to −7.0202 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 7.389 | −38.4% | −6.3436 to −2.8790 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 3.471 | 0.1333 | −96.2% | −9.7292 to +3.0542 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 33.9 | 0.7 | −97.9% | −106.0395 to +39.6395 | no |
| queue: job turnaround, submitted to done, mean (s) | 195 | 167.5 | −14.1% | −54.3600 to −0.5484 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.766 | −18.6% | −3.8111 to −0.6569 | yes: GAIN |
| node-hours | 5.027 | 4.093 | −18.6% | −1.6001 to −0.2673 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.9 | 526.7 | +0.5% | +0.0521 to +5.6211 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.9 | 456.6 | −12.8% | −118.8045 to −15.7265 | yes: GAIN |
| response time (ms), mean | 391.7 | 689.5 | +76.0% | +91.4197 to +504.2035 | yes: LOSS |
| response time (ms), 95th percentile | 1300 | 2796 | +115.1% | +763.3271 to +2228.8999 | yes: LOSS |
| response time (ms), 99th percentile | 1718 | 3719 | +116.4% | +1006.4946 to +2994.2166 | yes: LOSS |
| time over the response line (% of samples) | 15.62 | 21.89 | +40.1% | +2.3818 to +10.1404 | yes: LOSS |
| failed requests (%) | 0 | 0.04356 | +0.044 (native is 0) | −0.0142 to +0.1013 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.2 | 14.2 | +54.3% | +2.4766 to +7.5234 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 75.4 | +75.400 (native is 0) | +17.4104 to +133.3896 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.68 | 14.02 | +31.3% | +1.1970 to +5.4797 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03223 | 0.04365 | +35.4% | +0.0074 to +0.0154 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.547 | 1.704 | +10.1% | +0.0504 to +0.2632 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04079 | +0.041 (native is 0) | +0.0329 to +0.0487 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.547 | 1.745 | +12.8% | +0.0840 to +0.3112 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 833.3 | 653.8 | −21.5% | −240.4887 to −118.4993 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.04 | 4.554 | +12.7% | +0.0291 to +1.0002 | yes: power given |
| pods started | 0.4 | 2.4 | +500.0% | +0.4184 to +3.5816 | yes: power given |
| pod start wait, total (s) | 1.2 | 7.2 | +500.0% | +1.2672 to +10.7328 | yes: LOSS |
| pod start wait, mean (s) | 1.2 | 2.103 | +75.3% | −0.4898 to +2.2965 | no |
| host CPU busy, the real machine under kind (%) | 47.71 | 60.54 | +26.9% | +9.8060 to +15.8483 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 815 | 987.3 | +21.1% | +91.0602 to +253.5398 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.108 | −32.4% | −6.0983 to −1.6850 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.07917 | 7.721 | +9652.6% | −3.0237 to +18.3070 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 65.9 | +10883.3% | −30.7248 to +161.3248 | no |
| queue: job turnaround, submitted to done, mean (s) | 125.5 | 285.4 | +127.4% | +83.4369 to +236.4381 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*