# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.33 | 11 |
| node-hours | 5.033 | 5.019 | 4.333 | 4.601 |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 526.4 | 527.2 | 527.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 526.4 | 474.7 | 496.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 531.3 | 800.9 | 639.3 | 1037 |
| response time (ms), 95th percentile | 1889 | 2629 | 2444 | 3286 |
| response time (ms), 99th percentile | 2438 | 3342 | 3093 | 4035 |
| time over the response line (% of samples) | 21.15 | 31.07 | 26.38 | 38.26 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 14.5 | 13.9 | 16.6 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 168.1 | 81.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 20.61 | 32.67 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.47 | 14.91 | 15.45 | 18.91 |
| utilisation (used / allocatable) | 0.03438 | 0.03726 | 0.04135 | 0.04177 |
| CPU used (cores), mean | 1.65 | 1.788 | 1.713 | 1.855 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05813 | 0.05753 |
| CPU used with Omni's own (cores), mean | 1.65 | 1.788 | 1.771 | 1.913 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 782.8 | 729 | 673.1 | 656.7 |
| HPA replicas, mean | 4.111 | 3.997 | 4.569 | 4.514 |
| pods started | 0.1 | 0.1 | 2.8 | 2.9 |
| pod start wait, total (s) | 0.3 | 0.2 | 7.8 | 8.7 |
| pod start wait, mean (s) | 0.3 | 0.2 | 2.537 | 2.433 |
| host CPU busy, the real machine under kind (%) | 51.38 | 58.88 | 57.7 | 65.95 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 865.4 | 988.7 | 916.6 | 1063 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 8.875 | 9.907 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 9.367 | 0.1625 | 18.24 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 37.1 | 0.8 | 93.8 |
| queue: job turnaround, submitted to done, mean (s) | 176.6 | 267.4 | 219.4 | 332.5 |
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
| worker nodes in service, mean | 12 | 11 | −8.3% | −1.8928 to −0.0978 | yes: GAIN |
| node-hours | 5.019 | 4.601 | −8.3% | −0.7933 to −0.0426 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.4 | 527.5 | +0.2% | −0.7507 to +2.9207 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.4 | 496.3 | −5.7% | −58.7457 to −1.4218 | yes: GAIN |
| response time (ms), mean | 800.9 | 1037 | +29.5% | +25.1398 to +447.5847 | yes: LOSS |
| response time (ms), 95th percentile | 2629 | 3286 | +25.0% | +255.3275 to +1058.7585 | yes: LOSS |
| response time (ms), 99th percentile | 3342 | 4035 | +20.8% | +296.5640 to +1091.2040 | yes: LOSS |
| time over the response line (% of samples) | 31.07 | 38.26 | +23.1% | +2.6625 to +11.7179 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.5 | 16.6 | +14.5% | +0.7324 to +3.4676 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 81.5 | +81.500 (native is 0) | +18.6178 to +144.3822 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.91 | 18.91 | +26.8% | +0.7884 to +7.2150 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03726 | 0.04177 | +12.1% | +0.0023 to +0.0067 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.788 | 1.855 | +3.8% | +0.0083 to +0.1260 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05753 | +0.058 (native is 0) | +0.0527 to +0.0624 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.788 | 1.913 | +7.0% | +0.0667 to +0.1826 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 729 | 656.7 | −9.9% | −111.2212 to −33.2724 | yes, down (shown, not judged) |
| HPA replicas, mean | 3.997 | 4.514 | +12.9% | +0.0195 to +1.0138 | yes: power given |
| pods started | 0.1 | 2.9 | +2800.0% | +1.3774 to +4.2226 | yes: power given |
| pod start wait, total (s) | 0.2 | 8.7 | +4250.0% | +2.8350 to +14.1650 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.433 | +1116.7% | +1.2324 to +3.2343 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 58.88 | 65.95 | +12.0% | +6.0435 to +8.0856 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 988.7 | 1063 | +7.5% | +45.3323 to +102.8677 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.907 | −17.4% | −3.6306 to −0.5557 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 9.367 | 18.24 | +94.8% | −13.1357 to +30.8857 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 37.1 | 93.8 | +152.8% | −69.1412 to +182.5412 | no |
| queue: job turnaround, submitted to done, mean (s) | 267.4 | 332.5 | +24.3% | +23.9038 to +106.2129 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.033 | 5.019 | −0.3% | −0.0288 to +0.0008 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 526.4 | +0.1% | −1.1515 to +2.2363 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 526.4 | +0.1% | −1.1515 to +2.2363 | no |
| response time (ms), mean | 531.3 | 800.9 | +50.7% | +118.3506 to +420.7205 | yes: LOSS |
| response time (ms), 95th percentile | 1889 | 2629 | +39.1% | +424.2863 to +1054.7177 | yes: LOSS |
| response time (ms), 99th percentile | 2438 | 3342 | +37.1% | +507.1549 to +1300.5339 | yes: LOSS |
| time over the response line (% of samples) | 21.15 | 31.07 | +46.9% | +6.2389 to +13.5894 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 14.5 | +27.2% | +1.5383 to +4.6617 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.47 | 14.91 | +19.6% | +0.2256 to +4.6577 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03438 | 0.03726 | +8.4% | +0.0019 to +0.0038 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.65 | 1.788 | +8.4% | +0.0922 to +0.1834 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.65 | 1.788 | +8.4% | +0.0922 to +0.1834 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 782.8 | 729 | −6.9% | −65.6353 to −42.1433 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.111 | 3.997 | −2.8% | −0.3712 to +0.1445 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.3 | 0.2 | −33.3% | −0.9564 to +0.7564 | no |
| pod start wait, mean (s) | 0.3 | 0.2 | −33.3% | −0.9564 to +0.7564 | no |
| host CPU busy, the real machine under kind (%) | 51.38 | 58.88 | +14.6% | +5.2556 to +9.7533 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 865.4 | 988.7 | +14.2% | +58.7459 to +187.8541 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 9.367 | +7393.3% | −1.9843 to +20.4676 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 37.1 | +5200.0% | −43.1777 to +115.9777 | no |
| queue: job turnaround, submitted to done, mean (s) | 176.6 | 267.4 | +51.4% | +43.4740 to +138.1760 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.33 | −13.9% | −2.9905 to −0.3494 | yes: GAIN |
| node-hours | 5.033 | 4.333 | −13.9% | −1.2544 to −0.1461 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 527.2 | +0.3% | −0.2453 to +2.8900 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 474.7 | −9.7% | −93.1449 to −9.1938 | yes: GAIN |
| response time (ms), mean | 531.3 | 639.3 | +20.3% | +32.7988 to +183.0934 | yes: LOSS |
| response time (ms), 95th percentile | 1889 | 2444 | +29.4% | +268.0850 to +841.9550 | yes: LOSS |
| response time (ms), 99th percentile | 2438 | 3093 | +26.9% | +324.1425 to +986.1457 | yes: LOSS |
| time over the response line (% of samples) | 21.15 | 26.38 | +24.7% | +3.2235 to +7.2280 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 13.9 | +21.9% | +0.0394 to +4.9606 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 168.1 | +168.100 (native is 0) | +62.9672 to +273.2328 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.47 | 15.45 | +23.9% | +1.3449 to +4.6151 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03438 | 0.04135 | +20.3% | +0.0033 to +0.0107 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.65 | 1.713 | +3.8% | +0.0083 to +0.1176 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05813 | +0.058 (native is 0) | +0.0537 to +0.0626 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.65 | 1.771 | +7.3% | +0.0652 to +0.1769 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 782.8 | 673.1 | −14.0% | −170.3432 to −49.0558 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.111 | 4.569 | +11.2% | +0.1300 to +0.7868 | yes: power given |
| pods started | 0.1 | 2.8 | +2700.0% | +1.2674 to +4.1326 | yes: power given |
| pod start wait, total (s) | 0.3 | 7.8 | +2500.0% | +2.8981 to +12.1019 | yes: LOSS |
| pod start wait, mean (s) | 0.3 | 2.537 | +745.6% | +0.7603 to +3.7131 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 51.38 | 57.7 | +12.3% | +5.1140 to +7.5279 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 865.4 | 916.6 | +5.9% | +20.9839 to +81.4161 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.875 | −26.0% | −5.2925 to −0.9576 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 0.1625 | +30.0% | −0.0276 to +0.1026 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 0.8 | +14.3% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 176.6 | 219.4 | +24.3% | +22.6727 to +63.0273 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.33 | −13.9% | −2.9905 to −0.3494 | yes: GAIN |
| node-hours | 5.019 | 4.333 | −13.7% | −1.2374 to −0.1350 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.4 | 527.2 | +0.1% | −0.5761 to +2.1359 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.4 | 474.7 | −9.8% | −92.9741 to −10.4494 | yes: GAIN |
| response time (ms), mean | 800.9 | 639.3 | −20.2% | −251.1869 to −71.9920 | yes: GAIN |
| response time (ms), 95th percentile | 2629 | 2444 | −7.0% | −369.7224 to +0.7584 | no |
| response time (ms), 99th percentile | 3342 | 3093 | −7.4% | −507.4326 to +10.0320 | no |
| time over the response line (% of samples) | 31.07 | 26.38 | −15.1% | −7.6227 to −1.7542 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.5 | 13.9 | −4.1% | −2.1155 to +0.9155 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 168.1 | +168.100 (native is 0) | +62.9672 to +273.2328 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.91 | 15.45 | +3.6% | −1.4199 to +2.4966 | no |
| utilisation (used / allocatable) | 0.03726 | 0.04135 | +11.0% | −0.0003 to +0.0084 | no |
| CPU used (cores), mean | 1.788 | 1.713 | −4.2% | −0.1009 to −0.0489 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05813 | +0.058 (native is 0) | +0.0537 to +0.0626 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.788 | 1.771 | −0.9% | −0.0441 to +0.0106 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 729 | 673.1 | −7.7% | −117.6962 to +6.0758 | no |
| HPA replicas, mean | 3.997 | 4.569 | +14.3% | +0.2067 to +0.9368 | yes: power given |
| pods started | 0.1 | 2.8 | +2700.0% | +1.3919 to +4.0081 | yes: power given |
| pod start wait, total (s) | 0.2 | 7.8 | +3800.0% | +3.2791 to +11.9209 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.537 | +1168.3% | +1.2501 to +3.4233 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 58.88 | 57.7 | −2.0% | −2.4099 to +0.0428 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 988.7 | 916.6 | −7.3% | −107.5516 to −36.6484 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 8.875 | −26.0% | −5.2925 to −0.9576 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 9.367 | 0.1625 | −98.3% | −20.3994 to +1.9910 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 37.1 | 0.8 | −97.8% | −115.9033 to +43.3033 | no |
| queue: job turnaround, submitted to done, mean (s) | 267.4 | 219.4 | −17.9% | −77.3157 to −18.6343 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 11 | −8.3% | −1.8928 to −0.0978 | yes: GAIN |
| node-hours | 5.033 | 4.601 | −8.6% | −0.8078 to −0.0560 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 525.9 | 527.5 | +0.3% | +0.3405 to +2.9143 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 525.9 | 496.3 | −5.6% | −58.6692 to −0.4135 | yes: GAIN |
| response time (ms), mean | 531.3 | 1037 | +95.2% | +212.2528 to +799.5427 | yes: LOSS |
| response time (ms), 95th percentile | 1889 | 3286 | +73.9% | +871.4907 to +1921.5993 | yes: LOSS |
| response time (ms), 99th percentile | 2438 | 4035 | +65.5% | +1030.6824 to +2164.7744 | yes: LOSS |
| time over the response line (% of samples) | 21.15 | 38.26 | +80.9% | +12.0467 to +22.1620 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 16.6 | +45.6% | +2.7966 to +7.6034 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 81.5 | +81.500 (native is 0) | +18.6178 to +144.3822 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.47 | 18.91 | +51.7% | +2.4276 to +10.4590 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03438 | 0.04177 | +21.5% | +0.0057 to +0.0090 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.65 | 1.855 | +12.4% | +0.1241 to +0.2858 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05753 | +0.058 (native is 0) | +0.0527 to +0.0624 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.65 | 1.913 | +15.9% | +0.1809 to +0.3441 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 782.8 | 656.7 | −16.1% | −165.9076 to −86.3646 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.111 | 4.514 | +9.8% | +0.0940 to +0.7127 | yes: power given |
| pods started | 0.1 | 2.9 | +2800.0% | +1.3379 to +4.2621 | yes: power given |
| pod start wait, total (s) | 0.3 | 8.7 | +2800.0% | +2.7960 to +14.0040 | yes: LOSS |
| pod start wait, mean (s) | 0.3 | 2.433 | +711.1% | +1.2740 to +2.9927 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 51.38 | 65.95 | +28.4% | +11.9852 to +17.1528 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 865.4 | 1063 | +22.8% | +118.6966 to +276.1034 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.907 | −17.4% | −3.6306 to −0.5557 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 18.24 | +14493.3% | −4.6181 to +40.8515 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 93.8 | +13300.0% | −20.8700 to +207.0700 | no |
| queue: job turnaround, submitted to done, mean (s) | 176.6 | 332.5 | +88.3% | +92.3272 to +219.4395 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*