# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | Native tuned, HPA target 40 | Native tuned, HPA target 30 | Native tuned, HPA target 20 | omni |
|---|---:|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 | 6 |
| node-hours | 1.513 | 1.512 | 1.513 | 1.512 | 1.513 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.7 | 158.4 | 158.4 | 158.4 | 158.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.7 | 158.4 | 158.4 | 158.4 | 158.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan | nan |
| response time (ms), mean | 145.3 | 137.6 | 135.9 | 133.8 | 75.53 |
| response time (ms), 95th percentile | 314.5 | 296.6 | 294 | 284.5 | 113.2 |
| response time (ms), 99th percentile | 531.4 | 501.4 | 487.8 | 469.1 | 148.4 |
| time over the response line (% of samples) | 1.841 | 1.252 | 1.423 | 1.266 | 0 |
| failed requests (%) | 0 | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 1.2 | 1.4 | 1.4 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 0 | 0 | 20.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2733 | 0.1333 | 0.05333 | 0.05333 | 0.4833 |
| utilisation (used / allocatable) | 0.03731 | 0.03638 | 0.03634 | 0.03641 | 0.0356 |
| CPU used (cores), mean | 0.8955 | 0.873 | 0.8721 | 0.8738 | 0.8543 |
| Omni's own CPU (cores), mean | 0 | 0 | 0 | 0 | 0.03713 |
| CPU used with Omni's own (cores), mean | 0.8955 | 0.873 | 0.8721 | 0.8738 | 0.8915 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 746.1 | 756.9 | 759.6 | 757 | 766.9 |
| HPA replicas, mean | 8.542 | 8.904 | 9.429 | 9.874 | 8.791 |
| pods started | 4.8 | 4.5 | 2.8 | 0.9 | 4.7 |
| pod start wait, total (s) | 8 | 6.6 | 4.1 | 1.2 | 7.3 |
| pod start wait, mean (s) | 1.671 | 1.495 | 1.293 | 0.5 | 1.586 |
| host CPU busy, the real machine under kind (%) | 28.08 | 27.23 | 27.26 | 27.16 | 28.19 |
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
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.513 | 1.513 | +0.0% | −0.0024 to +0.0031 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.7 | 158.3 | −0.2% | −1.0308 to +0.2648 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.7 | 158.3 | −0.2% | −1.0308 to +0.2648 | no |
| response time (ms), mean | 145.3 | 75.53 | −48.0% | −94.4069 to −45.2022 | yes: GAIN |
| response time (ms), 95th percentile | 314.5 | 113.2 | −64.0% | −264.3297 to −138.1253 | yes: GAIN |
| response time (ms), 99th percentile | 531.4 | 148.4 | −72.1% | −500.4281 to −265.6451 | yes: GAIN |
| time over the response line (% of samples) | 1.841 | 0 | −100.0% | −3.0504 to −0.6309 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 0 | −100.0% | −3.3903 to −0.6097 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 20.1 | +20.100 (native is 0) | +18.6516 to +21.5484 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2733 | 0.4833 | +76.8% | −0.2110 to +0.6310 | no |
| utilisation (used / allocatable) | 0.03731 | 0.0356 | −4.6% | −0.0034 to −0.0000 | yes, down (shown, not judged) |
| CPU used (cores), mean | 0.8955 | 0.8543 | −4.6% | −0.0811 to −0.0012 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03713 | +0.037 (native is 0) | +0.0331 to +0.0412 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8955 | 0.8915 | −0.4% | −0.0414 to +0.0334 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 746.1 | 766.9 | +2.8% | −0.4740 to +42.1926 | no |
| HPA replicas, mean | 8.542 | 8.791 | +2.9% | +0.0597 to +0.4386 | yes: power given |
| pods started | 4.8 | 4.7 | −2.1% | −1.3367 to +1.1367 | no |
| pod start wait, total (s) | 8 | 7.3 | −8.8% | −3.5423 to +2.1423 | no |
| pod start wait, mean (s) | 1.671 | 1.586 | −5.1% | −0.3912 to +0.2207 | no |
| host CPU busy, the real machine under kind (%) | 28.08 | 28.19 | +0.4% | −0.8433 to +1.0771 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The cost to match: native tuned harder by its operator, against native with Omni-Compass on top

Kubernetes alone with its HPA target lowered (more pods, faster answers), as an operator would tune it without Omni-Compass, against the same Kubernetes with Omni-Compass on top. Same work in every arm; means over the repetitions.

| Arm | p95 (ms) | p99 (ms) | HPA replicas | CPU used incl. Omni's own (cores) | Machines in service |
|---|---:|---:|---:|---:|---:|
| native | 314.5 | 531.4 | 8.542 | 0.8955 | 6 |
| Native tuned, HPA target 40 | 296.6 | 501.4 | 8.904 | 0.873 | 6 |
| Native tuned, HPA target 30 | 294 | 487.8 | 9.429 | 0.8721 | 6 |
| Native tuned, HPA target 20 | 284.5 | 469.1 | 9.874 | 0.8738 | 6 |
| omni | 113.2 | 148.4 | 8.791 | 0.8915 | 6 |

- omni (p95 113.2 ms): no native setting tried reached it; the lowest native p95 is 284.5 ms (Native tuned, HPA target 20).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*