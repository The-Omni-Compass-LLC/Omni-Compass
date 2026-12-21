# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.046 | 4.166 |
| node-hours | 2.514 | 2.518 | 1.697 | 1.746 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.8 | 271.1 | 270.7 | 269 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.8 | 271.1 | 209.3 | 211.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 248.2 | 248 | 259.7 | 256.2 |
| response time (ms), 95th percentile | 840.8 | 919 | 864.8 | 883.4 |
| response time (ms), 99th percentile | 1068 | 1240 | 1125 | 1129 |
| time over the response line (% of samples) | 9.076 | 7.782 | 9.876 | 8.524 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.5 | 4.8 | 5 | 4.7 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 13.5 | 15 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 77.5 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.49 | 11.98 | 9.907 | 13.48 |
| utilisation (used / allocatable) | 0.05621 | 0.0564 | 0.08219 | 0.07309 |
| CPU used (cores), mean | 1.349 | 1.354 | 1.297 | 1.235 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05357 | 0.06037 |
| CPU used with Omni's own (cores), mean | 1.349 | 1.354 | 1.35 | 1.295 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.9 | 492.7 | 387 | 424.7 |
| HPA replicas, mean | 1.954 | 2.021 | 2.073 | 2.066 |
| pods started | 0.1 | 0.2 | 0.4 | 0.6 |
| pod start wait, total (s) | 0.3 | 0.5 | 0.9 | 1.7 |
| pod start wait, mean (s) | 0.3 | 0.5 | 0.225 | 1.4 |
| host CPU busy, the real machine under kind (%) | 39.15 | 39.47 | 40.93 | 41.88 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 770 | 769.9 | 772.5 | 776 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.206 | 2.868 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1875 | 0.175 | 0.1375 | 0.1792 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.5 | 0.7 | 0.6 |
| queue: job turnaround, submitted to done, mean (s) | 74.89 | 78.78 | 75.3 | 83.66 |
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
| worker nodes in service, mean | 6 | 4.166 | −30.6% | −2.4923 to −1.1764 | yes: GAIN |
| node-hours | 2.518 | 1.746 | −30.6% | −1.0480 to −0.4951 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 269 | −0.8% | −3.4275 to −0.7074 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 211.3 | −22.0% | −81.6750 to −37.8683 | yes: GAIN |
| response time (ms), mean | 248 | 256.2 | +3.3% | −4.7940 to +21.1088 | no |
| response time (ms), 95th percentile | 919 | 883.4 | −3.9% | −92.4864 to +21.2934 | no |
| response time (ms), 99th percentile | 1240 | 1129 | −9.0% | −280.7575 to +58.0711 | no |
| time over the response line (% of samples) | 7.782 | 8.524 | +9.5% | −0.5749 to +2.0596 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.8 | 4.7 | −2.1% | −0.6278 to +0.4278 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15 | +15.000 (native is 0) | +11.0966 to +18.9034 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.98 | 13.48 | +12.6% | −0.5403 to +3.5570 | no |
| utilisation (used / allocatable) | 0.0564 | 0.07309 | +29.6% | +0.0114 to +0.0220 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.354 | 1.235 | −8.8% | −0.1999 to −0.0378 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06037 | +0.060 (native is 0) | +0.0509 to +0.0698 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.354 | 1.295 | −4.3% | −0.1485 to +0.0316 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 492.7 | 424.7 | −13.8% | −92.4818 to −43.4841 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.021 | 2.066 | +2.2% | −0.1530 to +0.2428 | no |
| pods started | 0.2 | 0.6 | +200.0% | −0.1001 to +0.9001 | no |
| pod start wait, total (s) | 0.5 | 1.7 | +240.0% | −0.3744 to +2.7744 | no |
| pod start wait, mean (s) | 0.5 | 1.4 | +180.0% | −0.5086 to +2.3086 | no |
| host CPU busy, the real machine under kind (%) | 39.47 | 41.88 | +6.1% | +1.5698 to +3.2562 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 769.9 | 776 | +0.8% | +0.4329 to +11.7671 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 2.868 | −52.2% | −4.0872 to −2.1762 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.175 | 0.1792 | +2.4% | −0.0315 to +0.0398 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.6 | +20.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 78.78 | 83.66 | +6.2% | +0.1788 to +9.5878 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 2.514 | 2.518 | +0.1% | −0.0065 to +0.0135 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.8 | 271.1 | +0.1% | −0.5891 to +1.2008 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.8 | 271.1 | +0.1% | −0.5891 to +1.2008 | no |
| response time (ms), mean | 248.2 | 248 | −0.1% | −9.0479 to +8.6089 | no |
| response time (ms), 95th percentile | 840.8 | 919 | +9.3% | −40.8266 to +197.1826 | no |
| response time (ms), 99th percentile | 1068 | 1240 | +16.2% | −59.2630 to +404.4582 | no |
| time over the response line (% of samples) | 9.076 | 7.782 | −14.3% | −2.9663 to +0.3775 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.5 | 4.8 | +6.7% | −0.4578 to +1.0578 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.49 | 11.98 | +14.2% | +0.1606 to +2.8161 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05621 | 0.0564 | +0.3% | −0.0011 to +0.0014 | no |
| CPU used (cores), mean | 1.349 | 1.354 | +0.3% | −0.0257 to +0.0345 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.349 | 1.354 | +0.3% | −0.0257 to +0.0345 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.9 | 492.7 | −0.8% | −20.3811 to +12.0174 | no |
| HPA replicas, mean | 1.954 | 2.021 | +3.4% | −0.0758 to +0.2091 | no |
| pods started | 0.1 | 0.2 | +100.0% | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0.3 | 0.5 | +66.7% | −0.2524 to +0.6524 | no |
| pod start wait, mean (s) | 0.3 | 0.5 | +66.7% | −0.2524 to +0.6524 | no |
| host CPU busy, the real machine under kind (%) | 39.15 | 39.47 | +0.8% | −0.0070 to +0.6384 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770 | 769.9 | −0.0% | −4.5281 to +4.3281 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1875 | 0.175 | −6.7% | −0.1957 to +0.1707 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.5 | ±0.0% | −0.8260 to +0.8260 | no |
| queue: job turnaround, submitted to done, mean (s) | 74.89 | 78.78 | +5.2% | −1.3763 to +9.1513 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.046 | −32.6% | −2.8768 to −1.0315 | yes: GAIN |
| node-hours | 2.514 | 1.697 | −32.5% | −1.2075 to −0.4267 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.8 | 270.7 | −0.0% | −1.0840 to +0.9120 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.8 | 209.3 | −22.7% | −90.9928 to −32.0126 | yes: GAIN |
| response time (ms), mean | 248.2 | 259.7 | +4.6% | +4.0963 to +18.8717 | yes: LOSS |
| response time (ms), 95th percentile | 840.8 | 864.8 | +2.9% | −11.9145 to +59.8575 | no |
| response time (ms), 99th percentile | 1068 | 1125 | +5.4% | +5.0913 to +109.6867 | yes: LOSS |
| time over the response line (% of samples) | 9.076 | 9.876 | +8.8% | −0.2019 to +1.8019 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.5 | 5 | +11.1% | −0.4079 to +1.4079 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 13.5 | +13.500 (native is 0) | +9.6813 to +17.3187 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.49 | 9.907 | −5.5% | −2.4660 to +1.3027 | no |
| utilisation (used / allocatable) | 0.05621 | 0.08219 | +46.2% | +0.0128 to +0.0391 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.349 | 1.297 | −3.9% | −0.0886 to −0.0161 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05357 | +0.054 (native is 0) | +0.0451 to +0.0621 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.349 | 1.35 | +0.1% | −0.0393 to +0.0418 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.9 | 387 | −22.1% | −169.4292 to −50.3410 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.954 | 2.073 | +6.1% | −0.1044 to +0.3410 | no |
| pods started | 0.1 | 0.4 | +300.0% | −0.6567 to +1.2567 | no |
| pod start wait, total (s) | 0.3 | 0.9 | +200.0% | −1.6163 to +2.8163 | no |
| pod start wait, mean (s) | 0.3 | 0.225 | −25.0% | −0.9673 to +0.8173 | no |
| host CPU busy, the real machine under kind (%) | 39.15 | 40.93 | +4.5% | +1.1487 to +2.4039 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770 | 772.5 | +0.3% | −1.1823 to +6.1823 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.206 | −46.6% | −4.0006 to −1.5869 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1875 | 0.1375 | −26.7% | −0.3281 to +0.2281 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.7 | +40.0% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 74.89 | 75.3 | +0.5% | −2.6148 to +3.4315 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.046 | −32.6% | −2.8768 to −1.0315 | yes: GAIN |
| node-hours | 2.518 | 1.697 | −32.6% | −1.2106 to −0.4305 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 270.7 | −0.1% | −1.3121 to +0.5284 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 209.3 | −22.8% | −91.2806 to −32.3364 | yes: GAIN |
| response time (ms), mean | 248 | 259.7 | +4.7% | −0.3801 to +23.7871 | no |
| response time (ms), 95th percentile | 919 | 864.8 | −5.9% | −192.4793 to +84.0663 | no |
| response time (ms), 99th percentile | 1240 | 1125 | −9.3% | −313.6360 to +83.2188 | no |
| time over the response line (% of samples) | 7.782 | 9.876 | +26.9% | −0.2883 to +4.4771 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.8 | 5 | +4.2% | −0.1016 to +0.5016 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 13.5 | +13.500 (native is 0) | +9.6813 to +17.3187 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.98 | 9.907 | −17.3% | −4.5811 to +0.4411 | no |
| utilisation (used / allocatable) | 0.0564 | 0.08219 | +45.7% | +0.0128 to +0.0388 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.354 | 1.297 | −4.2% | −0.0906 to −0.0229 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05357 | +0.054 (native is 0) | +0.0451 to +0.0621 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.354 | 1.35 | −0.2% | −0.0431 to +0.0367 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 492.7 | 387 | −21.5% | −159.4113 to −51.9952 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.021 | 2.073 | +2.6% | −0.1659 to +0.2692 | no |
| pods started | 0.2 | 0.4 | +100.0% | −0.5388 to +0.9388 | no |
| pod start wait, total (s) | 0.5 | 0.9 | +80.0% | −1.3907 to +2.1907 | no |
| pod start wait, mean (s) | 0.5 | 0.225 | −55.0% | −0.9622 to +0.4122 | no |
| host CPU busy, the real machine under kind (%) | 39.47 | 40.93 | +3.7% | +0.9557 to +1.9655 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 769.9 | 772.5 | +0.3% | −0.1847 to +5.3847 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.206 | −46.6% | −4.0006 to −1.5869 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.175 | 0.1375 | −21.4% | −0.2344 to +0.1594 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.7 | +40.0% | −0.8003 to +1.2003 | no |
| queue: job turnaround, submitted to done, mean (s) | 78.78 | 75.3 | −4.4% | −7.9563 to +0.9979 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.166 | −30.6% | −2.4923 to −1.1764 | yes: GAIN |
| node-hours | 2.514 | 1.746 | −30.5% | −1.0431 to −0.4930 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.8 | 269 | −0.7% | −3.1139 to −0.4094 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.8 | 211.3 | −22.0% | −81.2543 to −37.6773 | yes: GAIN |
| response time (ms), mean | 248.2 | 256.2 | +3.2% | −4.6348 to +20.5106 | no |
| response time (ms), 95th percentile | 840.8 | 883.4 | +5.1% | −23.1080 to +108.2710 | no |
| response time (ms), 99th percentile | 1068 | 1129 | +5.7% | −9.3224 to +131.8312 | no |
| time over the response line (% of samples) | 9.076 | 8.524 | −6.1% | −1.5065 to +0.4023 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.5 | 4.7 | +4.4% | −0.1016 to +0.5016 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 15 | +15.000 (native is 0) | +11.0966 to +18.9034 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.49 | 13.48 | +28.6% | −0.0598 to +6.0531 | no |
| utilisation (used / allocatable) | 0.05621 | 0.07309 | +30.0% | +0.0117 to +0.0220 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.349 | 1.235 | −8.5% | −0.1953 to −0.0336 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06037 | +0.060 (native is 0) | +0.0509 to +0.0698 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.349 | 1.295 | −4.0% | −0.1433 to +0.0351 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 496.9 | 424.7 | −14.5% | −99.9170 to −44.4125 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.954 | 2.066 | +5.7% | −0.0347 to +0.2579 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.1079 to +1.1079 | no |
| pod start wait, total (s) | 0.3 | 1.7 | +466.7% | −0.4221 to +3.2221 | no |
| pod start wait, mean (s) | 0.3 | 1.4 | +366.7% | −0.3871 to +2.5871 | no |
| host CPU busy, the real machine under kind (%) | 39.15 | 41.88 | +7.0% | +1.7231 to +3.7343 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770 | 776 | +0.8% | −1.6225 to +13.6225 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.868 | −52.2% | −4.0872 to −2.1762 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1875 | 0.1792 | −4.4% | −0.1859 to +0.1693 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.6 | +20.0% | −0.7564 to +0.9564 | no |
| queue: job turnaround, submitted to done, mean (s) | 74.89 | 83.66 | +11.7% | −0.8333 to +18.3749 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*