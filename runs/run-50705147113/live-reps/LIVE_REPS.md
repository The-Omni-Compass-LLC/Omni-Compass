# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 5.969 | 5.969 |
| node-hours | 4.155 | 4.155 |
| energy, parked workers still on at idle power (Wh, declared model) | 444 | 443.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 442.4 | 441.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 158.3 | 91.74 |
| response time (ms), 95th percentile | 313.5 | 116.2 |
| response time (ms), 99th percentile | 564.3 | 204.1 |
| time over the response line (% of samples) | 2.793 | 1.548 |
| failed requests (%) | 1.313 | 1.21 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.3 | 5.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 66 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 70 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1917 | 0.575 |
| utilisation (used / allocatable) | 0.04727 | 0.04614 |
| CPU used (cores), mean | 1.129 | 1.102 |
| Omni's own CPU (cores), mean | 0 | 0.03687 |
| CPU used with Omni's own (cores), mean | 1.129 | 1.138 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 581.3 | 592.8 |
| HPA replicas, mean | 8.471 | 9.059 |
| pods started | 8.5 | 12.4 |
| pod start wait, total (s) | 12.5 | 21.3 |
| pod start wait, mean (s) | 1.49 | 1.708 |
| host CPU busy, the real machine under kind (%) | 34.44 | 35.09 |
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
| worker nodes in service, mean | 5.969 | 5.969 | +0.0% | −0.0029 to +0.0038 | no |
| node-hours | 4.155 | 4.155 | 0.0% | raw −0.0088 to +0.0088 | STEADY, the same (to nine decimal places) |
| energy, parked workers still on at idle power (Wh, declared model) | 444 | 443.3 | −0.2% | −1.4942 to +0.1585 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 442.4 | 441.7 | −0.1% | −1.5549 to +0.2693 | no |
| response time (ms), mean | 158.3 | 91.74 | −42.0% | −81.0366 to −52.0613 | yes: GAIN |
| response time (ms), 95th percentile | 313.5 | 116.2 | −62.9% | −230.3885 to −164.1805 | yes: GAIN |
| response time (ms), 99th percentile | 564.3 | 204.1 | −63.8% | −426.4635 to −293.7977 | yes: GAIN |
| time over the response line (% of samples) | 2.793 | 1.548 | −44.6% | −1.8063 to −0.6833 | yes: GAIN |
| failed requests (%) | 1.313 | 1.21 | −7.8% | −0.2657 to +0.0605 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.3 | 5.6 | −32.5% | −4.2834 to −1.1166 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 66 | +66.000 (native is 0) | +58.5130 to +73.4870 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1917 | 0.575 | +200.0% | −0.2192 to +0.9859 | no |
| utilisation (used / allocatable) | 0.04727 | 0.04614 | −2.4% | −0.0019 to −0.0004 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.129 | 1.102 | −2.4% | −0.0449 to −0.0090 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03687 | +0.037 (native is 0) | +0.0322 to +0.0416 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.129 | 1.138 | +0.9% | −0.0056 to +0.0254 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 581.3 | 592.8 | +2.0% | +4.7345 to +18.3668 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.471 | 9.059 | +6.9% | −0.3615 to +1.5371 | no |
| pods started | 8.5 | 12.4 | +45.9% | +2.1014 to +5.6986 | yes: power given |
| pod start wait, total (s) | 12.5 | 21.3 | +70.4% | +4.2037 to +13.3963 | yes: LOSS |
| pod start wait, mean (s) | 1.49 | 1.708 | +14.6% | −0.0851 to +0.5210 | no |
| host CPU busy, the real machine under kind (%) | 34.44 | 35.09 | +1.9% | +0.2457 to +1.0702 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The fault test: the same faults at the same moments in every arm

Time to recover: from the fault's start until responses stay under the line for 30 seconds straight (at most 300 s). Over the line: the share of response samples over the line or failed in the 300 seconds after the fault. Paired means over the repetitions; a fall is a shorter time in both, a GAIN, and a rise a LOSS.

| Fault | Arm | Time to recover (s) | Over the line (%) | Change in recovery against native |
|---|---|---:|---:|---:|
| machine down | native | 65 | 3.6 |  |
| machine down | omni | 41 | 1.2 | -24 s (-37%) |
| spike | native | 256 | 56.2 |  |
| spike | omni | 249 | 48.8 | -7 s (-3%) |
| runaway pod started | native | 2 | 0.2 |  |
| runaway pod started | omni | 2 | 0.0 | +1 s (+31%) |
| probe blind | native | 63 | 0.9 |  |
| probe blind | omni | 54 | 0.0 | -9 s (-14%) |
| metrics down | native | 5 | 0.1 |  |
| metrics down | omni | 3 | 0.0 | -2 s (-39%) |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*