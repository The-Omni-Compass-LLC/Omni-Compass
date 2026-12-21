# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.334 | 4.343 |
| node-hours | 2.513 | 2.514 | 1.817 | 1.818 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.1 | 271.5 | 271.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 272.1 | 219.1 | 219.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 288.7 | 311.4 | 267.9 | 287.1 |
| response time (ms), 95th percentile | 956.4 | 1055 | 1026 | 1102 |
| response time (ms), 99th percentile | 1257 | 1382 | 1310 | 1475 |
| time over the response line (% of samples) | 10.59 | 11.01 | 10.71 | 10.97 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.9 | 5.1 | 5.5 | 6.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 129 | 130.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 56.25 | 32.5 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.763 | 9.022 | 10.63 | 11.25 |
| utilisation (used / allocatable) | 0.05846 | 0.05923 | 0.0799 | 0.08185 |
| CPU used (cores), mean | 1.403 | 1.421 | 1.363 | 1.395 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07234 | 0.07439 |
| CPU used with Omni's own (cores), mean | 1.403 | 1.421 | 1.436 | 1.469 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 474 | 469.1 | 386 | 377.5 |
| HPA replicas, mean | 1.933 | 1.991 | 2.133 | 2.081 |
| pods started | 0.2 | 0.2 | 1.2 | 0.3 |
| pod start wait, total (s) | 0.4 | 0.5 | 2.8 | 0.8 |
| pod start wait, mean (s) | 0.4 | 0.5 | 1.417 | 0.2667 |
| host CPU busy, the real machine under kind (%) | 40.79 | 41.88 | 43.79 | 44.73 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 777.9 | 787.1 | 781.1 | 789.1 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.31 | 3.292 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1083 | 0.8833 | 0.125 | 1.038 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 6.3 | 0.4 | 6.7 |
| queue: job turnaround, submitted to done, mean (s) | 80.84 | 86.87 | 84.97 | 89.69 |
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
| worker nodes in service, mean | 6 | 4.343 | −27.6% | −2.4803 to −0.8341 | yes: GAIN |
| node-hours | 2.514 | 1.818 | −27.7% | −1.0370 to −0.3548 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.7 | −0.2% | −1.1999 to +0.3799 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 219.6 | −19.3% | −78.0627 to −26.9449 | yes: GAIN |
| response time (ms), mean | 311.4 | 287.1 | −7.8% | −51.2672 to +2.6703 | no |
| response time (ms), 95th percentile | 1055 | 1102 | +4.4% | −59.8277 to +152.9077 | no |
| response time (ms), 99th percentile | 1382 | 1475 | +6.7% | −86.3642 to +271.1038 | no |
| time over the response line (% of samples) | 11.01 | 10.97 | −0.4% | −1.0965 to +1.0182 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.1 | 6.3 | +23.5% | −0.0064 to +2.4064 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 130.4 | +130.400 (native is 0) | +57.8574 to +202.9426 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.022 | 11.25 | +24.7% | +0.1481 to +4.3152 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05923 | 0.08185 | +38.2% | +0.0102 to +0.0350 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.421 | 1.395 | −1.9% | −0.0620 to +0.0091 | no |
| Omni's own CPU (cores), mean | 0 | 0.07439 | +0.074 (native is 0) | +0.0677 to +0.0811 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.421 | 1.469 | +3.4% | +0.0106 to +0.0852 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 469.1 | 377.5 | −19.5% | −140.0616 to −43.0208 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.991 | 2.081 | +4.5% | −0.0483 to +0.2278 | no |
| pods started | 0.2 | 0.3 | +50.0% | −0.6872 to +0.8872 | no |
| pod start wait, total (s) | 0.5 | 0.8 | +60.0% | −1.7800 to +2.3800 | no |
| pod start wait, mean (s) | 0.5 | 0.2667 | −46.7% | −1.2880 to +0.8214 | no |
| host CPU busy, the real machine under kind (%) | 41.88 | 44.73 | +6.8% | +1.9659 to +3.7468 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 787.1 | 789.1 | +0.3% | −9.6906 to +13.6906 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.292 | −45.1% | −3.8791 to −1.5374 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8833 | 1.038 | +17.5% | −0.3821 to +0.6905 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 6.3 | 6.7 | +6.3% | −3.9077 to +4.7077 | no |
| queue: job turnaround, submitted to done, mean (s) | 86.87 | 89.69 | +3.2% | −2.8386 to +8.4802 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.513 | 2.514 | +0.0% | −0.0059 to +0.0076 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.1 | +0.2% | −0.4022 to +1.2248 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 272.1 | +0.2% | −0.4022 to +1.2248 | no |
| response time (ms), mean | 288.7 | 311.4 | +7.8% | −6.5852 to +51.8723 | no |
| response time (ms), 95th percentile | 956.4 | 1055 | +10.3% | −19.3448 to +216.7168 | no |
| response time (ms), 99th percentile | 1257 | 1382 | +10.0% | −45.7590 to +296.8620 | no |
| time over the response line (% of samples) | 10.59 | 11.01 | +3.9% | −0.2801 to +1.1029 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.9 | 5.1 | +4.1% | −0.5388 to +0.9388 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.763 | 9.022 | −7.6% | −2.2952 to +0.8119 | no |
| utilisation (used / allocatable) | 0.05846 | 0.05923 | +1.3% | −0.0005 to +0.0020 | no |
| CPU used (cores), mean | 1.403 | 1.421 | +1.3% | −0.0116 to +0.0485 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.403 | 1.421 | +1.3% | −0.0116 to +0.0485 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 474 | 469.1 | −1.0% | −13.5789 to +3.7749 | no |
| HPA replicas, mean | 1.933 | 1.991 | +3.0% | −0.0672 to +0.1835 | no |
| pods started | 0.2 | 0.2 | ±0.0% | −0.4769 to +0.4769 | no |
| pod start wait, total (s) | 0.4 | 0.5 | +25.0% | −0.9900 to +1.1900 | no |
| pod start wait, mean (s) | 0.4 | 0.5 | +25.0% | −0.9900 to +1.1900 | no |
| host CPU busy, the real machine under kind (%) | 40.79 | 41.88 | +2.7% | +0.3245 to +1.8558 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.9 | 787.1 | +1.2% | −5.9957 to +24.3957 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1083 | 0.8833 | +715.4% | −0.6796 to +2.2296 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 6.3 | +687.5% | −5.9412 to +16.9412 | no |
| queue: job turnaround, submitted to done, mean (s) | 80.84 | 86.87 | +7.5% | −0.5195 to +12.5861 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.334 | −27.8% | −2.4983 to −0.8336 | yes: GAIN |
| node-hours | 2.513 | 1.817 | −27.7% | −1.0443 to −0.3473 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.5 | −0.1% | −0.9656 to +0.6440 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 219.1 | −19.3% | −79.1927 to −25.9206 | yes: GAIN |
| response time (ms), mean | 288.7 | 267.9 | −7.2% | −27.9361 to −13.7576 | yes: GAIN |
| response time (ms), 95th percentile | 956.4 | 1026 | +7.3% | +15.8012 to +123.2838 | yes: LOSS |
| response time (ms), 99th percentile | 1257 | 1310 | +4.2% | +1.9580 to +104.0802 | yes: LOSS |
| time over the response line (% of samples) | 10.59 | 10.71 | +1.1% | −0.1740 to +0.4033 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.9 | 5.5 | +12.2% | −0.0032 to +1.2032 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 129 | +129.000 (native is 0) | +53.1804 to +204.8196 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.763 | 10.63 | +8.9% | −0.5467 to +2.2867 | no |
| utilisation (used / allocatable) | 0.05846 | 0.0799 | +36.7% | +0.0107 to +0.0322 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.403 | 1.363 | −2.8% | −0.0815 to +0.0022 | no |
| Omni's own CPU (cores), mean | 0 | 0.07234 | +0.072 (native is 0) | +0.0648 to +0.0799 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.403 | 1.436 | +2.3% | −0.0147 to +0.0801 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 474 | 386 | −18.6% | −130.7348 to −45.3354 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.933 | 2.133 | +10.4% | +0.0163 to +0.3844 | yes: power given |
| pods started | 0.2 | 1.2 | +500.0% | +0.1079 to +1.8921 | yes: power given |
| pod start wait, total (s) | 0.4 | 2.8 | +600.0% | +0.3159 to +4.4841 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 1.417 | +254.2% | −0.0766 to +2.1100 | no |
| host CPU busy, the real machine under kind (%) | 40.79 | 43.79 | +7.4% | +2.3801 to +3.6248 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.9 | 781.1 | +0.4% | −1.0224 to +7.4224 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.31 | −44.8% | −3.8360 to −1.5437 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1083 | 0.125 | +15.4% | −0.0702 to +0.1035 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.4 | −50.0% | −1.1689 to +0.3689 | no |
| queue: job turnaround, submitted to done, mean (s) | 80.84 | 84.97 | +5.1% | −0.3673 to +8.6423 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.334 | −27.8% | −2.4983 to −0.8336 | yes: GAIN |
| node-hours | 2.514 | 1.817 | −27.7% | −1.0442 to −0.3490 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.5 | −0.2% | −1.5029 to +0.3587 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 219.1 | −19.5% | −79.4330 to −26.5028 | yes: GAIN |
| response time (ms), mean | 311.4 | 267.9 | −14.0% | −77.6648 to −9.3161 | yes: GAIN |
| response time (ms), 95th percentile | 1055 | 1026 | −2.8% | −123.7524 to +65.4654 | no |
| response time (ms), 99th percentile | 1382 | 1310 | −5.2% | −263.6140 to +118.5492 | no |
| time over the response line (% of samples) | 11.01 | 10.71 | −2.7% | −1.0996 to +0.5061 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.1 | 5.5 | +7.8% | −0.3689 to +1.1689 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 129 | +129.000 (native is 0) | +53.1804 to +204.8196 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.022 | 10.63 | +17.9% | −0.3171 to +3.5405 | no |
| utilisation (used / allocatable) | 0.05923 | 0.0799 | +34.9% | +0.0095 to +0.0319 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.421 | 1.363 | −4.1% | −0.1050 to −0.0113 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07234 | +0.072 (native is 0) | +0.0648 to +0.0799 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.421 | 1.436 | +1.0% | −0.0368 to +0.0653 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 469.1 | 386 | −17.7% | −126.7097 to −39.5565 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.991 | 2.133 | +7.1% | −0.0356 to +0.3200 | no |
| pods started | 0.2 | 1.2 | +500.0% | +0.1079 to +1.8921 | yes: power given |
| pod start wait, total (s) | 0.5 | 2.8 | +460.0% | −0.0129 to +4.6129 | no |
| pod start wait, mean (s) | 0.5 | 1.417 | +183.3% | −0.4313 to +2.2646 | no |
| host CPU busy, the real machine under kind (%) | 41.88 | 43.79 | +4.6% | +1.0646 to +2.7600 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 787.1 | 781.1 | −0.8% | −19.9968 to +7.9968 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.31 | −44.8% | −3.8360 to −1.5437 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8833 | 0.125 | −85.8% | −2.2044 to +0.6878 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 6.3 | 0.4 | −93.7% | −17.9991 to +6.1991 | no |
| queue: job turnaround, submitted to done, mean (s) | 86.87 | 84.97 | −2.2% | −6.7573 to +2.9656 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.343 | −27.6% | −2.4803 to −0.8341 | yes: GAIN |
| node-hours | 2.513 | 1.818 | −27.7% | −1.0373 to −0.3529 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.7 | +0.0% | −0.8800 to +0.8825 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 219.6 | −19.2% | −77.8920 to −26.2930 | yes: GAIN |
| response time (ms), mean | 288.7 | 287.1 | −0.6% | −18.7297 to +15.4199 | no |
| response time (ms), 95th percentile | 956.4 | 1102 | +15.2% | +10.3106 to +280.1414 | yes: LOSS |
| response time (ms), 99th percentile | 1257 | 1475 | +17.3% | +24.5001 to +411.3425 | yes: LOSS |
| time over the response line (% of samples) | 10.59 | 10.97 | +3.5% | −0.1329 to +0.8773 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.9 | 6.3 | +28.6% | +0.2715 to +2.5285 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 130.4 | +130.400 (native is 0) | +57.8574 to +202.9426 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.763 | 11.25 | +15.3% | −0.8789 to +3.8589 | no |
| utilisation (used / allocatable) | 0.05846 | 0.08185 | +40.0% | +0.0113 to +0.0354 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.403 | 1.395 | −0.6% | −0.0412 to +0.0252 | no |
| Omni's own CPU (cores), mean | 0 | 0.07439 | +0.074 (native is 0) | +0.0677 to +0.0811 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.403 | 1.469 | +4.7% | +0.0302 to +0.1026 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 474 | 377.5 | −20.3% | −144.3879 to −48.4985 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.933 | 2.081 | +7.7% | −0.0601 to +0.3559 | no |
| pods started | 0.2 | 0.3 | +50.0% | −0.4278 to +0.6278 | no |
| pod start wait, total (s) | 0.4 | 0.8 | +100.0% | −1.0775 to +1.8775 | no |
| pod start wait, mean (s) | 0.4 | 0.2667 | −33.3% | −0.6258 to +0.3592 | no |
| host CPU busy, the real machine under kind (%) | 40.79 | 44.73 | +9.7% | +3.3272 to +4.5658 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 777.9 | 789.1 | +1.4% | +0.3949 to +22.0051 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.292 | −45.1% | −3.8791 to −1.5374 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1083 | 1.037 | +857.7% | −0.4277 to +2.2861 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 6.7 | +737.5% | −3.5202 to +15.3202 | no |
| queue: job turnaround, submitted to done, mean (s) | 80.84 | 89.69 | +11.0% | −0.3862 to +18.0946 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*