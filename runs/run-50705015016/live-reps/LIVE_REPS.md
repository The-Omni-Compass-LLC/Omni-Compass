# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.855 | 5.908 |
| node-hours | 2.517 | 2.518 | 2.035 | 2.477 |
| energy, parked workers still on at idle power (Wh, declared model) | 273.9 | 285.8 | 273.9 | 285.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.9 | 285.8 | 237.9 | 282.8 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 410.5 | 589.3 | 400.9 | 555.4 |
| response time (ms), 95th percentile | 1459 | 965.5 | 1603 | 947.1 |
| response time (ms), 99th percentile | 1956 | 1134 | 2138 | 1130 |
| time over the response line (% of samples) | 20.86 | 57.32 | 20.57 | 53.31 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.2 | 22.5 | 10.3 | 21.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 91.7 | 38.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | 90 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 2.36 | 11.08 | 2.26 |
| utilisation (used / allocatable) | 0.06315 | 0.0948 | 0.0804 | 0.09675 |
| CPU used (cores), mean | 1.516 | 2.275 | 1.522 | 2.287 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07162 | 0.04432 |
| CPU used with Omni's own (cores), mean | 1.516 | 2.275 | 1.594 | 2.332 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.9 | 300.7 | 372.9 | 295.5 |
| HPA replicas, mean | 2.023 | 2.025 | 2.236 | 2.517 |
| pods started | 0.2 | 0.1 | 1.5 | 1.3 |
| pod start wait, total (s) | 0.5 | 0.2 | 3.8 | 5.1 |
| pod start wait, mean (s) | 0.5 | 0.2 | 1.233 | 3.15 |
| host CPU busy, the real machine under kind (%) | 43.75 | 73.49 | 46.92 | 75.1 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 816.7 | 1420 | 828.1 | 1429 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 4.22 | 4.505 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 594 | 0.2042 | 563.1 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 1034 | 1.7 | 1039 |
| queue: job turnaround, submitted to done, mean (s) | 119.7 | 915.8 | 131.7 | 906.1 |
| queue: jobs unfinished at the window's end | 0 | 13.9 | 0 | 13.7 |
| work inside the response line (requests a second; the capacity test's own gauge) | nan | nan | nan | nan |
| work per dollar of the bill (answers inside the line for each $; the cloud's judged number) | nan | nan | nan | nan |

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
| worker nodes in service, mean | 6 | 5.908 | −1.5% | −0.2568 to +0.0726 | no |
| node-hours | 2.518 | 2.477 | −1.6% | −0.1088 to +0.0270 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 285.8 | 285.7 | −0.0% | −1.3968 to +1.2568 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 285.8 | 282.8 | −1.0% | −7.9345 to +2.0028 | no |
| response time (ms), mean | 589.3 | 555.4 | −5.7% | −65.2489 to −2.3942 | yes: GAIN |
| response time (ms), 95th percentile | 965.5 | 947.1 | −1.9% | −57.9107 to +21.0057 | no |
| response time (ms), 99th percentile | 1134 | 1130 | −0.3% | −52.0565 to +44.8635 | no |
| time over the response line (% of samples) | 57.32 | 53.31 | −7.0% | −8.4250 to +0.4181 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 22.5 | 21.6 | −4.0% | −3.7303 to +1.9303 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 38.9 | +38.900 (native is 0) | +33.5743 to +44.2257 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.36 | 2.26 | −4.2% | −0.6535 to +0.4535 | no |
| utilisation (used / allocatable) | 0.0948 | 0.09675 | +2.1% | −0.0013 to +0.0052 | no |
| CPU used (cores), mean | 2.275 | 2.287 | +0.5% | −0.0171 to +0.0415 | no |
| Omni's own CPU (cores), mean | 0 | 0.04432 | +0.044 (native is 0) | +0.0387 to +0.0500 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.275 | 2.332 | +2.5% | +0.0306 to +0.0825 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 300.7 | 295.5 | −1.7% | −13.5269 to +3.1947 | no |
| HPA replicas, mean | 2.025 | 2.517 | +24.3% | +0.1875 to +0.7957 | yes: power given |
| pods started | 0.1 | 1.3 | +1200.0% | +0.2583 to +2.1417 | yes: power given |
| pod start wait, total (s) | 0.2 | 5.1 | +2450.0% | +1.3562 to +8.4438 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 3.15 | +1475.0% | +1.2771 to +4.6229 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 73.49 | 75.1 | +2.2% | +0.8224 to +2.3906 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1420 | 1429 | +0.6% | −11.6690 to +28.8690 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 4.505 | −24.9% | −5.3368 to +2.3473 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 594 | 563.1 | −5.2% | −99.9500 to +38.3037 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1034 | 1039 | +0.5% | −35.0551 to +46.2661 | no |
| queue: job turnaround, submitted to done, mean (s) | 915.8 | 906.1 | −1.1% | −46.1800 to +26.8467 | no |
| queue: jobs unfinished at the window's end | 13.9 | 13.7 | −1.4% | −1.7744 to +1.3744 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.518 | +0.0% | −0.0094 to +0.0111 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 273.9 | 285.8 | +4.4% | +10.2405 to +13.5934 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.9 | 285.8 | +4.4% | +10.2405 to +13.5934 | yes: power given |
| response time (ms), mean | 410.5 | 589.3 | +43.6% | +132.5183 to +225.0370 | yes: LOSS |
| response time (ms), 95th percentile | 1459 | 965.5 | −33.8% | −1033.9671 to +46.7011 | no |
| response time (ms), 99th percentile | 1956 | 1134 | −42.0% | −1566.9886 to −77.8234 | yes: GAIN |
| time over the response line (% of samples) | 20.86 | 57.32 | +174.8% | +23.9516 to +48.9681 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.2 | 22.5 | +120.6% | +9.8673 to +14.7327 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 2.36 | −77.1% | −12.0975 to −3.7959 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.06315 | 0.0948 | +50.1% | +0.0266 to +0.0367 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.516 | 2.275 | +50.1% | +0.6388 to +0.8804 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.516 | 2.275 | +50.1% | +0.6388 to +0.8804 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.9 | 300.7 | −32.4% | −192.7425 to −95.7770 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.023 | 2.025 | +0.1% | −0.1089 to +0.1137 | no |
| pods started | 0.2 | 0.1 | −50.0% | −0.5060 to +0.3060 | no |
| pod start wait, total (s) | 0.5 | 0.2 | −60.0% | −1.2567 to +0.6567 | no |
| pod start wait, mean (s) | 0.5 | 0.2 | −60.0% | −1.2567 to +0.6567 | no |
| host CPU busy, the real machine under kind (%) | 43.75 | 73.49 | +68.0% | +27.3311 to +32.1492 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 816.7 | 1420 | +73.9% | +530.5627 to +677.0373 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 594 | +375028.9% | +322.9106 to +864.6810 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 1034 | +79407.4% | +597.2074 to +1467.3844 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 119.7 | 915.8 | +665.4% | +629.6567 to +962.6266 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 13.9 | +13.900 (native is 0) | +6.9612 to +20.8388 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.855 | −19.1% | −2.0888 to −0.2017 | yes: GAIN |
| node-hours | 2.517 | 2.035 | −19.1% | −0.8818 to −0.0820 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 273.9 | 273.9 | −0.0% | −1.1778 to +1.1583 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.9 | 237.9 | −13.1% | −66.1382 to −5.8146 | yes: GAIN |
| response time (ms), mean | 410.5 | 400.9 | −2.3% | −30.0818 to +10.8418 | no |
| response time (ms), 95th percentile | 1459 | 1603 | +9.9% | +60.5048 to +227.8972 | yes: LOSS |
| response time (ms), 99th percentile | 1956 | 2138 | +9.3% | +4.0568 to +358.6674 | yes: LOSS |
| time over the response line (% of samples) | 20.86 | 20.57 | −1.4% | −1.1873 to +0.6223 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.2 | 10.3 | +1.0% | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 91.7 | +91.700 (native is 0) | +5.2822 to +178.1178 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 11.08 | +7.5% | −0.7807 to +2.3307 | no |
| utilisation (used / allocatable) | 0.06315 | 0.0804 | +27.3% | +0.0030 to +0.0315 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.516 | 1.522 | +0.4% | −0.0117 to +0.0245 | no |
| Omni's own CPU (cores), mean | 0 | 0.07162 | +0.072 (native is 0) | +0.0650 to +0.0783 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.516 | 1.594 | +5.1% | +0.0578 to +0.0982 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.9 | 372.9 | −16.2% | −133.0515 to −10.9159 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.023 | 2.236 | +10.5% | −0.0274 to +0.4540 | no |
| pods started | 0.2 | 1.5 | +650.0% | +0.0819 to +2.5181 | yes: power given |
| pod start wait, total (s) | 0.5 | 3.8 | +660.0% | +0.0473 to +6.5527 | yes: LOSS |
| pod start wait, mean (s) | 0.5 | 1.233 | +146.7% | −0.4228 to +1.8895 | no |
| host CPU busy, the real machine under kind (%) | 43.75 | 46.92 | +7.2% | +2.7299 to +3.6022 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 816.7 | 828.1 | +1.4% | +3.3128 to +19.4872 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.22 | −29.7% | −3.0662 to −0.4935 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 0.2042 | +28.9% | −0.0192 to +0.1109 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 1.7 | +30.8% | −0.3689 to +1.1689 | no |
| queue: job turnaround, submitted to done, mean (s) | 119.7 | 131.7 | +10.1% | +3.1283 to +20.9301 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.855 | −19.1% | −2.0888 to −0.2017 | yes: GAIN |
| node-hours | 2.518 | 2.035 | −19.2% | −0.8766 to −0.0888 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 285.8 | 273.9 | −4.2% | −14.0715 to −9.7818 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 285.8 | 237.9 | −16.8% | −78.9817 to −16.8049 | yes: GAIN |
| response time (ms), mean | 589.3 | 400.9 | −32.0% | −229.2011 to −147.5941 | yes: GAIN |
| response time (ms), 95th percentile | 965.5 | 1603 | +66.1% | +46.2775 to +1229.3905 | yes: LOSS |
| response time (ms), 99th percentile | 1134 | 2138 | +88.5% | +183.0214 to +1824.5148 | yes: LOSS |
| time over the response line (% of samples) | 57.32 | 20.57 | −64.1% | −49.5434 to −23.9412 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 22.5 | 10.3 | −54.2% | −14.6733 to −9.7267 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 91.7 | +91.700 (native is 0) | +5.2822 to +178.1178 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 2.36 | 11.08 | +369.6% | +4.1935 to +13.2498 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.0948 | 0.0804 | −15.2% | −0.0250 to −0.0038 | yes, down (shown, not judged) |
| CPU used (cores), mean | 2.275 | 1.522 | −33.1% | −0.8809 to −0.6255 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07162 | +0.072 (native is 0) | +0.0650 to +0.0783 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 2.275 | 1.594 | −30.0% | −0.8140 to −0.5492 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 300.7 | 372.9 | +24.0% | +55.5472 to +89.0050 | yes, up (shown, not judged) |
| HPA replicas, mean | 2.025 | 2.236 | +10.4% | −0.0201 to +0.4418 | no |
| pods started | 0.1 | 1.5 | +1400.0% | +0.1293 to +2.6707 | yes: power given |
| pod start wait, total (s) | 0.2 | 3.8 | +1800.0% | +0.1911 to +7.0089 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.233 | +516.7% | −0.1639 to +2.2305 | no |
| host CPU busy, the real machine under kind (%) | 73.49 | 46.92 | −36.2% | −28.8816 to −24.2665 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1420 | 828.1 | −41.7% | −662.6024 to −522.1976 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | −4.0000 to −4.0000 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 594 | 0.2042 | −100.0% | −864.6117 to −322.8883 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1034 | 1.7 | −99.8% | −1466.7710 to −597.0208 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 915.8 | 131.7 | −85.6% | −945.6233 to −622.6017 | yes: GAIN |
| queue: jobs unfinished at the window's end | 13.9 | 0 | −100.0% | −20.8388 to −6.9612 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.908 | −1.5% | −0.2568 to +0.0726 | no |
| node-hours | 2.517 | 2.477 | −1.6% | −0.1114 to +0.0312 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 273.9 | 285.7 | +4.3% | +9.4245 to +14.2695 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 273.9 | 282.8 | +3.3% | +3.6922 to +14.2101 | yes: power given |
| response time (ms), mean | 410.5 | 555.4 | +35.3% | +77.5791 to +212.3331 | yes: LOSS |
| response time (ms), 95th percentile | 1459 | 947.1 | −35.1% | −1056.7225 to +32.5515 | no |
| response time (ms), 99th percentile | 1956 | 1130 | −42.2% | −1561.3261 to −90.6789 | yes: GAIN |
| time over the response line (% of samples) | 20.86 | 53.31 | +155.6% | +21.2847 to +43.6280 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 10.2 | 21.6 | +111.8% | +7.7340 to +15.0660 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 38.9 | +38.900 (native is 0) | +33.5743 to +44.2257 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 2.26 | −78.1% | −12.2674 to −3.8259 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.06315 | 0.09675 | +53.2% | +0.0265 to +0.0407 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.516 | 2.287 | +50.9% | +0.6303 to +0.9134 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04432 | +0.044 (native is 0) | +0.0387 to +0.0500 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.516 | 2.332 | +53.9% | +0.6786 to +0.9537 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 444.9 | 295.5 | −33.6% | −204.5646 to −94.2872 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.023 | 2.517 | +24.4% | +0.1803 to +0.8077 | yes: power given |
| pods started | 0.2 | 1.3 | +550.0% | +0.1796 to +2.0204 | yes: power given |
| pod start wait, total (s) | 0.5 | 5.1 | +920.0% | +1.0124 to +8.1876 | yes: LOSS |
| pod start wait, mean (s) | 0.5 | 3.15 | +530.0% | +1.0860 to +4.2140 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 43.75 | 75.1 | +71.6% | +28.9542 to +33.7391 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 816.7 | 1429 | +75.0% | +547.5900 to +677.2100 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.505 | −24.9% | −5.3368 to +2.3473 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 563.1 | +355561.7% | +304.5723 to +821.3729 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.3 | 1039 | +79838.6% | +590.3966 to +1485.4062 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 119.7 | 906.1 | +657.3% | +628.2789 to +944.6711 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 13.7 | +13.700 (native is 0) | +6.8968 to +20.5032 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*