# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.375 |
| node-hours | 2.512 | 1.833 |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 270.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 219.5 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 189.1 | 205.9 |
| response time (ms), 95th percentile | 648 | 882.9 |
| response time (ms), 99th percentile | 903.3 | 1196 |
| time over the response line (% of samples) | 5.241 | 7.655 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.9 | 5.9 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 92.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.22 | 12.53 |
| utilisation (used / allocatable) | 0.05369 | 0.07724 |
| CPU used (cores), mean | 1.288 | 1.302 |
| Omni's own CPU (cores), mean | 0 | 0.07208 |
| CPU used with Omni's own (cores), mean | 1.288 | 1.374 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 507.8 | 403 |
| HPA replicas, mean | 1.938 | 2.19 |
| pods started | 0.1 | 0.6 |
| pod start wait, total (s) | 0.2 | 1.2 |
| pod start wait, mean (s) | 0.2 | 0.5333 |
| host CPU busy, the real machine under kind (%) | 39.55 | 43.22 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 751.8 | 774.4 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.438 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7 | 0.875 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.2 | 1.6 |
| queue: job turnaround, submitted to done, mean (s) | 59.83 | 79.53 |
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
| worker nodes in service, mean | 6 | 4.375 | −27.1% | −2.5173 to −0.7326 | yes: GAIN |
| node-hours | 2.512 | 1.833 | −27.0% | −1.0533 to −0.3055 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 270.5 | +0.2% | −0.6542 to +1.8250 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 219.5 | −18.7% | −78.9673 to −21.9703 | yes: GAIN |
| response time (ms), mean | 189.1 | 205.9 | +8.9% | −29.2524 to +62.8510 | no |
| response time (ms), 95th percentile | 648 | 882.9 | +36.3% | −35.8695 to +505.7955 | no |
| response time (ms), 99th percentile | 903.3 | 1196 | +32.4% | +13.9806 to +570.5760 | yes: LOSS |
| time over the response line (% of samples) | 5.241 | 7.655 | +46.1% | −0.5730 to +5.4009 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.9 | 5.9 | +51.3% | +0.1226 to +3.8774 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 92.5 | +92.500 (native is 0) | +45.8686 to +139.1314 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.22 | 12.53 | +2.6% | −3.6842 to +4.3109 | no |
| utilisation (used / allocatable) | 0.05369 | 0.07724 | +43.9% | +0.0111 to +0.0360 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.288 | 1.302 | +1.1% | −0.0524 to +0.0800 | no |
| Omni's own CPU (cores), mean | 0 | 0.07208 | +0.072 (native is 0) | +0.0663 to +0.0779 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.288 | 1.374 | +6.7% | +0.0177 to +0.1540 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 507.8 | 403 | −20.6% | −158.4863 to −51.1669 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.938 | 2.19 | +13.0% | +0.1189 to +0.3835 | yes: power given |
| pods started | 0.1 | 0.6 | +500.0% | −0.3430 to +1.3430 | no |
| pod start wait, total (s) | 0.2 | 1.2 | +500.0% | −0.8469 to +2.8469 | no |
| pod start wait, mean (s) | 0.2 | 0.5333 | +166.7% | −0.5373 to +1.2040 | no |
| host CPU busy, the real machine under kind (%) | 39.55 | 43.22 | +9.3% | +2.0235 to +5.3180 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 751.8 | 774.4 | +3.0% | −6.5325 to +51.7325 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.438 | −42.7% | −3.7682 to −1.3560 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7 | 0.875 | +25.0% | +0.0251 to +0.3249 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.2 | 1.6 | +33.3% | −0.2911 to +1.0911 | no |
| queue: job turnaround, submitted to done, mean (s) | 59.83 | 79.53 | +32.9% | −6.1812 to +45.5728 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*