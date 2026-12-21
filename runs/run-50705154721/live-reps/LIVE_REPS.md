# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | Native tuned, HPA target 40 | Native tuned, HPA target 30 | Native tuned, HPA target 20 | omni |
|---|---:|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 | 6 |
| node-hours | 1.517 | 1.518 | 1.513 | 1.512 | 1.514 |
| energy, parked workers still on at idle power (Wh, declared model) | 157.4 | 157.5 | 156.9 | 156.9 | 157 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 157.4 | 157.5 | 156.9 | 156.9 | 157 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan | nan |
| response time (ms), mean | 102.3 | 98.36 | 97.87 | 94.32 | 60.25 |
| response time (ms), 95th percentile | 223 | 207.7 | 208 | 192.1 | 84.87 |
| response time (ms), 99th percentile | 351.5 | 325.5 | 313 | 310.3 | 107 |
| time over the response line (% of samples) | 0.6356 | 0.7346 | 0.6803 | 0.4687 | 0.02424 |
| failed requests (%) | 0 | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.6 | 0.7 | 0.5 | 0.6 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 0 | 0 | 19.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | nan | 90 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.07833 | 0.265 | 0.02667 | 0 | 0.2683 |
| utilisation (used / allocatable) | 0.02957 | 0.02946 | 0.02976 | 0.02973 | 0.02941 |
| CPU used (cores), mean | 0.7097 | 0.7072 | 0.7143 | 0.7135 | 0.7058 |
| Omni's own CPU (cores), mean | 0 | 0 | 0 | 0 | 0.03122 |
| CPU used with Omni's own (cores), mean | 0.7097 | 0.7072 | 0.7143 | 0.7135 | 0.737 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 934.4 | 937.9 | 924.7 | 924.4 | 926.1 |
| HPA replicas, mean | 7.523 | 8.449 | 9.06 | 9.668 | 7.591 |
| pods started | 5.4 | 5.1 | 4.2 | 2.2 | 5.8 |
| pod start wait, total (s) | 8.2 | 8 | 5.6 | 3.2 | 7.8 |
| pod start wait, mean (s) | 1.564 | 1.64 | 1.408 | 1 | 1.341 |
| host CPU busy, the real machine under kind (%) | 22.53 | 22.57 | 22.75 | 22.57 | 23.48 |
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
| node-hours | 1.517 | 1.514 | −0.2% | −0.0112 to +0.0042 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 157.4 | 157 | −0.3% | −1.1963 to +0.3723 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 157.4 | 157 | −0.3% | −1.1963 to +0.3723 | no |
| response time (ms), mean | 102.3 | 60.25 | −41.1% | −63.2030 to −20.9104 | yes: GAIN |
| response time (ms), 95th percentile | 223 | 84.87 | −61.9% | −192.1185 to −84.2035 | yes: GAIN |
| response time (ms), 99th percentile | 351.5 | 107 | −69.6% | −329.5638 to −159.4736 | yes: GAIN |
| time over the response line (% of samples) | 0.6356 | 0.02424 | −96.2% | −1.4097 to +0.1870 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.6 | 0 | −100.0% | −1.5048 to +0.3048 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 19.8 | +19.800 (native is 0) | +18.1208 to +21.4792 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.07833 | 0.2683 | +242.6% | −0.1460 to +0.5260 | no |
| utilisation (used / allocatable) | 0.02957 | 0.02941 | −0.6% | −0.0013 to +0.0010 | no |
| CPU used (cores), mean | 0.7097 | 0.7058 | −0.6% | −0.0323 to +0.0243 | no |
| Omni's own CPU (cores), mean | 0 | 0.03122 | +0.031 (native is 0) | +0.0274 to +0.0350 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.7097 | 0.737 | +3.8% | +0.0019 to +0.0526 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 934.4 | 926.1 | −0.9% | −32.2418 to +15.6622 | no |
| HPA replicas, mean | 7.523 | 7.591 | +0.9% | −0.1755 to +0.3101 | no |
| pods started | 5.4 | 5.8 | +7.4% | −0.3689 to +1.1689 | no |
| pod start wait, total (s) | 8.2 | 7.8 | −4.9% | −2.6418 to +1.8418 | no |
| pod start wait, mean (s) | 1.564 | 1.341 | −14.3% | −0.4642 to +0.0175 | no |
| host CPU busy, the real machine under kind (%) | 22.53 | 23.48 | +4.2% | +0.5685 to +1.3343 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The cost to match: native tuned harder by its operator, against native with Omni-Compass on top

Kubernetes alone with its HPA target lowered (more pods, faster answers), as an operator would tune it without Omni-Compass, against the same Kubernetes with Omni-Compass on top. Same work in every arm; means over the repetitions.

| Arm | p95 (ms) | p99 (ms) | HPA replicas | CPU used incl. Omni's own (cores) | Machines in service |
|---|---:|---:|---:|---:|---:|
| native | 223 | 351.5 | 7.523 | 0.7097 | 6 |
| Native tuned, HPA target 40 | 207.7 | 325.5 | 8.449 | 0.7072 | 6 |
| Native tuned, HPA target 30 | 208 | 313 | 9.06 | 0.7143 | 6 |
| Native tuned, HPA target 20 | 192.1 | 310.3 | 9.668 | 0.7135 | 6 |
| omni | 84.87 | 107 | 7.591 | 0.737 | 6 |

- omni (p95 84.87 ms): no native setting tried reached it; the lowest native p95 is 192.1 ms (Native tuned, HPA target 20).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*