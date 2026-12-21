# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 3.931 | 4.091 |
| node-hours | 2.513 | 2.513 | 1.648 | 1.715 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.4 | 270.7 | 270.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 270.4 | 205.6 | 210.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 194.9 | 171.5 | 183.7 | 152.2 |
| response time (ms), 95th percentile | 548.5 | 535.3 | 640.5 | 588.3 |
| response time (ms), 99th percentile | 732.6 | 737.3 | 832.9 | 831.7 |
| time over the response line (% of samples) | 5.658 | 3.966 | 6.84 | 4.107 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.2 | 3.5 | 5.3 | 3.9 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 172.5 | 146.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 16.67 | 79.17 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.002 | 6.945 | 7.27 | 7.25 |
| utilisation (used / allocatable) | 0.05541 | 0.05452 | 0.08413 | 0.08173 |
| CPU used (cores), mean | 1.33 | 1.308 | 1.291 | 1.291 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07115 | 0.0705 |
| CPU used with Omni's own (cores), mean | 1.33 | 1.308 | 1.362 | 1.362 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 490.9 | 499.7 | 379.7 | 387.5 |
| HPA replicas, mean | 1.937 | 2.036 | 2.044 | 2.21 |
| pods started | 0 | 0.2 | 0.9 | 0.9 |
| pod start wait, total (s) | 0 | 0.6 | 2.1 | 1.8 |
| pod start wait, mean (s) | 0 | 0.6 | 0.95 | 0.65 |
| host CPU busy, the real machine under kind (%) | 38.46 | 38.25 | 41.46 | 41.29 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 741.7 | 743.8 | 745.5 | 747.5 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 2.848 | 3.119 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.03333 | 0.05 | 0.04167 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.1 | 0.4 | 0.2 |
| queue: job turnaround, submitted to done, mean (s) | 47.98 | 50.83 | 52.8 | 53.16 |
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
| worker nodes in service, mean | 6 | 4.091 | −31.8% | −2.7350 to −1.0827 | yes: GAIN |
| node-hours | 2.513 | 1.715 | −31.8% | −1.1461 to −0.4499 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.7 | +0.1% | −0.7586 to +1.3966 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 210.6 | −22.1% | −85.9273 to −33.5346 | yes: GAIN |
| response time (ms), mean | 171.5 | 152.2 | −11.2% | −30.9306 to −7.6136 | yes: GAIN |
| response time (ms), 95th percentile | 535.3 | 588.3 | +9.9% | −43.1337 to +149.1327 | no |
| response time (ms), 99th percentile | 737.3 | 831.7 | +12.8% | −9.3222 to +198.1562 | no |
| time over the response line (% of samples) | 3.966 | 4.107 | +3.6% | −1.1304 to +1.4124 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.5 | 3.9 | +11.4% | −0.3689 to +1.1689 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 146.6 | +146.600 (native is 0) | +84.2572 to +208.9428 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.945 | 7.25 | +4.4% | −1.8391 to +2.4491 | no |
| utilisation (used / allocatable) | 0.05452 | 0.08173 | +49.9% | +0.0145 to +0.0399 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.308 | 1.291 | −1.3% | −0.0445 to +0.0103 | no |
| Omni's own CPU (cores), mean | 0 | 0.0705 | +0.071 (native is 0) | +0.0653 to +0.0757 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.308 | 1.362 | +4.1% | +0.0246 to +0.0822 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 499.7 | 387.5 | −22.5% | −163.2985 to −61.1283 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.036 | 2.21 | +8.6% | −0.1300 to +0.4785 | no |
| pods started | 0.2 | 0.9 | +350.0% | −0.4209 to +1.8209 | no |
| pod start wait, total (s) | 0.6 | 1.8 | +200.0% | −1.8497 to +4.2497 | no |
| pod start wait, mean (s) | 0.6 | 0.65 | +8.3% | −1.3244 to +1.4244 | no |
| host CPU busy, the real machine under kind (%) | 38.25 | 41.29 | +7.9% | +2.6901 to +3.3813 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 743.8 | 747.5 | +0.5% | −0.7230 to +8.1230 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.119 | −48.0% | −4.0224 to −1.7392 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.04167 | +25.0% | −0.0224 to +0.0391 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.2 | +100.0% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 50.83 | 53.16 | +4.6% | −1.1048 to +5.7798 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.513 | 2.513 | +0.0% | −0.0084 to +0.0094 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.4 | −0.0% | −1.2903 to +1.0285 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 270.4 | −0.0% | −1.2903 to +1.0285 | no |
| response time (ms), mean | 194.9 | 171.5 | −12.0% | −66.2197 to +19.4091 | no |
| response time (ms), 95th percentile | 548.5 | 535.3 | −2.4% | −102.6504 to +76.2624 | no |
| response time (ms), 99th percentile | 732.6 | 737.3 | +0.6% | −72.6569 to +82.1747 | no |
| time over the response line (% of samples) | 5.658 | 3.966 | −29.9% | −5.5515 to +2.1674 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.2 | 3.5 | −16.7% | −1.2889 to −0.1111 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.002 | 6.945 | −0.8% | −1.4768 to +1.3635 | no |
| utilisation (used / allocatable) | 0.05541 | 0.05452 | −1.6% | −0.0019 to +0.0001 | no |
| CPU used (cores), mean | 1.33 | 1.308 | −1.6% | −0.0448 to +0.0020 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.33 | 1.308 | −1.6% | −0.0448 to +0.0020 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 490.9 | 499.7 | +1.8% | −0.6861 to +18.3911 | no |
| HPA replicas, mean | 1.937 | 2.036 | +5.1% | −0.0197 to +0.2180 | no |
| pods started | 0 | 0.2 | +0.200 (native is 0) | −0.1016 to +0.5016 | no |
| pod start wait, total (s) | 0 | 0.6 | +0.600 (native is 0) | −0.3656 to +1.5656 | no |
| pod start wait, mean (s) | 0 | 0.6 | +0.600 (native is 0) | −0.3656 to +1.5656 | no |
| host CPU busy, the real machine under kind (%) | 38.46 | 38.25 | −0.5% | −0.5517 to +0.1376 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 741.7 | 743.8 | +0.3% | −0.6898 to +4.8898 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.03333 | −20.0% | −0.0523 to +0.0356 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.1 | −50.0% | −0.3262 to +0.1262 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.98 | 50.83 | +5.9% | −0.6071 to +6.2988 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 3.931 | −34.5% | −2.7998 to −1.3387 | yes: GAIN |
| node-hours | 2.513 | 1.648 | −34.4% | −1.1686 to −0.5612 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.7 | +0.1% | −0.8033 to +1.1956 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 205.6 | −24.0% | −87.9680 to −41.8230 | yes: GAIN |
| response time (ms), mean | 194.9 | 183.7 | −5.7% | −18.0174 to −4.2533 | yes: GAIN |
| response time (ms), 95th percentile | 548.5 | 640.5 | +16.8% | +21.7130 to +162.3030 | yes: LOSS |
| response time (ms), 99th percentile | 732.6 | 832.9 | +13.7% | +7.0567 to +193.6817 | yes: LOSS |
| time over the response line (% of samples) | 5.658 | 6.84 | +20.9% | −0.0772 to +2.4408 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.2 | 5.3 | +26.2% | +0.1198 to +2.0802 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 172.5 | +172.500 (native is 0) | +94.8188 to +250.1812 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.002 | 7.27 | +3.8% | −1.5738 to +2.1105 | no |
| utilisation (used / allocatable) | 0.05541 | 0.08413 | +51.8% | +0.0180 to +0.0394 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.33 | 1.291 | −3.0% | −0.0746 to −0.0040 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07115 | +0.071 (native is 0) | +0.0649 to +0.0774 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.33 | 1.362 | +2.4% | −0.0072 to +0.0709 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 490.9 | 379.7 | −22.6% | −148.6597 to −73.6632 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.937 | 2.044 | +5.6% | −0.0782 to +0.2934 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.0802 to +1.8802 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | −0.3421 to +4.5421 | no |
| pod start wait, mean (s) | 0 | 0.95 | +0.950 (native is 0) | −0.0104 to +1.9104 | no |
| host CPU busy, the real machine under kind (%) | 38.46 | 41.46 | +7.8% | +2.4080 to +3.6017 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 741.7 | 745.5 | +0.5% | −2.9254 to +10.5254 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.848 | −52.5% | −4.0484 to −2.2565 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.05 | +20.0% | −0.0105 to +0.0272 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.4 | +100.0% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.98 | 52.8 | +10.0% | −1.6177 to +11.2510 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 3.931 | −34.5% | −2.7998 to −1.3387 | yes: GAIN |
| node-hours | 2.513 | 1.648 | −34.4% | −1.1730 to −0.5578 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.4 | 270.7 | +0.1% | −0.5810 to +1.2351 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.4 | 205.6 | −24.0% | −88.1140 to −41.4151 | yes: GAIN |
| response time (ms), mean | 171.5 | 183.7 | +7.2% | −34.3045 to +58.8445 | no |
| response time (ms), 95th percentile | 535.3 | 640.5 | +19.7% | −37.4121 to +247.8161 | no |
| response time (ms), 99th percentile | 737.3 | 832.9 | +13.0% | −9.7358 to +200.9564 | no |
| time over the response line (% of samples) | 3.966 | 6.84 | +72.5% | −0.7589 to +6.5067 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.5 | 5.3 | +51.4% | +0.4597 to +3.1403 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 172.5 | +172.500 (native is 0) | +94.8188 to +250.1812 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.945 | 7.27 | +4.7% | −0.9619 to +1.6119 | no |
| utilisation (used / allocatable) | 0.05452 | 0.08413 | +54.3% | +0.0186 to +0.0407 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.308 | 1.291 | −1.4% | −0.0506 to +0.0148 | no |
| Omni's own CPU (cores), mean | 0 | 0.07115 | +0.071 (native is 0) | +0.0649 to +0.0774 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.308 | 1.362 | +4.1% | +0.0166 to +0.0899 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 499.7 | 379.7 | −24.0% | −162.8955 to −77.1324 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.036 | 2.044 | +0.4% | −0.1695 to +0.1866 | no |
| pods started | 0.2 | 0.9 | +350.0% | −0.1953 to +1.5953 | no |
| pod start wait, total (s) | 0.6 | 2.1 | +250.0% | −0.4444 to +3.4444 | no |
| pod start wait, mean (s) | 0.6 | 0.95 | +58.3% | −0.8187 to +1.5187 | no |
| host CPU busy, the real machine under kind (%) | 38.25 | 41.46 | +8.4% | +2.7301 to +3.6937 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 743.8 | 745.5 | +0.2% | −6.0998 to +9.4998 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.848 | −52.5% | −4.0484 to −2.2565 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.03333 | 0.05 | +50.0% | −0.0183 to +0.0517 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.4 | +300.0% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 50.83 | 52.8 | +3.9% | −3.8722 to +7.8139 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.091 | −31.8% | −2.7350 to −1.0827 | yes: GAIN |
| node-hours | 2.513 | 1.715 | −31.7% | −1.1427 to −0.4523 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.7 | +0.1% | −0.4526 to +0.8288 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 210.6 | −22.1% | −85.8595 to −33.8643 | yes: GAIN |
| response time (ms), mean | 194.9 | 152.2 | −21.9% | −79.9687 to −5.3861 | yes: GAIN |
| response time (ms), 95th percentile | 548.5 | 588.3 | +7.3% | −12.7985 to +92.4095 | no |
| response time (ms), 99th percentile | 732.6 | 831.7 | +13.5% | −30.1842 to +228.5360 | no |
| time over the response line (% of samples) | 5.658 | 4.107 | −27.4% | −5.0119 to +1.9098 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 4.2 | 3.9 | −7.1% | −1.0578 to +0.4578 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 146.6 | +146.600 (native is 0) | +84.2572 to +208.9428 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.002 | 7.25 | +3.5% | −0.9653 to +1.4619 | no |
| utilisation (used / allocatable) | 0.05541 | 0.08173 | +47.5% | +0.0139 to +0.0387 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.33 | 1.291 | −2.9% | −0.0656 to −0.0114 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0705 | +0.071 (native is 0) | +0.0653 to +0.0757 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.33 | 1.362 | +2.4% | +0.0019 to +0.0621 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 490.9 | 387.5 | −21.1% | −149.6680 to −57.0537 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.937 | 2.21 | +14.1% | −0.0659 to +0.6127 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.0802 to +1.8802 | no |
| pod start wait, total (s) | 0 | 1.8 | +1.800 (native is 0) | −0.8722 to +4.4722 | no |
| pod start wait, mean (s) | 0 | 0.65 | +0.650 (native is 0) | −0.0663 to +1.3663 | no |
| host CPU busy, the real machine under kind (%) | 38.46 | 41.29 | +7.4% | +2.3442 to +3.3131 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 741.7 | 747.5 | +0.8% | +0.0498 to +11.5502 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.119 | −48.0% | −4.0224 to −1.7392 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.04167 | 0.0% | raw −0.0397 to +0.0397 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.2 | ±0.0% | −0.3372 to +0.3372 | no |
| queue: job turnaround, submitted to done, mean (s) | 47.98 | 53.16 | +10.8% | −0.9521 to +11.3188 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*