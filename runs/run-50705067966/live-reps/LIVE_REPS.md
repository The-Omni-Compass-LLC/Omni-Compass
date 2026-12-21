# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 5.969 | 5.968 |
| node-hours | 4.155 | 4.16 |
| energy, parked workers still on at idle power (Wh, declared model) | 441.4 | 441.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 439.7 | 439.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 150 | 88.76 |
| response time (ms), 95th percentile | 287.2 | 106.3 |
| response time (ms), 99th percentile | 635.3 | 308 |
| time over the response line (% of samples) | 2.478 | 1.491 |
| failed requests (%) | 0.9644 | 0.8186 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 5.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 63.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 85 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.16 | 0.2183 |
| utilisation (used / allocatable) | 0.04296 | 0.04184 |
| CPU used (cores), mean | 1.026 | 0.9988 |
| Omni's own CPU (cores), mean | 0 | 0.0345 |
| CPU used with Omni's own (cores), mean | 1.026 | 1.033 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 649.3 | 661.4 |
| HPA replicas, mean | 8.008 | 8.116 |
| pods started | 8.8 | 12.1 |
| pod start wait, total (s) | 12.6 | 21.5 |
| pod start wait, mean (s) | 1.436 | 1.785 |
| host CPU busy, the real machine under kind (%) | 31.64 | 32.23 |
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
| worker nodes in service, mean | 5.969 | 5.968 | −0.0% | −0.0040 to +0.0018 | no |
| node-hours | 4.155 | 4.16 | +0.1% | −0.0030 to +0.0124 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 441.4 | 441.3 | −0.0% | −1.2899 to +1.1833 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 439.7 | 439.6 | −0.0% | −1.3424 to +1.1149 | no |
| response time (ms), mean | 150 | 88.76 | −40.8% | −86.0438 to −36.4175 | yes: GAIN |
| response time (ms), 95th percentile | 287.2 | 106.3 | −63.0% | −216.6986 to −144.9654 | yes: GAIN |
| response time (ms), 99th percentile | 635.3 | 308 | −51.5% | −461.1166 to −193.4484 | yes: GAIN |
| time over the response line (% of samples) | 2.478 | 1.491 | −39.8% | −1.6356 to −0.3381 | yes: GAIN |
| failed requests (%) | 0.9644 | 0.8186 | −15.1% | −0.2863 to −0.0054 | yes: GAIN |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 5.3 | −27.4% | −3.7843 to −0.2157 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 63.3 | +63.300 (native is 0) | +53.3824 to +73.2176 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.16 | 0.2183 | +36.5% | −0.2939 to +0.4105 | no |
| utilisation (used / allocatable) | 0.04296 | 0.04184 | −2.6% | −0.0020 to −0.0002 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.026 | 0.9988 | −2.6% | −0.0488 to −0.0050 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0345 | +0.034 (native is 0) | +0.0291 to +0.0399 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.026 | 1.033 | +0.7% | −0.0100 to +0.0252 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 649.3 | 661.4 | +1.9% | +2.4036 to +21.7776 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.008 | 8.116 | +1.3% | −0.5616 to +0.7768 | no |
| pods started | 8.8 | 12.1 | +37.5% | +1.6811 to +4.9189 | yes: power given |
| pod start wait, total (s) | 12.6 | 21.5 | +70.6% | +4.3204 to +13.4796 | yes: LOSS |
| pod start wait, mean (s) | 1.436 | 1.785 | +24.3% | +0.0672 to +0.6310 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 31.64 | 32.23 | +1.9% | +0.2867 to +0.8990 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The fault test: the same faults at the same moments in every arm

Time to recover: from the fault's start until responses stay under the line for 30 seconds straight (at most 300 s). Over the line: the share of response samples over the line or failed in the 300 seconds after the fault. Paired means over the repetitions; a fall is a shorter time in both, a GAIN, and a rise a LOSS.

| Fault | Arm | Time to recover (s) | Over the line (%) | Change in recovery against native |
|---|---|---:|---:|---:|
| machine down | native | 68 | 3.4 |  |
| machine down | omni | 36 | 1.0 | -32 s (-47%) |
| spike | native | 223 | 40.7 |  |
| spike | omni | 196 | 39.9 | -27 s (-12%) |
| runaway pod started | native | 4 | 0.1 |  |
| runaway pod started | omni | 1 | 0.0 | -3 s (-67%) |
| probe blind | native | 63 | 0.5 |  |
| probe blind | omni | 60 | 0.0 | -3 s (-5%) |
| metrics down | native | 2 | 0.1 |  |
| metrics down | omni | 2 | 0.0 | +0 s (+0%) |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*