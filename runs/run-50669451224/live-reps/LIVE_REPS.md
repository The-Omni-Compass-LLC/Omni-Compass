# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 6 |
| node-hours | 0.2183 | 0.2195 |
| energy, parked workers still on at idle power (Wh, declared model) | 25.1 | 25.24 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 25.1 | 25.24 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 941.9 | 936.1 |
| response time (ms), 95th percentile | 1584 | 1618 |
| response time (ms), 99th percentile | 1779 | 1876 |
| time over the response line (% of samples) | 52.08 | 52.51 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.4 | 1.4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 16.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 3.622 | 2.532 |
| utilisation (used / allocatable) | 0.1045 | 0.1045 |
| CPU used (cores), mean | 2.508 | 2.508 |
| Omni's own CPU (cores), mean | 0 | 0.06578 |
| CPU used with Omni's own (cores), mean | 2.508 | 2.574 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 279.5 | 279.9 |
| HPA replicas, mean | 4.237 | 4.062 |
| pods started | 0.2 | 0.1 |
| pod start wait, total (s) | 0.8 | 0.4 |
| pod start wait, mean (s) | 0.8 | 0.4 |
| host CPU busy, the real machine under kind (%) | 75.18 | 77.61 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 132.8 | 133.2 |
| batch: worker machines in service after the queue finished, mean | nan | nan |
| queue: job wait, submitted to its first pod running, mean (s) | 0.6654 | 0.4251 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 7.3 | 6.3 |
| queue: job turnaround, submitted to done, mean (s) | 54.73 | 53.73 |
| queue: jobs unfinished at the window's end | 5.9 | 6.1 |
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
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 0.2183 | 0.2195 | +0.5% | −0.0084 to +0.0108 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 25.1 | 25.24 | +0.6% | −1.3788 to +1.6552 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 25.1 | 25.24 | +0.6% | −1.3788 to +1.6552 | no |
| response time (ms), mean | 941.9 | 936.1 | −0.6% | −1037.2914 to +1025.6979 | no |
| response time (ms), 95th percentile | 1584 | 1618 | +2.1% | −1496.2280 to +1563.9180 | no |
| response time (ms), 99th percentile | 1779 | 1876 | +5.5% | −1591.2535 to +1786.5467 | no |
| time over the response line (% of samples) | 52.08 | 52.51 | +0.8% | −60.7009 to +61.5651 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.4 | 1.4 | ±0.0% | −1.0663 to +1.0663 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 16.8 | +16.800 (native is 0) | +5.4109 to +28.1891 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 3.622 | 2.532 | −30.1% | −3.0027 to +0.8227 | no |
| utilisation (used / allocatable) | 0.1045 | 0.1045 | −0.0% | −0.0211 to +0.0211 | no |
| CPU used (cores), mean | 2.508 | 2.508 | −0.0% | −0.5062 to +0.5058 | no |
| Omni's own CPU (cores), mean | 0 | 0.06578 | +0.066 (native is 0) | +0.0592 to +0.0724 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.508 | 2.574 | +2.6% | −0.4425 to +0.5737 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 279.5 | 279.9 | +0.1% | −49.7432 to +50.5513 | no |
| HPA replicas, mean | 4.237 | 4.062 | −4.1% | −2.6803 to +2.3312 | no |
| pods started | 0.2 | 0.1 | −50.0% | −0.5060 to +0.3060 | no |
| pod start wait, total (s) | 0.8 | 0.4 | −50.0% | −2.0588 to +1.2588 | no |
| pod start wait, mean (s) | 0.8 | 0.4 | −50.0% | −2.0588 to +1.2588 | no |
| host CPU busy, the real machine under kind (%) | 75.18 | 77.61 | +3.2% | −2.2774 to +7.1252 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 132.8 | 133.2 | +0.3% | −3.8546 to +4.6546 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.6654 | 0.4251 | −36.1% | −1.2884 to +0.8078 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 7.3 | 6.3 | −13.7% | −15.1141 to +13.1141 | no |
| queue: job turnaround, submitted to done, mean (s) | 54.73 | 53.73 | −1.8% | −33.4410 to +31.4407 | no |
| queue: jobs unfinished at the window's end | 5.9 | 6.1 | +3.4% | −6.7662 to +7.1662 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*