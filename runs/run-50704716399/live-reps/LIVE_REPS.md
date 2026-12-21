# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.329 |
| node-hours | 2.514 | 1.813 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 218.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 252.4 | 240.7 |
| response time (ms), 95th percentile | 985.4 | 1026 |
| response time (ms), 99th percentile | 1280 | 1372 |
| time over the response line (% of samples) | 7.329 | 8.397 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5 | 6.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 73.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 83.33 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 17.26 |
| utilisation (used / allocatable) | 0.05722 | 0.079 |
| CPU used (cores), mean | 1.373 | 1.356 |
| Omni's own CPU (cores), mean | 0 | 0.07643 |
| CPU used with Omni's own (cores), mean | 1.373 | 1.433 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 480.2 | 387.3 |
| HPA replicas, mean | 2.056 | 2.064 |
| pods started | 0.2 | 0.1 |
| pod start wait, total (s) | 0.3 | 0.2 |
| pod start wait, mean (s) | 0.3 | 0.2 |
| host CPU busy, the real machine under kind (%) | 42.23 | 45.2 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 782.6 | 789 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.043 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8458 | 1.125 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 4 |
| queue: job turnaround, submitted to done, mean (s) | 87.87 | 92.99 |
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
| worker nodes in service, mean | 6 | 4.329 | −27.8% | −2.2982 to −1.0438 | yes: GAIN |
| node-hours | 2.514 | 1.813 | −27.9% | −0.9652 to −0.4384 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.3 | −0.0% | −0.9168 to +0.7240 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 218.8 | −19.4% | −72.5502 to −32.7093 | yes: GAIN |
| response time (ms), mean | 252.4 | 240.7 | −4.6% | −33.3923 to +10.0965 | no |
| response time (ms), 95th percentile | 985.4 | 1026 | +4.2% | −17.9310 to +99.8400 | no |
| response time (ms), 99th percentile | 1280 | 1372 | +7.2% | −39.4268 to +223.5808 | no |
| time over the response line (% of samples) | 7.329 | 8.397 | +14.6% | −0.2135 to +2.3500 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5 | 6.3 | +26.0% | +0.2310 to +2.3690 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 73.4 | +73.400 (native is 0) | +39.2875 to +107.5125 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 17.26 | +15.3% | −0.9712 to +5.5479 | no |
| utilisation (used / allocatable) | 0.05722 | 0.079 | +38.1% | +0.0130 to +0.0306 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.373 | 1.356 | −1.2% | −0.0422 to +0.0087 | no |
| Omni's own CPU (cores), mean | 0 | 0.07643 | +0.076 (native is 0) | +0.0703 to +0.0826 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.373 | 1.433 | +4.3% | +0.0302 to +0.0893 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 480.2 | 387.3 | −19.4% | −131.2171 to −54.7290 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.056 | 2.064 | +0.4% | −0.1756 to +0.1923 | no |
| pods started | 0.2 | 0.1 | −50.0% | −0.5060 to +0.3060 | no |
| pod start wait, total (s) | 0.3 | 0.2 | −33.3% | −0.8113 to +0.6113 | no |
| pod start wait, mean (s) | 0.3 | 0.2 | −33.3% | −0.8113 to +0.6113 | no |
| host CPU busy, the real machine under kind (%) | 42.23 | 45.2 | +7.0% | +2.6572 to +3.2879 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 782.6 | 789 | +0.8% | +1.5112 to +11.2888 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.043 | −49.3% | −3.8454 to −2.0685 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8458 | 1.125 | +33.0% | +0.0053 to +0.5531 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 4 | +90.5% | −0.5187 to +4.3187 | no |
| queue: job turnaround, submitted to done, mean (s) | 87.87 | 92.99 | +5.8% | +0.8513 to +9.3821 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*