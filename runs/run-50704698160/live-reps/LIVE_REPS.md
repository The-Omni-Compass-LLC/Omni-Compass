# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 4.276 |
| node-hours | 2.514 | 1.793 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 216.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 234.3 | 207.2 |
| response time (ms), 95th percentile | 716.7 | 760.7 |
| response time (ms), 99th percentile | 956.5 | 1018 |
| time over the response line (% of samples) | 7.12 | 7.229 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.4 | 4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 180.2 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 58.33 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.022 | 7.858 |
| utilisation (used / allocatable) | 0.05483 | 0.07771 |
| CPU used (cores), mean | 1.316 | 1.3 |
| Omni's own CPU (cores), mean | 0 | 0.07404 |
| CPU used with Omni's own (cores), mean | 1.316 | 1.374 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.7 | 398.7 |
| HPA replicas, mean | 2.037 | 2.15 |
| pods started | 0 | 0.7 |
| pod start wait, total (s) | 0 | 1.8 |
| pod start wait, mean (s) | 0 | 1 |
| host CPU busy, the real machine under kind (%) | 38.51 | 41.66 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 753.8 | 758 |
| batch: worker machines in service after the queue finished, mean | 6 | 3.272 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.04583 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.4 |
| queue: job turnaround, submitted to done, mean (s) | 59.57 | 61 |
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
| worker nodes in service, mean | 6 | 4.276 | −28.7% | −2.4707 to −0.9767 | yes: GAIN |
| node-hours | 2.514 | 1.793 | −28.7% | −1.0369 to −0.4039 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.5 | +0.0% | −0.6981 to +0.8753 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 216.3 | −20.0% | −77.7341 to −30.4970 | yes: GAIN |
| response time (ms), mean | 234.3 | 207.2 | −11.6% | −38.3708 to −15.8065 | yes: GAIN |
| response time (ms), 95th percentile | 716.7 | 760.7 | +6.1% | +11.7215 to +76.1065 | yes: LOSS |
| response time (ms), 99th percentile | 956.5 | 1018 | +6.4% | +3.9636 to +118.2448 | yes: LOSS |
| time over the response line (% of samples) | 7.12 | 7.229 | +1.5% | −0.2267 to +0.4443 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.4 | 4 | +17.6% | −0.0032 to +1.2032 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 180.2 | +180.200 (native is 0) | +115.3290 to +245.0710 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.022 | 7.858 | +11.9% | −0.5833 to +2.2567 | no |
| utilisation (used / allocatable) | 0.05483 | 0.07771 | +41.7% | +0.0108 to +0.0350 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.316 | 1.3 | −1.2% | −0.0548 to +0.0227 | no |
| Omni's own CPU (cores), mean | 0 | 0.07404 | +0.074 (native is 0) | +0.0683 to +0.0798 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.316 | 1.374 | +4.4% | +0.0218 to +0.0942 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 504.7 | 398.7 | −21.0% | −169.2075 to −42.8582 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.037 | 2.15 | +5.6% | −0.1118 to +0.3389 | no |
| pods started | 0 | 0.7 | +0.700 (native is 0) | +0.0214 to +1.3786 | yes: power given |
| pod start wait, total (s) | 0 | 1.8 | +1.800 (native is 0) | −0.0407 to +3.6407 | no |
| pod start wait, mean (s) | 0 | 1 | +1.000 (native is 0) | +0.0463 to +1.9537 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 38.51 | 41.66 | +8.2% | +2.7902 to +3.5037 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 753.8 | 758 | +0.6% | +0.7645 to +7.6355 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.272 | −45.5% | −3.7138 to −1.7424 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.04583 | +10.0% | −0.0315 to +0.0398 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.4 | +300.0% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 59.57 | 61 | +2.4% | +0.0998 to +2.7585 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*