# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.08 | 10.77 |
| node-hours | 5.038 | 5.034 | 4.224 | 4.505 |
| energy, parked workers still on at idle power (Wh, declared model) | 526.3 | 527.3 | 526.2 | 527.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.3 | 527.3 | 465.9 | 489.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 489.7 | 765.9 | 546.9 | 930.3 |
| response time (ms), 95th percentile | 1733 | 2480 | 2075 | 3044 |
| response time (ms), 99th percentile | 2263 | 3082 | 2696 | 3863 |
| time over the response line (% of samples) | 21.59 | 31.79 | 24.38 | 37.34 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.8 | 14.3 | 12.5 | 16.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 152.5 | 116.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 35.83 | 16.9 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.12 | 13.72 | 12.82 | 18.31 |
| utilisation (used / allocatable) | 0.03401 | 0.03629 | 0.04163 | 0.04264 |
| CPU used (cores), mean | 1.633 | 1.742 | 1.669 | 1.848 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05362 | 0.05437 |
| CPU used with Omni's own (cores), mean | 1.633 | 1.742 | 1.723 | 1.902 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 792 | 758.7 | 679.2 | 647.5 |
| HPA replicas, mean | 4.091 | 4.03 | 4.435 | 4.506 |
| pods started | 0 | 0.1 | 2.4 | 2.1 |
| pod start wait, total (s) | 0 | 0.2 | 7.3 | 6.6 |
| pod start wait, mean (s) | 0 | 0.2 | 1.876 | 2.121 |
| host CPU busy, the real machine under kind (%) | 50.16 | 57.11 | 55.77 | 64.5 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 855.4 | 982.2 | 896.5 | 1053 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 8.581 | 9.142 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 2.892 | 0.1125 | 14.67 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1.7 | 0.7 | 80.2 |
| queue: job turnaround, submitted to done, mean (s) | 165.2 | 258.2 | 200.1 | 325 |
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
| worker nodes in service, mean | 12 | 10.77 | −10.2% | −2.3168 to −0.1425 | yes: GAIN |
| node-hours | 5.034 | 4.505 | −10.5% | −0.9801 to −0.0764 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 527.3 | 527.9 | +0.1% | −1.1402 to +2.2868 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 527.3 | 489.2 | −7.2% | −71.6933 to −4.4477 | yes: GAIN |
| response time (ms), mean | 765.9 | 930.3 | +21.5% | +80.9137 to +247.9413 | yes: LOSS |
| response time (ms), 95th percentile | 2480 | 3044 | +22.7% | +132.3164 to +995.5976 | yes: LOSS |
| response time (ms), 99th percentile | 3082 | 3863 | +25.3% | +227.3964 to +1332.8594 | yes: LOSS |
| time over the response line (% of samples) | 31.79 | 37.34 | +17.5% | +2.3422 to +8.7620 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.3 | 16.5 | +15.4% | +0.4221 to +3.9779 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 116.3 | +116.300 (native is 0) | +30.1887 to +202.4113 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.72 | 18.31 | +33.4% | +1.8562 to +7.3138 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03629 | 0.04264 | +17.5% | +0.0027 to +0.0100 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.742 | 1.848 | +6.1% | +0.0565 to +0.1557 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05437 | +0.054 (native is 0) | +0.0488 to +0.0599 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.742 | 1.902 | +9.2% | +0.1146 to +0.2063 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 758.7 | 647.5 | −14.7% | −190.3721 to −32.0119 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.03 | 4.506 | +11.8% | +0.2220 to +0.7300 | yes: power given |
| pods started | 0.1 | 2.1 | +2000.0% | +0.4920 to +3.5080 | yes: power given |
| pod start wait, total (s) | 0.2 | 6.6 | +3200.0% | +0.9191 to +11.8809 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.121 | +960.7% | +0.7502 to +3.0926 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 57.11 | 64.5 | +13.0% | +6.3893 to +8.4039 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 982.2 | 1053 | +7.2% | +34.4515 to +107.7485 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.142 | −23.8% | −4.9116 to −0.8052 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 2.892 | 14.67 | +407.2% | −6.1872 to +29.7372 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 80.2 | +4617.6% | −42.5832 to +199.5832 | no |
| queue: job turnaround, submitted to done, mean (s) | 258.2 | 325 | +25.8% | +29.5365 to +103.9051 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 5.038 | 5.034 | −0.1% | −0.0196 to +0.0116 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.3 | 527.3 | +0.2% | −1.1242 to +3.0656 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.3 | 527.3 | +0.2% | −1.1242 to +3.0656 | no |
| response time (ms), mean | 489.7 | 765.9 | +56.4% | +105.1200 to +447.1717 | yes: LOSS |
| response time (ms), 95th percentile | 1733 | 2480 | +43.1% | +396.8648 to +1097.4182 | yes: LOSS |
| response time (ms), 99th percentile | 2263 | 3082 | +36.2% | +482.4560 to +1156.3634 | yes: LOSS |
| time over the response line (% of samples) | 21.59 | 31.79 | +47.2% | +6.2325 to +14.1619 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.8 | 14.3 | +21.2% | +1.5315 to +3.4685 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.12 | 13.72 | +13.2% | −0.7195 to +3.9262 | no |
| utilisation (used / allocatable) | 0.03401 | 0.03629 | +6.7% | +0.0007 to +0.0038 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.633 | 1.742 | +6.7% | +0.0344 to +0.1841 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.633 | 1.742 | +6.7% | +0.0344 to +0.1841 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 792 | 758.7 | −4.2% | −67.1581 to +0.4769 | no |
| HPA replicas, mean | 4.091 | 4.03 | −1.5% | −0.2260 to +0.1038 | no |
| pods started | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| pod start wait, mean (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| host CPU busy, the real machine under kind (%) | 50.16 | 57.11 | +13.9% | +4.7586 to +9.1363 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 855.4 | 982.2 | +14.8% | +56.4410 to +197.1590 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 2.892 | +2470.4% | −2.6095 to +8.1679 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 1.7 | +183.3% | +0.2436 to +1.9564 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 165.2 | 258.2 | +56.4% | +44.0450 to +142.0967 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.08 | −16.0% | −3.4363 to −0.4026 | yes: GAIN |
| node-hours | 5.038 | 4.224 | −16.1% | −1.4515 to −0.1750 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.3 | 526.2 | −0.0% | −2.2963 to +2.0857 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.3 | 465.9 | −11.5% | −108.8496 to −12.0485 | yes: GAIN |
| response time (ms), mean | 489.7 | 546.9 | +11.7% | −26.5378 to +140.8401 | no |
| response time (ms), 95th percentile | 1733 | 2075 | +19.7% | +64.9261 to +618.5669 | yes: LOSS |
| response time (ms), 99th percentile | 2263 | 2696 | +19.2% | +141.1232 to +725.6160 | yes: LOSS |
| time over the response line (% of samples) | 21.59 | 24.38 | +12.9% | +0.6342 to +4.9404 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.8 | 12.5 | +5.9% | +0.2172 to +1.1828 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 152.5 | +152.500 (native is 0) | +72.4032 to +232.5968 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.12 | 12.82 | +5.7% | −2.1741 to +3.5641 | no |
| utilisation (used / allocatable) | 0.03401 | 0.04163 | +22.4% | +0.0028 to +0.0125 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.633 | 1.669 | +2.2% | −0.0245 to +0.0975 | no |
| Omni's own CPU (cores), mean | 0 | 0.05362 | +0.054 (native is 0) | +0.0484 to +0.0589 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.633 | 1.723 | +5.5% | +0.0246 to +0.1556 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 792 | 679.2 | −14.2% | −185.1480 to −40.4650 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.091 | 4.435 | +8.4% | −0.0191 to +0.7084 | no |
| pods started | 0 | 2.4 | +2.400 (native is 0) | +0.7412 to +4.0588 | yes: power given |
| pod start wait, total (s) | 0 | 7.3 | +7.300 (native is 0) | +1.2487 to +13.3513 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.876 | +1.876 (native is 0) | +0.7894 to +2.9630 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 50.16 | 55.77 | +11.2% | +4.2515 to +6.9715 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 855.4 | 896.5 | +4.8% | +9.2665 to +72.9335 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.581 | −28.5% | −5.6202 to −1.2171 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.1125 | 0.0% | raw −0.0444 to +0.0444 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 0.7 | +16.7% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 165.2 | 200.1 | +21.2% | +11.0971 to +58.7945 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.08 | −16.0% | −3.4363 to −0.4026 | yes: GAIN |
| node-hours | 5.034 | 4.224 | −16.1% | −1.4439 to −0.1746 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 527.3 | 526.2 | −0.2% | −2.9271 to +0.7751 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 527.3 | 465.9 | −11.6% | −108.5151 to −14.3244 | yes: GAIN |
| response time (ms), mean | 765.9 | 546.9 | −28.6% | −333.5459 to −104.4434 | yes: GAIN |
| response time (ms), 95th percentile | 2480 | 2075 | −16.3% | −644.4425 to −166.3475 | yes: GAIN |
| response time (ms), 99th percentile | 3082 | 2696 | −12.5% | −674.4204 to −97.6598 | yes: GAIN |
| time over the response line (% of samples) | 31.79 | 24.38 | −23.3% | −11.1921 to −3.6277 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 14.3 | 12.5 | −12.6% | −2.7417 to −0.8583 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 152.5 | +152.500 (native is 0) | +72.4032 to +232.5968 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.72 | 12.82 | −6.6% | −2.9853 to +1.1687 | no |
| utilisation (used / allocatable) | 0.03629 | 0.04163 | +14.7% | −0.0007 to +0.0114 | no |
| CPU used (cores), mean | 1.742 | 1.669 | −4.2% | −0.1121 to −0.0334 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05362 | +0.054 (native is 0) | +0.0484 to +0.0589 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.742 | 1.723 | −1.1% | −0.0598 to +0.0215 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 758.7 | 679.2 | −10.5% | −181.6802 to +22.7483 | no |
| HPA replicas, mean | 4.03 | 4.435 | +10.1% | +0.0179 to +0.7937 | yes: power given |
| pods started | 0.1 | 2.4 | +2300.0% | +0.5462 to +4.0538 | yes: power given |
| pod start wait, total (s) | 0.2 | 7.3 | +3550.0% | +0.8965 to +13.3035 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.876 | +838.1% | +0.3299 to +3.0225 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 57.11 | 55.77 | −2.3% | −3.0300 to +0.3581 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 982.2 | 896.5 | −8.7% | −134.7750 to −36.6250 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 8.581 | −28.5% | −5.6202 to −1.2171 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 2.892 | 0.1125 | −96.1% | −8.1365 to +2.5782 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.7 | 0.7 | −58.8% | −1.8921 to −0.1079 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 258.2 | 200.1 | −22.5% | −91.7365 to −24.5135 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.77 | −10.2% | −2.3168 to −0.1425 | yes: GAIN |
| node-hours | 5.038 | 4.505 | −10.6% | −0.9866 to −0.0779 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.3 | 527.9 | +0.3% | −0.3454 to +3.4334 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.3 | 489.2 | −7.0% | −71.8680 to −2.3315 | yes: GAIN |
| response time (ms), mean | 489.7 | 930.3 | +90.0% | +251.3866 to +629.7602 | yes: LOSS |
| response time (ms), 95th percentile | 1733 | 3044 | +75.7% | +883.8627 to +1738.3343 | yes: LOSS |
| response time (ms), 99th percentile | 2263 | 3863 | +70.7% | +981.5731 to +2217.5021 | yes: LOSS |
| time over the response line (% of samples) | 21.59 | 37.34 | +72.9% | +11.4786 to +20.0199 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.8 | 16.5 | +39.8% | +2.1531 to +7.2469 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 116.3 | +116.300 (native is 0) | +30.1887 to +202.4113 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.12 | 18.31 | +51.1% | +3.7378 to +8.6389 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03401 | 0.04264 | +25.4% | +0.0060 to +0.0112 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.633 | 1.848 | +13.2% | +0.1451 to +0.2855 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05437 | +0.054 (native is 0) | +0.0488 to +0.0599 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.633 | 1.902 | +16.5% | +0.1977 to +0.3416 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 792 | 647.5 | −18.2% | −196.8599 to −92.2054 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.091 | 4.506 | +10.1% | +0.0977 to +0.7320 | yes: power given |
| pods started | 0 | 2.1 | +2.100 (native is 0) | +0.6129 to +3.5871 | yes: power given |
| pod start wait, total (s) | 0 | 6.6 | +6.600 (native is 0) | +1.1712 to +12.0288 | yes: LOSS |
| pod start wait, mean (s) | 0 | 2.121 | +2.121 (native is 0) | +1.0020 to +3.2408 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 50.16 | 64.5 | +28.6% | +12.5493 to +16.1387 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 855.4 | 1053 | +23.1% | +135.4749 to +260.3251 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.142 | −23.8% | −4.9116 to −0.8052 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 14.67 | +12937.0% | −4.6829 to +33.7912 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.6 | 80.2 | +13266.7% | −42.1126 to +201.3126 | no |
| queue: job turnaround, submitted to done, mean (s) | 165.2 | 325 | +96.8% | +110.3546 to +209.2287 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*