# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | native | omni |
|---|---:|---:|
| worker nodes in service, mean | 5.97 | 5.969 |
| node-hours | 4.159 | 4.165 |
| energy, parked workers still on at idle power (Wh, declared model) | 441.7 | 441.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 440.2 | 440.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan |
| response time (ms), mean | 142.3 | 86.93 |
| response time (ms), 95th percentile | 278.5 | 106 |
| response time (ms), 99th percentile | 570.6 | 314.6 |
| time over the response line (% of samples) | 2.452 | 1.629 |
| failed requests (%) | 1.073 | 0.9106 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.2 | 5.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 61.8 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2267 | 0.7133 |
| utilisation (used / allocatable) | 0.04335 | 0.04233 |
| CPU used (cores), mean | 1.035 | 1.011 |
| Omni's own CPU (cores), mean | 0 | 0.03577 |
| CPU used with Omni's own (cores), mean | 1.035 | 1.046 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 639.1 | 647.3 |
| HPA replicas, mean | 8.118 | 8.15 |
| pods started | 8.7 | 12.1 |
| pod start wait, total (s) | 12.8 | 24.2 |
| pod start wait, mean (s) | 1.49 | 1.966 |
| host CPU busy, the real machine under kind (%) | 31.88 | 32.6 |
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
| worker nodes in service, mean | 5.97 | 5.969 | −0.0% | −0.0061 to +0.0046 | no |
| node-hours | 4.159 | 4.165 | +0.1% | +0.0009 to +0.0107 | yes: power given |
| energy, parked workers still on at idle power (Wh, declared model) | 441.7 | 441.9 | +0.0% | −0.7514 to +1.1134 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 440.2 | 440.3 | +0.0% | −0.7745 to +1.0532 | no |
| response time (ms), mean | 142.3 | 86.93 | −38.9% | −72.4012 to −38.3540 | yes: GAIN |
| response time (ms), 95th percentile | 278.5 | 106 | −61.9% | −205.1385 to −139.7415 | yes: GAIN |
| response time (ms), 99th percentile | 570.6 | 314.6 | −44.9% | −327.2507 to −184.7481 | yes: GAIN |
| time over the response line (% of samples) | 2.452 | 1.629 | −33.6% | −1.3487 to −0.2977 | yes: GAIN |
| failed requests (%) | 1.073 | 0.9106 | −15.1% | −0.2923 to −0.0329 | yes: GAIN |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.2 | 5.5 | −23.6% | −3.0081 to −0.3919 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 61.8 | +61.800 (native is 0) | +53.4459 to +70.1541 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2267 | 0.7133 | +214.7% | −0.1859 to +1.1592 | no |
| utilisation (used / allocatable) | 0.04335 | 0.04233 | −2.4% | −0.0021 to +0.0001 | no |
| CPU used (cores), mean | 1.035 | 1.011 | −2.4% | −0.0512 to +0.0020 | no |
| Omni's own CPU (cores), mean | 0 | 0.03577 | +0.036 (native is 0) | +0.0316 to +0.0399 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.035 | 1.046 | +1.1% | −0.0120 to +0.0344 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 639.1 | 647.3 | +1.3% | −4.6260 to +20.9801 | no |
| HPA replicas, mean | 8.118 | 8.15 | +0.4% | −0.5931 to +0.6583 | no |
| pods started | 8.7 | 12.1 | +39.1% | +2.0428 to +4.7572 | yes: power given |
| pod start wait, total (s) | 12.8 | 24.2 | +89.1% | +6.5112 to +16.2888 | yes: LOSS |
| pod start wait, mean (s) | 1.49 | 1.966 | +31.9% | +0.2103 to +0.7405 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 31.88 | 32.6 | +2.3% | +0.2509 to +1.2003 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## The fault test: the same faults at the same moments in every arm

Time to recover: from the fault's start until responses stay under the line for 30 seconds straight (at most 300 s). Over the line: the share of response samples over the line or failed in the 300 seconds after the fault. Paired means over the repetitions; a fall is a shorter time in both, a GAIN, and a rise a LOSS.

| Fault | Arm | Time to recover (s) | Over the line (%) | Change in recovery against native |
|---|---|---:|---:|---:|
| machine down | native | 55 | 3.1 |  |
| machine down | omni | 39 | 1.2 | -16 s (-29%) |
| spike | native | 226 | 41.8 |  |
| spike | omni | 216 | 39.4 | -10 s (-4%) |
| runaway pod started | native | 7 | 0.2 |  |
| runaway pod started | omni | 2 | 0.0 | -5 s (-69%) |
| probe blind | native | 54 | 0.4 |  |
| probe blind | omni | 60 | 0.0 | +6 s (+11%) |
| metrics down | native | 3 | 0.1 |  |
| metrics down | omni | 3 | 0.0 | -0 s (-12%) |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*