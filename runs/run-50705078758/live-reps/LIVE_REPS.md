# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | Native tuned, HPA target 40 | Native tuned, HPA target 30 | Native tuned, HPA target 20 | omni |
|---|---:|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 | 6 |
| node-hours | 1.511 | 1.512 | 1.51 | 1.512 | 1.513 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.1 | 158.1 | 158 | 158.2 | 158 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.1 | 158.1 | 158 | 158.2 | 158 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan | nan |
| response time (ms), mean | 136.3 | 136.4 | 131.1 | 131.3 | 73.97 |
| response time (ms), 95th percentile | 305 | 294.5 | 292.3 | 286.7 | 108.7 |
| response time (ms), 99th percentile | 470.5 | 488.7 | 491.9 | 468.6 | 147.7 |
| time over the response line (% of samples) | 1.697 | 1.634 | 1.48 | 1.52 | 0 |
| failed requests (%) | 0 | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 1.5 | 1.4 | 1.5 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 0 | 0 | 18.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.16 | 0.1867 | 0.08 | 0.08 | 0.2117 |
| utilisation (used / allocatable) | 0.03568 | 0.0355 | 0.03597 | 0.03579 | 0.03442 |
| CPU used (cores), mean | 0.8564 | 0.852 | 0.8633 | 0.859 | 0.8261 |
| Omni's own CPU (cores), mean | 0 | 0 | 0 | 0 | 0.03391 |
| CPU used with Omni's own (cores), mean | 0.8564 | 0.852 | 0.8633 | 0.859 | 0.86 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 807.8 | 806.3 | 794.7 | 801.7 | 815.5 |
| HPA replicas, mean | 8.145 | 8.706 | 9.432 | 9.791 | 8.352 |
| pods started | 4.8 | 5.1 | 3.1 | 1.2 | 4.7 |
| pod start wait, total (s) | 7.4 | 7.6 | 4.2 | 1.4 | 6.1 |
| pod start wait, mean (s) | 1.568 | 1.536 | 1.117 | 0.35 | 1.403 |
| host CPU busy, the real machine under kind (%) | 26.38 | 26.55 | 26.61 | 26.33 | 26.9 |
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
| node-hours | 1.511 | 1.513 | +0.1% | +0.0005 to +0.0028 | yes: power given |
| energy, parked workers still on at idle power (Wh, declared model) | 158.1 | 158 | −0.1% | −0.4720 to +0.2183 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.1 | 158 | −0.1% | −0.4720 to +0.2183 | no |
| response time (ms), mean | 136.3 | 73.97 | −45.7% | −87.2271 to −37.3739 | yes: GAIN |
| response time (ms), 95th percentile | 305 | 108.7 | −64.3% | −265.2675 to −127.2035 | yes: GAIN |
| response time (ms), 99th percentile | 470.5 | 147.7 | −68.6% | −436.8580 to −208.6596 | yes: GAIN |
| time over the response line (% of samples) | 1.697 | 0 | −100.0% | −3.0597 to −0.3334 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 0 | −100.0% | −3.7521 to −0.2479 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 18.5 | +18.500 (native is 0) | +17.0205 to +19.9795 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.16 | 0.2117 | +32.3% | −0.1548 to +0.2581 | no |
| utilisation (used / allocatable) | 0.03568 | 0.03442 | −3.5% | −0.0027 to +0.0002 | no |
| CPU used (cores), mean | 0.8564 | 0.8261 | −3.5% | −0.0647 to +0.0039 | no |
| Omni's own CPU (cores), mean | 0 | 0.03391 | +0.034 (native is 0) | +0.0282 to +0.0396 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8564 | 0.86 | +0.4% | −0.0259 to +0.0330 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 807.8 | 815.5 | +1.0% | −22.1879 to +37.7199 | no |
| HPA replicas, mean | 8.145 | 8.352 | +2.5% | −0.1176 to +0.5318 | no |
| pods started | 4.8 | 4.7 | −2.1% | −1.3367 to +1.1367 | no |
| pod start wait, total (s) | 7.4 | 6.1 | −17.6% | −3.5380 to +0.9380 | no |
| pod start wait, mean (s) | 1.568 | 1.403 | −10.5% | −0.5796 to +0.2496 | no |
| host CPU busy, the real machine under kind (%) | 26.38 | 26.9 | +2.0% | −0.0261 to +1.0739 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The cost to match: native tuned harder by its operator, against native with Omni-Compass on top

Kubernetes alone with its HPA target lowered (more pods, faster answers), as an operator would tune it without Omni-Compass, against the same Kubernetes with Omni-Compass on top. Same work in every arm; means over the repetitions.

| Arm | p95 (ms) | p99 (ms) | HPA replicas | CPU used incl. Omni's own (cores) | Machines in service |
|---|---:|---:|---:|---:|---:|
| native | 305 | 470.5 | 8.145 | 0.8564 | 6 |
| Native tuned, HPA target 40 | 294.5 | 488.7 | 8.706 | 0.852 | 6 |
| Native tuned, HPA target 30 | 292.3 | 491.9 | 9.432 | 0.8633 | 6 |
| Native tuned, HPA target 20 | 286.7 | 468.6 | 9.791 | 0.859 | 6 |
| omni | 108.7 | 147.7 | 8.352 | 0.86 | 6 |

- omni (p95 108.7 ms): no native setting tried reached it; the lowest native p95 is 286.7 ms (Native tuned, HPA target 20).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*