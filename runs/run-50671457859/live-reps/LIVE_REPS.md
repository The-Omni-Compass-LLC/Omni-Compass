# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.242 |
| node-hours | 2.518 | 1.779 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.6 | 271.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.6 | 216.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 227 | 216 |
| response time (ms), 95th percentile | 854.8 | 933.5 |
| response time (ms), 99th percentile | 1107 | 1233 |
| time over the response line (% of samples) | 6.159 | 6.799 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.1 | 4.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 132.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.548 | 8.077 |
| utilisation (used / allocatable) | 0.05652 | 0.08196 |
| CPU used (cores), mean | 1.357 | 1.347 |
| Omni's own CPU (cores), mean | 0 | 0.07034 |
| CPU used with Omni's own (cores), mean | 1.357 | 1.417 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 486.2 | 381.7 |
| HPA replicas, mean | 2.097 | 2.23 |
| pods started | 0.1 | 1 |
| pod start wait, total (s) | 0.4 | 2.2 |
| pod start wait, mean (s) | 0.4 | 1.067 |
| host CPU busy, the real machine under kind (%) | 39.48 | 42.45 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 759.8 | 766.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.347 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.0375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.2 |
| queue: job turnaround, submitted to done, mean (s) | 67.79 | 72.97 |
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
| worker nodes in service, mean | 6 | 4.242 | −29.3% | −2.6641 to −0.8520 | yes: GAIN |
| node-hours | 2.518 | 1.779 | −29.3% | −1.1166 to −0.3609 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.6 | 271.7 | +0.0% | −1.1347 to +1.2536 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.6 | 216.4 | −20.3% | −83.6989 to −26.8447 | yes: GAIN |
| response time (ms), mean | 227 | 216 | −4.9% | −39.1593 to +17.1295 | no |
| response time (ms), 95th percentile | 854.8 | 933.5 | +9.2% | −76.1417 to +233.4867 | no |
| response time (ms), 99th percentile | 1107 | 1233 | +11.4% | −59.8036 to +312.1446 | no |
| time over the response line (% of samples) | 6.159 | 6.799 | +10.4% | −0.7821 to +2.0618 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.1 | 4.5 | +9.8% | −0.2032 to +1.0032 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 132.7 | +132.700 (native is 0) | +60.3207 to +205.0793 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.548 | 8.077 | +7.0% | −1.5099 to +2.5665 | no |
| utilisation (used / allocatable) | 0.05652 | 0.08196 | +45.0% | +0.0123 to +0.0386 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.357 | 1.347 | −0.7% | −0.0454 to +0.0262 | no |
| Omni's own CPU (cores), mean | 0 | 0.07034 | +0.070 (native is 0) | +0.0649 to +0.0758 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.357 | 1.417 | +4.5% | +0.0225 to +0.0990 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 486.2 | 381.7 | −21.5% | −158.8308 to −50.0354 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.097 | 2.23 | +6.3% | −0.2464 to +0.5113 | no |
| pods started | 0.1 | 1 | +900.0% | −0.0204 to +1.8204 | no |
| pod start wait, total (s) | 0.4 | 2.2 | +450.0% | −0.1312 to +3.7312 | no |
| pod start wait, mean (s) | 0.4 | 1.067 | +166.7% | −0.7236 to +2.0570 | no |
| host CPU busy, the real machine under kind (%) | 39.48 | 42.45 | +7.5% | +2.5088 to +3.4387 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 759.8 | 766.8 | +0.9% | −1.9405 to +15.9405 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.347 | −44.2% | −3.9702 to −1.3362 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.0375 | −10.0% | −0.0262 to +0.0178 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.2 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job turnaround, submitted to done, mean (s) | 67.79 | 72.97 | +7.6% | −4.2598 to +14.6182 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*