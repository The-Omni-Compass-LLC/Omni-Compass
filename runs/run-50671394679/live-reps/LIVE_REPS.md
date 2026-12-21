# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.991 |
| node-hours | 2.514 | 2.507 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 270.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 270.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 115.1 | 118.9 |
| response time (ms), 95th percentile | 183.5 | 200.8 |
| response time (ms), 99th percentile | 236 | 258.6 |
| time over the response line (% of samples) | 0.007692 | 0.007692 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 39.2 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 977.2 | 1032 |
| utilisation (used / allocatable) | 0.05912 | 0.05821 |
| CPU used (cores), mean | 1.419 | 1.395 |
| Omni's own CPU (cores), mean | 0 | 0.06094 |
| CPU used with Omni's own (cores), mean | 1.419 | 1.456 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 457.4 | 463.7 |
| HPA replicas, mean | 2.016 | 2.09 |
| pods started | 0 | 0.5 |
| pod start wait, total (s) | 0 | 1.5 |
| pod start wait, mean (s) | 0 | 0.3 |
| host CPU busy, the real machine under kind (%) | 43.79 | 45.39 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 1412 | 1460 |
| batch: worker machines in service after the queue finished, mean | 6 | 5.733 |
| queue: job wait, submitted to its first pod running, mean (s) | 114.5 | 175.6 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 549.7 | 744.6 |
| queue: job turnaround, submitted to done, mean (s) | 765.6 | 786.9 |
| queue: jobs unfinished at the window's end | 7.5 | 8.7 |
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
| worker nodes in service, mean | 6 | 5.991 | −0.1% | −0.0278 to +0.0107 | no |
| node-hours | 2.514 | 2.507 | −0.3% | −0.0184 to +0.0039 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 270.9 | −0.3% | −1.9212 to +0.2352 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 270.6 | −0.4% | −2.1885 to −0.0309 | yes: GAIN |
| response time (ms), mean | 115.1 | 118.9 | +3.3% | +0.7242 to +6.8970 | yes: LOSS |
| response time (ms), 95th percentile | 183.5 | 200.8 | +9.5% | +11.6550 to +23.0720 | yes: LOSS |
| response time (ms), 99th percentile | 236 | 258.6 | +9.6% | +13.2389 to +31.8773 | yes: LOSS |
| time over the response line (% of samples) | 0.007692 | 0.007692 | ±0.0% | ±0.0000 to ±0.0000 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 39.2 | +39.200 (native is 0) | +22.2801 to +56.1199 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 977.2 | 1032 | +5.6% | −2.7067 to +112.0701 | no |
| utilisation (used / allocatable) | 0.05912 | 0.05821 | −1.5% | −0.0018 to −0.0000 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.419 | 1.395 | −1.7% | −0.0426 to −0.0046 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06094 | +0.061 (native is 0) | +0.0547 to +0.0672 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.419 | 1.456 | +2.6% | +0.0211 to +0.0536 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 457.4 | 463.7 | +1.4% | +0.1376 to +12.3533 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.016 | 2.09 | +3.7% | −0.1538 to +0.3023 | no |
| pods started | 0 | 0.5 | +0.500 (native is 0) | −0.6310 to +1.6310 | no |
| pod start wait, total (s) | 0 | 1.5 | +1.500 (native is 0) | −1.8930 to +4.8930 | no |
| pod start wait, mean (s) | 0 | 0.3 | +0.300 (native is 0) | −0.3786 to +0.9786 | no |
| host CPU busy, the real machine under kind (%) | 43.79 | 45.39 | +3.7% | +1.1169 to +2.0822 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1412 | 1460 | +3.4% | −7.8292 to +103.6292 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 5.733 | −4.4% | −3.6549 to +3.1216 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 114.5 | 175.6 | +53.3% | +29.8788 to +92.2045 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 549.7 | 744.6 | +35.5% | +40.2350 to +349.5650 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 765.6 | 786.9 | +2.8% | −32.8187 to +75.3687 | no |
| queue: jobs unfinished at the window's end | 7.5 | 8.7 | +16.0% | −2.6858 to +5.0858 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*