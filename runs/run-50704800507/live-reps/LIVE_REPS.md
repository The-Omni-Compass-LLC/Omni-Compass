# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.363 | 4.235 |
| node-hours | 2.514 | 2.512 | 1.83 | 1.774 |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 271.6 | 271.6 | 272 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 271.6 | 220.2 | 216.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 335.8 | 316.4 | 312.9 | 293.9 |
| response time (ms), 95th percentile | 1158 | 1324 | 1247 | 1462 |
| response time (ms), 99th percentile | 1526 | 1725 | 1605 | 1893 |
| time over the response line (% of samples) | 16.51 | 11.83 | 15.88 | 10.78 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.3 | 7.4 | 7.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 130.1 | 108.2 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | nan | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.09 | 9.865 | 9.712 | 10.97 |
| utilisation (used / allocatable) | 0.0591 | 0.05799 | 0.07946 | 0.08258 |
| CPU used (cores), mean | 1.418 | 1.392 | 1.362 | 1.382 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06904 | 0.06973 |
| CPU used with Omni's own (cores), mean | 1.418 | 1.392 | 1.431 | 1.451 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.7 | 491.6 | 393.1 | 380.5 |
| HPA replicas, mean | 2.024 | 2.014 | 2.004 | 2.179 |
| pods started | 0.1 | 0.6 | 0.3 | 0.9 |
| pod start wait, total (s) | 0.2 | 1.1 | 0.6 | 2.3 |
| pod start wait, mean (s) | 0.2 | 0.9 | 0.4 | 1.217 |
| host CPU busy, the real machine under kind (%) | 40.64 | 40.54 | 43.16 | 43.65 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 791.1 | 793.4 | 796.3 | 807.5 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.6 | 3.23 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.08333 | 0.2792 | 0.1458 | 0.3208 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 1.8 | 0.6 | 2.1 |
| queue: job turnaround, submitted to done, mean (s) | 96.04 | 99.78 | 100.2 | 113.6 |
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
| worker nodes in service, mean | 6 | 4.235 | −29.4% | −2.6629 to −0.8681 | yes: GAIN |
| node-hours | 2.512 | 1.774 | −29.4% | −1.1136 to −0.3626 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.6 | 272 | +0.1% | −0.5620 to +1.3205 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.6 | 216.4 | −20.3% | −83.4612 to −26.9678 | yes: GAIN |
| response time (ms), mean | 316.4 | 293.9 | −7.1% | −65.0099 to +20.0102 | no |
| response time (ms), 95th percentile | 1324 | 1462 | +10.5% | −178.2574 to +455.5414 | no |
| response time (ms), 99th percentile | 1725 | 1893 | +9.7% | −151.4390 to +487.0628 | no |
| time over the response line (% of samples) | 11.83 | 10.78 | −8.9% | −2.1830 to +0.0813 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.5 | +2.7% | −0.2524 to +0.6524 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 108.2 | +108.200 (native is 0) | +46.3703 to +170.0297 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.865 | 10.97 | +11.2% | −3.3076 to +5.5209 | no |
| utilisation (used / allocatable) | 0.05799 | 0.08258 | +42.4% | +0.0122 to +0.0369 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.392 | 1.382 | −0.7% | −0.0652 to +0.0449 | no |
| Omni's own CPU (cores), mean | 0 | 0.06973 | +0.070 (native is 0) | +0.0600 to +0.0795 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.392 | 1.451 | +4.3% | +0.0006 to +0.1185 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 491.6 | 380.5 | −22.6% | −178.2550 to −44.0193 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.014 | 2.179 | +8.2% | −0.0900 to +0.4194 | no |
| pods started | 0.6 | 0.9 | +50.0% | −0.6567 to +1.2567 | no |
| pod start wait, total (s) | 1.1 | 2.3 | +109.1% | −1.4076 to +3.8076 | no |
| pod start wait, mean (s) | 0.9 | 1.217 | +35.2% | −0.9971 to +1.6304 | no |
| host CPU busy, the real machine under kind (%) | 40.54 | 43.65 | +7.7% | +1.6832 to +4.5357 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 793.4 | 807.5 | +1.8% | −11.0195 to +39.2195 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.23 | −46.2% | −3.8365 to −1.7038 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2792 | 0.3208 | +14.9% | −0.2372 to +0.3206 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.8 | 2.1 | +16.7% | −1.9882 to +2.5882 | no |
| queue: job turnaround, submitted to done, mean (s) | 99.78 | 113.6 | +13.9% | −9.0831 to +36.7914 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.512 | −0.1% | −0.0091 to +0.0048 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 271.6 | −0.2% | −1.3939 to +0.4586 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 271.6 | −0.2% | −1.3939 to +0.4586 | no |
| response time (ms), mean | 335.8 | 316.4 | −5.8% | −57.5178 to +18.8111 | no |
| response time (ms), 95th percentile | 1158 | 1324 | +14.3% | −59.7220 to +391.8250 | no |
| response time (ms), 99th percentile | 1526 | 1725 | +13.0% | −29.0142 to +425.7356 | no |
| time over the response line (% of samples) | 16.51 | 11.83 | −28.4% | −8.3472 to −1.0249 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.3 | ±0.0% | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.09 | 9.865 | −2.3% | −2.8117 to +2.3517 | no |
| utilisation (used / allocatable) | 0.0591 | 0.05799 | −1.9% | −0.0026 to +0.0003 | no |
| CPU used (cores), mean | 1.418 | 1.392 | −1.9% | −0.0612 to +0.0081 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.418 | 1.392 | −1.9% | −0.0612 to +0.0081 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.7 | 491.6 | +2.9% | −5.0279 to +32.9030 | no |
| HPA replicas, mean | 2.024 | 2.014 | −0.5% | −0.1368 to +0.1171 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.0058 to +1.0058 | no |
| pod start wait, total (s) | 0.2 | 1.1 | +450.0% | −0.1900 to +1.9900 | no |
| pod start wait, mean (s) | 0.2 | 0.9 | +350.0% | −0.1294 to +1.5294 | no |
| host CPU busy, the real machine under kind (%) | 40.64 | 40.54 | −0.2% | −0.6634 to +0.4630 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791.1 | 793.4 | +0.3% | −9.2588 to +13.8588 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.08333 | 0.2792 | +235.0% | −0.1012 to +0.4929 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 1.8 | +500.0% | −0.7176 to +3.7176 | no |
| queue: job turnaround, submitted to done, mean (s) | 96.04 | 99.78 | +3.9% | −8.9638 to +16.4471 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.363 | −27.3% | −2.6255 to −0.6480 | yes: GAIN |
| node-hours | 2.514 | 1.83 | −27.2% | −1.1027 to −0.2654 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 271.6 | −0.1% | −1.5392 to +0.7287 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 220.2 | −19.1% | −83.9210 to −19.7770 | yes: GAIN |
| response time (ms), mean | 335.8 | 312.9 | −6.8% | −36.0878 to −9.5977 | yes: GAIN |
| response time (ms), 95th percentile | 1158 | 1247 | +7.7% | +7.6831 to +170.5329 | yes: LOSS |
| response time (ms), 99th percentile | 1526 | 1605 | +5.2% | +0.4964 to +157.1198 | yes: LOSS |
| time over the response line (% of samples) | 16.51 | 15.88 | −3.9% | −1.4023 to +0.1286 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.4 | +1.4% | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 130.1 | +130.100 (native is 0) | +46.4811 to +213.7189 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.09 | 9.712 | −3.8% | −2.6117 to +1.8450 | no |
| utilisation (used / allocatable) | 0.0591 | 0.07946 | +34.4% | +0.0071 to +0.0336 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.418 | 1.362 | −4.0% | −0.1048 to −0.0075 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06904 | +0.069 (native is 0) | +0.0607 to +0.0774 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.418 | 1.431 | +0.9% | −0.0424 to +0.0682 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.7 | 393.1 | −17.7% | −139.5760 to −29.7017 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.024 | 2.004 | −1.0% | −0.1860 to +0.1457 | no |
| pods started | 0.1 | 0.3 | +200.0% | −0.3642 to +0.7642 | no |
| pod start wait, total (s) | 0.2 | 0.6 | +200.0% | −0.7285 to +1.5285 | no |
| pod start wait, mean (s) | 0.2 | 0.4 | +100.0% | −0.6121 to +1.0121 | no |
| host CPU busy, the real machine under kind (%) | 40.64 | 43.16 | +6.2% | +2.0830 to +2.9645 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791.1 | 796.3 | +0.7% | −0.5699 to +10.9699 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.6 | −40.0% | −3.6692 to −1.1301 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.08333 | 0.1458 | +75.0% | −0.0419 to +0.1669 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.6 | +100.0% | −0.0455 to +0.6455 | no |
| queue: job turnaround, submitted to done, mean (s) | 96.04 | 100.2 | +4.3% | −2.3320 to +10.5820 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.363 | −27.3% | −2.6255 to −0.6480 | yes: GAIN |
| node-hours | 2.512 | 1.83 | −27.1% | −1.0998 to −0.2641 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.6 | 271.6 | +0.0% | −1.1946 to +1.3194 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.6 | 220.2 | −18.9% | −83.2151 to −19.5477 | yes: GAIN |
| response time (ms), mean | 316.4 | 312.9 | −1.1% | −34.4644 to +27.4857 | no |
| response time (ms), 95th percentile | 1324 | 1247 | −5.8% | −264.5876 to +110.7006 | no |
| response time (ms), 99th percentile | 1725 | 1605 | −6.9% | −318.3939 to +79.2887 | no |
| time over the response line (% of samples) | 11.83 | 15.88 | +34.2% | +0.8685 to +7.2299 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.4 | +1.4% | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 130.1 | +130.100 (native is 0) | +46.4811 to +213.7189 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 9.865 | 9.712 | −1.6% | −3.2026 to +2.8960 | no |
| utilisation (used / allocatable) | 0.05799 | 0.07946 | +37.0% | +0.0079 to +0.0350 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.392 | 1.362 | −2.1% | −0.0771 to +0.0180 | no |
| Omni's own CPU (cores), mean | 0 | 0.06904 | +0.069 (native is 0) | +0.0607 to +0.0774 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.392 | 1.431 | +2.8% | −0.0117 to +0.0906 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 491.6 | 393.1 | −20.1% | −163.5476 to −33.6051 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.014 | 2.004 | −0.5% | −0.1711 to +0.1506 | no |
| pods started | 0.6 | 0.3 | −50.0% | −0.8889 to +0.2889 | no |
| pod start wait, total (s) | 1.1 | 0.6 | −45.5% | −1.6310 to +0.6310 | no |
| pod start wait, mean (s) | 0.9 | 0.4 | −55.6% | −1.1079 to +0.1079 | no |
| host CPU busy, the real machine under kind (%) | 40.54 | 43.16 | +6.5% | +1.8895 to +3.3584 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 793.4 | 796.3 | +0.4% | −9.7008 to +15.5008 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.6 | −40.0% | −3.6692 to −1.1301 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.2792 | 0.1458 | −47.8% | −0.3359 to +0.0692 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.8 | 0.6 | −66.7% | −3.1604 to +0.7604 | no |
| queue: job turnaround, submitted to done, mean (s) | 99.78 | 100.2 | +0.4% | −10.8252 to +11.5919 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.235 | −29.4% | −2.6629 to −0.8681 | yes: GAIN |
| node-hours | 2.514 | 1.774 | −29.4% | −1.1170 to −0.3635 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 272 | −0.0% | −0.9968 to +0.8200 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 216.4 | −20.5% | −84.2984 to −27.0659 | yes: GAIN |
| response time (ms), mean | 335.8 | 293.9 | −12.5% | −82.0508 to −1.6557 | yes: GAIN |
| response time (ms), 95th percentile | 1158 | 1462 | +26.3% | −3.3005 to +612.6875 | no |
| response time (ms), 99th percentile | 1526 | 1893 | +24.0% | −45.3588 to +777.7040 | no |
| time over the response line (% of samples) | 16.51 | 10.78 | −34.7% | −10.1531 to −1.3208 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.3 | 7.5 | +2.7% | −0.2524 to +0.6524 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 108.2 | +108.200 (native is 0) | +46.3703 to +170.0297 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.09 | 10.97 | +8.7% | −1.6132 to +3.3665 | no |
| utilisation (used / allocatable) | 0.0591 | 0.08258 | +39.7% | +0.0118 to +0.0352 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.418 | 1.382 | −2.6% | −0.0910 to +0.0175 | no |
| Omni's own CPU (cores), mean | 0 | 0.06973 | +0.070 (native is 0) | +0.0600 to +0.0795 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.418 | 1.451 | +2.3% | −0.0281 to +0.0940 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 477.7 | 380.5 | −20.3% | −151.3056 to −43.0936 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.024 | 2.179 | +7.7% | −0.0586 to +0.3683 | no |
| pods started | 0.1 | 0.9 | +800.0% | +0.0612 to +1.5388 | yes: power given |
| pod start wait, total (s) | 0.2 | 2.3 | +1050.0% | +0.0923 to +4.1077 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.217 | +508.3% | +0.1561 to +1.8772 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 40.64 | 43.65 | +7.4% | +1.6956 to +4.3229 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791.1 | 807.5 | +2.1% | −5.2916 to +38.0916 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.23 | −46.2% | −3.8365 to −1.7038 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.08333 | 0.3208 | +285.0% | −0.0606 to +0.5356 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 2.1 | +600.0% | −0.2176 to +3.8176 | no |
| queue: job turnaround, submitted to done, mean (s) | 96.04 | 113.6 | +18.3% | −2.2733 to +37.4650 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*