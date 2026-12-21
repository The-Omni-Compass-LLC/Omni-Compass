# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.167 |
| node-hours | 2.512 | 1.748 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.5 | 271.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.5 | 214.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 246.2 | 232.5 |
| response time (ms), 95th percentile | 973.6 | 1050 |
| response time (ms), 99th percentile | 1251 | 1332 |
| time over the response line (% of samples) | 6.953 | 7.006 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.6 | 4.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 78.57 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.273 | 8.445 |
| utilisation (used / allocatable) | 0.0577 | 0.0837 |
| CPU used (cores), mean | 1.385 | 1.357 |
| Omni's own CPU (cores), mean | 0 | 0.06941 |
| CPU used with Omni's own (cores), mean | 1.385 | 1.427 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 478.6 | 375.7 |
| HPA replicas, mean | 2.01 | 2.217 |
| pods started | 0 | 0.9 |
| pod start wait, total (s) | 0 | 1.4 |
| pod start wait, mean (s) | 0 | 0.5 |
| host CPU busy, the real machine under kind (%) | 40.08 | 42.84 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 769.8 | 776.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.174 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.075 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.5 |
| queue: job turnaround, submitted to done, mean (s) | 76.58 | 82.19 |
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
| worker nodes in service, mean | 6 | 4.167 | −30.6% | −2.7010 to −0.9652 | yes: GAIN |
| node-hours | 2.512 | 1.748 | −30.4% | −1.1310 to −0.3974 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.5 | 271.8 | +0.1% | −0.6400 to +1.2844 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.5 | 214.2 | −21.1% | −84.9812 to −29.6077 | yes: GAIN |
| response time (ms), mean | 246.2 | 232.5 | −5.6% | −35.4478 to +8.1017 | no |
| response time (ms), 95th percentile | 973.6 | 1050 | +7.8% | −17.2313 to +170.0633 | no |
| response time (ms), 99th percentile | 1251 | 1332 | +6.4% | −6.9716 to +168.1444 | no |
| time over the response line (% of samples) | 6.953 | 7.006 | +0.8% | −0.6639 to +0.7704 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.6 | 4.6 | ±0.0% | −0.3372 to +0.3372 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135.1 | +135.100 (native is 0) | +67.2346 to +202.9654 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.273 | 8.445 | +2.1% | −1.6748 to +2.0182 | no |
| utilisation (used / allocatable) | 0.0577 | 0.0837 | +45.1% | +0.0130 to +0.0390 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.385 | 1.357 | −2.0% | −0.0466 to −0.0083 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06941 | +0.069 (native is 0) | +0.0628 to +0.0760 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.385 | 1.427 | +3.0% | +0.0186 to +0.0654 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 478.6 | 375.7 | −21.5% | −155.3460 to −50.4031 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.217 | +10.3% | −0.1012 to +0.5141 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.2898 to +2.0898 | no |
| pod start wait, total (s) | 0 | 1.4 | +1.400 (native is 0) | −0.3907 to +3.1907 | no |
| pod start wait, mean (s) | 0 | 0.5 | +0.500 (native is 0) | −0.0840 to +1.0840 | no |
| host CPU busy, the real machine under kind (%) | 40.08 | 42.84 | +6.9% | +2.1994 to +3.3298 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 769.8 | 776.8 | +0.9% | −0.9224 to +14.9224 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.174 | −47.1% | −4.0425 to −1.6089 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.075 | 0.075 | ±0.0% | −0.0397 to +0.0397 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.5 | +25.0% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 76.58 | 82.19 | +7.3% | −1.8790 to +13.0957 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*