# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.52 | 6.255 |
| node-hours | 5.023 | 5.029 | 4.412 | 2.624 |
| energy, parked workers still on at idle power (Wh, declared model) | 526.9 | 504.9 | 529 | 505.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.9 | 504.9 | 482.6 | 324.7 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 724.2 | 126.7 | 828.7 | 75.32 |
| response time (ms), 95th percentile | 2743 | 172.2 | 3175 | 100.5 |
| response time (ms), 99th percentile | 3561 | 196.1 | 4001 | 133.3 |
| time over the response line (% of samples) | 27.45 | 0.003817 | 29.79 | 0 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 0 | 14.1 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 126.3 | 33.6 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 47.5 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.82 | 0.05333 | 17.18 | 0.24 |
| utilisation (used / allocatable) | 0.03711 | 0.006209 | 0.04365 | 0.009979 |
| CPU used (cores), mean | 1.781 | 0.298 | 1.835 | 0.25 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05985 | 0.03247 |
| CPU used with Omni's own (cores), mean | 1.781 | 0.298 | 1.894 | 0.2825 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.3 | 4114 | 638.1 | 3172 |
| HPA replicas, mean | 4.082 | 4.286 | 4.765 | 4.552 |
| pods started | 0.6 | 0.2 | 2.9 | 1.9 |
| pod start wait, total (s) | 1.2 | 0.4 | 9 | 3.5 |
| pod start wait, mean (s) | 1 | 0.4 | 2.723 | 1.43 |
| host CPU busy, the real machine under kind (%) | 54.99 | 16.48 | 61.01 | 19.36 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 931.7 | 1505 | 984.5 | 1508 |
| batch: worker machines in service after the queue finished, mean | 12 | nan | 9.399 | nan |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 1159 | 0.1458 | 1161 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 1475 | 0.7 | 1477 |
| queue: job turnaround, submitted to done, mean (s) | 241 | 1159 | 283.8 | 1161 |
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
| worker nodes in service, mean | 12 | 6.255 | −47.9% | −5.8669 to −5.6224 | yes: GAIN |
| node-hours | 5.029 | 2.624 | −47.8% | −2.4593 to −2.3509 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 504.9 | 505.5 | +0.1% | −0.8601 to +2.0318 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.9 | 324.7 | −35.7% | −184.4245 to −175.8705 | yes: GAIN |
| response time (ms), mean | 126.7 | 75.32 | −40.5% | −60.8506 to −41.8204 | yes: GAIN |
| response time (ms), 95th percentile | 172.2 | 100.5 | −41.6% | −85.4011 to −58.0119 | yes: GAIN |
| response time (ms), 99th percentile | 196.1 | 133.3 | −32.0% | −79.7951 to −45.9113 | yes: GAIN |
| time over the response line (% of samples) | 0.003817 | 0 | −100.0% | −0.0125 to +0.0048 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 33.6 | +33.600 (native is 0) | +30.8982 to +36.3018 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.24 | +350.0% | +0.0296 to +0.3437 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.006209 | 0.009979 | +60.7% | +0.0033 to +0.0043 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.298 | 0.25 | −16.1% | −0.0539 to −0.0420 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03247 | +0.032 (native is 0) | +0.0290 to +0.0360 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.298 | 0.2825 | −5.2% | −0.0222 to −0.0089 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4114 | 3172 | −22.9% | −1015.4931 to −867.1390 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.286 | 4.552 | +6.2% | +0.0457 to +0.4864 | yes: power given |
| pods started | 0.2 | 1.9 | +850.0% | +0.3076 to +3.0924 | yes: power given |
| pod start wait, total (s) | 0.4 | 3.5 | +775.0% | +0.2899 to +5.9101 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 1.43 | +257.5% | −0.1382 to +2.1982 | no |
| host CPU busy, the real machine under kind (%) | 16.48 | 19.36 | +17.5% | +2.3542 to +3.3995 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1505 | 1508 | +0.2% | −1.6945 to +6.8945 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 1159 | 1161 | +0.2% | −2.1255 to +6.5338 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1475 | 1477 | +0.1% | −2.0892 to +6.4892 | no |
| queue: job turnaround, submitted to done, mean (s) | 1159 | 1161 | +0.2% | −2.1255 to +6.5338 | no |
| queue: jobs unfinished at the window's end | 24 | 24 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.023 | 5.029 | +0.1% | −0.0100 to +0.0226 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.9 | 504.9 | −4.2% | −25.7918 to −18.2217 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.9 | 504.9 | −4.2% | −25.7918 to −18.2217 | yes: GAIN |
| response time (ms), mean | 724.2 | 126.7 | −82.5% | −878.2778 to −316.8073 | yes: GAIN |
| response time (ms), 95th percentile | 2743 | 172.2 | −93.7% | −3797.5531 to −1344.3339 | yes: GAIN |
| response time (ms), 99th percentile | 3561 | 196.1 | −94.5% | −4926.1555 to −1804.1269 | yes: GAIN |
| time over the response line (% of samples) | 27.45 | 0.003817 | −100.0% | −38.5963 to −16.2956 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 0 | −100.0% | −18.4264 to −8.3736 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.82 | 0.05333 | −99.6% | −18.4097 to −9.1170 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03711 | 0.006209 | −83.3% | −0.0349 to −0.0269 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.781 | 0.298 | −83.3% | −1.6734 to −1.2933 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.781 | 0.298 | −83.3% | −1.6734 to −1.2933 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.3 | 4114 | +465.6% | +3037.0638 to +3735.3843 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.082 | 4.286 | +5.0% | +0.0293 to +0.3795 | yes: power given |
| pods started | 0.6 | 0.2 | −66.7% | −0.9001 to +0.1001 | no |
| pod start wait, total (s) | 1.2 | 0.4 | −66.7% | −1.9583 to +0.3583 | no |
| pod start wait, mean (s) | 1 | 0.4 | −60.0% | −1.5048 to +0.3048 | no |
| host CPU busy, the real machine under kind (%) | 54.99 | 16.48 | −70.0% | −43.7864 to −33.2399 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 931.7 | 1505 | +61.6% | +469.4166 to +677.9834 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 1159 | +731813.2% | +1156.0471 to +1161.3612 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 1475 | +163800.0% | +1471.4647 to +1476.9353 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 241 | 1159 | +380.8% | +815.3064 to +1020.4019 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.52 | −12.3% | −3.0088 to +0.0498 | no |
| node-hours | 5.023 | 4.412 | −12.2% | −1.2515 to +0.0303 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.9 | 529 | +0.4% | +0.3322 to +3.9103 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.9 | 482.6 | −8.4% | −93.2400 to +4.5950 | no |
| response time (ms), mean | 724.2 | 828.7 | +14.4% | −7.1164 to +216.0510 | no |
| response time (ms), 95th percentile | 2743 | 3175 | +15.7% | +24.7065 to +837.9265 | yes: LOSS |
| response time (ms), 99th percentile | 3561 | 4001 | +12.3% | −18.2131 to +897.1635 | no |
| time over the response line (% of samples) | 27.45 | 29.79 | +8.5% | −0.7370 to +5.4186 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 14.1 | +5.2% | −0.1294 to +1.5294 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 126.3 | +126.300 (native is 0) | +26.2257 to +226.3743 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.82 | 17.18 | +24.3% | −0.0520 to +6.7687 | no |
| utilisation (used / allocatable) | 0.03711 | 0.04365 | +17.6% | +0.0019 to +0.0112 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.781 | 1.835 | +3.0% | −0.0321 to +0.1385 | no |
| Omni's own CPU (cores), mean | 0 | 0.05985 | +0.060 (native is 0) | +0.0559 to +0.0638 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.781 | 1.894 | +6.3% | +0.0248 to +0.2013 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.3 | 638.1 | −12.3% | −156.7071 to −21.7477 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.082 | 4.765 | +16.7% | +0.2748 to +1.0912 | yes: power given |
| pods started | 0.6 | 2.9 | +383.3% | +1.4706 to +3.1294 | yes: power given |
| pod start wait, total (s) | 1.2 | 9 | +650.0% | +4.5342 to +11.0658 | yes: LOSS |
| pod start wait, mean (s) | 1 | 2.723 | +172.3% | +0.6940 to +2.7527 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 54.99 | 61.01 | +10.9% | +3.9853 to +8.0579 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 931.7 | 984.5 | +5.7% | +10.2945 to +95.3055 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.399 | −21.7% | −4.8566 to −0.3451 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 0.1458 | −7.9% | −0.0408 to +0.0158 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 0.7 | −22.2% | −0.5016 to +0.1016 | no |
| queue: job turnaround, submitted to done, mean (s) | 241 | 283.8 | +17.8% | +4.2416 to +81.3751 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.52 | −12.3% | −3.0088 to +0.0498 | no |
| node-hours | 5.029 | 4.412 | −12.3% | −1.2652 to +0.0314 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 504.9 | 529 | +4.8% | +19.1525 to +29.1034 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 504.9 | 482.6 | −4.4% | −74.7742 to +30.1426 | no |
| response time (ms), mean | 126.7 | 828.7 | +554.3% | +327.6947 to +1076.3250 | yes: LOSS |
| response time (ms), 95th percentile | 172.2 | 3175 | +1743.1% | +1483.7559 to +4520.7641 | yes: LOSS |
| response time (ms), 99th percentile | 196.1 | 4001 | +1939.8% | +1961.3926 to +5647.8402 | yes: LOSS |
| time over the response line (% of samples) | 0.003817 | 29.79 | +780412.8% | +17.4538 to +42.1197 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 14.1 | +14.100 (native is 0) | +8.4833 to +19.7167 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 126.3 | +126.300 (native is 0) | +26.2257 to +226.3743 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 17.18 | +32103.1% | +11.6857 to +22.5576 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.006209 | 0.04365 | +603.1% | +0.0349 to +0.0400 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.298 | 1.835 | +515.6% | +1.2750 to +1.7981 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05985 | +0.060 (native is 0) | +0.0559 to +0.0638 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.298 | 1.894 | +535.7% | +1.3322 to +1.8605 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 4114 | 638.1 | −84.5% | −3882.9109 to −3067.9921 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.286 | 4.765 | +11.2% | +0.1262 to +0.8310 | yes: power given |
| pods started | 0.2 | 2.9 | +1350.0% | +1.6856 to +3.7144 | yes: power given |
| pod start wait, total (s) | 0.4 | 9 | +2150.0% | +5.1579 to +12.0421 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 2.723 | +580.8% | +1.4909 to +3.1558 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 16.48 | 61.01 | +270.2% | +37.7404 to +51.3291 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1505 | 984.5 | −34.6% | −661.8393 to −379.9607 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1159 | 0.1458 | −100.0% | −1161.3753 to −1156.0580 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1475 | 0.7 | −100.0% | −1477.1018 to −1471.6982 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 1159 | 283.8 | −75.5% | −1008.3625 to −741.7291 | yes: GAIN |
| queue: jobs unfinished at the window's end | 24 | 0 | −100.0% | −24.0000 to −24.0000 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 6.255 | −47.9% | −5.8669 to −5.6224 | yes: GAIN |
| node-hours | 5.023 | 2.624 | −47.8% | −2.4526 to −2.3449 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.9 | 505.5 | −4.1% | −24.2057 to −18.6360 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.9 | 324.7 | −38.4% | −206.3573 to −197.9511 | yes: GAIN |
| response time (ms), mean | 724.2 | 75.32 | −89.6% | −937.5479 to −360.2082 | yes: GAIN |
| response time (ms), 95th percentile | 2743 | 100.5 | −96.3% | −3875.4333 to −1409.8667 | yes: GAIN |
| response time (ms), 99th percentile | 3561 | 133.3 | −96.3% | −4987.9924 to −1867.9964 | yes: GAIN |
| time over the response line (% of samples) | 27.45 | 0 | −100.0% | −38.6021 to −16.2974 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 13.4 | 0 | −100.0% | −18.4264 to −8.3736 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 33.6 | +33.600 (native is 0) | +30.8982 to +36.3018 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.82 | 0.24 | −98.3% | −18.1798 to −8.9736 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.03711 | 0.009979 | −73.1% | −0.0307 to −0.0236 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.781 | 0.25 | −86.0% | −1.7216 to −1.3410 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03247 | +0.032 (native is 0) | +0.0290 to +0.0360 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.781 | 0.2825 | −84.1% | −1.6858 to −1.3119 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 727.3 | 3172 | +336.2% | +2138.8174 to +2750.9987 | yes, up (shown, not judged) |
| HPA replicas, mean | 4.082 | 4.552 | +11.5% | +0.2659 to +0.6750 | yes: power given |
| pods started | 0.6 | 1.9 | +216.7% | +0.3433 to +2.2567 | yes: power given |
| pod start wait, total (s) | 1.2 | 3.5 | +191.7% | +0.4515 to +4.1485 | yes: LOSS |
| pod start wait, mean (s) | 1 | 1.43 | +43.0% | −0.6900 to +1.5500 | no |
| host CPU busy, the real machine under kind (%) | 54.99 | 19.36 | −64.8% | −40.5687 to −30.7038 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 931.7 | 1508 | +61.9% | +473.1088 to +679.4912 | yes: LOSS |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1583 | 1161 | +733205.3% | +1157.9674 to +1163.8493 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.9 | 1477 | +164044.4% | +1473.4759 to +1479.3241 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 241 | 1161 | +381.8% | +818.8712 to +1021.2454 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 24 | +24.000 (native is 0) | +24.0000 to +24.0000 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*