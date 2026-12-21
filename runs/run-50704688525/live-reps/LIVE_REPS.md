# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 6 |
| node-hours | 2.517 | 2.515 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 271.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 121.5 | 122.5 |
| response time (ms), 95th percentile | 201.3 | 204.8 |
| response time (ms), 99th percentile | 263.3 | 263.6 |
| time over the response line (% of samples) | 0.01551 | 0.007692 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 32.2 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1062 | 1132 |
| utilisation (used / allocatable) | 0.06008 | 0.05893 |
| CPU used (cores), mean | 1.442 | 1.414 |
| Omni's own CPU (cores), mean | 0 | 0.06295 |
| CPU used with Omni's own (cores), mean | 1.442 | 1.477 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 450.3 | 458.5 |
| HPA replicas, mean | 2.005 | 1.963 |
| pods started | 0.2 | 0.2 |
| pod start wait, total (s) | 0.4 | 0.3 |
| pod start wait, mean (s) | 0.4 | 0.3 |
| host CPU busy, the real machine under kind (%) | 45.28 | 46.46 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 1479 | 1506 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 |
| queue: job wait, submitted to its first pod running, mean (s) | 138.6 | 168.8 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 612.3 | 692.7 |
| queue: job turnaround, submitted to done, mean (s) | 803.4 | 836.9 |
| queue: jobs unfinished at the window's end | 6.2 | 9.2 |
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
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.515 | −0.1% | −0.0116 to +0.0086 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.8 | −0.2% | −1.8652 to +0.8649 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 271.8 | −0.2% | −1.8652 to +0.8649 | no |
| response time (ms), mean | 121.5 | 122.5 | +0.8% | −2.1237 to +4.0614 | no |
| response time (ms), 95th percentile | 201.3 | 204.8 | +1.7% | −5.3565 to +12.2325 | no |
| response time (ms), 99th percentile | 263.3 | 263.6 | +0.1% | −8.7731 to +9.4043 | no |
| time over the response line (% of samples) | 0.01551 | 0.007692 | −50.4% | −0.0256 to +0.0099 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 32.2 | +32.200 (native is 0) | +18.7678 to +45.6322 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1062 | 1132 | +6.7% | +15.4623 to +126.2410 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.06008 | 0.05893 | −1.9% | −0.0023 to +0.0000 | no |
| CPU used (cores), mean | 1.442 | 1.414 | −1.9% | −0.0559 to +0.0008 | no |
| Omni's own CPU (cores), mean | 0 | 0.06295 | +0.063 (native is 0) | +0.0573 to +0.0686 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.442 | 1.477 | +2.5% | +0.0032 to +0.0676 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 450.3 | 458.5 | +1.8% | +0.2455 to +16.2723 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.005 | 1.963 | −2.1% | −0.1521 to +0.0685 | no |
| pods started | 0.2 | 0.2 | ±0.0% | −0.4769 to +0.4769 | no |
| pod start wait, total (s) | 0.4 | 0.3 | −25.0% | −0.9564 to +0.7564 | no |
| pod start wait, mean (s) | 0.4 | 0.3 | −25.0% | −0.9564 to +0.7564 | no |
| host CPU busy, the real machine under kind (%) | 45.28 | 46.46 | +2.6% | +0.2991 to +2.0643 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1479 | 1506 | +1.8% | −24.8144 to +78.4144 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 138.6 | 168.8 | +21.8% | +4.8154 to +55.6180 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 612.3 | 692.7 | +13.1% | −80.1854 to +240.9854 | no |
| queue: job turnaround, submitted to done, mean (s) | 803.4 | 836.9 | +4.2% | −11.3033 to +78.3533 | no |
| queue: jobs unfinished at the window's end | 6.2 | 9.2 | +48.4% | +0.5919 to +5.4081 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*