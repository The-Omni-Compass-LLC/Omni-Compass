# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.43 | 10.5 |
| node-hours | 5.028 | 5.026 | 4.369 | 4.401 |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 525 | 524.8 | 527.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 525 | 475.5 | 480.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 365.4 | 435.7 | 399.3 | 625.1 |
| response time (ms), 95th percentile | 1244 | 1789 | 1527 | 2785 |
| response time (ms), 99th percentile | 1714 | 2622 | 2117 | 3741 |
| time over the response line (% of samples) | 19.85 | 17.5 | 23.19 | 23.1 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.2 | 14.9 | 13.7 | 16 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 139 | 54.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 40 | 24.32 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.17 | 11.38 | 11.44 | 15.25 |
| utilisation (used / allocatable) | 0.03303 | 0.03382 | 0.03867 | 0.04165 |
| CPU used (cores), mean | 1.586 | 1.623 | 1.614 | 1.742 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05223 | 0.04303 |
| CPU used with Omni's own (cores), mean | 1.586 | 1.623 | 1.666 | 1.785 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 794.6 | 780.8 | 707.9 | 661.3 |
| HPA replicas, mean | 4.064 | 4.206 | 4.606 | 4.723 |
| pods started | 0.4 | 0.5 | 2.4 | 2.6 |
| pod start wait, total (s) | 0.7 | 1.2 | 6.6 | 7.7 |
| pod start wait, mean (s) | 0.6 | 0.4833 | 1.956 | 2.017 |
| host CPU busy, the real machine under kind (%) | 48.57 | 53.97 | 53.65 | 61.68 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 800 | 884.8 | 833.4 | 985.1 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 8.651 | 9.154 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1292 | 0.8333 | 0.1292 | 3.908 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 1.6 | 0.7 | 35.4 |
| queue: job turnaround, submitted to done, mean (s) | 115.6 | 188.6 | 145 | 284.2 |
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
| worker nodes in service, mean | 12 | 10.5 | −12.5% | −2.5591 to −0.4504 | yes: GAIN |
| node-hours | 5.026 | 4.401 | −12.4% | −1.0704 to −0.1805 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525 | 527.7 | +0.5% | +1.1756 to +4.2397 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525 | 480.3 | −8.5% | −78.8008 to −10.5005 | yes: GAIN |
| response time (ms), mean | 435.7 | 625.1 | +43.5% | +73.9605 to +304.9580 | yes: LOSS |
| response time (ms), 95th percentile | 1789 | 2785 | +55.7% | +475.6330 to +1517.5530 | yes: LOSS |
| response time (ms), 99th percentile | 2622 | 3741 | +42.7% | +584.3477 to +1653.5543 | yes: LOSS |
| time over the response line (% of samples) | 17.5 | 23.1 | +32.0% | +2.8078 to +8.3807 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.9 | 16 | +7.4% | +0.0100 to +2.1900 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 54.5 | +54.500 (native is 0) | +44.3043 to +64.6957 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.38 | 15.25 | +34.1% | +1.5825 to +6.1675 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03382 | 0.04165 | +23.1% | +0.0050 to +0.0106 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.623 | 1.742 | +7.3% | +0.0525 to +0.1854 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04303 | +0.043 (native is 0) | +0.0375 to +0.0486 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.623 | 1.785 | +10.0% | +0.0926 to +0.2314 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 780.8 | 661.3 | −15.3% | −156.1624 to −82.9857 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.206 | 4.723 | +12.3% | −0.0088 to +1.0422 | no |
| pods started | 0.5 | 2.6 | +420.0% | +0.2090 to +3.9910 | yes: power given |
| pod start wait, total (s) | 1.2 | 7.7 | +541.7% | +0.7651 to +12.2349 | yes: LOSS |
| pod start wait, mean (s) | 0.4833 | 2.017 | +317.2% | +0.0672 to +2.9994 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.97 | 61.68 | +14.3% | +6.0207 to +9.3919 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 884.8 | 985.1 | +11.3% | +60.7929 to +139.8071 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.154 | −23.7% | −4.4877 to −1.2038 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8333 | 3.908 | +369.0% | −3.1333 to +9.2833 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.6 | 35.4 | +2112.5% | −40.1472 to +107.7472 | no |
| queue: job turnaround, submitted to done, mean (s) | 188.6 | 284.2 | +50.7% | +51.4824 to +139.6509 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.028 | 5.026 | −0.0% | −0.0119 to +0.0085 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 525 | +0.1% | −0.6699 to +1.6423 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 525 | +0.1% | −0.6699 to +1.6423 | no |
| response time (ms), mean | 365.4 | 435.7 | +19.2% | −6.2461 to +146.6995 | no |
| response time (ms), 95th percentile | 1244 | 1789 | +43.8% | +168.2194 to +920.7596 | yes: LOSS |
| response time (ms), 99th percentile | 1714 | 2622 | +53.0% | +367.3186 to +1448.1154 | yes: LOSS |
| time over the response line (% of samples) | 19.85 | 17.5 | −11.8% | −6.1859 to +1.4967 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.2 | 14.9 | +22.1% | +0.7037 to +4.6963 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.17 | 11.38 | +1.8% | −2.1323 to +2.5390 | no |
| utilisation (used / allocatable) | 0.03303 | 0.03382 | +2.4% | −0.0005 to +0.0021 | no |
| CPU used (cores), mean | 1.586 | 1.623 | +2.4% | −0.0255 to +0.1012 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.586 | 1.623 | +2.4% | −0.0255 to +0.1012 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 794.6 | 780.8 | −1.7% | −42.1820 to +14.6193 | no |
| HPA replicas, mean | 4.064 | 4.206 | +3.5% | −0.1985 to +0.4837 | no |
| pods started | 0.4 | 0.5 | +25.0% | −0.7564 to +0.9564 | no |
| pod start wait, total (s) | 0.7 | 1.2 | +71.4% | −1.1259 to +2.1259 | no |
| pod start wait, mean (s) | 0.6 | 0.4833 | −19.4% | −0.9273 to +0.6940 | no |
| host CPU busy, the real machine under kind (%) | 48.57 | 53.97 | +11.1% | +3.4474 to +7.3586 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 800 | 884.8 | +10.6% | +40.5038 to +129.0962 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1292 | 0.8333 | +545.2% | +0.4202 to +0.9881 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 1.6 | +128.6% | +0.3722 to +1.4278 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 115.6 | 188.6 | +63.2% | +30.2737 to +115.7930 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.43 | −13.1% | −2.2498 to −0.8857 | yes: GAIN |
| node-hours | 5.028 | 4.369 | −13.1% | −0.9496 to −0.3684 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 524.8 | +0.1% | −1.2657 to +1.8450 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 475.5 | −9.3% | −71.3420 to −26.5245 | yes: GAIN |
| response time (ms), mean | 365.4 | 399.3 | +9.3% | −14.8288 to +82.6255 | no |
| response time (ms), 95th percentile | 1244 | 1527 | +22.7% | +54.9610 to +510.9210 | yes: LOSS |
| response time (ms), 99th percentile | 1714 | 2117 | +23.5% | +100.1205 to +705.4553 | yes: LOSS |
| time over the response line (% of samples) | 19.85 | 23.19 | +16.8% | +1.4636 to +5.2167 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.2 | 13.7 | +12.3% | +0.0205 to +2.9795 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 139 | +139.000 (native is 0) | +61.6380 to +216.3620 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.17 | 11.44 | +2.4% | −1.7917 to +2.3317 | no |
| utilisation (used / allocatable) | 0.03303 | 0.03867 | +17.1% | +0.0038 to +0.0074 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.586 | 1.614 | +1.8% | −0.0209 to +0.0768 | no |
| Omni's own CPU (cores), mean | 0 | 0.05223 | +0.052 (native is 0) | +0.0487 to +0.0558 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.586 | 1.666 | +5.1% | +0.0294 to +0.1310 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 794.6 | 707.9 | −10.9% | −113.0423 to −60.4249 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.064 | 4.606 | +13.3% | +0.1131 to +0.9704 | yes: power given |
| pods started | 0.4 | 2.4 | +500.0% | +0.2479 to +3.7521 | yes: power given |
| pod start wait, total (s) | 0.7 | 6.6 | +842.9% | +0.7479 to +11.0521 | yes: LOSS |
| pod start wait, mean (s) | 0.6 | 1.956 | +226.0% | +0.1685 to +2.5434 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.57 | 53.65 | +10.5% | +3.8556 to +6.3101 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 800 | 833.4 | +4.2% | +9.6443 to +57.1557 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.651 | −27.9% | −4.7559 to −1.9416 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1292 | 0.1292 | 0.0% | raw −0.0344 to +0.0344 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 0.7 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job turnaround, submitted to done, mean (s) | 115.6 | 145 | +25.4% | +7.6822 to +51.1344 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.43 | −13.1% | −2.2498 to −0.8857 | yes: GAIN |
| node-hours | 5.026 | 4.369 | −13.1% | −0.9487 to −0.3659 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525 | 524.8 | −0.0% | −2.0804 to +1.6873 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525 | 475.5 | −9.4% | −71.6321 to −27.2068 | yes: GAIN |
| response time (ms), mean | 435.7 | 399.3 | −8.3% | −99.9226 to +27.2659 | no |
| response time (ms), 95th percentile | 1789 | 1527 | −14.6% | −577.8592 to +54.7622 | no |
| response time (ms), 99th percentile | 2622 | 2117 | −19.3% | −950.1466 to −59.7116 | yes: GAIN |
| time over the response line (% of samples) | 17.5 | 23.19 | +32.5% | +2.7765 to +8.5929 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.9 | 13.7 | −8.1% | −2.0121 to −0.3879 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 139 | +139.000 (native is 0) | +61.6380 to +216.3620 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.38 | 11.44 | +0.6% | −2.2653 to +2.3987 | no |
| utilisation (used / allocatable) | 0.03382 | 0.03867 | +14.3% | +0.0027 to +0.0070 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.623 | 1.614 | −0.6% | −0.0641 to +0.0444 | no |
| Omni's own CPU (cores), mean | 0 | 0.05223 | +0.052 (native is 0) | +0.0487 to +0.0558 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.623 | 1.666 | +2.6% | −0.0115 to +0.0963 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 780.8 | 707.9 | −9.3% | −106.9214 to −38.9830 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.206 | 4.606 | +9.5% | −0.1029 to +0.9012 | no |
| pods started | 0.5 | 2.4 | +380.0% | +0.3023 to +3.4977 | yes: power given |
| pod start wait, total (s) | 1.2 | 6.6 | +450.0% | +0.6170 to +10.1830 | yes: LOSS |
| pod start wait, mean (s) | 0.4833 | 1.956 | +304.7% | +0.5262 to +2.4190 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.97 | 53.65 | −0.6% | −1.9769 to +1.3367 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 884.8 | 833.4 | −5.8% | −86.1056 to −16.6944 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 8.651 | −27.9% | −4.7559 to −1.9416 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8333 | 0.1292 | −84.5% | −0.9874 to −0.4209 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.6 | 0.7 | −56.2% | −1.4278 to −0.3722 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 188.6 | 145 | −23.1% | −76.2576 to −10.9924 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.5 | −12.5% | −2.5591 to −0.4504 | yes: GAIN |
| node-hours | 5.028 | 4.401 | −12.5% | −1.0686 to −0.1856 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 527.7 | +0.6% | +1.3798 to +5.0079 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 480.3 | −8.4% | −78.5551 to −9.7738 | yes: GAIN |
| response time (ms), mean | 365.4 | 625.1 | +71.1% | +85.6090 to +433.7629 | yes: LOSS |
| response time (ms), 95th percentile | 1244 | 2785 | +123.8% | +802.9456 to +2279.2194 | yes: LOSS |
| response time (ms), 99th percentile | 1714 | 3741 | +118.2% | +1190.3962 to +2862.9398 | yes: LOSS |
| time over the response line (% of samples) | 19.85 | 23.1 | +16.4% | −1.4777 to +7.9770 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.2 | 16 | +31.1% | +2.0221 to +5.5779 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 54.5 | +54.500 (native is 0) | +44.3043 to +64.6957 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.17 | 15.25 | +36.5% | +0.9009 to +7.2557 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03303 | 0.04165 | +26.1% | +0.0067 to +0.0106 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.586 | 1.742 | +9.9% | +0.0510 to +0.2625 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04303 | +0.043 (native is 0) | +0.0375 to +0.0486 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.586 | 1.785 | +12.6% | +0.0893 to +0.3103 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 794.6 | 661.3 | −16.8% | −155.6781 to −111.0327 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.064 | 4.723 | +16.2% | +0.1142 to +1.2044 | yes: power given |
| pods started | 0.4 | 2.6 | +550.0% | +0.5550 to +3.8450 | yes: power given |
| pod start wait, total (s) | 0.7 | 7.7 | +1000.0% | +1.8750 to +12.1250 | yes: LOSS |
| pod start wait, mean (s) | 0.6 | 2.017 | +236.1% | +0.0083 to +2.8250 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.57 | 61.68 | +27.0% | +10.1682 to +16.0504 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 800 | 985.1 | +23.1% | +115.8801 to +254.3199 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.154 | −23.7% | −4.4877 to −1.2038 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1292 | 3.908 | +2925.8% | −2.6122 to +10.1705 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 35.4 | +4957.1% | −39.5252 to +108.9252 | no |
| queue: job turnaround, submitted to done, mean (s) | 115.6 | 284.2 | +145.9% | +93.8874 to +243.3126 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*