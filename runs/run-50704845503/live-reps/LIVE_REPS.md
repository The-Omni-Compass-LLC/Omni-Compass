# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.516 | 1.516 | 1.516 | 1.51 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.9 | 159.7 | 158.9 | 159.3 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.9 | 159.7 | 158.9 | 159.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 119.4 | 124.7 | 121.5 | 125.2 |
| response time (ms), 95th percentile | 249.8 | 258.7 | 243.3 | 252.1 |
| response time (ms), 99th percentile | 357.1 | 360.7 | 349.3 | 360.3 |
| time over the response line (% of samples) | 0.2167 | 0.2297 | 0.1404 | 0.2178 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | 0.1 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 5.7 | 5.5 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.3183 | 0.245 | 0.1333 | 0.2933 |
| utilisation (used / allocatable) | 0.03675 | 0.0406 | 0.03705 | 0.04167 |
| CPU used (cores), mean | 0.882 | 0.9745 | 0.8891 | 1 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.02859 | 0.04507 |
| CPU used with Omni's own (cores), mean | 0.882 | 0.9745 | 0.9177 | 1.045 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.1 | 651.4 | 710.9 | 635.9 |
| HPA replicas, mean | 8.818 | 8.82 | 9.702 | 9.698 |
| pods started | 4.9 | 5.2 | 6.8 | 6.3 |
| pod start wait, total (s) | 5.7 | 7.3 | 10.5 | 10.2 |
| pod start wait, mean (s) | 1.172 | 1.413 | 1.513 | 1.609 |
| host CPU busy, the real machine under kind (%) | 26.75 | 30.2 | 27.94 | 32.48 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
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
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.51 | −0.4% | −0.0137 to +0.0020 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.7 | 159.3 | −0.2% | −1.1648 to +0.4210 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.7 | 159.3 | −0.2% | −1.1648 to +0.4210 | no |
| response time (ms), mean | 124.7 | 125.2 | +0.4% | −2.5943 to +3.6479 | no |
| response time (ms), 95th percentile | 258.7 | 252.1 | −2.5% | −21.8998 to +8.8358 | no |
| response time (ms), 99th percentile | 360.7 | 360.3 | −0.1% | −17.3201 to +16.4735 | no |
| time over the response line (% of samples) | 0.2297 | 0.2178 | −5.2% | −0.1116 to +0.0877 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.5 | +5.500 (native is 0) | +3.9826 to +7.0174 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.245 | 0.2933 | +19.7% | −0.3032 to +0.3999 | no |
| utilisation (used / allocatable) | 0.0406 | 0.04167 | +2.6% | +0.0005 to +0.0016 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.9745 | 1 | +2.6% | +0.0126 to +0.0387 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04507 | +0.045 (native is 0) | +0.0383 to +0.0519 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9745 | 1.045 | +7.3% | +0.0550 to +0.0865 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 651.4 | 635.9 | −2.4% | −23.8306 to −7.0741 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.82 | 9.698 | +10.0% | +0.0771 to +1.6783 | yes: power given |
| pods started | 5.2 | 6.3 | +21.2% | −0.3086 to +2.5086 | no |
| pod start wait, total (s) | 7.3 | 10.2 | +39.7% | +0.5529 to +5.2471 | yes: LOSS |
| pod start wait, mean (s) | 1.413 | 1.609 | +13.8% | +0.0036 to +0.3869 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 30.2 | 32.48 | +7.5% | +1.7557 to +2.8004 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.516 | −0.0% | −0.0110 to +0.0096 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.9 | 159.7 | +0.5% | −0.2919 to +1.8872 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.9 | 159.7 | +0.5% | −0.2919 to +1.8872 | no |
| response time (ms), mean | 119.4 | 124.7 | +4.5% | +1.9708 to +8.7136 | yes: LOSS |
| response time (ms), 95th percentile | 249.8 | 258.7 | +3.6% | −2.5715 to +20.3405 | no |
| response time (ms), 99th percentile | 357.1 | 360.7 | +1.0% | −15.7534 to +22.9556 | no |
| time over the response line (% of samples) | 0.2167 | 0.2297 | +6.0% | −0.1767 to +0.2027 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.3183 | 0.245 | −23.0% | −0.4023 to +0.2556 | no |
| utilisation (used / allocatable) | 0.03675 | 0.0406 | +10.5% | +0.0032 to +0.0045 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.882 | 0.9745 | +10.5% | +0.0763 to +0.1087 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.882 | 0.9745 | +10.5% | +0.0763 to +0.1087 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.1 | 651.4 | −8.9% | −72.2021 to −55.1332 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.818 | 8.82 | +0.0% | −0.1304 to +0.1339 | no |
| pods started | 4.9 | 5.2 | +6.1% | −0.0455 to +0.6455 | no |
| pod start wait, total (s) | 5.7 | 7.3 | +28.1% | +0.2428 to +2.9572 | yes: LOSS |
| pod start wait, mean (s) | 1.172 | 1.413 | +20.6% | −0.0584 to +0.5418 | no |
| host CPU busy, the real machine under kind (%) | 26.75 | 30.2 | +12.9% | +2.9361 to +3.9704 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.516 | −0.0% | −0.0067 to +0.0057 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.9 | 158.9 | +0.0% | −0.5946 to +0.6234 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.9 | 158.9 | +0.0% | −0.5946 to +0.6234 | no |
| response time (ms), mean | 119.4 | 121.5 | +1.8% | −1.7125 to +6.0510 | no |
| response time (ms), 95th percentile | 249.8 | 243.3 | −2.6% | −19.3114 to +6.3934 | no |
| response time (ms), 99th percentile | 357.1 | 349.3 | −2.2% | −40.4344 to +24.6894 | no |
| time over the response line (% of samples) | 0.2167 | 0.1404 | −35.2% | −0.3258 to +0.1731 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.7 | +5.700 (native is 0) | +3.7910 to +7.6090 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.3183 | 0.1333 | −58.1% | −0.4235 to +0.0535 | no |
| utilisation (used / allocatable) | 0.03675 | 0.03705 | +0.8% | −0.0005 to +0.0011 | no |
| CPU used (cores), mean | 0.882 | 0.8891 | +0.8% | −0.0113 to +0.0256 | no |
| Omni's own CPU (cores), mean | 0 | 0.02859 | +0.029 (native is 0) | +0.0244 to +0.0328 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.882 | 0.9177 | +4.1% | +0.0152 to +0.0563 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.1 | 710.9 | −0.6% | −18.3089 to +9.9753 | no |
| HPA replicas, mean | 8.818 | 9.702 | +10.0% | −0.0195 to +1.7875 | no |
| pods started | 4.9 | 6.8 | +38.8% | +0.1014 to +3.6986 | yes: power given |
| pod start wait, total (s) | 5.7 | 10.5 | +84.2% | +1.1871 to +8.4129 | yes: LOSS |
| pod start wait, mean (s) | 1.172 | 1.513 | +29.1% | +0.0547 to +0.6284 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 26.75 | 27.94 | +4.4% | +0.5807 to +1.7987 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.516 | +0.0% | −0.0089 to +0.0093 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.7 | 158.9 | −0.5% | −1.8131 to +0.2465 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.7 | 158.9 | −0.5% | −1.8131 to +0.2465 | no |
| response time (ms), mean | 124.7 | 121.5 | −2.5% | −6.6790 to +0.3332 | no |
| response time (ms), 95th percentile | 258.7 | 243.3 | −5.9% | −27.3449 to −3.3421 | yes: GAIN |
| response time (ms), 99th percentile | 360.7 | 349.3 | −3.2% | −39.4708 to +16.5236 | no |
| time over the response line (% of samples) | 0.2297 | 0.1404 | −38.9% | −0.2340 to +0.0553 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.7 | +5.700 (native is 0) | +3.7910 to +7.6090 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.245 | 0.1333 | −45.6% | −0.4167 to +0.1934 | no |
| utilisation (used / allocatable) | 0.0406 | 0.03705 | −8.8% | −0.0044 to −0.0028 | yes, down (shown, not judged) |
| CPU used (cores), mean | 0.9745 | 0.8891 | −8.8% | −0.1046 to −0.0661 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02859 | +0.029 (native is 0) | +0.0244 to +0.0328 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.9745 | 0.9177 | −5.8% | −0.0761 to −0.0374 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 651.4 | 710.9 | +9.1% | +44.5404 to +74.4614 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.82 | 9.702 | +10.0% | +0.0330 to +1.7315 | yes: power given |
| pods started | 5.2 | 6.8 | +30.8% | −0.3429 to +3.5429 | no |
| pod start wait, total (s) | 7.3 | 10.5 | +43.8% | −0.8576 to +7.2576 | no |
| pod start wait, mean (s) | 1.413 | 1.513 | +7.1% | −0.2477 to +0.4474 | no |
| host CPU busy, the real machine under kind (%) | 30.2 | 27.94 | −7.5% | −2.7790 to −1.7482 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.516 | 1.51 | −0.4% | −0.0134 to +0.0004 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.9 | 159.3 | +0.3% | −0.2798 to +1.1313 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.9 | 159.3 | +0.3% | −0.2798 to +1.1313 | no |
| response time (ms), mean | 119.4 | 125.2 | +4.9% | +1.2914 to +10.4466 | yes: LOSS |
| response time (ms), 95th percentile | 249.8 | 252.1 | +0.9% | −13.6000 to +18.3050 | no |
| response time (ms), 99th percentile | 357.1 | 360.3 | +0.9% | −30.5019 to +36.8575 | no |
| time over the response line (% of samples) | 0.2167 | 0.2178 | +0.5% | −0.1723 to +0.1744 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.5 | +5.500 (native is 0) | +3.9826 to +7.0174 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.3183 | 0.2933 | −7.9% | −0.4107 to +0.3607 | no |
| utilisation (used / allocatable) | 0.03675 | 0.04167 | +13.4% | +0.0041 to +0.0058 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.882 | 1 | +13.4% | +0.0980 to +0.1384 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04507 | +0.045 (native is 0) | +0.0383 to +0.0519 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.882 | 1.045 | +18.5% | +0.1385 to +0.1880 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 715.1 | 635.9 | −11.1% | −88.9102 to −69.3298 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.818 | 9.698 | +10.0% | +0.0433 to +1.7157 | yes: power given |
| pods started | 4.9 | 6.3 | +28.6% | +0.1749 to +2.6251 | yes: power given |
| pod start wait, total (s) | 5.7 | 10.2 | +78.9% | +2.1336 to +6.8664 | yes: LOSS |
| pod start wait, mean (s) | 1.172 | 1.609 | +37.3% | +0.1301 to +0.7438 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 26.75 | 32.48 | +21.4% | +4.8240 to +6.6387 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*