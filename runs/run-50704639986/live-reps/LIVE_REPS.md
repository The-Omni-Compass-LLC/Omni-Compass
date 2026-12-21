# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.003 |
| node-hours | 2.516 | 1.676 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 269.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 207.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 224 | 209.1 |
| response time (ms), 95th percentile | 720.3 | 792.1 |
| response time (ms), 99th percentile | 958.6 | 1035 |
| time over the response line (% of samples) | 6.884 | 7.236 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 4.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 185.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 52.5 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.422 | 8.202 |
| utilisation (used / allocatable) | 0.05461 | 0.08066 |
| CPU used (cores), mean | 1.311 | 1.266 |
| Omni's own CPU (cores), mean | 0 | 0.06763 |
| CPU used with Omni's own (cores), mean | 1.311 | 1.334 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.8 | 396.6 |
| HPA replicas, mean | 2.023 | 2.107 |
| pods started | 0.1 | 0.3 |
| pod start wait, total (s) | 0.2 | 0.5 |
| pod start wait, mean (s) | 0.2 | 0.4 |
| host CPU busy, the real machine under kind (%) | 37.74 | 40.58 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 753.5 | 758.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 2.993 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 0.05 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.2 |
| queue: job turnaround, submitted to done, mean (s) | 60.26 | 63.71 |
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
| worker nodes in service, mean | 6 | 4.003 | −33.3% | −2.8394 to −1.1541 | yes: GAIN |
| node-hours | 2.516 | 1.676 | −33.4% | −1.1916 to −0.4885 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.6 | 269.7 | −0.3% | −1.8380 to +0.0365 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.6 | 207.1 | −23.5% | −90.2590 to −36.8259 | yes: GAIN |
| response time (ms), mean | 224 | 209.1 | −6.6% | −19.9644 to −9.8062 | yes: GAIN |
| response time (ms), 95th percentile | 720.3 | 792.1 | +10.0% | +12.8592 to +130.7448 | yes: LOSS |
| response time (ms), 99th percentile | 958.6 | 1035 | +8.0% | −5.4511 to +158.5079 | no |
| time over the response line (% of samples) | 6.884 | 7.236 | +5.1% | −0.0330 to +0.7379 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.2 | 4.3 | +34.4% | −0.1818 to +2.3818 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 185.1 | +185.100 (native is 0) | +102.5679 to +267.6321 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.422 | 8.202 | +10.5% | −0.8682 to +2.4282 | no |
| utilisation (used / allocatable) | 0.05461 | 0.08066 | +47.7% | +0.0140 to +0.0381 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.311 | 1.266 | −3.4% | −0.0972 to +0.0085 | no |
| Omni's own CPU (cores), mean | 0 | 0.06763 | +0.068 (native is 0) | +0.0591 to +0.0761 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.311 | 1.334 | +1.8% | −0.0359 to +0.0824 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.8 | 396.6 | −21.4% | −154.1637 to −62.2596 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.023 | 2.107 | +4.1% | −0.0063 to +0.1734 | no |
| pods started | 0.1 | 0.3 | +200.0% | −0.3642 to +0.7642 | no |
| pod start wait, total (s) | 0.2 | 0.5 | +150.0% | −0.6567 to +1.2567 | no |
| pod start wait, mean (s) | 0.2 | 0.4 | +100.0% | −0.6793 to +1.0793 | no |
| host CPU busy, the real machine under kind (%) | 37.74 | 40.58 | +7.5% | +2.2350 to +3.4560 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 753.5 | 758.2 | +0.6% | −2.6495 to +12.0495 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.993 | −50.1% | −4.1644 to −1.8497 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 0.05 | 0.0% | raw −0.0596 to +0.0596 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.2 | −33.3% | −0.5060 to +0.3060 | no |
| queue: job turnaround, submitted to done, mean (s) | 60.26 | 63.71 | +5.7% | −1.3561 to +8.2561 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*