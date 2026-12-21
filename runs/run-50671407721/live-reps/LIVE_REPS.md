# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.33 |
| node-hours | 2.51 | 1.817 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 219.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 279.7 | 253.9 |
| response time (ms), 95th percentile | 1149 | 1235 |
| response time (ms), 99th percentile | 1479 | 1615 |
| time over the response line (% of samples) | 9.096 | 8.359 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.9 | 6.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 138.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 9.74 |
| utilisation (used / allocatable) | 0.05886 | 0.08269 |
| CPU used (cores), mean | 1.413 | 1.387 |
| Omni's own CPU (cores), mean | 0 | 0.06871 |
| CPU used with Omni's own (cores), mean | 1.413 | 1.456 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.8 | 378 |
| HPA replicas, mean | 2.085 | 2.159 |
| pods started | 0.5 | 0.6 |
| pod start wait, total (s) | 0.7 | 0.8 |
| pod start wait, mean (s) | 0.5 | 0.4 |
| host CPU busy, the real machine under kind (%) | 40.82 | 43.35 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 783.2 | 791.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.59 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0375 | 0.1333 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 1.1 |
| queue: job turnaround, submitted to done, mean (s) | 90.41 | 96.78 |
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
| worker nodes in service, mean | 6 | 4.33 | −27.8% | −2.6701 to −0.6696 | yes: GAIN |
| node-hours | 2.51 | 1.817 | −27.6% | −1.1107 to −0.2742 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.3 | +0.2% | −0.3202 to +1.5180 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 219.7 | −19.1% | −83.6360 to −20.2828 | yes: GAIN |
| response time (ms), mean | 279.7 | 253.9 | −9.2% | −58.9358 to +7.3187 | no |
| response time (ms), 95th percentile | 1149 | 1235 | +7.5% | −37.2671 to +208.7911 | no |
| response time (ms), 99th percentile | 1479 | 1615 | +9.2% | −3.5289 to +275.1495 | no |
| time over the response line (% of samples) | 9.096 | 8.359 | −8.1% | −2.6143 to +1.1397 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.9 | 6.2 | +5.1% | −0.2889 to +0.8889 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 138.6 | +138.600 (native is 0) | +51.3396 to +225.8604 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 9.74 | −3.7% | −2.3891 to +1.6491 | no |
| utilisation (used / allocatable) | 0.05886 | 0.08269 | +40.5% | +0.0097 to +0.0380 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.413 | 1.387 | −1.8% | −0.0659 to +0.0146 | no |
| Omni's own CPU (cores), mean | 0 | 0.06871 | +0.069 (native is 0) | +0.0615 to +0.0759 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.413 | 1.456 | +3.0% | −0.0029 to +0.0889 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.8 | 378 | −20.1% | −150.6576 to −39.0066 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.085 | 2.159 | +3.5% | −0.1048 to +0.2526 | no |
| pods started | 0.5 | 0.6 | +20.0% | −0.8802 to +1.0802 | no |
| pod start wait, total (s) | 0.7 | 0.8 | +14.3% | −1.3484 to +1.5484 | no |
| pod start wait, mean (s) | 0.5 | 0.4 | −20.0% | −0.8113 to +0.6113 | no |
| host CPU busy, the real machine under kind (%) | 40.82 | 43.35 | +6.2% | +1.6212 to +3.4376 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.2 | 791.2 | +1.0% | +1.2140 to +14.7860 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.59 | −40.2% | −3.7489 to −1.0707 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0375 | 0.1333 | +255.6% | −0.1121 to +0.3038 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 1.1 | +1000.0% | −0.7843 to +2.7843 | no |
| queue: job turnaround, submitted to done, mean (s) | 90.41 | 96.78 | +7.0% | +0.4836 to +12.2498 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*