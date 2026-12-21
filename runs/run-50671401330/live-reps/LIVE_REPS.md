# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.044 |
| node-hours | 2.514 | 1.697 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 209 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 250.9 | 229.3 |
| response time (ms), 95th percentile | 805.9 | 864 |
| response time (ms), 99th percentile | 1064 | 1149 |
| time over the response line (% of samples) | 10.06 | 9.56 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.6 | 4.8 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 173.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.868 | 9.297 |
| utilisation (used / allocatable) | 0.05519 | 0.08123 |
| CPU used (cores), mean | 1.324 | 1.282 |
| Omni's own CPU (cores), mean | 0 | 0.06768 |
| CPU used with Omni's own (cores), mean | 1.324 | 1.35 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.4 | 391.8 |
| HPA replicas, mean | 1.965 | 2.148 |
| pods started | 0 | 1 |
| pod start wait, total (s) | 0 | 2.1 |
| pod start wait, mean (s) | 0 | 0.7267 |
| host CPU busy, the real machine under kind (%) | 38.17 | 41.06 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 766.1 | 769.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.176 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.1333 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.9 |
| queue: job turnaround, submitted to done, mean (s) | 71.33 | 73.13 |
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
| worker nodes in service, mean | 6 | 4.044 | −32.6% | −2.9010 to −1.0113 | yes: GAIN |
| node-hours | 2.514 | 1.697 | −32.5% | −1.2164 to −0.4180 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.5 | −0.0% | −0.9036 to +0.8486 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 209 | −22.7% | −91.6763 to −31.4120 | yes: GAIN |
| response time (ms), mean | 250.9 | 229.3 | −8.6% | −36.7880 to −6.3248 | yes: GAIN |
| response time (ms), 95th percentile | 805.9 | 864 | +7.2% | −20.1512 to +136.4062 | no |
| response time (ms), 99th percentile | 1064 | 1149 | +8.0% | −52.8011 to +221.9973 | no |
| time over the response line (% of samples) | 10.06 | 9.56 | −5.0% | −1.4671 to +0.4638 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.6 | 4.8 | +4.3% | −0.2524 to +0.6524 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 173.1 | +173.100 (native is 0) | +85.9137 to +260.2863 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.868 | 9.297 | +4.8% | −1.9950 to +2.8516 | no |
| utilisation (used / allocatable) | 0.05519 | 0.08123 | +47.2% | +0.0129 to +0.0392 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.324 | 1.282 | −3.2% | −0.0792 to −0.0056 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06768 | +0.068 (native is 0) | +0.0593 to +0.0761 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.324 | 1.35 | +1.9% | −0.0180 to +0.0685 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.4 | 391.8 | −22.3% | −169.7785 to −55.2748 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.965 | 2.148 | +9.3% | −0.0730 to +0.4392 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | −0.2158 to +2.2158 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.8675 to +5.0675 | no |
| pod start wait, mean (s) | 0 | 0.7267 | +0.727 (native is 0) | +0.0012 to +1.4521 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 38.17 | 41.06 | +7.6% | +2.3689 to +3.4149 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 766.1 | 769.8 | +0.5% | −3.4296 to +10.8296 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.176 | −47.1% | −4.0876 to −1.5600 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.1333 | +128.6% | −0.0749 to +0.2249 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.9 | +350.0% | −0.6509 to +2.0509 | no |
| queue: job turnaround, submitted to done, mean (s) | 71.33 | 73.13 | +2.5% | −5.5774 to +9.1774 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*