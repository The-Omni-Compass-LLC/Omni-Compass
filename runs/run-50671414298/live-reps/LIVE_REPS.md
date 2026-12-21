# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.027 |
| node-hours | 2.512 | 2.106 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.8 | 273.4 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.8 | 243 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 423.9 | 407.3 |
| response time (ms), 95th percentile | 1848 | 1912 |
| response time (ms), 99th percentile | 2306 | 2477 |
| time over the response line (% of samples) | 15.87 | 16.17 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.9 | 10.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 72.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 22.03 | 27.5 |
| utilisation (used / allocatable) | 0.0617 | 0.07702 |
| CPU used (cores), mean | 1.481 | 1.51 |
| Omni's own CPU (cores), mean | 0 | 0.07669 |
| CPU used with Omni's own (cores), mean | 1.481 | 1.586 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 456.1 | 385.3 |
| HPA replicas, mean | 2.117 | 2.214 |
| pods started | 0.1 | 1 |
| pod start wait, total (s) | 0.2 | 1.7 |
| pod start wait, mean (s) | 0.2 | 0.5167 |
| host CPU busy, the real machine under kind (%) | 45.29 | 48.62 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 843.4 | 856.8 |
| batch: worker machines in service after the queue finished, mean | 6 | 4.584 |
| queue: job wait, submitted to its first pod running, mean (s) | 1.188 | 1.375 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.8 | 3.6 |
| queue: job turnaround, submitted to done, mean (s) | 145.4 | 157.8 |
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
| worker nodes in service, mean | 6 | 5.027 | −16.2% | −1.9384 to −0.0081 | yes: GAIN |
| node-hours | 2.512 | 2.106 | −16.2% | −0.8119 to −0.0005 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.8 | 273.4 | +0.2% | −0.3406 to +1.5330 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.8 | 243 | −11.0% | −60.4868 to +0.6959 | no |
| response time (ms), mean | 423.9 | 407.3 | −3.9% | −32.0334 to −1.0729 | yes: GAIN |
| response time (ms), 95th percentile | 1848 | 1912 | +3.5% | −42.4551 to +171.7781 | no |
| response time (ms), 99th percentile | 2306 | 2477 | +7.4% | +37.5328 to +303.9556 | yes: LOSS |
| time over the response line (% of samples) | 15.87 | 16.17 | +1.9% | −1.1237 to +1.7229 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.9 | 10.2 | +3.0% | −0.7144 to +1.3144 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 72.7 | +72.700 (native is 0) | +18.3816 to +127.0184 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 22.03 | 27.5 | +24.8% | +0.5841 to +10.3526 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.0617 | 0.07702 | +24.8% | +0.0014 to +0.0292 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.481 | 1.51 | +1.9% | +0.0019 to +0.0559 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07669 | +0.077 (native is 0) | +0.0684 to +0.0850 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.481 | 1.586 | +7.1% | +0.0736 to +0.1376 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 456.1 | 385.3 | −15.5% | −134.5711 to −6.9721 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.117 | 2.214 | +4.6% | −0.1495 to +0.3436 | no |
| pods started | 0.1 | 1 | +900.0% | −0.1366 to +1.9366 | no |
| pod start wait, total (s) | 0.2 | 1.7 | +750.0% | −0.4444 to +3.4444 | no |
| pod start wait, mean (s) | 0.2 | 0.5167 | +158.3% | −0.3301 to +0.9635 | no |
| host CPU busy, the real machine under kind (%) | 45.29 | 48.62 | +7.3% | +2.8061 to +3.8463 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 843.4 | 856.8 | +1.6% | +5.4475 to +21.3525 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.584 | −23.6% | −2.7186 to −0.1141 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1.188 | 1.375 | +15.8% | −0.1152 to +0.4902 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.8 | 3.6 | +28.6% | −0.7004 to +2.3004 | no |
| queue: job turnaround, submitted to done, mean (s) | 145.4 | 157.8 | +8.5% | +4.0649 to +20.6768 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*