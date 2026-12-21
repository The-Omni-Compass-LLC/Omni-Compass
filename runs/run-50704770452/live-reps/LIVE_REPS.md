# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.466 | 5.997 |
| node-hours | 2.513 | 2.516 | 1.873 | 2.518 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 272.1 | 271.3 | 271.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 272.1 | 223 | 271.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 249.9 | 130.4 | 241.1 | 132.3 |
| response time (ms), 95th percentile | 746 | 214.6 | 904.7 | 220.7 |
| response time (ms), 99th percentile | 995.5 | 280 | 1217 | 281.9 |
| time over the response line (% of samples) | 10.32 | 0.02317 | 10.58 | 0.01533 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.6 | 0 | 7 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 147.5 | 37.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 72.78 | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.07 | 1126 | 9.3 | 1181 |
| utilisation (used / allocatable) | 0.05696 | 0.05961 | 0.07664 | 0.05803 |
| CPU used (cores), mean | 1.367 | 1.431 | 1.343 | 1.392 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07231 | 0.06348 |
| CPU used with Omni's own (cores), mean | 1.367 | 1.431 | 1.415 | 1.456 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 481 | 453.8 | 396.7 | 465.2 |
| HPA replicas, mean | 1.997 | 1.986 | 2.19 | 2.05 |
| pods started | 0 | 0.3 | 1.2 | 0.2 |
| pod start wait, total (s) | 0 | 0.8 | 3 | 0.3 |
| pod start wait, mean (s) | 0 | 0.5 | 1.233 | 0.15 |
| host CPU busy, the real machine under kind (%) | 39.51 | 44.63 | 42.68 | 46.09 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 755.9 | 1463 | 762.1 | 1488 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.537 | 5.786 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.06667 | 135.5 | 0.0625 | 166.4 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 630.3 | 0.5 | 678.9 |
| queue: job turnaround, submitted to done, mean (s) | 60.73 | 829.3 | 66.6 | 843.1 |
| queue: jobs unfinished at the window's end | 0 | 10.3 | 0 | 11.1 |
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
| worker nodes in service, mean | 6 | 5.997 | −0.1% | −0.0110 to +0.0042 | no |
| node-hours | 2.516 | 2.518 | +0.1% | −0.0055 to +0.0086 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.8 | −0.1% | −1.2861 to +0.6706 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 271.7 | −0.2% | −1.3063 to +0.4782 | no |
| response time (ms), mean | 130.4 | 132.3 | +1.5% | +0.2961 to +3.5185 | yes: LOSS |
| response time (ms), 95th percentile | 214.6 | 220.7 | +2.8% | −0.8283 to +12.9463 | no |
| response time (ms), 99th percentile | 280 | 281.9 | +0.7% | −10.6067 to +14.5745 | no |
| time over the response line (% of samples) | 0.02317 | 0.01533 | −33.8% | −0.0484 to +0.0327 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 37.6 | +37.600 (native is 0) | +24.3880 to +50.8120 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1126 | 1181 | +4.8% | −3.3308 to +112.5574 | no |
| utilisation (used / allocatable) | 0.05961 | 0.05803 | −2.6% | −0.0022 to −0.0009 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.431 | 1.392 | −2.7% | −0.0550 to −0.0223 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06348 | +0.063 (native is 0) | +0.0573 to +0.0696 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.431 | 1.456 | +1.7% | +0.0083 to +0.0413 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 465.2 | +2.5% | +6.6652 to +16.0105 | yes, up (shown, not judged) |
| HPA replicas, mean | 1.986 | 2.05 | +3.2% | −0.0986 to +0.2251 | no |
| pods started | 0.3 | 0.2 | −33.3% | −0.8113 to +0.6113 | no |
| pod start wait, total (s) | 0.8 | 0.3 | −62.5% | −2.1259 to +1.1259 | no |
| pod start wait, mean (s) | 0.5 | 0.15 | −70.0% | −1.2429 to +0.5429 | no |
| host CPU busy, the real machine under kind (%) | 44.63 | 46.09 | +3.3% | +0.8691 to +2.0624 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1463 | 1488 | +1.7% | −26.7916 to +77.3916 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 5.786 | −3.6% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 135.5 | 166.4 | +22.8% | −3.7592 to +65.6508 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 630.3 | 678.9 | +7.7% | −77.9333 to +175.1333 | no |
| queue: job turnaround, submitted to done, mean (s) | 829.3 | 843.1 | +1.7% | −19.7775 to +47.2525 | no |
| queue: jobs unfinished at the window's end | 10.3 | 11.1 | +7.8% | −1.5313 to +3.1313 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.513 | 2.516 | +0.1% | −0.0052 to +0.0118 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 272.1 | +0.4% | −0.9390 to +3.0005 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 272.1 | +0.4% | −0.9390 to +3.0005 | no |
| response time (ms), mean | 249.9 | 130.4 | −47.8% | −222.9086 to −16.1405 | yes: GAIN |
| response time (ms), 95th percentile | 746 | 214.6 | −71.2% | −986.5669 to −76.1391 | yes: GAIN |
| response time (ms), 99th percentile | 995.5 | 280 | −71.9% | −1309.4417 to −121.7289 | yes: GAIN |
| time over the response line (% of samples) | 10.32 | 0.02317 | −99.8% | −20.8348 to +0.2506 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.6 | 0 | −100.0% | −10.1516 to −1.0484 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.07 | 1126 | +15833.1% | +893.6509 to +1345.1558 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05696 | 0.05961 | +4.7% | −0.0029 to +0.0082 | no |
| CPU used (cores), mean | 1.367 | 1.431 | +4.7% | −0.0697 to +0.1969 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.367 | 1.431 | +4.7% | −0.0697 to +0.1969 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 481 | 453.8 | −5.6% | −68.2782 to +14.0497 | no |
| HPA replicas, mean | 1.997 | 1.986 | −0.5% | −0.1376 to +0.1168 | no |
| pods started | 0 | 0.3 | +0.300 (native is 0) | −0.1828 to +0.7828 | no |
| pod start wait, total (s) | 0 | 0.8 | +0.800 (native is 0) | −0.5821 to +2.1821 | no |
| pod start wait, mean (s) | 0 | 0.5 | +0.500 (native is 0) | −0.2726 to +1.2726 | no |
| host CPU busy, the real machine under kind (%) | 39.51 | 44.63 | +12.9% | +2.0404 to +8.1911 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.9 | 1463 | +93.5% | +640.7174 to +773.2826 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.06667 | 135.5 | +203106.3% | +96.2651 to +174.5433 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 630.3 | +210000.0% | +462.9234 to +797.0766 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 60.73 | 829.3 | +1265.6% | +662.8178 to +874.3905 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 10.3 | +10.300 (native is 0) | +4.3721 to +16.2279 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.466 | −25.6% | −2.3123 to −0.7565 | yes: GAIN |
| node-hours | 2.513 | 1.873 | −25.5% | −0.9697 to −0.3106 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 271.3 | +0.1% | −0.8763 to +1.2231 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 223 | −17.7% | −73.2202 to −22.9121 | yes: GAIN |
| response time (ms), mean | 249.9 | 241.1 | −3.5% | −30.2327 to +12.6977 | no |
| response time (ms), 95th percentile | 746 | 904.7 | +21.3% | −27.9685 to +345.3525 | no |
| response time (ms), 99th percentile | 995.5 | 1217 | +22.2% | −58.0135 to +500.6709 | no |
| time over the response line (% of samples) | 10.32 | 10.58 | +2.5% | −0.8239 to +1.3459 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.6 | 7 | +25.0% | +0.1749 to +2.6251 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 147.5 | +147.500 (native is 0) | +66.8162 to +228.1838 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.07 | 9.3 | +31.5% | +0.0802 to +4.3798 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05696 | 0.07664 | +34.6% | +0.0095 to +0.0298 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.367 | 1.343 | −1.8% | −0.0590 to +0.0106 | no |
| Omni's own CPU (cores), mean | 0 | 0.07231 | +0.072 (native is 0) | +0.0666 to +0.0780 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.367 | 1.415 | +3.5% | +0.0087 to +0.0875 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 481 | 396.7 | −17.5% | −125.9141 to −42.6508 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.997 | 2.19 | +9.7% | −0.0836 to +0.4709 | no |
| pods started | 0 | 1.2 | +1.200 (native is 0) | +0.0919 to +2.3081 | yes: power given |
| pod start wait, total (s) | 0 | 3 | +3.000 (native is 0) | +0.0604 to +5.9396 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.233 | +1.233 (native is 0) | +0.2727 to +2.1940 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.51 | 42.68 | +8.0% | +2.7429 to +3.6039 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.9 | 762.1 | +0.8% | −1.7782 to +14.1782 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.537 | −41.0% | −3.5378 to −1.3879 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.06667 | 0.0625 | −6.2% | −0.0303 to +0.0219 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.5 | +66.7% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 60.73 | 66.6 | +9.7% | +0.0397 to +11.6937 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.466 | −25.6% | −2.3123 to −0.7565 | yes: GAIN |
| node-hours | 2.516 | 1.873 | −25.6% | −0.9689 to −0.3182 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.3 | −0.3% | −3.0437 to +1.3290 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 223 | −18.0% | −75.4924 to −22.7015 | yes: GAIN |
| response time (ms), mean | 130.4 | 241.1 | +84.9% | −6.9676 to +228.4817 | no |
| response time (ms), 95th percentile | 214.6 | 904.7 | +321.5% | +91.6985 to +1288.3915 | yes: LOSS |
| response time (ms), 99th percentile | 280 | 1217 | +334.7% | +123.1099 to +1750.7181 | yes: LOSS |
| time over the response line (% of samples) | 0.02317 | 10.58 | +45554.1% | +0.6483 to +20.4579 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 7 | +7.000 (native is 0) | +2.6424 to +11.3576 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 147.5 | +147.500 (native is 0) | +66.8162 to +228.1838 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1126 | 9.3 | −99.2% | −1342.2557 to −892.0909 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05961 | 0.07664 | +28.6% | +0.0107 to +0.0233 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.431 | 1.343 | −6.1% | −0.2479 to +0.0723 | no |
| Omni's own CPU (cores), mean | 0 | 0.07231 | +0.072 (native is 0) | +0.0666 to +0.0780 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.431 | 1.415 | −1.1% | −0.1796 to +0.1487 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 453.8 | 396.7 | −12.6% | −74.0001 to −40.3363 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.986 | 2.19 | +10.3% | +0.0005 to +0.4077 | yes: power given |
| pods started | 0.3 | 1.2 | +300.0% | −0.3818 to +2.1818 | no |
| pod start wait, total (s) | 0.8 | 3 | +275.0% | −1.1517 to +5.5517 | no |
| pod start wait, mean (s) | 0.5 | 1.233 | +146.7% | −0.3610 to +1.8277 | no |
| host CPU busy, the real machine under kind (%) | 44.63 | 42.68 | −4.4% | −5.3545 to +1.4699 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1463 | 762.1 | −47.9% | −768.6070 to −632.9930 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | −4.0000 to −4.0000 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 135.5 | 0.0625 | −100.0% | −174.5599 to −96.2568 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 630.3 | 0.5 | −99.9% | −797.0972 to −462.5028 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 829.3 | 66.6 | −92.0% | −865.4899 to −659.9851 | yes: GAIN |
| queue: jobs unfinished at the window's end | 10.3 | 0 | −100.0% | −16.2279 to −4.3721 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.997 | −0.1% | −0.0110 to +0.0042 | no |
| node-hours | 2.513 | 2.518 | +0.2% | −0.0064 to +0.0162 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.1 | 271.8 | +0.3% | −1.8077 to +3.2537 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.1 | 271.7 | +0.2% | −1.8631 to +3.0966 | no |
| response time (ms), mean | 249.9 | 132.3 | −47.1% | −220.2213 to −15.0132 | yes: GAIN |
| response time (ms), 95th percentile | 746 | 220.7 | −70.4% | −979.5665 to −71.0215 | yes: GAIN |
| response time (ms), 99th percentile | 995.5 | 281.9 | −71.7% | −1306.3303 to −120.8725 | yes: GAIN |
| time over the response line (% of samples) | 10.32 | 0.01533 | −99.9% | −20.8624 to +0.2625 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.6 | 0 | −100.0% | −10.1516 to −1.0484 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 37.6 | +37.600 (native is 0) | +24.3880 to +50.8120 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.07 | 1181 | +16605.6% | +956.9446 to +1391.0887 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05696 | 0.05803 | +1.9% | −0.0047 to +0.0068 | no |
| CPU used (cores), mean | 1.367 | 1.392 | +1.8% | −0.1123 to +0.1622 | no |
| Omni's own CPU (cores), mean | 0 | 0.06348 | +0.063 (native is 0) | +0.0573 to +0.0696 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.367 | 1.456 | +6.5% | −0.0431 to +0.2200 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 481 | 465.2 | −3.3% | −58.0168 to +26.4640 | no |
| HPA replicas, mean | 1.997 | 2.05 | +2.6% | −0.1855 to +0.2912 | no |
| pods started | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| pod start wait, total (s) | 0 | 0.3 | +0.300 (native is 0) | −0.3786 to +0.9786 | no |
| pod start wait, mean (s) | 0 | 0.15 | +0.150 (native is 0) | −0.1893 to +0.4893 | no |
| host CPU busy, the real machine under kind (%) | 39.51 | 46.09 | +16.7% | +3.7990 to +9.3640 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 755.9 | 1488 | +96.9% | +677.3458 to +787.2542 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 5.786 | −3.6% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.06667 | 166.4 | +249525.0% | +144.1246 to +188.5754 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 678.9 | +226200.0% | +565.4944 to +791.7056 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 60.73 | 843.1 | +1288.2% | +686.8349 to +877.8484 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 11.1 | +11.100 (native is 0) | +6.3498 to +15.8502 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*