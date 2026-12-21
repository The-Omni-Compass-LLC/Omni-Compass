# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.186 | 6.232 |
| node-hours | 5.022 | 5.03 | 3.848 | 2.613 |
| energy, parked workers still on at idle power (Wh, declared model) | 523.5 | 504.7 | 524.9 | 505 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.5 | 504.7 | 436.3 | 323.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 427.1 | 109.4 | 482.4 | 65.16 |
| response time (ms), 95th percentile | 1507 | 155 | 1814 | 86.43 |
| response time (ms), 99th percentile | 2013 | 175.9 | 2353 | 114.3 |
| time over the response line (% of samples) | 16.71 | 0 | 18.77 | 0 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.3 | 0 | 9.9 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 206.3 | 33 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 60.27 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 0.07833 | 12.2 | 0.1317 |
| utilisation (used / allocatable) | 0.03245 | 0.00559 | 0.04299 | 0.008999 |
| CPU used (cores), mean | 1.558 | 0.2683 | 1.566 | 0.2248 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.053 | 0.02907 |
| CPU used with Omni's own (cores), mean | 1.558 | 0.2683 | 1.619 | 0.2539 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 832.6 | 4588 | 677.8 | 3543 |
| HPA replicas, mean | 4.043 | 4.165 | 4.743 | 4.489 |
| pods started | 0 | 0.8 | 2.7 | 1.9 |
| pod start wait, total (s) | 0 | 1.1 | 7.3 | 3.5 |
| pod start wait, mean (s) | 0 | 0.8333 | 2.02 | 1.542 |
| host CPU busy, the real machine under kind (%) | 47.8 | 14.62 | 52.97 | 17.27 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 830.7 | 1507 | 864.8 | 1508 |
| batch: worker machines in service after the queue finished, mean | 12 | nan | 7.659 | nan |
| queue: job wait, submitted to its first pod running, mean (s) | 0.09167 | 1160 | 0.1167 | 1162 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 1476 | 0.7 | 1478 |
| queue: job turnaround, submitted to done, mean (s) | 139.1 | 1160 | 169 | 1162 |
| queue: jobs unfinished at the window's end | 0 | 24 | 0 | 24 |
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
| worker nodes in service, mean | 12 | 6.232 | −48.1% | −5.9397 to −5.5965 | yes: GAIN |
| node-hours | 5.03 | 2.613 | −48.1% | −2.4902 to −2.3436 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.7 | 505 | +0.1% | −0.9289 to +1.5933 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.7 | 323.6 | −35.9% | −186.6811 to −175.4462 | yes: GAIN |
| response time (ms), mean | 109.4 | 65.16 | −40.4% | −55.0987 to −33.4064 | yes: GAIN |
| response time (ms), 95th percentile | 155 | 86.43 | −44.2% | −84.6643 to −52.4567 | yes: GAIN |
| response time (ms), 99th percentile | 175.9 | 114.3 | −35.0% | −79.8109 to −43.3815 | yes: GAIN |
| time over the response line (% of samples) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 33 | +33.000 (native is 0) | +30.8147 to +35.1853 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.07833 | 0.1317 | +68.1% | −0.0938 to +0.2005 | no |
| utilisation (used / allocatable) | 0.00559 | 0.008999 | +61.0% | +0.0029 to +0.0040 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2683 | 0.2248 | −16.2% | −0.0488 to −0.0382 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02907 | +0.029 (native is 0) | +0.0249 to +0.0333 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2683 | 0.2539 | −5.4% | −0.0221 to −0.0067 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4588 | 3543 | −22.8% | −1173.4240 to −917.3911 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.165 | 4.489 | +7.8% | +0.0835 to +0.5651 | yes: power given |
| pods started | 0.8 | 1.9 | +137.5% | −0.0410 to +2.2410 | no |
| pod start wait, total (s) | 1.1 | 3.5 | +218.2% | −0.1053 to +4.9053 | no |
| pod start wait, mean (s) | 0.8333 | 1.542 | +85.0% | −0.2259 to +1.6425 | no |
| host CPU busy, the real machine under kind (%) | 14.62 | 17.27 | +18.1% | +1.9641 to +3.3298 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1507 | 1508 | +0.1% | −2.0120 to +5.6120 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 1162 | +0.2% | −2.1323 to +5.6656 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 1478 | +0.1% | −2.1004 to +5.7004 | no |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 1162 | +0.2% | −2.1323 to +5.6656 | no |
| queue: jobs unfinished at the window's end | 24 | 24 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.022 | 5.03 | +0.2% | −0.0065 to +0.0218 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 523.5 | 504.7 | −3.6% | −22.9402 to −14.6683 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.5 | 504.7 | −3.6% | −22.9402 to −14.6683 | yes: GAIN |
| response time (ms), mean | 427.1 | 109.4 | −74.4% | −576.2755 to −59.0161 | yes: GAIN |
| response time (ms), 95th percentile | 1507 | 155 | −89.7% | −2454.8906 to −249.7664 | yes: GAIN |
| response time (ms), 99th percentile | 2013 | 175.9 | −91.3% | −3214.8391 to −460.0601 | yes: GAIN |
| time over the response line (% of samples) | 16.71 | 0 | −100.0% | −28.7708 to −4.6488 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.3 | 0 | −100.0% | −14.6108 to −3.9892 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 0.07833 | −99.2% | −14.1855 to −5.8778 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03245 | 0.00559 | −82.8% | −0.0310 to −0.0227 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.558 | 0.2683 | −82.8% | −1.4888 to −1.0902 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.558 | 0.2683 | −82.8% | −1.4888 to −1.0902 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 832.6 | 4588 | +451.1% | +3344.7412 to +4166.9959 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.043 | 4.165 | +3.0% | −0.0290 to +0.2711 | no |
| pods started | 0 | 0.8 | +0.800 (native is 0) | +0.1427 to +1.4573 | yes: power given |
| pod start wait, total (s) | 0 | 1.1 | +1.100 (native is 0) | +0.1796 to +2.0204 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.8333 | +0.833 (native is 0) | +0.2575 to +1.4092 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 47.8 | 14.62 | −69.4% | −38.7771 to −27.5914 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 830.7 | 1507 | +81.4% | +578.0421 to +773.9579 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.09167 | 1160 | +1265513.6% | +1157.4490 to +1162.6593 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 1476 | +295140.0% | +1473.2210 to +1478.1790 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 139.1 | 1160 | +734.2% | +923.2638 to +1118.8862 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.186 | −23.4% | −4.6614 to −0.9658 | yes: GAIN |
| node-hours | 5.022 | 3.848 | −23.4% | −1.9424 to −0.4060 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.5 | 524.9 | +0.3% | +0.1151 to +2.7361 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.5 | 436.3 | −16.7% | −145.4499 to −28.8781 | yes: GAIN |
| response time (ms), mean | 427.1 | 482.4 | +13.0% | −45.1390 to +155.9117 | no |
| response time (ms), 95th percentile | 1507 | 1814 | +20.3% | −77.5265 to +690.5985 | no |
| response time (ms), 99th percentile | 2013 | 2353 | +16.9% | −121.6116 to +801.8776 | no |
| time over the response line (% of samples) | 16.71 | 18.77 | +12.3% | −0.4653 to +4.5884 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.3 | 9.9 | +6.5% | −0.3656 to +1.5656 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.3 | +206.300 (native is 0) | +87.9052 to +324.6948 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 12.2 | +20.7% | +0.3607 to +3.8160 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03245 | 0.04299 | +32.5% | +0.0050 to +0.0161 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.558 | 1.566 | +0.5% | −0.0860 to +0.1022 | no |
| Omni's own CPU (cores), mean | 0 | 0.053 | +0.053 (native is 0) | +0.0470 to +0.0590 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.558 | 1.619 | +3.9% | −0.0367 to +0.1589 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 832.6 | 677.8 | −18.6% | −240.5633 to −69.0835 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.043 | 4.743 | +17.3% | +0.3632 to +1.0349 | yes: power given |
| pods started | 0 | 2.7 | +2.700 (native is 0) | +1.2283 to +4.1717 | yes: power given |
| pod start wait, total (s) | 0 | 7.3 | +7.300 (native is 0) | +2.0430 to +12.5570 | yes: LOSS |
| pod start wait, mean (s) | 0 | 2.02 | +2.020 (native is 0) | +1.0184 to +3.0221 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 47.8 | 52.97 | +10.8% | +2.8828 to +7.4487 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 830.7 | 864.8 | +4.1% | −8.1260 to +76.3260 | no |
| batch: worker machines in service after the queue finished, mean | 12 | 7.659 | −36.2% | −6.7995 to −1.8823 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.09167 | 0.1167 | +27.3% | −0.0455 to +0.0955 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.7 | +40.0% | −0.2524 to +0.6524 | no |
| queue: job turnaround, submitted to done, mean (s) | 139.1 | 169 | +21.5% | −5.6225 to +65.4141 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.186 | −23.4% | −4.6614 to −0.9658 | yes: GAIN |
| node-hours | 5.03 | 3.848 | −23.5% | −1.9576 to −0.4062 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.7 | 524.9 | +4.0% | +15.9949 to +24.4647 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.7 | 436.3 | −13.5% | −130.3062 to −6.4133 | yes: GAIN |
| response time (ms), mean | 109.4 | 482.4 | +340.9% | +25.7051 to +720.3592 | yes: LOSS |
| response time (ms), 95th percentile | 155 | 1814 | +1070.3% | +229.0290 to +3088.7000 | yes: LOSS |
| response time (ms), 99th percentile | 175.9 | 2353 | +1238.1% | +455.5295 to +3899.6357 | yes: LOSS |
| time over the response line (% of samples) | 0 | 18.77 | +18.771 (native is 0) | +5.9078 to +31.6349 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 9.9 | +9.900 (native is 0) | +3.9779 to +15.8221 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.3 | +206.300 (native is 0) | +87.9052 to +324.6948 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.07833 | 12.2 | +15472.3% | +7.0741 to +17.1659 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.00559 | 0.04299 | +669.1% | +0.0344 to +0.0404 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.2683 | 1.566 | +483.6% | +1.0185 to +1.5767 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.053 | +0.053 (native is 0) | +0.0470 to +0.0590 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.2683 | 1.619 | +503.4% | +1.0670 to +1.6342 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4588 | 677.8 | −85.2% | −4402.1859 to −3419.1980 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.165 | 4.743 | +13.9% | +0.1875 to +0.9685 | yes: power given |
| pods started | 0.8 | 2.7 | +237.5% | +0.1333 to +3.6667 | yes: power given |
| pod start wait, total (s) | 1.1 | 7.3 | +563.6% | +0.6306 to +11.7694 | yes: LOSS |
| pod start wait, mean (s) | 0.8333 | 2.02 | +142.4% | −0.1210 to +2.4948 | no |
| host CPU busy, the real machine under kind (%) | 14.62 | 52.97 | +262.3% | +31.1519 to +45.5482 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1507 | 864.8 | −42.6% | −776.6516 to −507.1484 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1160 | 0.1167 | −100.0% | −1162.6540 to −1157.4043 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1476 | 0.7 | −100.0% | −1478.2238 to −1472.7762 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 1160 | 169 | −85.4% | −1119.4767 to −862.8816 | yes: GAIN |
| queue: jobs unfinished at the window's end | 24 | 0 | −100.0% | −24.0000 to −24.0000 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 6.232 | −48.1% | −5.9397 to −5.5965 | yes: GAIN |
| node-hours | 5.022 | 2.613 | −48.0% | −2.4828 to −2.3357 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.5 | 505 | −3.5% | −22.0345 to −14.9096 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.5 | 323.6 | −38.2% | −204.6479 to −195.0878 | yes: GAIN |
| response time (ms), mean | 427.1 | 65.16 | −84.7% | −629.3024 to −94.4943 | yes: GAIN |
| response time (ms), 95th percentile | 1507 | 86.43 | −94.3% | −2530.9047 to −310.8733 | yes: GAIN |
| response time (ms), 99th percentile | 2013 | 114.3 | −94.3% | −3281.5911 to −516.5005 | yes: GAIN |
| time over the response line (% of samples) | 16.71 | 0 | −100.0% | −28.7708 to −4.6488 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 9.3 | 0 | −100.0% | −14.6108 to −3.9892 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 33 | +33.000 (native is 0) | +30.8147 to +35.1853 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.11 | 0.1317 | −98.7% | −14.0508 to −5.9059 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03245 | 0.008999 | −72.3% | −0.0272 to −0.0197 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.558 | 0.2248 | −85.6% | −1.5309 to −1.1351 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02907 | +0.029 (native is 0) | +0.0249 to +0.0333 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.558 | 0.2539 | −83.7% | −1.4977 to −1.1101 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 832.6 | 3543 | +325.5% | +2353.3324 to +3067.5897 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.043 | 4.489 | +11.0% | +0.2293 to +0.6614 | yes: power given |
| pods started | 0 | 1.9 | +1.900 (native is 0) | +0.9198 to +2.8802 | yes: power given |
| pod start wait, total (s) | 0 | 3.5 | +3.500 (native is 0) | +1.3343 to +5.6657 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.542 | +1.542 (native is 0) | +1.0459 to +2.0374 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 47.8 | 17.27 | −63.9% | −35.5482 to −25.5264 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 830.7 | 1508 | +81.6% | +580.8532 to +774.7468 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.09167 | 1162 | +1267440.9% | +1158.7133 to +1164.9284 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 1478 | +295500.0% | +1474.4233 to +1480.5767 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 139.1 | 1162 | +735.5% | +926.1953 to +1119.4880 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*