# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.562 | 4.463 |
| node-hours | 2.517 | 2.515 | 1.91 | 1.873 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.7 | 271.3 | 271.4 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 271.7 | 226.1 | 223 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 261.9 | 250.5 | 270.6 | 272 |
| response time (ms), 95th percentile | 829.1 | 843.1 | 870.7 | 913.9 |
| response time (ms), 99th percentile | 1095 | 1118 | 1113 | 1139 |
| time over the response line (% of samples) | 8.263 | 6.362 | 8.266 | 6.782 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 3.5 | 5.7 | 4.1 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 15.5 | 13.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 72.92 | 80.56 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 12 | 11.08 | 12.98 |
| utilisation (used / allocatable) | 0.05941 | 0.05871 | 0.07676 | 0.07508 |
| CPU used (cores), mean | 1.426 | 1.409 | 1.373 | 1.34 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05932 | 0.06542 |
| CPU used with Omni's own (cores), mean | 1.426 | 1.409 | 1.433 | 1.405 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.3 | 467.6 | 395.9 | 402.8 |
| HPA replicas, mean | 1.964 | 2.01 | 2.185 | 2.129 |
| pods started | 0.1 | 0.1 | 0.7 | 0.4 |
| pod start wait, total (s) | 0.2 | 0.2 | 1.1 | 0.8 |
| pod start wait, mean (s) | 0.2 | 0.2 | 0.6 | 0.4 |
| host CPU busy, the real machine under kind (%) | 41 | 41.51 | 43.33 | 43.84 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 768.7 | 770.9 | 772.4 | 774.5 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.532 | 3.241 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1 | 0.475 | 0.1375 | 0.1583 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.8 | 1.1 | 0.6 |
| queue: job turnaround, submitted to done, mean (s) | 71.62 | 76.33 | 74.79 | 80.66 |
| queue: jobs unfinished at the window's end | 0 | 0 | 0 | 0 |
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
| worker nodes in service, mean | 6 | 4.463 | −25.6% | −2.1995 to −0.8748 | yes: GAIN |
| node-hours | 2.515 | 1.873 | −25.5% | −0.9212 to −0.3639 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.4 | −0.1% | −1.2981 to +0.6198 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 223 | −17.9% | −70.1823 to −27.2251 | yes: GAIN |
| response time (ms), mean | 250.5 | 272 | +8.6% | −4.1913 to +47.3115 | no |
| response time (ms), 95th percentile | 843.1 | 913.9 | +8.4% | −21.0058 to +162.4658 | no |
| response time (ms), 99th percentile | 1118 | 1139 | +1.8% | −40.7372 to +81.7912 | no |
| time over the response line (% of samples) | 6.362 | 6.782 | +6.6% | −0.4068 to +1.2473 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.5 | 4.1 | +17.1% | −0.1689 to +1.3689 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 13.9 | +13.900 (native is 0) | +11.1929 to +16.6071 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12 | 12.98 | +8.2% | −1.5045 to +3.4612 | no |
| utilisation (used / allocatable) | 0.05871 | 0.07508 | +27.9% | +0.0096 to +0.0232 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.409 | 1.34 | −4.9% | −0.1459 to +0.0075 | no |
| Omni's own CPU (cores), mean | 0 | 0.06542 | +0.065 (native is 0) | +0.0572 to +0.0736 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.409 | 1.405 | −0.3% | −0.0856 to +0.0780 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 467.6 | 402.8 | −13.8% | −92.1136 to −37.3998 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.129 | +5.9% | −0.0254 to +0.2637 | no |
| pods started | 0.1 | 0.4 | +300.0% | −0.3786 to +0.9786 | no |
| pod start wait, total (s) | 0.2 | 0.8 | +300.0% | −0.7572 to +1.9572 | no |
| pod start wait, mean (s) | 0.2 | 0.4 | +100.0% | −0.6121 to +1.0121 | no |
| host CPU busy, the real machine under kind (%) | 41.51 | 43.84 | +5.6% | +1.7879 to +2.8772 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.9 | 774.5 | +0.5% | −2.9054 to +10.1054 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.241 | −46.0% | −3.8981 to −1.6196 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.475 | 0.1583 | −66.7% | −1.0252 to +0.3919 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.6 | −25.0% | −0.6524 to +0.2524 | no |
| queue: job turnaround, submitted to done, mean (s) | 76.33 | 80.66 | +5.7% | −1.3547 to +10.0213 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.515 | −0.1% | −0.0092 to +0.0066 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.7 | −0.2% | −1.1296 to +0.2479 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 271.7 | −0.2% | −1.1296 to +0.2479 | no |
| response time (ms), mean | 261.9 | 250.5 | −4.4% | −21.1028 to −1.7837 | yes: GAIN |
| response time (ms), 95th percentile | 829.1 | 843.1 | +1.7% | −124.6717 to +152.7777 | no |
| response time (ms), 99th percentile | 1095 | 1118 | +2.1% | −110.9162 to +157.2692 | no |
| time over the response line (% of samples) | 8.263 | 6.362 | −23.0% | −3.7256 to −0.0765 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 3.5 | −35.2% | −3.6342 to −0.1658 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 12 | +16.4% | −2.2009 to +5.5776 | no |
| utilisation (used / allocatable) | 0.05941 | 0.05871 | −1.2% | −0.0016 to +0.0002 | no |
| CPU used (cores), mean | 1.426 | 1.409 | −1.2% | −0.0388 to +0.0049 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.426 | 1.409 | −1.2% | −0.0388 to +0.0049 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.3 | 467.6 | +1.1% | −1.5765 to +12.0928 | no |
| HPA replicas, mean | 1.964 | 2.01 | +2.4% | −0.0865 to +0.1796 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.2 | 0.2 | ±0.0% | −0.6744 to +0.6744 | no |
| pod start wait, mean (s) | 0.2 | 0.2 | ±0.0% | −0.6744 to +0.6744 | no |
| host CPU busy, the real machine under kind (%) | 41 | 41.51 | +1.2% | +0.1287 to +0.8822 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 768.7 | 770.9 | +0.3% | −1.1686 to +5.5686 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1 | 0.475 | +375.0% | −0.2475 to +0.9975 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.8 | +33.3% | −0.9081 to +1.3081 | no |
| queue: job turnaround, submitted to done, mean (s) | 71.62 | 76.33 | +6.6% | −3.5621 to +12.9787 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.562 | −24.0% | −2.1826 to −0.6943 | yes: GAIN |
| node-hours | 2.517 | 1.91 | −24.1% | −0.9195 to −0.2943 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.3 | −0.3% | −1.6923 to −0.0564 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 226.1 | −16.9% | −69.8271 to −22.1549 | yes: GAIN |
| response time (ms), mean | 261.9 | 270.6 | +3.3% | −2.1026 to +19.4596 | no |
| response time (ms), 95th percentile | 829.1 | 870.7 | +5.0% | −30.6128 to +113.8508 | no |
| response time (ms), 99th percentile | 1095 | 1113 | +1.7% | −44.1245 to +81.0691 | no |
| time over the response line (% of samples) | 8.263 | 8.266 | +0.0% | −0.3404 to +0.3465 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 5.7 | +5.6% | −0.6567 to +1.2567 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15.5 | +15.500 (native is 0) | +13.4698 to +17.5302 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 11.08 | +7.5% | −1.7583 to +3.2983 | no |
| utilisation (used / allocatable) | 0.05941 | 0.07676 | +29.2% | +0.0078 to +0.0269 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.426 | 1.373 | −3.7% | −0.0962 to −0.0090 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05932 | +0.059 (native is 0) | +0.0527 to +0.0660 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.426 | 1.433 | +0.5% | −0.0419 to +0.0553 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.3 | 395.9 | −14.4% | −101.5966 to −31.2659 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.964 | 2.185 | +11.3% | +0.0281 to +0.4144 | yes: power given |
| pods started | 0.1 | 0.7 | +600.0% | −0.1689 to +1.3689 | no |
| pod start wait, total (s) | 0.2 | 1.1 | +450.0% | −0.4254 to +2.2254 | no |
| pod start wait, mean (s) | 0.2 | 0.6 | +200.0% | −0.4225 to +1.2225 | no |
| host CPU busy, the real machine under kind (%) | 41 | 43.33 | +5.7% | +1.7322 to +2.9125 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 768.7 | 772.4 | +0.5% | −0.8246 to +8.2246 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.532 | −41.1% | −3.5555 to −1.3811 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1 | 0.1375 | +37.5% | −0.0057 to +0.0807 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1.1 | +83.3% | −0.0058 to +1.0058 | no |
| queue: job turnaround, submitted to done, mean (s) | 71.62 | 74.79 | +4.4% | −0.6619 to +6.9952 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.562 | −24.0% | −2.1826 to −0.6943 | yes: GAIN |
| node-hours | 2.515 | 1.91 | −24.1% | −0.9183 to −0.2928 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.3 | −0.2% | −1.1588 to +0.2918 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 226.1 | −16.8% | −69.3638 to −21.7366 | yes: GAIN |
| response time (ms), mean | 250.5 | 270.6 | +8.0% | +9.5774 to +30.6659 | yes: LOSS |
| response time (ms), 95th percentile | 843.1 | 870.7 | +3.3% | −42.3703 to +97.5023 | no |
| response time (ms), 99th percentile | 1118 | 1113 | −0.4% | −85.0287 to +75.6203 | no |
| time over the response line (% of samples) | 6.362 | 8.266 | +29.9% | +0.0717 to +3.7365 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.5 | 5.7 | +62.9% | +0.7379 to +3.6621 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15.5 | +15.500 (native is 0) | +13.4698 to +17.5302 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12 | 11.08 | −7.7% | −3.8673 to +2.0307 | no |
| utilisation (used / allocatable) | 0.05871 | 0.07676 | +30.8% | +0.0085 to +0.0276 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.409 | 1.373 | −2.5% | −0.0749 to +0.0036 | no |
| Omni's own CPU (cores), mean | 0 | 0.05932 | +0.059 (native is 0) | +0.0527 to +0.0660 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.409 | 1.433 | +1.7% | −0.0198 to +0.0671 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 467.6 | 395.9 | −15.3% | −106.8689 to −36.5099 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.01 | 2.185 | +8.7% | −0.1065 to +0.4559 | no |
| pods started | 0.1 | 0.7 | +600.0% | −0.0032 to +1.2032 | no |
| pod start wait, total (s) | 0.2 | 1.1 | +450.0% | −0.1366 to +1.9366 | no |
| pod start wait, mean (s) | 0.2 | 0.6 | +200.0% | −0.1792 to +0.9792 | no |
| host CPU busy, the real machine under kind (%) | 41.51 | 43.33 | +4.4% | +1.3405 to +2.2933 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.9 | 772.4 | +0.2% | −1.2238 to +4.2238 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.532 | −41.1% | −3.5555 to −1.3811 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.475 | 0.1375 | −71.1% | −0.9290 to +0.2540 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 1.1 | +37.5% | −1.1717 to +1.7717 | no |
| queue: job turnaround, submitted to done, mean (s) | 76.33 | 74.79 | −2.0% | −6.2439 to +3.1605 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.463 | −25.6% | −2.1995 to −0.8748 | yes: GAIN |
| node-hours | 2.517 | 1.873 | −25.6% | −0.9236 to −0.3641 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.4 | −0.3% | −1.9209 to +0.3610 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 223 | −18.1% | −70.6991 to −27.5900 | yes: GAIN |
| response time (ms), mean | 261.9 | 272 | +3.9% | −18.8532 to +39.0869 | no |
| response time (ms), 95th percentile | 829.1 | 913.9 | +10.2% | −121.0096 to +290.5756 | no |
| response time (ms), 99th percentile | 1095 | 1139 | +4.0% | −99.8512 to +187.2582 | no |
| time over the response line (% of samples) | 8.263 | 6.782 | −17.9% | −3.0422 to +0.0806 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 4.1 | −24.1% | −3.2676 to +0.6676 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 13.9 | +13.900 (native is 0) | +11.1929 to +16.6071 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.31 | 12.98 | +25.9% | −2.7721 to +8.1055 | no |
| utilisation (used / allocatable) | 0.05941 | 0.07508 | +26.4% | +0.0085 to +0.0229 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.426 | 1.34 | −6.0% | −0.1661 to −0.0062 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06542 | +0.065 (native is 0) | +0.0572 to +0.0736 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.426 | 1.405 | −1.5% | −0.1061 to +0.0646 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.3 | 402.8 | −12.9% | −89.5771 to −29.4199 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.964 | 2.129 | +8.4% | −0.0163 to +0.3477 | no |
| pods started | 0.1 | 0.4 | +300.0% | −0.3786 to +0.9786 | no |
| pod start wait, total (s) | 0.2 | 0.8 | +300.0% | −0.7572 to +1.9572 | no |
| pod start wait, mean (s) | 0.2 | 0.4 | +100.0% | −0.6121 to +1.0121 | no |
| host CPU busy, the real machine under kind (%) | 41 | 43.84 | +6.9% | +2.0387 to +3.6372 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 768.7 | 774.5 | +0.8% | −3.5435 to +15.1435 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.241 | −46.0% | −3.8981 to −1.6196 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1 | 0.1583 | +58.3% | −0.0635 to +0.1802 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.6 | ±0.0% | −1.0663 to +1.0663 | no |
| queue: job turnaround, submitted to done, mean (s) | 71.62 | 80.66 | +12.6% | −4.8927 to +22.9760 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*