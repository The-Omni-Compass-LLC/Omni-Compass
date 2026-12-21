# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.299 |
| node-hours | 2.513 | 1.805 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 271.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 218.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 240.8 | 229.9 |
| response time (ms), 95th percentile | 735.2 | 840.4 |
| response time (ms), 99th percentile | 984.4 | 1151 |
| time over the response line (% of samples) | 8.405 | 9.878 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.9 | 6.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 151.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 42.22 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.892 | 7.728 |
| utilisation (used / allocatable) | 0.05681 | 0.07934 |
| CPU used (cores), mean | 1.363 | 1.333 |
| Omni's own CPU (cores), mean | 0 | 0.07465 |
| CPU used with Omni's own (cores), mean | 1.363 | 1.407 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 484 | 390.5 |
| HPA replicas, mean | 2.019 | 2.119 |
| pods started | 0 | 0.4 |
| pod start wait, total (s) | 0 | 0.9 |
| pod start wait, mean (s) | 0 | 0.9 |
| host CPU busy, the real machine under kind (%) | 39.8 | 42.73 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 755.1 | 760.9 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.326 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02917 | 0.04583 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0 | 0.3 |
| queue: job turnaround, submitted to done, mean (s) | 61.97 | 67.66 |
| queue: jobs unfinished at the window's end | 0 | 0 |
| work inside the response line (requests a second; the capacity test's own gauge) | nan | nan |
| work per dollar of the bill (answers inside the line for each $; the cloud's judged number) | nan | nan |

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
| worker nodes in service, mean | 6 | 4.299 | −28.3% | −2.5441 to −0.8571 | yes: GAIN |
| node-hours | 2.513 | 1.805 | −28.2% | −1.0649 to −0.3522 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 271.5 | +0.2% | −0.3968 to +1.3168 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 218.1 | −19.6% | −80.1068 to −25.9107 | yes: GAIN |
| response time (ms), mean | 240.8 | 229.9 | −4.5% | −19.7874 to −2.1278 | yes: GAIN |
| response time (ms), 95th percentile | 735.2 | 840.4 | +14.3% | +37.7123 to +172.6217 | yes: LOSS |
| response time (ms), 99th percentile | 984.4 | 1151 | +17.0% | +20.3789 to +313.3709 | yes: LOSS |
| time over the response line (% of samples) | 8.405 | 9.878 | +17.5% | −0.5051 to +3.4530 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.9 | 6.5 | +10.2% | −0.2396 to +1.4396 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 151.3 | +151.300 (native is 0) | +67.4140 to +235.1860 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.892 | 7.728 | −2.1% | −1.5950 to +1.2683 | no |
| utilisation (used / allocatable) | 0.05681 | 0.07934 | +39.7% | +0.0111 to +0.0339 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.363 | 1.333 | −2.3% | −0.0719 to +0.0104 | no |
| Omni's own CPU (cores), mean | 0 | 0.07465 | +0.075 (native is 0) | +0.0675 to +0.0818 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.363 | 1.407 | +3.2% | +0.0025 to +0.0853 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 484 | 390.5 | −19.3% | −140.6432 to −46.4586 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.019 | 2.119 | +5.0% | −0.0235 to +0.2251 | no |
| pods started | 0 | 0.4 | +0.400 (native is 0) | +0.0306 to +0.7694 | yes: power given |
| pod start wait, total (s) | 0 | 0.9 | +0.900 (native is 0) | +0.0436 to +1.7564 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.9 | +0.900 (native is 0) | +0.0436 to +1.7564 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.8 | 42.73 | +7.4% | +2.4397 to +3.4318 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.1 | 760.9 | +0.8% | +1.0099 to +10.5901 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.326 | −44.6% | −3.8699 to −1.4772 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02917 | 0.04583 | +57.1% | −0.0282 to +0.0615 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0 | 0.3 | +0.300 (native is 0) | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 61.97 | 67.66 | +9.2% | +1.2396 to +10.1437 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*