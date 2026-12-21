# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.022 |
| node-hours | 2.514 | 1.685 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.1 | 270.1 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.1 | 207.9 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 159 | 144.4 |
| response time (ms), 95th percentile | 445.1 | 542 |
| response time (ms), 99th percentile | 704.7 | 745.6 |
| time over the response line (% of samples) | 2.548 | 3.196 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.4 | 2.8 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 157.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.133 | 7.005 |
| utilisation (used / allocatable) | 0.05338 | 0.08096 |
| CPU used (cores), mean | 1.281 | 1.266 |
| Omni's own CPU (cores), mean | 0 | 0.06906 |
| CPU used with Omni's own (cores), mean | 1.281 | 1.335 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 509.6 | 391.7 |
| HPA replicas, mean | 2.05 | 2.063 |
| pods started | 0.1 | 0.5 |
| pod start wait, total (s) | 0.2 | 0.8 |
| pod start wait, mean (s) | 0.2 | 0.4667 |
| host CPU busy, the real machine under kind (%) | 37.42 | 40.25 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 739.3 | 741.3 |
| batch: worker machines in service after the queue finished, mean | 6 | 2.97 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 0.0375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.3 |
| queue: job turnaround, submitted to done, mean (s) | 45.71 | 48 |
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
| worker nodes in service, mean | 6 | 4.022 | −33.0% | −2.7545 to −1.2006 | yes: GAIN |
| node-hours | 2.514 | 1.685 | −33.0% | −1.1500 to −0.5092 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.1 | 270.1 | −0.0% | −0.7832 to +0.7789 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.1 | 207.9 | −23.0% | −86.1840 to −38.1828 | yes: GAIN |
| response time (ms), mean | 159 | 144.4 | −9.2% | −41.0008 to +11.8042 | no |
| response time (ms), 95th percentile | 445.1 | 542 | +21.8% | −135.7480 to +329.5900 | no |
| response time (ms), 99th percentile | 704.7 | 745.6 | +5.8% | −17.3720 to +99.2704 | no |
| time over the response line (% of samples) | 2.548 | 3.196 | +25.4% | −0.1365 to +1.4320 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.4 | 2.8 | +16.7% | −0.1001 to +0.9001 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 157.5 | +157.500 (native is 0) | +91.8975 to +223.1025 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.133 | 7.005 | −1.8% | −1.8212 to +1.5646 | no |
| utilisation (used / allocatable) | 0.05338 | 0.08096 | +51.7% | +0.0165 to +0.0386 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.281 | 1.266 | −1.2% | −0.0407 to +0.0102 | no |
| Omni's own CPU (cores), mean | 0 | 0.06906 | +0.069 (native is 0) | +0.0628 to +0.0753 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.281 | 1.335 | +4.2% | +0.0259 to +0.0818 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 509.6 | 391.7 | −23.1% | −163.7502 to −72.1273 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.05 | 2.063 | +0.7% | −0.2600 to +0.2867 | no |
| pods started | 0.1 | 0.5 | +400.0% | −0.3689 to +1.1689 | no |
| pod start wait, total (s) | 0.2 | 0.8 | +300.0% | −0.7146 to +1.9146 | no |
| pod start wait, mean (s) | 0.2 | 0.4667 | +133.3% | −0.5265 to +1.0599 | no |
| host CPU busy, the real machine under kind (%) | 37.42 | 40.25 | +7.5% | +2.3749 to +3.2705 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 739.3 | 741.3 | +0.3% | −1.6317 to +5.6317 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.97 | −50.5% | −4.0733 to −1.9864 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 0.0375 | −18.2% | −0.0391 to +0.0224 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.3 | +50.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 45.71 | 48 | +5.0% | −1.0911 to +5.6661 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*