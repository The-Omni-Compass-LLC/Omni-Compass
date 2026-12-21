# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.072 |
| node-hours | 2.511 | 2.123 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 242.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 275.9 | 259.7 |
| response time (ms), 95th percentile | 981.2 | 1095 |
| response time (ms), 99th percentile | 1277 | 1463 |
| time over the response line (% of samples) | 8.494 | 9.404 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.7 | 7.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 48.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 15.9 | 17.73 |
| utilisation (used / allocatable) | 0.05884 | 0.06948 |
| CPU used (cores), mean | 1.412 | 1.406 |
| Omni's own CPU (cores), mean | 0 | 0.07603 |
| CPU used with Omni's own (cores), mean | 1.412 | 1.482 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 414.8 |
| HPA replicas, mean | 1.944 | 2.112 |
| pods started | 0.1 | 0.6 |
| pod start wait, total (s) | 0.1 | 0.7 |
| pod start wait, mean (s) | 0.1 | 0.5 |
| host CPU busy, the real machine under kind (%) | 43.2 | 46.09 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 779.3 | 791.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 4.182 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.925 | 0.9542 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.8 | 2.4 |
| queue: job turnaround, submitted to done, mean (s) | 86.45 | 95.61 |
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
| worker nodes in service, mean | 6 | 5.072 | −15.5% | −1.4708 to −0.3860 | yes: GAIN |
| node-hours | 2.511 | 2.123 | −15.4% | −0.6114 to −0.1645 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.8 | +0.0% | −0.7057 to +0.9427 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 242.6 | −10.7% | −46.0574 to −12.0472 | yes: GAIN |
| response time (ms), mean | 275.9 | 259.7 | −5.9% | −40.3087 to +7.9289 | no |
| response time (ms), 95th percentile | 981.2 | 1095 | +11.6% | −21.5536 to +248.9496 | no |
| response time (ms), 99th percentile | 1277 | 1463 | +14.6% | −55.5587 to +427.9939 | no |
| time over the response line (% of samples) | 8.494 | 9.404 | +10.7% | −1.1220 to +2.9414 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.7 | 7.5 | +11.9% | −2.1358 to +3.7358 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 48.7 | +48.700 (native is 0) | +26.7742 to +70.6258 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 15.9 | 17.73 | +11.5% | −1.9069 to +5.5703 | no |
| utilisation (used / allocatable) | 0.05884 | 0.06948 | +18.1% | +0.0053 to +0.0160 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.412 | 1.406 | −0.4% | −0.0432 to +0.0312 | no |
| Omni's own CPU (cores), mean | 0 | 0.07603 | +0.076 (native is 0) | +0.0712 to +0.0809 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.412 | 1.482 | +5.0% | +0.0300 to +0.1101 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 414.8 | −10.8% | −73.6949 to −26.5733 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.944 | 2.112 | +8.6% | −0.0797 to +0.4157 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.1952 to +1.1952 | no |
| pod start wait, total (s) | 0.1 | 0.7 | +600.0% | −0.1689 to +1.3689 | no |
| pod start wait, mean (s) | 0.1 | 0.5 | +400.0% | −0.1001 to +0.9001 | no |
| host CPU busy, the real machine under kind (%) | 43.2 | 46.09 | +6.7% | +2.1447 to +3.6259 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 779.3 | 791.2 | +1.5% | −0.1236 to +23.9236 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.182 | −30.3% | −2.8653 to −0.7715 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.925 | 0.9542 | +3.2% | −0.1463 to +0.2047 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.8 | 2.4 | +33.3% | −0.4228 to +1.6228 | no |
| queue: job turnaround, submitted to done, mean (s) | 86.45 | 95.61 | +10.6% | −1.7814 to +20.1147 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*