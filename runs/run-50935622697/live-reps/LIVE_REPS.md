# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.375 |
| node-hours | 2.517 | 1.834 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 272.6 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 221.5 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 327.5 | 317.9 |
| response time (ms), 95th percentile | 1112 | 1270 |
| response time (ms), 99th percentile | 1470 | 1628 |
| time over the response line (% of samples) | 14.71 | 14 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.5 | 7.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 113.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 80 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.618 | 9.28 |
| utilisation (used / allocatable) | 0.06066 | 0.08287 |
| CPU used (cores), mean | 1.456 | 1.423 |
| Omni's own CPU (cores), mean | 0 | 0.07377 |
| CPU used with Omni's own (cores), mean | 1.456 | 1.497 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 455.8 | 373.3 |
| HPA replicas, mean | 1.967 | 2.145 |
| pods started | 0 | 1.1 |
| pod start wait, total (s) | 0 | 2.7 |
| pod start wait, mean (s) | 0 | 0.8833 |
| host CPU busy, the real machine under kind (%) | 41.88 | 45.32 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 783.4 | 795.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.423 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.07083 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.5 |
| queue: job turnaround, submitted to done, mean (s) | 89.02 | 100.4 |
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
| worker nodes in service, mean | 6 | 4.375 | −27.1% | −2.4384 to −0.8112 | yes: GAIN |
| node-hours | 2.517 | 1.834 | −27.1% | −1.0246 to −0.3402 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.9 | 272.6 | −0.1% | −1.2755 to +0.6280 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.9 | 221.5 | −18.8% | −77.5698 to −25.2652 | yes: GAIN |
| response time (ms), mean | 327.5 | 317.9 | −2.9% | −25.8254 to +6.7876 | no |
| response time (ms), 95th percentile | 1112 | 1270 | +14.2% | +28.5662 to +287.4418 | yes: LOSS |
| response time (ms), 99th percentile | 1470 | 1628 | +10.8% | −9.6703 to +326.0233 | no |
| time over the response line (% of samples) | 14.71 | 14 | −4.8% | −1.4181 to −0.0022 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.5 | 7.6 | +1.3% | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 113.3 | +113.300 (native is 0) | +42.1110 to +184.4890 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.618 | 9.28 | +7.7% | −0.9132 to +2.2366 | no |
| utilisation (used / allocatable) | 0.06066 | 0.08287 | +36.6% | +0.0111 to +0.0334 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.456 | 1.423 | −2.2% | −0.0811 to +0.0159 | no |
| Omni's own CPU (cores), mean | 0 | 0.07377 | +0.074 (native is 0) | +0.0668 to +0.0807 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.456 | 1.497 | +2.8% | −0.0122 to +0.0946 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 455.8 | 373.3 | −18.1% | −123.3533 to −41.6185 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.967 | 2.145 | +9.0% | −0.0557 to +0.4114 | no |
| pods started | 0 | 1.1 | +1.100 (native is 0) | −0.0410 to +2.2410 | no |
| pod start wait, total (s) | 0 | 2.7 | +2.700 (native is 0) | −0.2980 to +5.6980 | no |
| pod start wait, mean (s) | 0 | 0.8833 | +0.883 (native is 0) | −0.0054 to +1.7720 | no |
| host CPU busy, the real machine under kind (%) | 41.88 | 45.32 | +8.2% | +2.8020 to +4.0732 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.4 | 795.2 | +1.5% | +0.1103 to +23.4897 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.423 | −42.9% | −3.6006 to −1.5533 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.07083 | +21.4% | −0.0274 to +0.0524 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.5 | +25.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 89.02 | 100.4 | +12.8% | +0.3690 to +22.4727 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*