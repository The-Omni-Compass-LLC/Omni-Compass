# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.513 | 1.511 | 1.514 | 1.512 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.3 | 159.1 | 158.5 | 159.1 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.3 | 159.1 | 158.5 | 159.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 106.1 | 110 | 107 | 109 |
| response time (ms), 95th percentile | 219.3 | 221.5 | 225.1 | 224 |
| response time (ms), 99th percentile | 310.3 | 315.4 | 314.1 | 302.8 |
| time over the response line (% of samples) | 0.05161 | 0.08808 | 0.05026 | 0.05089 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 4.5 | 4.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1833 | 0.02667 | 0.24 | 0.4067 |
| utilisation (used / allocatable) | 0.03604 | 0.04009 | 0.03577 | 0.04004 |
| CPU used (cores), mean | 0.8649 | 0.9621 | 0.8584 | 0.9609 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.02645 | 0.04122 |
| CPU used with Omni's own (cores), mean | 0.8649 | 0.9621 | 0.8849 | 1.002 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.5 | 658.1 | 733.2 | 658.5 |
| HPA replicas, mean | 8.859 | 8.776 | 9.098 | 9.166 |
| pods started | 5 | 5.1 | 5.6 | 5.6 |
| pod start wait, total (s) | 6.4 | 6.7 | 7.8 | 7.8 |
| pod start wait, mean (s) | 1.28 | 1.33 | 1.366 | 1.342 |
| host CPU busy, the real machine under kind (%) | 26.51 | 29.68 | 27.15 | 31.16 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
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
| worker nodes in service, mean | 6 | 6 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 1.511 | 1.512 | +0.0% | −0.0082 to +0.0085 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.1 | 159.1 | −0.0% | −0.9731 to +0.9294 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.1 | 159.1 | −0.0% | −0.9731 to +0.9294 | no |
| response time (ms), mean | 110 | 109 | −0.9% | −4.0132 to +2.0719 | no |
| response time (ms), 95th percentile | 221.5 | 224 | +1.1% | −7.8625 to +12.9315 | no |
| response time (ms), 99th percentile | 315.4 | 302.8 | −4.0% | −34.3988 to +9.1740 | no |
| time over the response line (% of samples) | 0.08808 | 0.05089 | −42.2% | −0.0800 to +0.0056 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4.5 | +4.500 (native is 0) | +3.7274 to +5.2726 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.02667 | 0.4067 | +1425.0% | +0.1693 to +0.5907 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.04009 | 0.04004 | −0.1% | −0.0007 to +0.0006 | no |
| CPU used (cores), mean | 0.9621 | 0.9609 | −0.1% | −0.0175 to +0.0153 | no |
| Omni's own CPU (cores), mean | 0 | 0.04122 | +0.041 (native is 0) | +0.0362 to +0.0462 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9621 | 1.002 | +4.2% | +0.0212 to +0.0590 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 658.1 | 658.5 | +0.1% | −10.1959 to +11.1831 | no |
| HPA replicas, mean | 8.776 | 9.166 | +4.4% | −0.1746 to +0.9550 | no |
| pods started | 5.1 | 5.6 | +9.8% | −0.7274 to +1.7274 | no |
| pod start wait, total (s) | 6.7 | 7.8 | +16.4% | −2.7217 to +4.9217 | no |
| pod start wait, mean (s) | 1.33 | 1.342 | +0.9% | −0.3901 to +0.4134 | no |
| host CPU busy, the real machine under kind (%) | 29.68 | 31.16 | +5.0% | +1.0642 to +1.8934 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.513 | 1.511 | −0.1% | −0.0113 to +0.0087 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.3 | 159.1 | +0.5% | −0.3547 to +1.8733 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.3 | 159.1 | +0.5% | −0.3547 to +1.8733 | no |
| response time (ms), mean | 106.1 | 110 | +3.6% | +1.2366 to +6.5093 | yes: LOSS |
| response time (ms), 95th percentile | 219.3 | 221.5 | +1.0% | −10.4681 to +14.7851 | no |
| response time (ms), 99th percentile | 310.3 | 315.4 | +1.7% | −17.5382 to +27.8446 | no |
| time over the response line (% of samples) | 0.05161 | 0.08808 | +70.6% | −0.0595 to +0.1325 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1833 | 0.02667 | −85.5% | −0.2886 to −0.0247 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03604 | 0.04009 | +11.2% | +0.0034 to +0.0047 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8649 | 0.9621 | +11.2% | +0.0817 to +0.1127 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.8649 | 0.9621 | +11.2% | +0.0817 to +0.1127 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.5 | 658.1 | −9.5% | −79.3247 to −59.6125 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.859 | 8.776 | −0.9% | −0.2162 to +0.0498 | no |
| pods started | 5 | 5.1 | +2.0% | −0.4278 to +0.6278 | no |
| pod start wait, total (s) | 6.4 | 6.7 | +4.7% | −1.3877 to +1.9877 | no |
| pod start wait, mean (s) | 1.28 | 1.33 | +3.9% | −0.2658 to +0.3658 | no |
| host CPU busy, the real machine under kind (%) | 26.51 | 29.68 | +12.0% | +2.7478 to +3.6082 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.513 | 1.514 | +0.1% | −0.0000 to +0.0034 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.3 | 158.5 | +0.1% | −0.1873 to +0.3958 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.3 | 158.5 | +0.1% | −0.1873 to +0.3958 | no |
| response time (ms), mean | 106.1 | 107 | +0.8% | −2.2269 to +3.9124 | no |
| response time (ms), 95th percentile | 219.3 | 225.1 | +2.6% | −7.1529 to +18.7139 | no |
| response time (ms), 99th percentile | 310.3 | 314.1 | +1.2% | −21.6852 to +29.3736 | no |
| time over the response line (% of samples) | 0.05161 | 0.05026 | −2.6% | −0.0759 to +0.0732 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4.5 | +4.500 (native is 0) | +3.7274 to +5.2726 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1833 | 0.24 | +30.9% | −0.2771 to +0.3904 | no |
| utilisation (used / allocatable) | 0.03604 | 0.03577 | −0.7% | −0.0007 to +0.0002 | no |
| CPU used (cores), mean | 0.8649 | 0.8584 | −0.7% | −0.0178 to +0.0048 | no |
| Omni's own CPU (cores), mean | 0 | 0.02645 | +0.026 (native is 0) | +0.0233 to +0.0296 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8649 | 0.8849 | +2.3% | +0.0064 to +0.0336 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.5 | 733.2 | +0.8% | −2.6721 to +13.9963 | no |
| HPA replicas, mean | 8.859 | 9.098 | +2.7% | −0.1976 to +0.6747 | no |
| pods started | 5 | 5.6 | +12.0% | −0.5285 to +1.7285 | no |
| pod start wait, total (s) | 6.4 | 7.8 | +21.9% | −1.3642 to +4.1642 | no |
| pod start wait, mean (s) | 1.28 | 1.366 | +6.7% | −0.2318 to +0.4041 | no |
| host CPU busy, the real machine under kind (%) | 26.51 | 27.15 | +2.4% | +0.3382 to +0.9566 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.511 | 1.514 | +0.2% | −0.0070 to +0.0130 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.1 | 158.5 | −0.4% | −1.7763 to +0.4662 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.1 | 158.5 | −0.4% | −1.7763 to +0.4662 | no |
| response time (ms), mean | 110 | 107 | −2.8% | −6.0656 to +0.0052 | no |
| response time (ms), 95th percentile | 221.5 | 225.1 | +1.6% | −8.2000 to +15.4440 | no |
| response time (ms), 99th percentile | 315.4 | 314.1 | −0.4% | −22.4920 to +19.8740 | no |
| time over the response line (% of samples) | 0.08808 | 0.05026 | −42.9% | −0.1221 to +0.0464 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4.5 | +4.500 (native is 0) | +3.7274 to +5.2726 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.02667 | 0.24 | +800.0% | −0.0534 to +0.4801 | no |
| utilisation (used / allocatable) | 0.04009 | 0.03577 | −10.8% | −0.0050 to −0.0036 | yes, down (shown, not judged) |
| CPU used (cores), mean | 0.9621 | 0.8584 | −10.8% | −0.1204 to −0.0869 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02645 | +0.026 (native is 0) | +0.0233 to +0.0296 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9621 | 0.8849 | −8.0% | −0.0952 to −0.0592 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 658.1 | 733.2 | +11.4% | +62.0791 to +88.1822 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.776 | 9.098 | +3.7% | −0.1366 to +0.7799 | no |
| pods started | 5.1 | 5.6 | +9.8% | −0.6310 to +1.6310 | no |
| pod start wait, total (s) | 6.7 | 7.8 | +16.4% | −1.9987 to +4.1987 | no |
| pod start wait, mean (s) | 1.33 | 1.366 | +2.7% | −0.3615 to +0.4337 | no |
| host CPU busy, the real machine under kind (%) | 29.68 | 27.15 | −8.5% | −2.9435 to −2.1177 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.513 | 1.512 | −0.1% | −0.0082 to +0.0059 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.3 | 159.1 | +0.5% | −0.0127 to +1.4876 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.3 | 159.1 | +0.5% | −0.0127 to +1.4876 | no |
| response time (ms), mean | 106.1 | 109 | +2.7% | −0.4092 to +6.2139 | no |
| response time (ms), 95th percentile | 219.3 | 224 | +2.1% | −2.5706 to +11.9566 | no |
| response time (ms), 99th percentile | 310.3 | 302.8 | −2.4% | −33.4932 to +18.5748 | no |
| time over the response line (% of samples) | 0.05161 | 0.05089 | −1.4% | −0.0754 to +0.0739 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 4.5 | +4.500 (native is 0) | +3.7274 to +5.2726 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1833 | 0.4067 | +121.8% | +0.0488 to +0.3978 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03604 | 0.04004 | +11.1% | +0.0032 to +0.0048 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8649 | 0.9609 | +11.1% | +0.0779 to +0.1142 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04122 | +0.041 (native is 0) | +0.0362 to +0.0462 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8649 | 1.002 | +15.9% | +0.1160 to +0.1586 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.5 | 658.5 | −9.5% | −80.6746 to −57.2753 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.859 | 9.166 | +3.5% | −0.2297 to +0.8437 | no |
| pods started | 5 | 5.6 | +12.0% | −0.6707 to +1.8707 | no |
| pod start wait, total (s) | 6.4 | 7.8 | +21.9% | −2.3881 to +5.1881 | no |
| pod start wait, mean (s) | 1.28 | 1.342 | +4.8% | −0.3654 to +0.4887 | no |
| host CPU busy, the real machine under kind (%) | 26.51 | 31.16 | +17.6% | +4.0118 to +5.3018 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*