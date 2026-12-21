# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 6 |
| node-hours | 1.51 | 1.514 |
| energy, parked workers still on at idle power (Wh, declared model) | 157.2 | 161.1 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 157.2 | 161.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 140.8 | 88.27 |
| response time (ms), 95th percentile | 296.9 | 156 |
| response time (ms), 99th percentile | 410.6 | 248.7 |
| time over the response line (% of samples) | 0.6547 | 0.0625 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.5 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 1482 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.08 | 0.05167 |
| utilisation (used / allocatable) | 0.03199 | 0.04733 |
| CPU used (cores), mean | 0.7679 | 1.136 |
| Omni's own CPU (cores), mean | 0 | 0.1636 |
| CPU used with Omni's own (cores), mean | 0.7679 | 1.3 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 816.6 | 564.2 |
| HPA replicas, mean | 9.649 | 12.21 |
| pods started | 3.3 | 6.5 |
| pod start wait, total (s) | 4.7 | 11.1 |
| pod start wait, mean (s) | 1.258 | 1.665 |
| host CPU busy, the real machine under kind (%) | 24.36 | 42.39 |
| host cores (the real machine under kind) | 4 | 4 |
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
| worker nodes in service, mean | 6 | 6 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 1.51 | 1.514 | +0.3% | −0.0036 to +0.0119 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 157.2 | 161.1 | +2.5% | +3.0552 to +4.7785 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 157.2 | 161.1 | +2.5% | +3.0552 to +4.7785 | yes: power given |
| response time (ms), mean | 140.8 | 88.27 | −37.3% | −60.1121 to −44.9890 | yes: GAIN |
| response time (ms), 95th percentile | 296.9 | 156 | −47.5% | −156.9126 to −124.9724 | yes: GAIN |
| response time (ms), 99th percentile | 410.6 | 248.7 | −39.4% | −193.4199 to −130.3923 | yes: GAIN |
| time over the response line (% of samples) | 0.6547 | 0.0625 | −90.5% | −1.2016 to +0.0171 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.5 | 0 | −100.0% | −1.2726 to +0.2726 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 1482 | +1481.900 (native is 0) | +1340.2164 to +1623.5836 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.08 | 0.05167 | −35.4% | −0.1388 to +0.0821 | no |
| utilisation (used / allocatable) | 0.03199 | 0.04733 | +47.9% | +0.0138 to +0.0168 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.7679 | 1.136 | +47.9% | +0.3319 to +0.4042 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.1636 | +0.164 (native is 0) | +0.1407 to +0.1865 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.7679 | 1.3 | +69.2% | +0.4738 to +0.5895 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 816.6 | 564.2 | −30.9% | −277.6230 to −227.3002 | yes, down (shown, not judged) |
| HPA replicas, mean | 9.649 | 12.21 | +26.5% | +1.8747 to +3.2472 | yes: power given |
| pods started | 3.3 | 6.5 | +97.0% | +1.8179 to +4.5821 | yes: power given |
| pod start wait, total (s) | 4.7 | 11.1 | +136.2% | +2.7808 to +10.0192 | yes: LOSS |
| pod start wait, mean (s) | 1.258 | 1.665 | +32.3% | −0.1309 to +0.9447 | no |
| host CPU busy, the real machine under kind (%) | 24.36 | 42.39 | +74.0% | +15.9554 to +20.1117 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*