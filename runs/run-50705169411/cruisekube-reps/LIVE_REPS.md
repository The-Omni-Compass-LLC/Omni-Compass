# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 5.933 | 5.978 |
| node-hours | 1.499 | 1.507 |
| energy, parked workers still on at idle power (Wh, declared model) | 162.4 | 161.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 161.2 | 160.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 72.71 | 75.46 |
| response time (ms), 95th percentile | 108.8 | 111.1 |
| response time (ms), 99th percentile | 120.3 | 131.7 |
| time over the response line (% of samples) | 0 | 0 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.1083 |
| utilisation (used / allocatable) | 0.0469 | 0.04684 |
| CPU used (cores), mean | 1.111 | 1.12 |
| Omni's own CPU (cores), mean | 0 | 0.04895 |
| CPU used with Omni's own (cores), mean | 1.111 | 1.168 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 580.2 | 575.3 |
| HPA replicas, mean | 2.792 | 2.701 |
| pods started | 1.6 | 1.2 |
| pod start wait, total (s) | 2.8 | 1.6 |
| pod start wait, mean (s) | 1.75 | 1.25 |
| host CPU busy, the real machine under kind (%) | 35.55 | 37.32 |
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
| worker nodes in service, mean | 5.933 | 5.978 | +0.8% | −0.0255 to +0.1158 | no |
| node-hours | 1.499 | 1.507 | +0.5% | −0.0140 to +0.0298 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 162.4 | 161.2 | −0.7% | −2.8735 to +0.4992 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 161.2 | 160.8 | −0.2% | −1.4314 to +0.7696 | no |
| response time (ms), mean | 72.71 | 75.46 | +3.8% | +1.6146 to +3.9030 | yes: LOSS |
| response time (ms), 95th percentile | 108.8 | 111.1 | +2.1% | +0.8196 to +3.7524 | yes: LOSS |
| response time (ms), 99th percentile | 120.3 | 131.7 | +9.5% | +4.4609 to +18.4277 | yes: LOSS |
| time over the response line (% of samples) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4 | +4.000 (native is 0) | +4.0000 to +4.0000 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.1083 | +103.1% | −0.0674 to +0.1774 | no |
| utilisation (used / allocatable) | 0.0469 | 0.04684 | −0.1% | −0.0013 to +0.0012 | no |
| CPU used (cores), mean | 1.111 | 1.12 | +0.8% | −0.0133 to +0.0300 | no |
| Omni's own CPU (cores), mean | 0 | 0.04895 | +0.049 (native is 0) | +0.0443 to +0.0536 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.111 | 1.168 | +5.2% | +0.0357 to +0.0789 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 580.2 | 575.3 | −0.9% | −15.4551 to +5.4828 | no |
| HPA replicas, mean | 2.792 | 2.701 | −3.3% | −0.2856 to +0.1023 | no |
| pods started | 1.6 | 1.2 | −25.0% | −0.7694 to −0.0306 | yes: GAIN |
| pod start wait, total (s) | 2.8 | 1.6 | −42.9% | −2.2003 to −0.1997 | yes: GAIN |
| pod start wait, mean (s) | 1.75 | 1.25 | −28.6% | −1.0058 to +0.0058 | no |
| host CPU busy, the real machine under kind (%) | 35.55 | 37.32 | +5.0% | +1.2199 to +2.3132 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*