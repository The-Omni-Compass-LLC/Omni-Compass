# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 10.51 | 10.75 |
| node-hours | 5.033 | 5.031 | 4.402 | 4.507 |
| energy, parked workers still on at idle power (Wh, declared model) | 526.7 | 528 | 527.5 | 529.7 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.7 | 528 | 480.7 | 490.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 613.1 | 798.1 | 745.9 | 1029 |
| response time (ms), 95th percentile | 2255 | 3117 | 2883 | 3773 |
| response time (ms), 99th percentile | 2914 | 3940 | 3767 | 4742 |
| time over the response line (% of samples) | 24.53 | 23.54 | 28.87 | 29.64 |
| failed requests (%) | 0 | 0 | 0.1938 | 0.009009 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.6 | 15.3 | 14.1 | 16.5 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 142.7 | 58.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 18.15 | 57.16 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 13.34 | 14.97 | 14.06 |
| utilisation (used / allocatable) | 0.03536 | 0.03732 | 0.04224 | 0.04364 |
| CPU used (cores), mean | 1.697 | 1.791 | 1.775 | 1.889 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05518 | 0.04595 |
| CPU used with Omni's own (cores), mean | 1.697 | 1.791 | 1.83 | 1.935 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 767.1 | 746.9 | 661.2 | 637.2 |
| HPA replicas, mean | 4.087 | 4.109 | 4.596 | 4.206 |
| pods started | 0.3 | 0.2 | 2.9 | 1 |
| pod start wait, total (s) | 0.7 | 0.7 | 9.1 | 3 |
| pod start wait, mean (s) | 0.7 | 0.7 | 2.415 | 1.5 |
| host CPU busy, the real machine under kind (%) | 52.14 | 58.95 | 58.49 | 65.62 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 892 | 1016 | 954.7 | 1094 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 9.562 | 9.971 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1417 | 3.779 | 0.125 | 13.28 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 2.5 | 0.9 | 128.8 |
| queue: job turnaround, submitted to done, mean (s) | 202.4 | 314.5 | 256.3 | 390.1 |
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
| worker nodes in service, mean | 12 | 10.75 | −10.4% | −2.6592 to +0.1659 | no |
| node-hours | 5.031 | 4.507 | −10.4% | −1.1193 to +0.0709 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 528 | 529.7 | +0.3% | −0.0729 to +3.5527 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 528 | 490.4 | −7.1% | −82.3709 to +7.3173 | no |
| response time (ms), mean | 798.1 | 1029 | +29.0% | +107.9386 to +354.4551 | yes: LOSS |
| response time (ms), 95th percentile | 3117 | 3773 | +21.1% | +339.3173 to +973.3527 | yes: LOSS |
| response time (ms), 99th percentile | 3940 | 4742 | +20.4% | +339.5147 to +1264.0839 | yes: LOSS |
| time over the response line (% of samples) | 23.54 | 29.64 | +25.9% | +3.4294 to +8.7740 | yes: LOSS |
| failed requests (%) | 0 | 0.009009 | +0.009 (native is 0) | −0.0114 to +0.0294 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 15.3 | 16.5 | +7.8% | +0.4612 to +1.9388 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 58.9 | +58.900 (native is 0) | +18.3541 to +99.4459 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.34 | 14.06 | +5.4% | −1.2611 to +2.7078 | no |
| utilisation (used / allocatable) | 0.03732 | 0.04364 | +16.9% | +0.0020 to +0.0106 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.791 | 1.889 | +5.5% | +0.0462 to +0.1493 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04595 | +0.046 (native is 0) | +0.0364 to +0.0555 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.791 | 1.935 | +8.0% | +0.0883 to +0.1991 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 746.9 | 637.2 | −14.7% | −199.9051 to −19.5094 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.109 | 4.206 | +2.3% | −0.2029 to +0.3955 | no |
| pods started | 0.2 | 1 | +400.0% | −0.1417 to +1.7417 | no |
| pod start wait, total (s) | 0.7 | 3 | +328.6% | −0.6017 to +5.2017 | no |
| pod start wait, mean (s) | 0.7 | 1.5 | +114.3% | −0.7099 to +2.3099 | no |
| host CPU busy, the real machine under kind (%) | 58.95 | 65.62 | +11.3% | +5.1861 to +8.1400 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1016 | 1094 | +7.7% | +47.7197 to +107.8803 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.971 | −16.9% | −4.2748 to +0.2171 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 3.779 | 13.28 | +251.5% | +1.6032 to +17.4051 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.5 | 128.8 | +5052.0% | +10.6766 to +241.9234 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 314.5 | 390.1 | +24.1% | +43.7291 to +107.5376 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.033 | 5.031 | −0.0% | −0.0202 to +0.0162 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.7 | 528 | +0.2% | −0.7133 to +3.1924 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.7 | 528 | +0.2% | −0.7133 to +3.1924 | no |
| response time (ms), mean | 613.1 | 798.1 | +30.2% | +60.8095 to +309.1334 | yes: LOSS |
| response time (ms), 95th percentile | 2255 | 3117 | +38.2% | +372.9002 to +1350.3748 | yes: LOSS |
| response time (ms), 99th percentile | 2914 | 3940 | +35.2% | +613.1468 to +1437.8146 | yes: LOSS |
| time over the response line (% of samples) | 24.53 | 23.54 | −4.1% | −2.8674 to +0.8781 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.6 | 15.3 | +21.4% | +1.4361 to +3.9639 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 13.34 | −10.9% | −3.9464 to +0.6864 | no |
| utilisation (used / allocatable) | 0.03536 | 0.03732 | +5.5% | +0.0004 to +0.0035 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.697 | 1.791 | +5.5% | +0.0187 to +0.1694 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.697 | 1.791 | +5.5% | +0.0187 to +0.1694 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 767.1 | 746.9 | −2.6% | −61.3590 to +20.9106 | no |
| HPA replicas, mean | 4.087 | 4.109 | +0.5% | −0.1853 to +0.2301 | no |
| pods started | 0.3 | 0.2 | −33.3% | −0.6278 to +0.4278 | no |
| pod start wait, total (s) | 0.7 | 0.7 | ±0.0% | −1.5452 to +1.5452 | no |
| pod start wait, mean (s) | 0.7 | 0.7 | ±0.0% | −1.5452 to +1.5452 | no |
| host CPU busy, the real machine under kind (%) | 52.14 | 58.95 | +13.1% | +4.8198 to +8.8001 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 892 | 1016 | +13.9% | +66.0936 to +182.7064 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1417 | 3.779 | +2567.6% | −0.7466 to +8.0216 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 2.5 | +212.5% | +0.3919 to +3.0081 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 202.4 | 314.5 | +55.3% | +59.5242 to +164.5258 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.51 | −12.4% | −3.0789 to +0.0981 | no |
| node-hours | 5.033 | 4.402 | −12.5% | −1.2974 to +0.0361 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.7 | 527.5 | +0.2% | −1.1739 to +2.8195 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.7 | 480.7 | −8.7% | −96.8039 to +4.8037 | no |
| response time (ms), mean | 613.1 | 745.9 | +21.6% | +45.8135 to +219.6599 | yes: LOSS |
| response time (ms), 95th percentile | 2255 | 2883 | +27.8% | +308.2091 to +947.7289 | yes: LOSS |
| response time (ms), 99th percentile | 2914 | 3767 | +29.3% | +300.4171 to +1405.4495 | yes: LOSS |
| time over the response line (% of samples) | 24.53 | 28.87 | +17.7% | +2.5981 to +6.0789 | yes: LOSS |
| failed requests (%) | 0 | 0.1938 | +0.194 (native is 0) | −0.2446 to +0.6323 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.6 | 14.1 | +11.9% | +0.4744 to +2.5256 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 142.7 | +142.700 (native is 0) | +50.9335 to +234.4665 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 14.97 | −0.0% | −2.6690 to +2.6656 | no |
| utilisation (used / allocatable) | 0.03536 | 0.04224 | +19.5% | +0.0024 to +0.0114 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.697 | 1.775 | +4.6% | +0.0047 to +0.1502 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05518 | +0.055 (native is 0) | +0.0482 to +0.0621 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.697 | 1.83 | +7.8% | +0.0538 to +0.2114 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 767.1 | 661.2 | −13.8% | −177.1652 to −34.6337 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.087 | 4.596 | +12.4% | +0.1623 to +0.8550 | yes: power given |
| pods started | 0.3 | 2.9 | +866.7% | +1.0845 to +4.1155 | yes: power given |
| pod start wait, total (s) | 0.7 | 9.1 | +1200.0% | +2.9607 to +13.8393 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 2.415 | +245.0% | +0.4744 to +2.9561 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 52.14 | 58.49 | +12.2% | +4.6484 to +8.0366 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 892 | 954.7 | +7.0% | +29.2798 to +96.1202 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.562 | −20.3% | −4.7208 to −0.1561 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1417 | 0.125 | −11.8% | −0.0615 to +0.0282 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.9 | +12.5% | −0.1262 to +0.3262 | no |
| queue: job turnaround, submitted to done, mean (s) | 202.4 | 256.3 | +26.6% | +27.8670 to +79.8663 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.51 | −12.4% | −3.0789 to +0.0981 | no |
| node-hours | 5.031 | 4.402 | −12.5% | −1.3000 to +0.0427 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 528 | 527.5 | −0.1% | −1.7517 to +0.9183 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 528 | 480.7 | −8.9% | −97.5373 to +3.0581 | no |
| response time (ms), mean | 798.1 | 745.9 | −6.5% | −113.5907 to +9.1212 | no |
| response time (ms), 95th percentile | 3117 | 2883 | −7.5% | −503.8652 to +36.5282 | no |
| response time (ms), 99th percentile | 3940 | 3767 | −4.4% | −659.5178 to +314.4230 | no |
| time over the response line (% of samples) | 23.54 | 28.87 | +22.7% | +2.5003 to +8.1660 | yes: LOSS |
| failed requests (%) | 0 | 0.1938 | +0.194 (native is 0) | −0.2446 to +0.6323 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 15.3 | 14.1 | −7.8% | −1.7642 to −0.6358 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 142.7 | +142.700 (native is 0) | +50.9335 to +234.4665 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 13.34 | 14.97 | +12.2% | −1.6390 to +4.8957 | no |
| utilisation (used / allocatable) | 0.03732 | 0.04224 | +13.2% | −0.0009 to +0.0107 | no |
| CPU used (cores), mean | 1.791 | 1.775 | −0.9% | −0.0474 to +0.0141 | no |
| Omni's own CPU (cores), mean | 0 | 0.05518 | +0.055 (native is 0) | +0.0482 to +0.0621 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.791 | 1.83 | +2.2% | +0.0093 to +0.0679 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 746.9 | 661.2 | −11.5% | −193.8622 to +22.5116 | no |
| HPA replicas, mean | 4.109 | 4.596 | +11.8% | +0.1409 to +0.8316 | yes: power given |
| pods started | 0.2 | 2.9 | +1350.0% | +1.0123 to +4.3877 | yes: power given |
| pod start wait, total (s) | 0.7 | 9.1 | +1200.0% | +2.5285 to +14.2715 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 2.415 | +245.0% | −0.0243 to +3.4548 | no |
| host CPU busy, the real machine under kind (%) | 58.95 | 58.49 | −0.8% | −1.0778 to +0.1429 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1016 | 954.7 | −6.1% | −89.8820 to −33.5180 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 9.562 | −20.3% | −4.7208 to −0.1561 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 3.779 | 0.125 | −96.7% | −8.0711 to +0.7628 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.5 | 0.9 | −64.0% | −2.9572 to −0.2428 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 314.5 | 256.3 | −18.5% | −89.3246 to −26.9921 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.75 | −10.4% | −2.6592 to +0.1659 | no |
| node-hours | 5.033 | 4.507 | −10.5% | −1.1161 to +0.0636 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 526.7 | 529.7 | +0.6% | +0.8454 to +5.1134 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.7 | 490.4 | −6.9% | −81.5441 to +8.9696 | no |
| response time (ms), mean | 613.1 | 1029 | +67.9% | +182.9081 to +649.4285 | yes: LOSS |
| response time (ms), 95th percentile | 2255 | 3773 | +67.3% | +898.2303 to +2137.7147 | yes: LOSS |
| response time (ms), 99th percentile | 2914 | 4742 | +62.7% | +1146.1906 to +2508.3694 | yes: LOSS |
| time over the response line (% of samples) | 24.53 | 29.64 | +20.8% | +2.8048 to +7.4093 | yes: LOSS |
| failed requests (%) | 0 | 0.009009 | +0.009 (native is 0) | −0.0114 to +0.0294 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.6 | 16.5 | +31.0% | +2.7590 to +5.0410 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 58.9 | +58.900 (native is 0) | +18.3541 to +99.4459 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 14.97 | 14.06 | −6.1% | −2.7307 to +0.9173 | no |
| utilisation (used / allocatable) | 0.03536 | 0.04364 | +23.4% | +0.0052 to +0.0114 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.697 | 1.889 | +11.3% | +0.0934 to +0.2903 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04595 | +0.046 (native is 0) | +0.0364 to +0.0555 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.697 | 1.935 | +14.0% | +0.1307 to +0.3448 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 767.1 | 637.2 | −16.9% | −185.0112 to −74.8517 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.087 | 4.206 | +2.9% | −0.1064 to +0.3438 | no |
| pods started | 0.3 | 1 | +233.3% | −0.0578 to +1.4578 | no |
| pod start wait, total (s) | 0.7 | 3 | +328.6% | +0.0118 to +4.5882 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 1.5 | +114.3% | −0.4181 to +2.0181 | no |
| host CPU busy, the real machine under kind (%) | 52.14 | 65.62 | +25.8% | +10.2864 to +16.6596 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 892 | 1094 | +22.7% | +121.2457 to +283.1543 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 9.971 | −16.9% | −4.2748 to +0.2171 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1417 | 13.28 | +9276.5% | +3.2419 to +23.0415 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 128.8 | +16000.0% | +11.4188 to +244.5812 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 202.4 | 390.1 | +92.7% | +108.6420 to +266.6747 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*