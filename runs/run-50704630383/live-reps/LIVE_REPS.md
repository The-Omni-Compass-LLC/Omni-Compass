# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.995 |
| node-hours | 2.52 | 2.514 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.6 | 271.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.6 | 271.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 147.4 | 138 |
| response time (ms), 95th percentile | 253 | 228.3 |
| response time (ms), 99th percentile | 323.1 | 296.5 |
| time over the response line (% of samples) | 0.55 | 0.01547 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.1 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 28.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1172 | 1236 |
| utilisation (used / allocatable) | 0.05935 | 0.05787 |
| CPU used (cores), mean | 1.424 | 1.388 |
| Omni's own CPU (cores), mean | 0 | 0.06711 |
| CPU used with Omni's own (cores), mean | 1.424 | 1.455 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 455.8 | 466.5 |
| HPA replicas, mean | 2.08 | 2.111 |
| pods started | 0.1 | 0.2 |
| pod start wait, total (s) | 0.1 | 0.4 |
| pod start wait, mean (s) | 0.1 | 0.4 |
| host CPU busy, the real machine under kind (%) | 45.13 | 46.66 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 1475 | 1486 |
| batch: worker machines in service after the queue finished, mean | 6 | 5.714 |
| queue: job wait, submitted to its first pod running, mean (s) | 155.7 | 162.4 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 719.8 | 725.2 |
| queue: job turnaround, submitted to done, mean (s) | 889 | 876.3 |
| queue: jobs unfinished at the window's end | 12.5 | 12.9 |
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
| worker nodes in service, mean | 6 | 5.995 | −0.1% | −0.0147 to +0.0057 | no |
| node-hours | 2.52 | 2.514 | −0.3% | −0.0146 to +0.0018 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.6 | 271.5 | −0.4% | −2.0562 to −0.0561 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.6 | 271.4 | −0.4% | −2.1276 to −0.2680 | yes: GAIN |
| response time (ms), mean | 147.4 | 138 | −6.4% | −35.8301 to +16.9310 | no |
| response time (ms), 95th percentile | 253 | 228.3 | −9.8% | −92.6624 to +43.3194 | no |
| response time (ms), 99th percentile | 323.1 | 296.5 | −8.2% | −115.1462 to +61.9628 | no |
| time over the response line (% of samples) | 0.55 | 0.01547 | −97.2% | −1.7827 to +0.7137 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.1 | 0 | −100.0% | −3.5882 to +1.3882 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 28.7 | +28.700 (native is 0) | +8.8824 to +48.5176 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1172 | 1236 | +5.4% | −36.7707 to +163.6940 | no |
| utilisation (used / allocatable) | 0.05935 | 0.05787 | −2.5% | −0.0027 to −0.0003 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.424 | 1.388 | −2.6% | −0.0649 to −0.0083 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06711 | +0.067 (native is 0) | +0.0611 to +0.0731 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.424 | 1.455 | +2.1% | +0.0042 to +0.0569 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 455.8 | 466.5 | +2.4% | +2.2595 to +19.1795 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.08 | 2.111 | +1.5% | −0.1471 to +0.2107 | no |
| pods started | 0.1 | 0.2 | +100.0% | −0.3060 to +0.5060 | no |
| pod start wait, total (s) | 0.1 | 0.4 | +300.0% | −0.3786 to +0.9786 | no |
| pod start wait, mean (s) | 0.1 | 0.4 | +300.0% | −0.3786 to +0.9786 | no |
| host CPU busy, the real machine under kind (%) | 45.13 | 46.66 | +3.4% | +0.8092 to +2.2521 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1475 | 1486 | +0.8% | −22.0133 to +44.4133 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 5.714 | −4.8% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 155.7 | 162.4 | +4.3% | −48.2500 to +61.6833 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 719.8 | 725.2 | +0.8% | −217.9969 to +228.7969 | no |
| queue: job turnaround, submitted to done, mean (s) | 889 | 876.3 | −1.4% | −64.8092 to +39.3758 | no |
| queue: jobs unfinished at the window's end | 12.5 | 12.9 | +3.2% | −1.6006 to +2.4006 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*