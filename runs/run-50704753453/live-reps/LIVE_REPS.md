# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.057 |
| node-hours | 2.512 | 1.703 |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 270.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 209.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 194 | 170.3 |
| response time (ms), 95th percentile | 686.7 | 751.5 |
| response time (ms), 99th percentile | 923.9 | 983.1 |
| time over the response line (% of samples) | 4.464 | 4.166 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.1 | 2.9 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 154.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 93.33 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.592 | 8.243 |
| utilisation (used / allocatable) | 0.05383 | 0.0818 |
| CPU used (cores), mean | 1.292 | 1.287 |
| Omni's own CPU (cores), mean | 0 | 0.06674 |
| CPU used with Omni's own (cores), mean | 1.292 | 1.354 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 511.2 | 387.4 |
| HPA replicas, mean | 1.98 | 2.126 |
| pods started | 0.2 | 0.7 |
| pod start wait, total (s) | 0.3 | 1.3 |
| pod start wait, mean (s) | 0.3 | 0.5833 |
| host CPU busy, the real machine under kind (%) | 37.53 | 40.38 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 750.6 | 755.6 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.131 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.0375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.3 |
| queue: job turnaround, submitted to done, mean (s) | 56.7 | 61.97 |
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
| worker nodes in service, mean | 6 | 4.057 | −32.4% | −2.8029 to −1.0831 | yes: GAIN |
| node-hours | 2.512 | 1.703 | −32.2% | −1.1713 to −0.4465 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 270.8 | +0.3% | −0.0699 to +1.8405 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 209.7 | −22.3% | −87.5358 to −33.0020 | yes: GAIN |
| response time (ms), mean | 194 | 170.3 | −12.3% | −34.3819 to −13.1763 | yes: GAIN |
| response time (ms), 95th percentile | 686.7 | 751.5 | +9.4% | −37.6707 to +167.4057 | no |
| response time (ms), 99th percentile | 923.9 | 983.1 | +6.4% | −40.7744 to +159.3296 | no |
| time over the response line (% of samples) | 4.464 | 4.166 | −6.7% | −1.2455 to +0.6489 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.1 | 2.9 | −6.5% | −0.9388 to +0.5388 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 154.1 | +154.100 (native is 0) | +86.0472 to +222.1528 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.592 | 8.243 | −4.1% | −1.5375 to +0.8408 | no |
| utilisation (used / allocatable) | 0.05383 | 0.0818 | +52.0% | +0.0148 to +0.0412 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.292 | 1.287 | −0.3% | −0.0485 to +0.0395 | no |
| Omni's own CPU (cores), mean | 0 | 0.06674 | +0.067 (native is 0) | +0.0599 to +0.0736 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.292 | 1.354 | +4.8% | +0.0167 to +0.1078 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 511.2 | 387.4 | −24.2% | −183.7938 to −63.6733 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.98 | 2.126 | +7.4% | −0.0580 to +0.3494 | no |
| pods started | 0.2 | 0.7 | +250.0% | −0.4685 to +1.4685 | no |
| pod start wait, total (s) | 0.3 | 1.3 | +333.3% | −0.7843 to +2.7843 | no |
| pod start wait, mean (s) | 0.3 | 0.5833 | +94.4% | −0.7062 to +1.2729 | no |
| host CPU busy, the real machine under kind (%) | 37.53 | 40.38 | +7.6% | +2.2305 to +3.4702 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 750.6 | 755.6 | +0.7% | −3.3826 to +13.3826 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.131 | −47.8% | −4.0120 to −1.7255 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.0375 | +12.5% | −0.0315 to +0.0398 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.3 | +50.0% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 56.7 | 61.97 | +9.3% | −1.8602 to +12.4019 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*