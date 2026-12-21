# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.405 | 4.579 |
| node-hours | 2.514 | 2.512 | 1.845 | 1.92 |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.8 | 272.2 | 272.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 271.8 | 222.1 | 227.6 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 284.4 | 228.9 | 286.9 | 227.7 |
| response time (ms), 95th percentile | 919.5 | 908.4 | 1113 | 1018 |
| response time (ms), 99th percentile | 1220 | 1217 | 1458 | 1322 |
| time over the response line (% of samples) | 11.38 | 5.934 | 13.3 | 6.696 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 3.6 | 6.7 | 4.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 135.5 | 107.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 55.56 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.422 | 12.68 | 9.758 | 15.66 |
| utilisation (used / allocatable) | 0.05927 | 0.05912 | 0.08296 | 0.07811 |
| CPU used (cores), mean | 1.423 | 1.419 | 1.417 | 1.421 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07271 | 0.07581 |
| CPU used with Omni's own (cores), mean | 1.423 | 1.419 | 1.49 | 1.497 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 467 | 374.4 | 385.7 |
| HPA replicas, mean | 2.017 | 2.083 | 2.199 | 2.184 |
| pods started | 0 | 1 | 1.3 | 0.9 |
| pod start wait, total (s) | 0 | 2.5 | 3.4 | 2 |
| pod start wait, mean (s) | 0 | 1.4 | 1.283 | 0.95 |
| host CPU busy, the real machine under kind (%) | 41.39 | 41.81 | 44.72 | 45.35 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 773.4 | 783.1 | 788.8 | 796.4 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.535 | 3.362 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.7708 | 0.08333 | 0.8417 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 1.5 | 0.5 | 1.8 |
| queue: job turnaround, submitted to done, mean (s) | 79.48 | 93.34 | 93.08 | 105.5 |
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
| worker nodes in service, mean | 6 | 4.579 | −23.7% | −2.0228 to −0.8198 | yes: GAIN |
| node-hours | 2.512 | 1.92 | −23.6% | −0.8446 to −0.3403 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272.2 | +0.2% | −0.5863 to +1.4623 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 227.6 | −16.3% | −63.3332 to −25.0533 | yes: GAIN |
| response time (ms), mean | 228.9 | 227.7 | −0.5% | −33.9399 to +31.4797 | no |
| response time (ms), 95th percentile | 908.4 | 1018 | +12.1% | −53.2840 to +272.4860 | no |
| response time (ms), 99th percentile | 1217 | 1322 | +8.7% | −53.6899 to +265.6719 | no |
| time over the response line (% of samples) | 5.934 | 6.696 | +12.9% | −0.1629 to +1.6884 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 4.2 | +16.7% | −0.0911 to +1.2911 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 107.5 | +107.500 (native is 0) | +47.8384 to +167.1616 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.68 | 15.66 | +23.5% | −0.2921 to +6.2621 | no |
| utilisation (used / allocatable) | 0.05912 | 0.07811 | +32.1% | +0.0107 to +0.0273 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.419 | 1.421 | +0.2% | −0.0347 to +0.0397 | no |
| Omni's own CPU (cores), mean | 0 | 0.07581 | +0.076 (native is 0) | +0.0691 to +0.0825 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.419 | 1.497 | +5.5% | +0.0372 to +0.1194 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 467 | 385.7 | −17.4% | −117.6449 to −44.9674 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.083 | 2.184 | +4.8% | −0.1940 to +0.3943 | no |
| pods started | 1 | 0.9 | −10.0% | −1.6617 to +1.4617 | no |
| pod start wait, total (s) | 2.5 | 2 | −20.0% | −4.0566 to +3.0566 | no |
| pod start wait, mean (s) | 1.4 | 0.95 | −32.1% | −1.7930 to +0.8930 | no |
| host CPU busy, the real machine under kind (%) | 41.81 | 45.35 | +8.5% | +2.8635 to +4.2086 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.1 | 796.4 | +1.7% | −0.3266 to +26.9266 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.362 | −44.0% | −3.5526 to −1.7240 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7708 | 0.8417 | +9.2% | −0.0812 to +0.2228 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.5 | 1.8 | +20.0% | −0.6567 to +1.2567 | no |
| queue: job turnaround, submitted to done, mean (s) | 93.34 | 105.5 | +13.0% | +0.1687 to +24.1146 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.512 | −0.1% | −0.0110 to +0.0070 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 271.8 | −0.1% | −1.2989 to +0.7116 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 271.8 | −0.1% | −1.2989 to +0.7116 | no |
| response time (ms), mean | 284.4 | 228.9 | −19.5% | −89.0980 to −21.7997 | yes: GAIN |
| response time (ms), 95th percentile | 919.5 | 908.4 | −1.2% | −221.7287 to +199.4967 | no |
| response time (ms), 99th percentile | 1220 | 1217 | −0.3% | −303.1356 to +295.3428 | no |
| time over the response line (% of samples) | 11.38 | 5.934 | −47.8% | −10.2138 to −0.6712 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 3.6 | −41.9% | −5.1945 to −0.0055 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.422 | 12.68 | +50.5% | +1.5920 to +6.9180 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05927 | 0.05912 | −0.3% | −0.0011 to +0.0008 | no |
| CPU used (cores), mean | 1.423 | 1.419 | −0.3% | −0.0258 to +0.0184 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.423 | 1.419 | −0.3% | −0.0258 to +0.0184 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 467 | +0.5% | −4.7384 to +9.0874 | no |
| HPA replicas, mean | 2.017 | 2.083 | +3.3% | −0.0528 to +0.1857 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | +0.3256 to +1.6744 | yes: power given |
| pod start wait, total (s) | 0 | 2.5 | +2.500 (native is 0) | +0.5266 to +4.4734 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.4 | +1.400 (native is 0) | +0.4198 to +2.3802 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.39 | 41.81 | +1.0% | −0.3041 to +1.1456 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 773.4 | 783.1 | +1.3% | −0.4219 to +19.8219 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.7708 | +1323.1% | +0.5896 to +0.8437 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 1.5 | +400.0% | +0.7476 to +1.6524 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 79.48 | 93.34 | +17.4% | −3.5965 to +31.3131 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.405 | −26.6% | −2.5147 to −0.6762 | yes: GAIN |
| node-hours | 2.514 | 1.845 | −26.6% | −1.0524 to −0.2864 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 272.2 | +0.1% | −0.5873 to +0.9264 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 222.1 | −18.4% | −78.9968 to −21.0224 | yes: GAIN |
| response time (ms), mean | 284.4 | 286.9 | +0.9% | −33.5354 to +38.5792 | no |
| response time (ms), 95th percentile | 919.5 | 1113 | +21.0% | +19.4053 to +366.7907 | yes: LOSS |
| response time (ms), 99th percentile | 1220 | 1458 | +19.5% | +15.0291 to +460.5565 | yes: LOSS |
| time over the response line (% of samples) | 11.38 | 13.3 | +16.9% | −1.7067 to +5.5458 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 6.7 | +8.1% | −0.1952 to +1.1952 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135.5 | +135.500 (native is 0) | +55.9073 to +215.0927 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.422 | 9.758 | +15.9% | −0.9374 to +3.6108 | no |
| utilisation (used / allocatable) | 0.05927 | 0.08296 | +40.0% | +0.0109 to +0.0364 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.423 | 1.417 | −0.4% | −0.0501 to +0.0389 | no |
| Omni's own CPU (cores), mean | 0 | 0.07271 | +0.073 (native is 0) | +0.0669 to +0.0785 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.423 | 1.49 | +4.7% | +0.0200 to +0.1142 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 374.4 | −19.5% | −137.0366 to −43.9013 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.017 | 2.199 | +9.0% | −0.0768 to +0.4410 | no |
| pods started | 0 | 1.3 | +1.300 (native is 0) | +0.2856 to +2.3144 | yes: power given |
| pod start wait, total (s) | 0 | 3.4 | +3.400 (native is 0) | +0.5150 to +6.2850 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.283 | +1.283 (native is 0) | +0.2623 to +2.3043 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.39 | 44.72 | +8.0% | +2.4573 to +4.1960 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 773.4 | 788.8 | +2.0% | +0.2253 to +30.5747 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.535 | −41.1% | −3.7759 to −1.1535 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.08333 | +53.8% | −0.0235 to +0.0818 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.5 | +66.7% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 79.48 | 93.08 | +17.1% | −1.4027 to +28.6027 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.405 | −26.6% | −2.5147 to −0.6762 | yes: GAIN |
| node-hours | 2.512 | 1.845 | −26.6% | −1.0510 to −0.2838 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.8 | 272.2 | +0.2% | −0.2302 to +1.1566 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.8 | 222.1 | −18.3% | −78.6775 to −20.7544 | yes: GAIN |
| response time (ms), mean | 228.9 | 286.9 | +25.3% | −5.4694 to +121.4109 | no |
| response time (ms), 95th percentile | 908.4 | 1113 | +22.5% | −55.8695 to +464.2975 | no |
| response time (ms), 99th percentile | 1217 | 1458 | +19.9% | −87.6287 to +571.0071 | no |
| time over the response line (% of samples) | 5.934 | 13.3 | +124.1% | +0.6766 to +14.0474 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 3.6 | 6.7 | +86.1% | +0.1710 to +6.0290 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135.5 | +135.500 (native is 0) | +55.9073 to +215.0927 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.68 | 9.758 | −23.0% | −4.5734 to −1.2632 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05912 | 0.08296 | +40.3% | +0.0106 to +0.0371 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.419 | 1.417 | −0.1% | −0.0441 to +0.0402 | no |
| Omni's own CPU (cores), mean | 0 | 0.07271 | +0.073 (native is 0) | +0.0669 to +0.0785 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.419 | 1.49 | +5.0% | +0.0275 to +0.1141 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 467 | 374.4 | −19.8% | −142.6457 to −42.6413 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.083 | 2.199 | +5.6% | −0.0979 to +0.3292 | no |
| pods started | 1 | 1.3 | +30.0% | −0.9639 to +1.5639 | no |
| pod start wait, total (s) | 2.5 | 3.4 | +36.0% | −2.1056 to +3.9056 | no |
| pod start wait, mean (s) | 1.4 | 1.283 | −8.3% | −1.4968 to +1.2634 | no |
| host CPU busy, the real machine under kind (%) | 41.81 | 44.72 | +7.0% | +1.9960 to +3.8158 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 783.1 | 788.8 | +0.7% | −11.8215 to +23.2215 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.535 | −41.1% | −3.7759 to −1.1535 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.7708 | 0.08333 | −89.2% | −0.7956 to −0.5794 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.5 | 0.5 | −66.7% | −1.3372 to −0.6628 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 93.34 | 93.08 | −0.3% | −20.9183 to +20.4017 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.579 | −23.7% | −2.0228 to −0.8198 | yes: GAIN |
| node-hours | 2.514 | 1.92 | −23.6% | −0.8485 to −0.3403 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.1 | 272.2 | +0.1% | −0.7968 to +1.0854 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.1 | 227.6 | −16.4% | −63.8986 to −25.0752 | yes: GAIN |
| response time (ms), mean | 284.4 | 227.7 | −19.9% | −72.4113 to −40.9466 | yes: GAIN |
| response time (ms), 95th percentile | 919.5 | 1018 | +10.7% | −226.8519 to +423.8219 | no |
| response time (ms), 99th percentile | 1220 | 1322 | +8.4% | −272.5584 to +476.7476 | no |
| time over the response line (% of samples) | 11.38 | 6.696 | −41.1% | −8.7538 to −0.6057 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.2 | 4.2 | −32.3% | −4.2620 to +0.2620 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 107.5 | +107.500 (native is 0) | +47.8384 to +167.1616 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.422 | 15.66 | +86.0% | +2.2664 to +12.2136 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05927 | 0.07811 | +31.8% | +0.0109 to +0.0268 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.423 | 1.421 | −0.1% | −0.0399 to +0.0375 | no |
| Omni's own CPU (cores), mean | 0 | 0.07581 | +0.076 (native is 0) | +0.0691 to +0.0825 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.423 | 1.497 | +5.2% | +0.0313 to +0.1179 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 464.9 | 385.7 | −17.0% | −112.2802 to −45.9831 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.017 | 2.184 | +8.3% | −0.1177 to +0.4510 | no |
| pods started | 0 | 0.9 | +0.900 (native is 0) | −0.2410 to +2.0410 | no |
| pod start wait, total (s) | 0 | 2 | +2.000 (native is 0) | −0.3604 to +4.3604 | no |
| pod start wait, mean (s) | 0 | 0.95 | +0.950 (native is 0) | +0.0507 to +1.8493 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.39 | 45.35 | +9.6% | +2.8483 to +5.0654 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 773.4 | 796.4 | +3.0% | +4.1711 to +41.8289 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.362 | −44.0% | −3.5526 to −1.7240 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05417 | 0.8417 | +1453.8% | +0.5634 to +1.0116 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 1.8 | +500.0% | +0.3198 to +2.6802 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 79.48 | 105.5 | +32.7% | +3.4906 to +48.5094 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*