# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.37 | 11.42 |
| node-hours | 5.029 | 5.033 | 4.351 | 4.787 |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 527.6 | 527.6 | 529.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 527.6 | 476.2 | 511.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 536.5 | 719.6 | 617.6 | 1005 |
| response time (ms), 95th percentile | 1897 | 2355 | 2357 | 3421 |
| response time (ms), 99th percentile | 2483 | 3113 | 3026 | 4311 |
| time over the response line (% of samples) | 23.89 | 32.68 | 27.71 | 40.05 |
| failed requests (%) | 0 | 0.009569 | 0 | 0.01036 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.2 | 14.7 | 14.2 | 17.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 145.5 | 70.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 21.33 | 11.75 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.38 | 15.27 | 15.53 | 19.15 |
| utilisation (used / allocatable) | 0.03474 | 0.03659 | 0.04106 | 0.04141 |
| CPU used (cores), mean | 1.668 | 1.756 | 1.709 | 1.895 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05454 | 0.05558 |
| CPU used with Omni's own (cores), mean | 1.668 | 1.756 | 1.764 | 1.95 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 768.9 | 737.6 | 674.7 | 651 |
| HPA replicas, mean | 4.211 | 4.082 | 4.619 | 4.461 |
| pods started | 0.1 | 0.1 | 2.4 | 2 |
| pod start wait, total (s) | 0.1 | 0.3 | 7.3 | 7.1 |
| pod start wait, mean (s) | 0.1 | 0.3 | 2.019 | 1.764 |
| host CPU busy, the real machine under kind (%) | 51.29 | 57.11 | 56.89 | 65.75 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 861.7 | 960.6 | 903.5 | 1069 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 8.78 | 10.69 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1042 | 16.35 | 0.1417 | 20.42 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 108.9 | 1 | 87.7 |
| queue: job turnaround, submitted to done, mean (s) | 173.4 | 232 | 210.2 | 338.2 |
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
| worker nodes in service, mean | 12 | 11.42 | −4.9% | −1.3595 to +0.1920 | no |
| node-hours | 5.033 | 4.787 | −4.9% | −0.5714 to +0.0796 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 527.6 | 529.7 | +0.4% | +0.3355 to +3.8839 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 527.6 | 511.3 | −3.1% | −40.6795 to +8.1655 | no |
| response time (ms), mean | 719.6 | 1005 | +39.6% | +184.8074 to +385.2446 | yes: LOSS |
| response time (ms), 95th percentile | 2355 | 3421 | +45.3% | +812.4704 to +1321.0176 | yes: LOSS |
| response time (ms), 99th percentile | 3113 | 4311 | +38.5% | +882.1372 to +1512.8954 | yes: LOSS |
| time over the response line (% of samples) | 32.68 | 40.05 | +22.5% | +4.4116 to +10.3163 | yes: LOSS |
| failed requests (%) | 0.009569 | 0.01036 | +8.3% | −0.0010 to +0.0026 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.7 | 17.6 | +19.7% | +0.8365 to +4.9635 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 70.6 | +70.600 (native is 0) | +39.4986 to +101.7014 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 15.27 | 19.15 | +25.4% | +0.6075 to +7.1625 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03659 | 0.04141 | +13.2% | +0.0020 to +0.0077 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.756 | 1.895 | +7.9% | +0.0751 to +0.2021 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05558 | +0.056 (native is 0) | +0.0504 to +0.0608 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.756 | 1.95 | +11.1% | +0.1340 to +0.2543 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 737.6 | 651 | −11.7% | −140.8939 to −32.2135 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.082 | 4.461 | +9.3% | −0.0496 to +0.8084 | no |
| pods started | 0.1 | 2 | +1900.0% | +0.1014 to +3.6986 | yes: power given |
| pod start wait, total (s) | 0.3 | 7.1 | +2266.7% | +0.0409 to +13.5591 | yes: LOSS |
| pod start wait, mean (s) | 0.3 | 1.764 | +488.1% | +0.1159 to +2.8124 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 57.11 | 65.75 | +15.1% | +7.2910 to +9.9979 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 960.6 | 1069 | +11.3% | +74.0520 to +143.1480 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 10.69 | −10.9% | −2.8025 to +0.1768 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 16.35 | 20.42 | +24.9% | −11.5613 to +19.7030 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 108.9 | 87.7 | −19.5% | −100.2527 to +57.8527 | no |
| queue: job turnaround, submitted to done, mean (s) | 232 | 338.2 | +45.7% | +67.9491 to +144.3426 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.029 | 5.033 | +0.1% | −0.0172 to +0.0246 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 527.6 | +0.3% | −0.1641 to +3.5552 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 527.6 | +0.3% | −0.1641 to +3.5552 | no |
| response time (ms), mean | 536.5 | 719.6 | +34.1% | +64.2739 to +301.9447 | yes: LOSS |
| response time (ms), 95th percentile | 1897 | 2355 | +24.1% | +249.7771 to +665.7189 | yes: LOSS |
| response time (ms), 99th percentile | 2483 | 3113 | +25.4% | +307.0573 to +952.8163 | yes: LOSS |
| time over the response line (% of samples) | 23.89 | 32.68 | +36.8% | +4.7852 to +12.8042 | yes: LOSS |
| failed requests (%) | 0 | 0.009569 | +0.010 (native is 0) | −0.0121 to +0.0312 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.2 | 14.7 | +11.4% | +0.8048 to +2.1952 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.38 | 15.27 | +23.4% | +0.8585 to +4.9215 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03474 | 0.03659 | +5.3% | +0.0008 to +0.0029 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.668 | 1.756 | +5.3% | +0.0392 to +0.1380 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.668 | 1.756 | +5.3% | +0.0392 to +0.1380 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 768.9 | 737.6 | −4.1% | −47.8965 to −14.8053 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.211 | 4.082 | −3.1% | −0.3302 to +0.0727 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.1 | 0.3 | +200.0% | −0.5388 to +0.9388 | no |
| pod start wait, mean (s) | 0.1 | 0.3 | +200.0% | −0.5388 to +0.9388 | no |
| host CPU busy, the real machine under kind (%) | 51.29 | 57.11 | +11.3% | +3.9381 to +7.7027 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 861.7 | 960.6 | +11.5% | +48.0037 to +149.7963 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1042 | 16.35 | +15592.0% | −2.4556 to +34.9389 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 108.9 | +15457.1% | −15.7778 to +232.1778 | no |
| queue: job turnaround, submitted to done, mean (s) | 173.4 | 232 | +33.8% | +28.6683 to +88.5901 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.37 | −13.6% | −2.7141 to −0.5482 | yes: GAIN |
| node-hours | 5.029 | 4.351 | −13.5% | −1.1290 to −0.2262 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 527.6 | +0.3% | −0.0361 to +3.4638 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 476.2 | −9.4% | −83.9646 to −15.2952 | yes: GAIN |
| response time (ms), mean | 536.5 | 617.6 | +15.1% | +10.0088 to +152.1162 | yes: LOSS |
| response time (ms), 95th percentile | 1897 | 2357 | +24.2% | +190.2897 to +729.4193 | yes: LOSS |
| response time (ms), 99th percentile | 2483 | 3026 | +21.8% | +297.6509 to +787.2087 | yes: LOSS |
| time over the response line (% of samples) | 23.89 | 27.71 | +16.0% | +2.0917 to +5.5617 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.2 | 14.2 | +7.6% | +0.1740 to +1.8260 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.5 | +145.500 (native is 0) | +65.9459 to +225.0541 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.38 | 15.53 | +25.5% | +1.1407 to +5.1659 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03474 | 0.04106 | +18.2% | +0.0035 to +0.0092 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.668 | 1.709 | +2.5% | −0.0173 to +0.1009 | no |
| Omni's own CPU (cores), mean | 0 | 0.05454 | +0.055 (native is 0) | +0.0487 to +0.0604 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.668 | 1.764 | +5.8% | +0.0322 to +0.1605 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 768.9 | 674.7 | −12.2% | −138.8146 to −49.5698 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.211 | 4.619 | +9.7% | −0.0062 to +0.8220 | no |
| pods started | 0.1 | 2.4 | +2300.0% | +0.9076 to +3.6924 | yes: power given |
| pod start wait, total (s) | 0.1 | 7.3 | +7200.0% | +1.6922 to +12.7078 | yes: LOSS |
| pod start wait, mean (s) | 0.1 | 2.019 | +1919.0% | +0.9279 to +2.9102 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 51.29 | 56.89 | +10.9% | +4.0766 to +7.1224 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 861.7 | 903.5 | +4.9% | +12.7386 to +70.8614 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.78 | −26.8% | −5.0873 to −1.3519 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1042 | 0.1417 | +36.0% | −0.0212 to +0.0962 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 1 | +42.9% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 173.4 | 210.2 | +21.2% | +14.7976 to +58.8440 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.37 | −13.6% | −2.7141 to −0.5482 | yes: GAIN |
| node-hours | 5.033 | 4.351 | −13.5% | −1.1391 to −0.2234 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 527.6 | 527.6 | +0.0% | −1.1454 to +1.1819 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 527.6 | 476.2 | −9.7% | −85.6485 to −17.0024 | yes: GAIN |
| response time (ms), mean | 719.6 | 617.6 | −14.2% | −181.8016 to −22.2920 | yes: GAIN |
| response time (ms), 95th percentile | 2355 | 2357 | +0.1% | −281.5209 to +285.7339 | no |
| response time (ms), 99th percentile | 3113 | 3026 | −2.8% | −488.5218 to +313.5078 | no |
| time over the response line (% of samples) | 32.68 | 27.71 | −15.2% | −8.6373 to −1.2987 | yes: GAIN |
| failed requests (%) | 0.009569 | 0 | −100.0% | −0.0312 to +0.0121 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.7 | 14.2 | −3.4% | −1.6802 to +0.6802 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.5 | +145.500 (native is 0) | +65.9459 to +225.0541 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 15.27 | 15.53 | +1.7% | −1.1045 to +1.6312 | no |
| utilisation (used / allocatable) | 0.03659 | 0.04106 | +12.2% | +0.0008 to +0.0082 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.756 | 1.709 | −2.7% | −0.0714 to −0.0222 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05454 | +0.055 (native is 0) | +0.0487 to +0.0604 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.756 | 1.764 | +0.4% | −0.0203 to +0.0358 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 737.6 | 674.7 | −8.5% | −120.1374 to −5.5452 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.082 | 4.619 | +13.1% | +0.1632 to +0.9101 | yes: power given |
| pods started | 0.1 | 2.4 | +2300.0% | +0.7166 to +3.8834 | yes: power given |
| pod start wait, total (s) | 0.3 | 7.3 | +2333.3% | +1.1595 to +12.8405 | yes: LOSS |
| pod start wait, mean (s) | 0.3 | 2.019 | +573.0% | +0.4513 to +2.9868 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 57.11 | 56.89 | −0.4% | −1.2657 to +0.8239 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 960.6 | 903.5 | −5.9% | −84.4951 to −29.7049 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 8.78 | −26.8% | −5.0873 to −1.3519 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 16.35 | 0.1417 | −99.1% | −34.9232 to +2.5148 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 108.9 | 1 | −99.1% | −232.0256 to +16.2256 | no |
| queue: job turnaround, submitted to done, mean (s) | 232 | 210.2 | −9.4% | −38.0599 to −5.5567 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 11.42 | −4.9% | −1.3595 to +0.1920 | no |
| node-hours | 5.029 | 4.787 | −4.8% | −0.5655 to +0.0811 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 529.7 | +0.7% | +2.5437 to +5.0668 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 511.3 | −2.8% | −39.2471 to +10.1243 | no |
| response time (ms), mean | 536.5 | 1005 | +87.3% | +295.8079 to +640.4625 | yes: LOSS |
| response time (ms), 95th percentile | 1897 | 3421 | +80.4% | +1159.8246 to +1889.1594 | yes: LOSS |
| response time (ms), 99th percentile | 2483 | 4311 | +73.6% | +1324.0296 to +2330.8766 | yes: LOSS |
| time over the response line (% of samples) | 23.89 | 40.05 | +67.6% | +11.8904 to +20.4269 | yes: LOSS |
| failed requests (%) | 0 | 0.01036 | +0.010 (native is 0) | −0.0131 to +0.0338 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.2 | 17.6 | +33.3% | +2.6740 to +6.1260 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 70.6 | +70.600 (native is 0) | +39.4986 to +101.7014 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.38 | 19.15 | +54.7% | +2.5362 to +11.0138 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03474 | 0.04141 | +19.2% | +0.0046 to +0.0088 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.668 | 1.895 | +13.6% | +0.1702 to +0.2841 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05558 | +0.056 (native is 0) | +0.0504 to +0.0608 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.668 | 1.95 | +17.0% | +0.2262 to +0.3393 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 768.9 | 651 | −15.3% | −161.9031 to −73.9060 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.211 | 4.461 | +6.0% | −0.2874 to +0.7888 | no |
| pods started | 0.1 | 2 | +1900.0% | −0.0502 to +3.8502 | no |
| pod start wait, total (s) | 0.1 | 7.1 | +7000.0% | −0.2085 to +14.2085 | no |
| pod start wait, mean (s) | 0.1 | 1.764 | +1664.2% | +0.3021 to +3.0263 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 51.29 | 65.75 | +28.2% | +12.6652 to +16.2646 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 861.7 | 1069 | +24.1% | +152.3442 to +262.6558 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 10.69 | −10.9% | −2.8025 to +0.1768 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1042 | 20.42 | +19500.0% | −4.8439 to +45.4689 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 87.7 | +12428.6% | −37.8643 to +211.8643 | no |
| queue: job turnaround, submitted to done, mean (s) | 173.4 | 338.2 | +95.0% | +121.0827 to +208.4673 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*