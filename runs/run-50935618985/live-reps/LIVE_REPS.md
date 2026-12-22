# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 6 | 5.433 |
| node-hours | 2.511 | 2.273 |
| energy, parked workers still on at idle power (Wh, declared model) | 273.8 | 273.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.8 | 255.9 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 431.7 | 402.6 |
| response time (ms), 95th percentile | 1555 | 1623 |
| response time (ms), 99th percentile | 1995 | 2148 |
| time over the response line (% of samples) | 21.35 | 20.97 |
| failed requests (%) | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.3 | 10.7 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 29.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 0 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.59 | 11.05 |
| utilisation (used / allocatable) | 0.06464 | 0.07247 |
| CPU used (cores), mean | 1.551 | 1.549 |
| Omni's own CPU (cores), mean | 0 | 0.01695 |
| CPU used with Omni's own (cores), mean | 1.551 | 1.566 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 430.4 | 397 |
| HPA replicas, mean | 2.07 | 2.095 |
| pods started | 0.2 | 0.1 |
| pod start wait, total (s) | 0.4 | 0.1 |
| pod start wait, mean (s) | 0.2 | 0.1 |
| host CPU busy, the real machine under kind (%) | 45.05 | 45.99 |
| host cores (the real machine under kind) | 4 | 4 |
| batch: queue finished (s) | 818.2 | 823.3 |
| batch: worker machines in service after the queue finished, mean | 6 | 5.094 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.1167 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.1 | 0.8 |
| queue: job turnaround, submitted to done, mean (s) | 122.7 | 126.8 |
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
| worker nodes in service, mean | 6 | 5.433 | −9.5% | −1.3281 to +0.1933 | no |
| node-hours | 2.511 | 2.273 | −9.5% | −0.5556 to +0.0793 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 273.8 | 273.7 | −0.0% | −0.9317 to +0.8921 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.8 | 255.9 | −6.5% | −41.7533 to +6.1179 | no |
| response time (ms), mean | 431.7 | 402.6 | −6.7% | −40.2002 to −17.9751 | yes: GAIN |
| response time (ms), 95th percentile | 1555 | 1623 | +4.4% | −14.8414 to +150.6054 | no |
| response time (ms), 99th percentile | 1995 | 2148 | +7.7% | +42.3630 to +263.3788 | yes: LOSS |
| time over the response line (% of samples) | 21.35 | 20.97 | −1.8% | −1.5866 to +0.8327 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.3 | 10.7 | +3.9% | −0.5656 to +1.3656 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 29.7 | +29.700 (native is 0) | +10.8861 to +48.5139 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.59 | 11.05 | +4.3% | −1.2200 to +2.1334 | no |
| utilisation (used / allocatable) | 0.06464 | 0.07247 | +12.1% | −0.0023 to +0.0180 | no |
| CPU used (cores), mean | 1.551 | 1.549 | −0.1% | −0.0293 to +0.0251 | no |
| Omni's own CPU (cores), mean | 0 | 0.01695 | +0.017 (native is 0) | +0.0161 to +0.0178 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.551 | 1.566 | +1.0% | −0.0127 to +0.0424 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 430.4 | 397 | −7.7% | −75.0486 to +8.3618 | no |
| HPA replicas, mean | 2.07 | 2.095 | +1.2% | −0.1272 to +0.1776 | no |
| pods started | 0.2 | 0.1 | −50.0% | −0.6278 to +0.4278 | no |
| pod start wait, total (s) | 0.4 | 0.1 | −75.0% | −1.2567 to +0.6567 | no |
| pod start wait, mean (s) | 0.2 | 0.1 | −50.0% | −0.6278 to +0.4278 | no |
| host CPU busy, the real machine under kind (%) | 45.05 | 45.99 | +2.1% | +0.7498 to +1.1141 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 818.2 | 823.3 | +0.6% | +1.5084 to +8.6916 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 5.094 | −15.1% | −2.0829 to +0.2706 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1667 | 0.1167 | −30.0% | −0.1945 to +0.0945 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.1 | 0.8 | −27.3% | −1.6081 to +1.0081 | no |
| queue: job turnaround, submitted to done, mean (s) | 122.7 | 126.8 | +3.3% | +0.7175 to +7.4575 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*