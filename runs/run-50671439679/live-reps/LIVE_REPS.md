# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.876 |
| node-hours | 2.516 | 2.045 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 272.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 236.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 276.8 | 270.9 |
| response time (ms), 95th percentile | 1048 | 1193 |
| response time (ms), 99th percentile | 1415 | 1566 |
| time over the response line (% of samples) | 8.934 | 9.618 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.6 | 6.9 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 70.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.04 | 16.24 |
| utilisation (used / allocatable) | 0.05782 | 0.07225 |
| CPU used (cores), mean | 1.388 | 1.388 |
| Omni's own CPU (cores), mean | 0 | 0.07683 |
| CPU used with Omni's own (cores), mean | 1.388 | 1.465 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 475 | 409.4 |
| HPA replicas, mean | 2.074 | 2.213 |
| pods started | 0.2 | 0.4 |
| pod start wait, total (s) | 0.4 | 0.6 |
| pod start wait, mean (s) | 0.2 | 0.3333 |
| host CPU busy, the real machine under kind (%) | 42.22 | 45.67 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 778.4 | 793.5 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.956 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8417 | 0.9917 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 3.1 |
| queue: job turnaround, submitted to done, mean (s) | 85.73 | 98.94 |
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
| worker nodes in service, mean | 6 | 4.876 | −18.7% | −1.8109 to −0.4366 | yes: GAIN |
| node-hours | 2.516 | 2.045 | −18.7% | −0.7610 to −0.1795 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 272.2 | +0.1% | −0.6451 to +1.2554 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 236.8 | −12.9% | −57.0258 to −13.0056 | yes: GAIN |
| response time (ms), mean | 276.8 | 270.9 | −2.1% | −27.6420 to +15.9274 | no |
| response time (ms), 95th percentile | 1048 | 1193 | +13.8% | +9.8893 to +279.9037 | yes: LOSS |
| response time (ms), 99th percentile | 1415 | 1566 | +10.6% | +12.7443 to +288.3877 | yes: LOSS |
| time over the response line (% of samples) | 8.934 | 9.618 | +7.7% | −0.6062 to +1.9744 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.6 | 6.9 | +4.5% | −0.7690 to +1.3690 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 70.5 | +70.500 (native is 0) | +37.3047 to +103.6953 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.04 | 16.24 | +15.7% | −0.8664 to +5.2631 | no |
| utilisation (used / allocatable) | 0.05782 | 0.07225 | +25.0% | +0.0056 to +0.0233 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.388 | 1.388 | +0.0% | −0.0316 to +0.0321 | no |
| Omni's own CPU (cores), mean | 0 | 0.07683 | +0.077 (native is 0) | +0.0718 to +0.0819 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.388 | 1.465 | +5.6% | +0.0439 to +0.1102 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 475 | 409.4 | −13.8% | −106.8425 to −24.3644 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.074 | 2.213 | +6.7% | −0.0586 to +0.3367 | no |
| pods started | 0.2 | 0.4 | +100.0% | −0.6793 to +1.0793 | no |
| pod start wait, total (s) | 0.4 | 0.6 | +50.0% | −1.2226 to +1.6226 | no |
| pod start wait, mean (s) | 0.2 | 0.3333 | +66.7% | −0.6054 to +0.8721 | no |
| host CPU busy, the real machine under kind (%) | 42.22 | 45.67 | +8.2% | +2.8671 to +4.0307 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 778.4 | 793.5 | +1.9% | +3.1427 to +27.0573 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.956 | −34.1% | −3.1298 to −0.9575 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8417 | 0.9917 | +17.8% | −0.0963 to +0.3963 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 3.1 | +82.4% | −1.5241 to +4.3241 | no |
| queue: job turnaround, submitted to done, mean (s) | 85.73 | 98.94 | +15.4% | +2.4931 to +23.9402 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*