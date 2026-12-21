# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | Native tuned, HPA target 40 | Native tuned, HPA target 30 | Native tuned, HPA target 20 | omni |
|---|---:|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 | 6 |
| node-hours | 1.51 | 1.51 | 1.511 | 1.51 | 1.511 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.7 | 158.7 | 158.6 | 158.6 | 158.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.7 | 158.7 | 158.6 | 158.6 | 158.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan | nan |
| response time (ms), mean | 155.5 | 152.4 | 149.2 | 150.6 | 79.07 |
| response time (ms), 95th percentile | 359.6 | 336.4 | 335.4 | 337.3 | 120.3 |
| response time (ms), 99th percentile | 567.8 | 556.1 | 553.3 | 545.5 | 165.4 |
| time over the response line (% of samples) | 2.674 | 2.323 | 2.213 | 2.339 | 0.01176 |
| failed requests (%) | 0 | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.5 | 2.2 | 2.1 | 2.3 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 0 | 0 | 18.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | nan | 90 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2133 | 0.02667 | 0.16 | 0.08 | 0.1917 |
| utilisation (used / allocatable) | 0.03872 | 0.0387 | 0.03824 | 0.03854 | 0.03665 |
| CPU used (cores), mean | 0.9294 | 0.9288 | 0.9178 | 0.925 | 0.8795 |
| Omni's own CPU (cores), mean | 0 | 0 | 0 | 0 | 0.03705 |
| CPU used with Omni's own (cores), mean | 0.9294 | 0.9288 | 0.9178 | 0.925 | 0.9166 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 734.5 | 734.6 | 743.6 | 737.6 | 761 |
| HPA replicas, mean | 8.41 | 8.992 | 9.501 | 9.839 | 8.699 |
| pods started | 5.2 | 4.2 | 2.9 | 1 | 3.7 |
| pod start wait, total (s) | 8.4 | 6.4 | 4.8 | 1.2 | 5.2 |
| pod start wait, mean (s) | 1.6 | 1.394 | 1.567 | 0.35 | 1.39 |
| host CPU busy, the real machine under kind (%) | 28.41 | 28.55 | 28.42 | 28.43 | 28.69 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 | 4 |
| work inside the response line (requests a second; the capacity test's own gauge) | nan | nan | nan | nan | nan |
| work per dollar of the bill (answers inside the line for each $; the cloud's judged number) | nan | nan | nan | nan | nan |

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
| node-hours | 1.51 | 1.511 | +0.1% | +0.0004 to +0.0023 | yes: power given |
| energy, parked workers still on at idle power (Wh, declared model) | 158.7 | 158.3 | −0.2% | −0.6659 to −0.0169 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.7 | 158.3 | −0.2% | −0.6659 to −0.0169 | yes: GAIN |
| response time (ms), mean | 155.5 | 79.07 | −49.2% | −101.9196 to −51.0180 | yes: GAIN |
| response time (ms), 95th percentile | 359.6 | 120.3 | −66.5% | −317.1881 to −161.4649 | yes: GAIN |
| response time (ms), 99th percentile | 567.8 | 165.4 | −70.9% | −536.8209 to −267.8447 | yes: GAIN |
| time over the response line (% of samples) | 2.674 | 0.01176 | −99.6% | −4.2900 to −1.0336 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2.5 | 0 | −100.0% | −4.0906 to −0.9094 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 18.6 | +18.600 (native is 0) | +16.9073 to +20.2927 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2133 | 0.1917 | −10.2% | −0.3519 to +0.3086 | no |
| utilisation (used / allocatable) | 0.03872 | 0.03665 | −5.4% | −0.0034 to −0.0008 | yes, down (shown, not judged) |
| CPU used (cores), mean | 0.9294 | 0.8795 | −5.4% | −0.0806 to −0.0191 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03705 | +0.037 (native is 0) | +0.0320 to +0.0421 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9294 | 0.9166 | −1.4% | −0.0398 to +0.0142 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 734.5 | 761 | +3.6% | +0.0682 to +52.8739 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.41 | 8.699 | +3.4% | −0.1002 to +0.6769 | no |
| pods started | 5.2 | 3.7 | −28.8% | −2.2726 to −0.7274 | yes: GAIN |
| pod start wait, total (s) | 8.4 | 5.2 | −38.1% | −5.5068 to −0.8932 | yes: GAIN |
| pod start wait, mean (s) | 1.6 | 1.39 | −13.1% | −0.5808 to +0.1608 | no |
| host CPU busy, the real machine under kind (%) | 28.41 | 28.69 | +1.0% | −0.1986 to +0.7626 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The cost to match: native tuned harder by its operator, against native with Omni-Compass on top

Kubernetes alone with its HPA target lowered (more pods, faster answers), as an operator would tune it without Omni-Compass, against the same Kubernetes with Omni-Compass on top. Same work in every arm; means over the repetitions.

| Arm | p95 (ms) | p99 (ms) | HPA replicas | CPU used incl. Omni's own (cores) | Machines in service |
|---|---:|---:|---:|---:|---:|
| native | 359.6 | 567.8 | 8.41 | 0.9294 | 6 |
| Native tuned, HPA target 40 | 336.4 | 556.1 | 8.992 | 0.9288 | 6 |
| Native tuned, HPA target 30 | 335.4 | 553.3 | 9.501 | 0.9178 | 6 |
| Native tuned, HPA target 20 | 337.3 | 545.5 | 9.839 | 0.925 | 6 |
| omni | 120.3 | 165.4 | 8.699 | 0.9166 | 6 |

- omni (p95 120.3 ms): no native setting tried reached it; the lowest native p95 is 335.4 ms (Native tuned, HPA target 30).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*