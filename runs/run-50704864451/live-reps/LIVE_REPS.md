# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.498 | 5.09 |
| node-hours | 2.517 | 2.517 | 1.886 | 2.136 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272 | 271.5 | 272.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 272 | 224.3 | 243.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 247.7 | 264.6 | 220.3 | 264.5 |
| response time (ms), 95th percentile | 742.6 | 955 | 777.7 | 1155 |
| response time (ms), 99th percentile | 965.6 | 1263 | 1036 | 1682 |
| time over the response line (% of samples) | 8.04 | 8.037 | 8.227 | 9.602 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6.5 | 6.9 | 8.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 123.4 | 55.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 63.1 | 55.56 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.637 | 13.54 | 9.138 | 16.97 |
| utilisation (used / allocatable) | 0.05764 | 0.05787 | 0.07769 | 0.06875 |
| CPU used (cores), mean | 1.383 | 1.389 | 1.368 | 1.386 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07385 | 0.07716 |
| CPU used with Omni's own (cores), mean | 1.383 | 1.389 | 1.441 | 1.463 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 473.8 | 472.5 | 392 | 422 |
| HPA replicas, mean | 1.953 | 2.053 | 2.294 | 2.263 |
| pods started | 0.1 | 0.1 | 1.4 | 0.6 |
| pod start wait, total (s) | 0.3 | 0.1 | 3.5 | 1.1 |
| pod start wait, mean (s) | 0.3 | 0.1 | 1.767 | 0.5167 |
| host CPU busy, the real machine under kind (%) | 40.32 | 42.38 | 43.34 | 45.84 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 755.1 | 772.7 | 757.8 | 785.9 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.462 | 4.318 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.9458 | 0.05 | 1.017 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1.7 | 0.3 | 2.1 |
| queue: job turnaround, submitted to done, mean (s) | 61.67 | 80.82 | 63.62 | 93.57 |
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
| worker nodes in service, mean | 6 | 5.09 | −15.2% | −1.4915 to −0.3276 | yes: GAIN |
| node-hours | 2.517 | 2.136 | −15.1% | −0.6257 to −0.1354 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 272.3 | +0.1% | −0.2998 to +1.0686 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 243.7 | −10.4% | −46.9240 to −9.5906 | yes: GAIN |
| response time (ms), mean | 264.6 | 264.5 | −0.1% | −36.6340 to +36.2886 | no |
| response time (ms), 95th percentile | 955 | 1155 | +20.9% | +19.3027 to +380.5953 | yes: LOSS |
| response time (ms), 99th percentile | 1263 | 1682 | +33.2% | −47.0389 to +884.4487 | no |
| time over the response line (% of samples) | 8.037 | 9.602 | +19.5% | −0.5897 to +3.7193 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.5 | 8.5 | +30.8% | −0.0232 to +4.0232 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 55.7 | +55.700 (native is 0) | +27.1552 to +84.2448 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.54 | 16.97 | +25.3% | +0.0052 to +6.8481 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05787 | 0.06875 | +18.8% | +0.0037 to +0.0180 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.389 | 1.386 | −0.2% | −0.0372 to +0.0307 | no |
| Omni's own CPU (cores), mean | 0 | 0.07716 | +0.077 (native is 0) | +0.0722 to +0.0821 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.389 | 1.463 | +5.3% | +0.0378 to +0.1100 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.5 | 422 | −10.7% | −80.1615 to −20.7454 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.053 | 2.263 | +10.2% | −0.1306 to +0.5501 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.2726 to +1.2726 | no |
| pod start wait, total (s) | 0.1 | 1.1 | +1000.0% | −0.5080 to +2.5080 | no |
| pod start wait, mean (s) | 0.1 | 0.5167 | +416.7% | −0.2272 to +1.0605 | no |
| host CPU busy, the real machine under kind (%) | 42.38 | 45.84 | +8.2% | +2.6263 to +4.2983 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 772.7 | 785.9 | +1.7% | +0.6745 to +25.7255 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.318 | −28.0% | −2.6163 to −0.7486 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.9458 | 1.017 | +7.5% | −0.0334 to +0.1751 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 2.1 | +23.5% | +0.0306 to +0.7694 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 80.82 | 93.57 | +15.8% | +1.4671 to +24.0329 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.517 | 0.0% | raw −0.0075 to +0.0075 | STEADY, the same (to nine decimal places) |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272 | +0.1% | −0.5107 to +0.8910 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 272 | +0.1% | −0.5107 to +0.8910 | no |
| response time (ms), mean | 247.7 | 264.6 | +6.8% | −9.8197 to +43.6997 | no |
| response time (ms), 95th percentile | 742.6 | 955 | +28.6% | −58.6272 to +483.2832 | no |
| response time (ms), 99th percentile | 965.6 | 1263 | +30.8% | −19.0118 to +613.6594 | no |
| time over the response line (% of samples) | 8.04 | 8.037 | −0.0% | −3.5504 to +3.5445 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6.5 | +18.2% | −0.6860 to +2.6860 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.637 | 13.54 | +77.3% | +3.0678 to +8.7422 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05764 | 0.05787 | +0.4% | −0.0005 to +0.0009 | no |
| CPU used (cores), mean | 1.383 | 1.389 | +0.4% | −0.0114 to +0.0224 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.383 | 1.389 | +0.4% | −0.0114 to +0.0224 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 473.8 | 472.5 | −0.3% | −7.0739 to +4.4111 | no |
| HPA replicas, mean | 1.953 | 2.053 | +5.2% | −0.0193 to +0.2209 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.3 | 0.1 | −66.7% | −0.9388 to +0.5388 | no |
| pod start wait, mean (s) | 0.3 | 0.1 | −66.7% | −0.9388 to +0.5388 | no |
| host CPU busy, the real machine under kind (%) | 40.32 | 42.38 | +5.1% | +1.6843 to +2.4396 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.1 | 772.7 | +2.3% | +4.3450 to +30.8550 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.9458 | +1646.2% | +0.6272 to +1.1561 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1.7 | +325.0% | +0.4706 to +2.1294 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 61.67 | 80.82 | +31.0% | +7.1933 to +31.0983 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.498 | −25.0% | −2.1858 to −0.8184 | yes: GAIN |
| node-hours | 2.517 | 1.886 | −25.1% | −0.9175 to −0.3445 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 271.5 | −0.1% | −0.9530 to +0.5201 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 224.3 | −17.5% | −69.1517 to −25.7770 | yes: GAIN |
| response time (ms), mean | 247.7 | 220.3 | −11.0% | −42.1990 to −12.5308 | yes: GAIN |
| response time (ms), 95th percentile | 742.6 | 777.7 | +4.7% | −41.3927 to +111.5557 | no |
| response time (ms), 99th percentile | 965.6 | 1036 | +7.3% | −38.8221 to +180.1901 | no |
| time over the response line (% of samples) | 8.04 | 8.227 | +2.3% | −0.4698 to +0.8434 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 6.9 | +25.5% | +0.5604 to +2.2396 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 123.4 | +123.400 (native is 0) | +57.9511 to +188.8489 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.637 | 9.138 | +19.7% | −0.0411 to +3.0444 | no |
| utilisation (used / allocatable) | 0.05764 | 0.07769 | +34.8% | +0.0096 to +0.0305 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.383 | 1.368 | −1.1% | −0.0463 to +0.0147 | no |
| Omni's own CPU (cores), mean | 0 | 0.07385 | +0.074 (native is 0) | +0.0687 to +0.0790 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.383 | 1.441 | +4.2% | +0.0268 to +0.0893 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 473.8 | 392 | −17.3% | −118.9036 to −44.5975 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.953 | 2.294 | +17.5% | +0.1238 to +0.5582 | yes: power given |
| pods started | 0.1 | 1.4 | +1300.0% | +0.5422 to +2.0578 | yes: power given |
| pod start wait, total (s) | 0.3 | 3.5 | +1066.7% | +1.1268 to +5.2732 | yes: LOSS |
| pod start wait, mean (s) | 0.3 | 1.767 | +488.9% | +0.3166 to +2.6168 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 40.32 | 43.34 | +7.5% | +2.6616 to +3.3714 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.1 | 757.8 | +0.4% | −2.3922 to +7.7922 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.462 | −42.3% | −3.4032 to −1.6720 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.05 | −7.7% | −0.0425 to +0.0342 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.3 | −25.0% | −0.6278 to +0.4278 | no |
| queue: job turnaround, submitted to done, mean (s) | 61.67 | 63.62 | +3.2% | −1.6232 to +5.5232 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.498 | −25.0% | −2.1858 to −0.8184 | yes: GAIN |
| node-hours | 2.517 | 1.886 | −25.1% | −0.9156 to −0.3464 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272 | 271.5 | −0.1% | −1.0819 to +0.2686 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272 | 224.3 | −17.5% | −69.2336 to −26.0755 | yes: GAIN |
| response time (ms), mean | 264.6 | 220.3 | −16.7% | −73.9209 to −14.6888 | yes: GAIN |
| response time (ms), 95th percentile | 955 | 777.7 | −18.6% | −425.0882 to +70.5952 | no |
| response time (ms), 99th percentile | 1263 | 1036 | −17.9% | −490.9303 to +37.6507 | no |
| time over the response line (% of samples) | 8.037 | 8.227 | +2.4% | −2.9378 to +3.3173 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.5 | 6.9 | +6.2% | −1.1155 to +1.9155 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 123.4 | +123.400 (native is 0) | +57.9511 to +188.8489 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.54 | 9.138 | −32.5% | −8.0055 to −0.8012 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05787 | 0.07769 | +34.3% | +0.0096 to +0.0301 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.389 | 1.368 | −1.5% | −0.0560 to +0.0134 | no |
| Omni's own CPU (cores), mean | 0 | 0.07385 | +0.074 (native is 0) | +0.0687 to +0.0790 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.389 | 1.441 | +3.8% | +0.0184 to +0.0866 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 472.5 | 392 | −17.0% | −116.2545 to −44.5838 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.053 | 2.294 | +11.7% | +0.0990 to +0.3815 | yes: power given |
| pods started | 0.1 | 1.4 | +1300.0% | +0.4047 to +2.1953 | yes: power given |
| pod start wait, total (s) | 0.1 | 3.5 | +3400.0% | +1.2888 to +5.5112 | yes: LOSS |
| pod start wait, mean (s) | 0.1 | 1.767 | +1666.7% | +0.5740 to +2.7593 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 42.38 | 43.34 | +2.3% | +0.6050 to +1.3042 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 772.7 | 757.8 | −1.9% | −26.4854 to −3.3146 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 3.462 | −42.3% | −3.4032 to −1.6720 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.9458 | 0.05 | −94.7% | −1.1773 to −0.6144 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 0.3 | −82.4% | −2.4769 to −0.3231 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 80.82 | 63.62 | −21.3% | −28.1028 to −6.2889 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.09 | −15.2% | −1.4915 to −0.3276 | yes: GAIN |
| node-hours | 2.517 | 2.136 | −15.1% | −0.6230 to −0.1381 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272.3 | +0.2% | −0.0300 to +1.1791 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 243.7 | −10.3% | −46.4924 to −9.6419 | yes: GAIN |
| response time (ms), mean | 247.7 | 264.5 | +6.8% | −21.8819 to +55.4164 | no |
| response time (ms), 95th percentile | 742.6 | 1155 | +55.5% | +80.7177 to +743.8363 | yes: LOSS |
| response time (ms), 99th percentile | 965.6 | 1682 | +74.2% | +177.1350 to +1254.9224 | yes: LOSS |
| time over the response line (% of samples) | 8.04 | 9.602 | +19.4% | −3.2817 to +6.4053 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.5 | 8.5 | +54.5% | +1.4548 to +4.5452 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 55.7 | +55.700 (native is 0) | +27.1552 to +84.2448 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.637 | 16.97 | +122.2% | +4.1039 to +14.5595 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05764 | 0.06875 | +19.3% | +0.0041 to +0.0181 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.383 | 1.386 | +0.2% | −0.0367 to +0.0412 | no |
| Omni's own CPU (cores), mean | 0 | 0.07716 | +0.077 (native is 0) | +0.0722 to +0.0821 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.383 | 1.463 | +5.7% | +0.0379 to +0.1209 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 473.8 | 422 | −10.9% | −80.4007 to −23.1689 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.953 | 2.263 | +15.9% | −0.0144 to +0.6354 | no |
| pods started | 0.1 | 0.6 | +500.0% | −0.1952 to +1.1952 | no |
| pod start wait, total (s) | 0.3 | 1.1 | +266.7% | −0.3583 to +1.9583 | no |
| pod start wait, mean (s) | 0.3 | 0.5167 | +72.2% | −0.2331 to +0.6664 | no |
| host CPU busy, the real machine under kind (%) | 40.32 | 45.84 | +13.7% | +4.5472 to +6.5013 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.1 | 785.9 | +4.1% | +7.3197 to +54.2803 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.318 | −28.0% | −2.6163 to −0.7486 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 1.017 | +1776.9% | +0.6758 to +1.2492 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 2.1 | +425.0% | +0.7433 to +2.6567 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 61.67 | 93.57 | +51.7% | +11.0370 to +52.7547 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*