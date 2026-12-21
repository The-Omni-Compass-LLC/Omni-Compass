# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.327 |
| node-hours | 2.512 | 1.815 |
| energy, parked workers still on at idle power (Wh, declared model) | 271 | 271.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271 | 218.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 234.2 | 205.2 |
| response time (ms), 95th percentile | 810.6 | 831.1 |
| response time (ms), 99th percentile | 1054 | 1130 |
| time over the response line (% of samples) | 5.615 | 6.275 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.4 | 4.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 127.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 78.57 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.923 | 7.618 |
| utilisation (used / allocatable) | 0.05678 | 0.07815 |
| CPU used (cores), mean | 1.363 | 1.324 |
| Omni's own CPU (cores), mean | 0 | 0.07161 |
| CPU used with Omni's own (cores), mean | 1.363 | 1.395 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 484 | 394.5 |
| HPA replicas, mean | 2.015 | 2.006 |
| pods started | 0.1 | 0.2 |
| pod start wait, total (s) | 0.2 | 0.4 |
| pod start wait, mean (s) | 0.2 | 0.4 |
| host CPU busy, the real machine under kind (%) | 39.66 | 42.19 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 758.8 | 760.7 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.406 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 0.0375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.3 |
| queue: job turnaround, submitted to done, mean (s) | 64.81 | 65.59 |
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
| worker nodes in service, mean | 6 | 4.327 | −27.9% | −2.4650 to −0.8809 | yes: GAIN |
| node-hours | 2.512 | 1.815 | −27.7% | −1.0289 to −0.3648 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271 | 271.2 | +0.1% | −0.4733 to +0.8782 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271 | 218.6 | −19.3% | −77.5976 to −27.2516 | yes: GAIN |
| response time (ms), mean | 234.2 | 205.2 | −12.4% | −52.3899 to −5.6156 | yes: GAIN |
| response time (ms), 95th percentile | 810.6 | 831.1 | +2.5% | −86.8774 to +127.9914 | no |
| response time (ms), 99th percentile | 1054 | 1130 | +7.2% | −50.1835 to +201.7779 | no |
| time over the response line (% of samples) | 5.615 | 6.275 | +11.7% | −1.1551 to +2.4736 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.4 | 4.6 | +4.5% | −0.4573 to +0.8573 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 127.8 | +127.800 (native is 0) | +64.2312 to +191.3688 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.923 | 7.618 | −3.8% | −1.8353 to +1.2253 | no |
| utilisation (used / allocatable) | 0.05678 | 0.07815 | +37.6% | +0.0105 to +0.0323 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.363 | 1.324 | −2.9% | −0.0801 to +0.0021 | no |
| Omni's own CPU (cores), mean | 0 | 0.07161 | +0.072 (native is 0) | +0.0656 to +0.0776 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.363 | 1.395 | +2.4% | −0.0105 to +0.0758 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 484 | 394.5 | −18.5% | −134.7131 to −44.3245 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.015 | 2.006 | −0.4% | −0.1253 to +0.1078 | no |
| pods started | 0.1 | 0.2 | +100.0% | −0.3060 to +0.5060 | no |
| pod start wait, total (s) | 0.2 | 0.4 | +100.0% | −0.6793 to +1.0793 | no |
| pod start wait, mean (s) | 0.2 | 0.4 | +100.0% | −0.6793 to +1.0793 | no |
| host CPU busy, the real machine under kind (%) | 39.66 | 42.19 | +6.4% | +1.8584 to +3.2141 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 758.8 | 760.7 | +0.3% | −4.0604 to +7.8604 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.406 | −43.2% | −3.6788 to −1.5099 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0625 | 0.0375 | −40.0% | −0.1009 to +0.0509 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.3 | ±0.0% | −0.3372 to +0.3372 | no |
| queue: job turnaround, submitted to done, mean (s) | 64.81 | 65.59 | +1.2% | −5.3358 to +6.8858 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*