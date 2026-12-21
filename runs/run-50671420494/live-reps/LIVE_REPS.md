# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.936 |
| node-hours | 2.514 | 2.492 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.5 | 271.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.5 | 269.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 132.2 | 128 |
| response time (ms), 95th percentile | 212.9 | 213.5 |
| response time (ms), 99th percentile | 274.2 | 278.7 |
| time over the response line (% of samples) | 0.008514 | 0.04341 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 48.89 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1080 | 1122 |
| utilisation (used / allocatable) | 0.05843 | 0.05803 |
| CPU used (cores), mean | 1.402 | 1.38 |
| Omni's own CPU (cores), mean | 0 | 0.06497 |
| CPU used with Omni's own (cores), mean | 1.402 | 1.445 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 465 | 468.5 |
| HPA replicas, mean | 2.087 | 2.01 |
| pods started | 0 | 0.5556 |
| pod start wait, total (s) | 0 | 1.444 |
| pod start wait, mean (s) | 0 | 0.4444 |
| host CPU busy, the real machine under kind (%) | 44.05 | 45.97 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 1431 | 1439 |
| batch: worker machines in service after the queue finished, mean | 6 | 4.962 |
| queue: job wait, submitted to its first pod running, mean (s) | 136.3 | 159.2 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 564.8 | 678.4 |
| queue: job turnaround, submitted to done, mean (s) | 783.3 | 800 |
| queue: jobs unfinished at the window's end | 10.56 | 9.889 |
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

## omni (compass law): Omni-Compass on top of native, push and pull on the HPA target and the node pool vs native, 8 paired repetitions

| Gauge | native | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.928 | −1.2% | −0.2380 to +0.0943 | no |
| node-hours | 2.515 | 2.487 | −1.1% | −0.0923 to +0.0363 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.6 | +0.1% | −0.8269 to +1.2312 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 269.3 | −0.8% | −6.9599 to +2.8225 | no |
| response time (ms), mean | 129.3 | 131.1 | +1.4% | −9.9108 to +13.4727 | no |
| response time (ms), 95th percentile | 207.1 | 217.6 | +5.1% | −9.9890 to +31.1202 | no |
| response time (ms), 99th percentile | 267.6 | 282 | +5.4% | −20.2957 to +49.0344 | no |
| time over the response line (% of samples) | 0.009579 | 0.04883 | +409.8% | −0.0215 to +0.1000 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 50.38 | +50.375 (native is 0) | +0.7745 to +99.9755 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1033 | 1106 | +7.1% | +0.6630 to +146.4162 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05788 | 0.05796 | +0.1% | −0.0026 to +0.0028 | no |
| CPU used (cores), mean | 1.389 | 1.377 | −0.9% | −0.0773 to +0.0528 | no |
| Omni's own CPU (cores), mean | 0 | 0.06545 | +0.065 (native is 0) | +0.0587 to +0.0722 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.389 | 1.442 | +3.8% | −0.0132 to +0.1196 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 469.1 | 469.5 | +0.1% | −18.0982 to +18.8634 | no |
| HPA replicas, mean | 2.076 | 1.998 | −3.8% | −0.2745 to +0.1179 | no |
| pods started | 0 | 0.625 | +0.625 (native is 0) | −0.5522 to +1.8022 | no |
| pod start wait, total (s) | 0 | 1.625 | +1.625 (native is 0) | −1.8925 to +5.1425 | no |
| pod start wait, mean (s) | 0 | 0.5 | +0.500 (native is 0) | −0.3939 to +1.3939 | no |
| host CPU busy, the real machine under kind (%) | 43.62 | 45.86 | +5.1% | +1.5067 to +2.9689 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1422 | 1429 | +0.5% | −20.5442 to +34.5442 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.962 | −17.3% | −13.2558 to +11.1788 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 135.7 | 156.5 | +15.3% | −17.3631 to +58.8214 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 565.2 | 682.9 | +20.8% | −31.7462 to +266.9962 | no |
| queue: job turnaround, submitted to done, mean (s) | 759.2 | 787.6 | +3.7% | −25.4851 to +82.3497 | no |
| queue: jobs unfinished at the window's end | 9.625 | 9.125 | −5.2% | −3.2551 to +2.2551 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*