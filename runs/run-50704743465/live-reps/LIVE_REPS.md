# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.052 |
| node-hours | 2.512 | 1.698 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.1 | 270.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.1 | 209.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 220.1 | 228.2 |
| response time (ms), 95th percentile | 680.9 | 847.8 |
| response time (ms), 99th percentile | 903.1 | 1111 |
| time over the response line (% of samples) | 7.191 | 9.104 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.9 | 4.8 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 176.4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.635 | 10.63 |
| utilisation (used / allocatable) | 0.0544 | 0.08168 |
| CPU used (cores), mean | 1.306 | 1.299 |
| Omni's own CPU (cores), mean | 0 | 0.06671 |
| CPU used with Omni's own (cores), mean | 1.306 | 1.366 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.7 | 389.1 |
| HPA replicas, mean | 1.934 | 2.09 |
| pods started | 0 | 0.3 |
| pod start wait, total (s) | 0 | 0.7 |
| pod start wait, mean (s) | 0 | 0.5 |
| host CPU busy, the real machine under kind (%) | 37.8 | 41.32 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 757.3 | 769.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.062 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.25 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 2 |
| queue: job turnaround, submitted to done, mean (s) | 63.13 | 75.41 |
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
| worker nodes in service, mean | 6 | 4.052 | −32.5% | −2.8052 to −1.0911 | yes: GAIN |
| node-hours | 2.512 | 1.698 | −32.4% | −1.1725 to −0.4559 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.1 | 270.5 | +0.2% | −0.6551 to +1.4768 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.1 | 209.2 | −22.5% | −88.0169 to −33.6864 | yes: GAIN |
| response time (ms), mean | 220.1 | 228.2 | +3.7% | −24.2242 to +40.2967 | no |
| response time (ms), 95th percentile | 680.9 | 847.8 | +24.5% | +24.2827 to +309.4533 | yes: LOSS |
| response time (ms), 99th percentile | 903.1 | 1111 | +23.0% | −15.8332 to +431.6352 | no |
| time over the response line (% of samples) | 7.191 | 9.104 | +26.6% | −1.7299 to +5.5560 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.9 | 4.8 | +23.1% | −0.4676 to +2.2676 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 176.4 | +176.400 (native is 0) | +92.2804 to +260.5196 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.635 | 10.63 | +23.0% | −1.8727 to +5.8527 | no |
| utilisation (used / allocatable) | 0.0544 | 0.08168 | +50.1% | +0.0154 to +0.0391 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.306 | 1.299 | −0.5% | −0.0537 to +0.0407 | no |
| Omni's own CPU (cores), mean | 0 | 0.06671 | +0.067 (native is 0) | +0.0611 to +0.0724 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.306 | 1.366 | +4.6% | +0.0087 to +0.1117 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.7 | 389.1 | −23.8% | −175.6978 to −67.4336 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.934 | 2.09 | +8.1% | −0.0991 to +0.4120 | no |
| pods started | 0 | 0.3 | +0.300 (native is 0) | −0.1828 to +0.7828 | no |
| pod start wait, total (s) | 0 | 0.7 | +0.700 (native is 0) | −0.3690 to +1.7690 | no |
| pod start wait, mean (s) | 0 | 0.5 | +0.500 (native is 0) | −0.2726 to +1.2726 | no |
| host CPU busy, the real machine under kind (%) | 37.8 | 41.32 | +9.3% | +2.7734 to +4.2619 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 757.3 | 769.8 | +1.7% | −0.6518 to +25.6518 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.062 | −49.0% | −4.0995 to −1.7764 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.25 | +361.5% | −0.2478 to +0.6395 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 2 | +566.7% | −2.1454 to +5.5454 | no |
| queue: job turnaround, submitted to done, mean (s) | 63.13 | 75.41 | +19.4% | −1.4248 to +25.9748 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*