# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.899 | 6.441 |
| node-hours | 5.022 | 5.028 | 4.159 | 2.702 |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 504.6 | 527.3 | 505.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 504.6 | 461.1 | 330.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 490.8 | 118.2 | 591.1 | 70.55 |
| response time (ms), 95th percentile | 1781 | 164.2 | 2249 | 89.66 |
| response time (ms), 99th percentile | 2369 | 182.6 | 2899 | 117.6 |
| time over the response line (% of samples) | 20.49 | 0.003846 | 25.58 | 0.003597 |
| failed requests (%) | 0 | 0 | 0.007435 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.7 | 0 | 12.5 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 156.6 | 32.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 36.67 | 95 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 0.05 | 14.66 | 0 |
| utilisation (used / allocatable) | 0.03374 | 0.005928 | 0.04213 | 0.009184 |
| CPU used (cores), mean | 1.62 | 0.2846 | 1.66 | 0.2371 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05557 | 0.03013 |
| CPU used with Omni's own (cores), mean | 1.62 | 0.2846 | 1.715 | 0.2673 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 796.8 | 4305 | 671.4 | 3384 |
| HPA replicas, mean | 4.11 | 4.267 | 4.373 | 4.387 |
| pods started | 0.2 | 0.7 | 2 | 1.5 |
| pod start wait, total (s) | 0.4 | 1.3 | 6.1 | 2.3 |
| pod start wait, mean (s) | 0.4 | 0.75 | 2.168 | 1.01 |
| host CPU busy, the real machine under kind (%) | 50.01 | 15.51 | 55.95 | 17.9 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 846.2 | 1506 | 892.6 | 1508 |
| batch: worker machines in service after the queue finished, mean | 12 | nan | 8.384 | nan |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1375 | 1160 | 0.1125 | 1161 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 1476 | 0.7 | 1478 |
| queue: job turnaround, submitted to done, mean (s) | 155.2 | 1160 | 199.8 | 1161 |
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
| worker nodes in service, mean | 12 | 6.441 | −46.3% | −5.9076 to −5.2096 | yes: GAIN |
| node-hours | 5.028 | 2.702 | −46.3% | −2.4744 to −2.1779 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.6 | 505.3 | +0.1% | +0.2827 to +1.1928 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.6 | 330.4 | −34.5% | −185.4134 to −162.9278 | yes: GAIN |
| response time (ms), mean | 118.2 | 70.55 | −40.3% | −56.9619 to −38.3939 | yes: GAIN |
| response time (ms), 95th percentile | 164.2 | 89.66 | −45.4% | −86.4450 to −62.5690 | yes: GAIN |
| response time (ms), 99th percentile | 182.6 | 117.6 | −35.6% | −74.2151 to −55.7903 | yes: GAIN |
| time over the response line (% of samples) | 0.003846 | 0.003597 | −6.5% | −0.0128 to +0.0123 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 32.7 | +32.700 (native is 0) | +28.4877 to +36.9123 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05 | 0 | −100.0% | −0.1631 to +0.0631 | no |
| utilisation (used / allocatable) | 0.005928 | 0.009184 | +54.9% | +0.0029 to +0.0036 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2846 | 0.2371 | −16.7% | −0.0559 to −0.0389 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03013 | +0.030 (native is 0) | +0.0268 to +0.0335 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2846 | 0.2673 | −6.1% | −0.0259 to −0.0087 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4305 | 3384 | −21.4% | −1056.4455 to −785.5675 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.267 | 4.387 | +2.8% | −0.1694 to +0.4107 | no |
| pods started | 0.7 | 1.5 | +114.3% | −0.8101 to +2.4101 | no |
| pod start wait, total (s) | 1.3 | 2.3 | +76.9% | −1.7601 to +3.7601 | no |
| pod start wait, mean (s) | 0.75 | 1.01 | +34.7% | −0.7341 to +1.2541 | no |
| host CPU busy, the real machine under kind (%) | 15.51 | 17.9 | +15.4% | +2.0691 to +2.7106 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1506 | 1508 | +0.1% | −0.4866 to +3.8866 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 1161 | +0.1% | −0.5384 to +3.5801 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 1478 | +0.1% | −0.5644 to +3.7644 | no |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 1161 | +0.1% | −0.5384 to +3.5801 | no |
| queue: jobs unfinished at the window's end | 24 | 24 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.022 | 5.028 | +0.1% | −0.0057 to +0.0177 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 504.6 | −3.8% | −23.1359 to −16.5782 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 504.6 | −3.8% | −23.1359 to −16.5782 | yes: GAIN |
| response time (ms), mean | 490.8 | 118.2 | −75.9% | −655.3129 to −89.7368 | yes: GAIN |
| response time (ms), 95th percentile | 1781 | 164.2 | −90.8% | −2861.9852 to −371.4038 | yes: GAIN |
| response time (ms), 99th percentile | 2369 | 182.6 | −92.3% | −3787.9965 to −584.2927 | yes: GAIN |
| time over the response line (% of samples) | 20.49 | 0.003846 | −100.0% | −30.4458 to −10.5183 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.7 | 0 | −100.0% | −16.3363 to −7.0637 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 0.05 | −99.6% | −16.1767 to −7.3666 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03374 | 0.005928 | −82.4% | −0.0317 to −0.0239 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.62 | 0.2846 | −82.4% | −1.5239 to −1.1461 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.62 | 0.2846 | −82.4% | −1.5239 to −1.1461 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 796.8 | 4305 | +440.3% | +3164.6876 to +3851.5876 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.11 | 4.267 | +3.8% | −0.0253 to +0.3391 | no |
| pods started | 0.2 | 0.7 | +250.0% | −0.1952 to +1.1952 | no |
| pod start wait, total (s) | 0.4 | 1.3 | +225.0% | −0.4676 to +2.2676 | no |
| pod start wait, mean (s) | 0.4 | 0.75 | +87.5% | −0.4049 to +1.1049 | no |
| host CPU busy, the real machine under kind (%) | 50.01 | 15.51 | −69.0% | −39.3272 to −29.6661 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 846.2 | 1506 | +78.0% | +559.0505 to +761.3495 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1375 | 1160 | +843366.7% | +1157.7100 to +1161.5483 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 1476 | +184387.5% | +1473.0923 to +1477.1077 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 155.2 | 1160 | +647.1% | +905.5814 to +1103.4853 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.899 | −17.5% | −3.6420 to −0.5598 | yes: GAIN |
| node-hours | 5.022 | 4.159 | −17.2% | −1.5122 to −0.2154 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 527.3 | +0.5% | +0.9526 to +4.7850 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 461.1 | −12.1% | −112.6674 to −13.9659 | yes: GAIN |
| response time (ms), mean | 490.8 | 591.1 | +20.4% | +13.0012 to +187.7003 | yes: LOSS |
| response time (ms), 95th percentile | 1781 | 2249 | +26.3% | +191.9038 to +745.2522 | yes: LOSS |
| response time (ms), 99th percentile | 2369 | 2899 | +22.4% | +222.2584 to +837.7060 | yes: LOSS |
| time over the response line (% of samples) | 20.49 | 25.58 | +24.9% | +2.3812 to +7.8012 | yes: LOSS |
| failed requests (%) | 0 | 0.007435 | +0.007 (native is 0) | −0.0094 to +0.0243 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.7 | 12.5 | +6.8% | +0.1427 to +1.4573 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 156.6 | +156.600 (native is 0) | +73.7257 to +239.4743 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 14.66 | +24.0% | +0.8172 to +4.8595 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03374 | 0.04213 | +24.9% | +0.0035 to +0.0133 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.62 | 1.66 | +2.5% | −0.0208 to +0.1013 | no |
| Omni's own CPU (cores), mean | 0 | 0.05557 | +0.056 (native is 0) | +0.0501 to +0.0610 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.62 | 1.715 | +5.9% | +0.0310 to +0.1606 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 796.8 | 671.4 | −15.7% | −199.0225 to −51.8096 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.11 | 4.373 | +6.4% | −0.0926 to +0.6179 | no |
| pods started | 0.2 | 2 | +900.0% | +0.5028 to +3.0972 | yes: power given |
| pod start wait, total (s) | 0.4 | 6.1 | +1425.0% | +0.9307 to +10.4693 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 2.168 | +442.1% | +0.8237 to +2.7130 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 50.01 | 55.95 | +11.9% | +4.4049 to +7.4801 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 846.2 | 892.6 | +5.5% | +14.1799 to +78.6201 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.384 | −30.1% | −5.7698 to −1.4624 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1375 | 0.1125 | −18.2% | −0.0833 to +0.0333 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.7 | −12.5% | −0.3262 to +0.1262 | no |
| queue: job turnaround, submitted to done, mean (s) | 155.2 | 199.8 | +28.7% | +18.7323 to +70.4677 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.899 | −17.5% | −3.6420 to −0.5598 | yes: GAIN |
| node-hours | 5.028 | 4.159 | −17.3% | −1.5187 to −0.2209 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.6 | 527.3 | +4.5% | +18.9490 to +26.5028 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.6 | 461.1 | −8.6% | −95.5162 to +8.5972 | no |
| response time (ms), mean | 118.2 | 591.1 | +400.0% | +106.4015 to +839.3497 | yes: LOSS |
| response time (ms), 95th percentile | 164.2 | 2249 | +1270.2% | +581.5738 to +3588.9712 | yes: LOSS |
| response time (ms), 99th percentile | 182.6 | 2899 | +1487.1% | +929.8530 to +4502.4006 | yes: LOSS |
| time over the response line (% of samples) | 0.003846 | 25.58 | +664903.6% | +14.3008 to +36.8457 | yes: LOSS |
| failed requests (%) | 0 | 0.007435 | +0.007 (native is 0) | −0.0094 to +0.0243 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 12.5 | +12.500 (native is 0) | +7.3945 to +17.6055 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 156.6 | +156.600 (native is 0) | +73.7257 to +239.4743 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05 | 14.66 | +29220.0% | +9.6890 to +19.5310 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.005928 | 0.04213 | +610.6% | +0.0334 to +0.0390 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2846 | 1.66 | +483.3% | +1.1291 to +1.6213 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05557 | +0.056 (native is 0) | +0.0501 to +0.0610 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2846 | 1.715 | +502.8% | +1.1808 to +1.6808 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4305 | 671.4 | −84.4% | −4043.8816 to −3223.2256 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.267 | 4.373 | +2.5% | −0.3544 to +0.5659 | no |
| pods started | 0.7 | 2 | +185.7% | −0.2834 to +2.8834 | no |
| pod start wait, total (s) | 1.3 | 6.1 | +369.2% | −0.2894 to +9.8894 | no |
| pod start wait, mean (s) | 0.75 | 2.168 | +189.1% | +0.4867 to +2.3500 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 15.51 | 55.95 | +260.7% | +34.2773 to +46.6011 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1506 | 892.6 | −40.7% | −745.0843 to −482.5157 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 0.1125 | −100.0% | −1161.5789 to −1157.7294 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 0.7 | −100.0% | −1477.1892 to −1473.2108 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 199.8 | −82.8% | −1082.1231 to −837.7436 | yes: GAIN |
| queue: jobs unfinished at the window's end | 24 | 0 | −100.0% | −24.0000 to −24.0000 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 6.441 | −46.3% | −5.9076 to −5.2096 | yes: GAIN |
| node-hours | 5.022 | 2.702 | −46.2% | −2.4707 to −2.1695 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.5 | 505.3 | −3.6% | −22.4642 to −15.7745 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.5 | 330.4 | −37.0% | −203.9919 to −184.0635 | yes: GAIN |
| response time (ms), mean | 490.8 | 70.55 | −85.6% | −710.5255 to −129.8800 | yes: GAIN |
| response time (ms), 95th percentile | 1781 | 89.66 | −95.0% | −2940.5241 to −441.8789 | yes: GAIN |
| response time (ms), 99th percentile | 2369 | 117.6 | −95.0% | −3852.6368 to −649.6578 | yes: GAIN |
| time over the response line (% of samples) | 20.49 | 0.003597 | −100.0% | −30.4463 to −10.5182 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.7 | 0 | −100.0% | −16.3363 to −7.0637 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 32.7 | +32.700 (native is 0) | +28.4877 to +36.9123 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 0 | −100.0% | −16.2277 to −7.4156 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03374 | 0.009184 | −72.8% | −0.0284 to −0.0207 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.62 | 0.2371 | −85.4% | −1.5723 to −1.1925 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03013 | +0.030 (native is 0) | +0.0268 to +0.0335 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.62 | 0.2673 | −83.5% | −1.5389 to −1.1656 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 796.8 | 3384 | +324.7% | +2335.7461 to +2838.5160 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.11 | 4.387 | +6.8% | +0.0032 to +0.5519 | yes: power given |
| pods started | 0.2 | 1.5 | +650.0% | −0.0081 to +2.6081 | no |
| pod start wait, total (s) | 0.4 | 2.3 | +475.0% | −0.3982 to +4.1982 | no |
| pod start wait, mean (s) | 0.4 | 1.01 | +152.5% | −0.5106 to +1.7306 | no |
| host CPU busy, the real machine under kind (%) | 50.01 | 17.9 | −64.2% | −36.8837 to −27.3299 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 846.2 | 1508 | +78.2% | +562.2416 to +761.5584 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1375 | 1161 | +844472.7% | +1159.1233 to +1163.1767 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 1478 | +184587.5% | +1474.6475 to +1478.7525 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 155.2 | 1161 | +648.1% | +908.4543 to +1103.6541 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*