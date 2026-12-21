# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.695 |
| node-hours | 2.515 | 1.969 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 231.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 318.6 | 307.4 |
| response time (ms), 95th percentile | 1271 | 1389 |
| response time (ms), 99th percentile | 1620 | 1774 |
| time over the response line (% of samples) | 10.85 | 11.19 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.7 | 8.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 69.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 80 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.85 | 21.11 |
| utilisation (used / allocatable) | 0.05912 | 0.07749 |
| CPU used (cores), mean | 1.419 | 1.412 |
| Omni's own CPU (cores), mean | 0 | 0.07769 |
| CPU used with Omni's own (cores), mean | 1.419 | 1.49 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.2 | 392.1 |
| HPA replicas, mean | 1.986 | 2.25 |
| pods started | 0.2 | 1.1 |
| pod start wait, total (s) | 0.4 | 2.4 |
| pod start wait, mean (s) | 0.4 | 0.725 |
| host CPU busy, the real machine under kind (%) | 43.07 | 46.56 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 797.5 | 810.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.889 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.9167 | 1.137 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 2.8 |
| queue: job turnaround, submitted to done, mean (s) | 103.6 | 115 |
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
| worker nodes in service, mean | 6 | 4.695 | −21.8% | −2.2005 to −0.4105 | yes: GAIN |
| node-hours | 2.515 | 1.969 | −21.7% | −0.9219 to −0.1704 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 272.7 | +0.2% | −0.4297 to +1.3636 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 231.6 | −14.9% | −68.9053 to −12.4317 | yes: GAIN |
| response time (ms), mean | 318.6 | 307.4 | −3.5% | −41.9577 to +19.5814 | no |
| response time (ms), 95th percentile | 1271 | 1389 | +9.3% | +23.5335 to +211.9135 | yes: LOSS |
| response time (ms), 99th percentile | 1620 | 1774 | +9.5% | +30.0338 to +278.7506 | yes: LOSS |
| time over the response line (% of samples) | 10.85 | 11.19 | +3.2% | −1.0692 to +1.7677 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.7 | 8.3 | +7.8% | −0.3656 to +1.5656 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 69.3 | +69.300 (native is 0) | +30.2066 to +108.3934 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.85 | 21.11 | +25.3% | −0.4884 to +9.0017 | no |
| utilisation (used / allocatable) | 0.05912 | 0.07749 | +31.1% | +0.0056 to +0.0312 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.419 | 1.412 | −0.5% | −0.0376 to +0.0247 | no |
| Omni's own CPU (cores), mean | 0 | 0.07769 | +0.078 (native is 0) | +0.0706 to +0.0848 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.419 | 1.49 | +5.0% | +0.0362 to +0.1063 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.2 | 392.1 | −16.2% | −128.8110 to −23.3155 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.986 | 2.25 | +13.3% | +0.0687 to +0.4596 | yes: power given |
| pods started | 0.2 | 1.1 | +450.0% | −0.3818 to +2.1818 | no |
| pod start wait, total (s) | 0.4 | 2.4 | +500.0% | −1.3888 to +5.3888 | no |
| pod start wait, mean (s) | 0.4 | 0.725 | +81.3% | −0.7281 to +1.3781 | no |
| host CPU busy, the real machine under kind (%) | 43.07 | 46.56 | +8.1% | +2.9854 to +3.9945 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 797.5 | 810.8 | +1.7% | +3.0498 to +23.5502 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.889 | −35.2% | −3.3940 to −0.8281 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.9167 | 1.137 | +24.1% | −0.1557 to +0.5973 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.1 | 2.8 | +33.3% | −0.6509 to +2.0509 | no |
| queue: job turnaround, submitted to done, mean (s) | 103.6 | 115 | +11.0% | +3.6644 to +19.0856 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*