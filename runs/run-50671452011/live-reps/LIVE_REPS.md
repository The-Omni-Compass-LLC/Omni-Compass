# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.002 |
| node-hours | 2.519 | 1.682 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 207.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 232.3 | 209.5 |
| response time (ms), 95th percentile | 729.4 | 764.4 |
| response time (ms), 99th percentile | 988 | 1016 |
| time over the response line (% of samples) | 8.558 | 9.178 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 5.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 164 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.08 | 8.322 |
| utilisation (used / allocatable) | 0.0538 | 0.07923 |
| CPU used (cores), mean | 1.291 | 1.258 |
| Omni's own CPU (cores), mean | 0 | 0.06617 |
| CPU used with Omni's own (cores), mean | 1.291 | 1.324 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 518.5 | 398.5 |
| HPA replicas, mean | 1.916 | 2.205 |
| pods started | 0 | 1 |
| pod start wait, total (s) | 0 | 2.9 |
| pod start wait, mean (s) | 0 | 0.9933 |
| host CPU busy, the real machine under kind (%) | 37.46 | 40.1 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 755.8 | 758.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 2.912 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 0.03333 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.1 |
| queue: job turnaround, submitted to done, mean (s) | 62.07 | 64.46 |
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
| worker nodes in service, mean | 6 | 4.002 | −33.3% | −2.7734 to −1.2219 | yes: GAIN |
| node-hours | 2.519 | 1.682 | −33.2% | −1.1640 to −0.5102 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 270.8 | +0.1% | −0.6727 to +1.0748 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 207.8 | −23.2% | −87.5045 to −38.0559 | yes: GAIN |
| response time (ms), mean | 232.3 | 209.5 | −9.8% | −36.7725 to −8.8778 | yes: GAIN |
| response time (ms), 95th percentile | 729.4 | 764.4 | +4.8% | −33.2341 to +103.3121 | no |
| response time (ms), 99th percentile | 988 | 1016 | +2.8% | −92.3615 to +148.2053 | no |
| time over the response line (% of samples) | 8.558 | 9.178 | +7.2% | −0.2782 to +1.5168 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.7 | 5.6 | −1.8% | −0.8872 to +0.6872 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 164 | +164.000 (native is 0) | +80.2150 to +247.7850 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.08 | 8.322 | +17.5% | −0.3684 to +2.8517 | no |
| utilisation (used / allocatable) | 0.0538 | 0.07923 | +47.3% | +0.0154 to +0.0355 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.291 | 1.258 | −2.6% | −0.0758 to +0.0089 | no |
| Omni's own CPU (cores), mean | 0 | 0.06617 | +0.066 (native is 0) | +0.0596 to +0.0728 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.291 | 1.324 | +2.5% | −0.0129 to +0.0783 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 518.5 | 398.5 | −23.1% | −176.3508 to −63.4921 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.916 | 2.205 | +15.1% | +0.0382 to +0.5399 | yes: power given |
| pods started | 0 | 1 | +1.000 (native is 0) | −0.2158 to +2.2158 | no |
| pod start wait, total (s) | 0 | 2.9 | +2.900 (native is 0) | −1.2222 to +7.0222 | no |
| pod start wait, mean (s) | 0 | 0.9933 | +0.993 (native is 0) | −0.0333 to +2.0199 | no |
| host CPU busy, the real machine under kind (%) | 37.46 | 40.1 | +7.0% | +2.2700 to +3.0122 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.8 | 758.8 | +0.4% | −2.9082 to +8.9082 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.912 | −51.5% | −4.0159 to −2.1591 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04583 | 0.03333 | −27.3% | −0.0370 to +0.0120 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.1 | −50.0% | −0.3262 to +0.1262 | no |
| queue: job turnaround, submitted to done, mean (s) | 62.07 | 64.46 | +3.8% | −2.7920 to +7.5670 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*