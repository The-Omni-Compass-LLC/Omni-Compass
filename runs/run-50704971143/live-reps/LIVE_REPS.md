# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.727 | 5.146 |
| node-hours | 2.511 | 2.514 | 1.983 | 2.152 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 272.2 | 272.4 | 271.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 272.2 | 232.4 | 245.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 292.9 | 325.9 | 276.4 | 300.4 |
| response time (ms), 95th percentile | 938.8 | 1251 | 1027 | 1325 |
| response time (ms), 99th percentile | 1230 | 1600 | 1369 | 1740 |
| time over the response line (% of samples) | 11.19 | 10.08 | 11.62 | 10.32 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.8 | 7 | 7.1 | 8.1 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 126.6 | 47.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 58.89 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.11 | 16.01 | 8.703 | 20.26 |
| utilisation (used / allocatable) | 0.05974 | 0.05958 | 0.07578 | 0.06956 |
| CPU used (cores), mean | 1.434 | 1.43 | 1.415 | 1.433 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07664 | 0.07826 |
| CPU used with Omni's own (cores), mean | 1.434 | 1.43 | 1.491 | 1.511 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 459.8 | 462.8 | 394.3 | 414 |
| HPA replicas, mean | 2.015 | 2.06 | 2.281 | 2.346 |
| pods started | 0 | 0.1 | 1.8 | 1.7 |
| pod start wait, total (s) | 0 | 0.2 | 4.7 | 3.5 |
| pod start wait, mean (s) | 0 | 0.2 | 1.75 | 1.395 |
| host CPU busy, the real machine under kind (%) | 41.52 | 43.93 | 44.76 | 47.28 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 770.3 | 796.2 | 777.3 | 806.4 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.714 | 4.274 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 1.042 | 0.075 | 1.221 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 2.8 | 0.3 | 3.7 |
| queue: job turnaround, submitted to done, mean (s) | 74.85 | 102.1 | 82.88 | 111.3 |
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
| worker nodes in service, mean | 6 | 5.146 | −14.2% | −1.2875 to −0.4204 | yes: GAIN |
| node-hours | 2.514 | 2.152 | −14.4% | −0.5414 to −0.1837 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 271.9 | −0.1% | −1.3359 to +0.7438 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 245.2 | −9.9% | −40.5379 to −13.6334 | yes: GAIN |
| response time (ms), mean | 325.9 | 300.4 | −7.8% | −54.2725 to +3.1147 | no |
| response time (ms), 95th percentile | 1251 | 1325 | +5.9% | −4.5674 to +152.2954 | no |
| response time (ms), 99th percentile | 1600 | 1740 | +8.8% | +56.8878 to +223.3288 | yes: LOSS |
| time over the response line (% of samples) | 10.08 | 10.32 | +2.4% | −1.6946 to +2.1689 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7 | 8.1 | +15.7% | −0.0898 to +2.2898 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 47.9 | +47.900 (native is 0) | +30.8975 to +64.9025 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.01 | 20.26 | +26.5% | −0.1238 to +8.6172 | no |
| utilisation (used / allocatable) | 0.05958 | 0.06956 | +16.8% | +0.0049 to +0.0150 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.43 | 1.433 | +0.2% | −0.0215 to +0.0280 | no |
| Omni's own CPU (cores), mean | 0 | 0.07826 | +0.078 (native is 0) | +0.0722 to +0.0843 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.43 | 1.511 | +5.7% | +0.0542 to +0.1088 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.8 | 414 | −10.6% | −74.5335 to −23.1800 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.06 | 2.346 | +13.9% | +0.0545 to +0.5182 | yes: power given |
| pods started | 0.1 | 1.7 | +1600.0% | +0.3293 to +2.8707 | yes: power given |
| pod start wait, total (s) | 0.2 | 3.5 | +1650.0% | +0.6653 to +5.9347 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.395 | +597.5% | +0.5367 to +1.8533 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 43.93 | 47.28 | +7.6% | +2.8965 to +3.7963 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 796.2 | 806.4 | +1.3% | +1.0533 to +19.3467 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.274 | −28.8% | −2.5621 to −0.8893 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1.042 | 1.221 | +17.2% | −0.3439 to +0.7022 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.8 | 3.7 | +32.1% | −3.1246 to +4.9246 | no |
| queue: job turnaround, submitted to done, mean (s) | 102.1 | 111.3 | +9.0% | +3.1124 to +15.1960 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.511 | 2.514 | +0.1% | −0.0039 to +0.0102 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 272.2 | +0.1% | −0.3789 to +1.0963 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 272.2 | +0.1% | −0.3789 to +1.0963 | no |
| response time (ms), mean | 292.9 | 325.9 | +11.3% | −5.6548 to +71.8021 | no |
| response time (ms), 95th percentile | 938.8 | 1251 | +33.2% | −5.6058 to +629.3418 | no |
| response time (ms), 99th percentile | 1230 | 1600 | +30.1% | +18.2993 to +721.1053 | yes: LOSS |
| time over the response line (% of samples) | 11.19 | 10.08 | −9.9% | −5.5525 to +3.3310 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.8 | 7 | +2.9% | −1.2226 to +1.6226 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.11 | 16.01 | +97.4% | +2.7730 to +13.0237 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05974 | 0.05958 | −0.3% | −0.0012 to +0.0009 | no |
| CPU used (cores), mean | 1.434 | 1.43 | −0.3% | −0.0293 to +0.0216 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.434 | 1.43 | −0.3% | −0.0293 to +0.0216 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 459.8 | 462.8 | +0.6% | −5.5953 to +11.5591 | no |
| HPA replicas, mean | 2.015 | 2.06 | +2.2% | −0.0861 to +0.1760 | no |
| pods started | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| pod start wait, total (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| pod start wait, mean (s) | 0 | 0.2 | +0.200 (native is 0) | −0.2524 to +0.6524 | no |
| host CPU busy, the real machine under kind (%) | 41.52 | 43.93 | +5.8% | +1.7264 to +3.0996 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 796.2 | +3.4% | +3.9627 to +47.8373 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 1.042 | +1983.3% | +0.5184 to +1.4650 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 2.8 | +600.0% | −0.5241 to +5.3241 | no |
| queue: job turnaround, submitted to done, mean (s) | 74.85 | 102.1 | +36.4% | +7.1174 to +47.4326 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.727 | −21.2% | −1.8859 to −0.6597 | yes: GAIN |
| node-hours | 2.511 | 1.983 | −21.0% | −0.7881 to −0.2686 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 272.4 | +0.2% | −0.2353 to +1.2874 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 232.4 | −14.5% | −59.2346 to −19.7842 | yes: GAIN |
| response time (ms), mean | 292.9 | 276.4 | −5.6% | −26.5383 to −6.4181 | yes: GAIN |
| response time (ms), 95th percentile | 938.8 | 1027 | +9.3% | +18.1984 to +157.2326 | yes: LOSS |
| response time (ms), 99th percentile | 1230 | 1369 | +11.3% | +8.9715 to +269.6823 | yes: LOSS |
| time over the response line (% of samples) | 11.19 | 11.62 | +3.8% | −0.4301 to +1.2887 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.8 | 7.1 | +4.4% | −1.2834 to +1.8834 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 126.6 | +126.600 (native is 0) | +58.8824 to +194.3176 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.11 | 8.703 | +7.3% | −0.9630 to +2.1497 | no |
| utilisation (used / allocatable) | 0.05974 | 0.07578 | +26.9% | +0.0076 to +0.0245 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.434 | 1.415 | −1.3% | −0.0422 to +0.0042 | no |
| Omni's own CPU (cores), mean | 0 | 0.07664 | +0.077 (native is 0) | +0.0718 to +0.0814 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.434 | 1.491 | +4.0% | +0.0333 to +0.0821 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 459.8 | 394.3 | −14.3% | −99.4203 to −31.6828 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.015 | 2.281 | +13.2% | +0.0039 to +0.5288 | yes: power given |
| pods started | 0 | 1.8 | +1.800 (native is 0) | +0.7444 to +2.8556 | yes: power given |
| pod start wait, total (s) | 0 | 4.7 | +4.700 (native is 0) | +1.6270 to +7.7730 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.75 | +1.750 (native is 0) | +0.8382 to +2.6618 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.52 | 44.76 | +7.8% | +2.8188 to +3.6704 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 777.3 | +0.9% | −0.3954 to +14.3954 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.714 | −38.1% | −3.1942 to −1.3774 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 0.075 | +50.0% | −0.0199 to +0.0699 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.3 | −25.0% | −0.3262 to +0.1262 | no |
| queue: job turnaround, submitted to done, mean (s) | 74.85 | 82.88 | +10.7% | +0.4226 to +15.6357 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.727 | −21.2% | −1.8859 to −0.6597 | yes: GAIN |
| node-hours | 2.514 | 1.983 | −21.1% | −0.7877 to −0.2753 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.2 | 272.4 | +0.1% | −0.8029 to +1.1377 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.2 | 232.4 | −14.6% | −59.2323 to −20.5038 | yes: GAIN |
| response time (ms), mean | 325.9 | 276.4 | −15.2% | −81.4569 to −17.6468 | yes: GAIN |
| response time (ms), 95th percentile | 1251 | 1027 | −17.9% | −490.3882 to +42.0832 | no |
| response time (ms), 99th percentile | 1600 | 1369 | −14.4% | −492.2027 to +31.4519 | no |
| time over the response line (% of samples) | 10.08 | 11.62 | +15.3% | −2.5368 to +5.6170 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7 | 7.1 | +1.4% | −1.9909 to +2.1909 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 126.6 | +126.600 (native is 0) | +58.8824 to +194.3176 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.01 | 8.703 | −45.6% | −12.1398 to −2.4702 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05958 | 0.07578 | +27.2% | +0.0076 to +0.0248 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.43 | 1.415 | −1.1% | −0.0386 to +0.0084 | no |
| Omni's own CPU (cores), mean | 0 | 0.07664 | +0.077 (native is 0) | +0.0718 to +0.0814 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.43 | 1.491 | +4.3% | +0.0385 to +0.0845 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 462.8 | 394.3 | −14.8% | −103.4181 to −33.6488 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.06 | 2.281 | +10.7% | −0.0715 to +0.5143 | no |
| pods started | 0.1 | 1.8 | +1700.0% | +0.5791 to +2.8209 | yes: power given |
| pod start wait, total (s) | 0.2 | 4.7 | +2250.0% | +1.2966 to +7.7034 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.75 | +775.0% | +0.5604 to +2.5396 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 43.93 | 44.76 | +1.9% | +0.3672 to +1.2961 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 796.2 | 777.3 | −2.4% | −35.1082 to −2.6918 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 3.714 | −38.1% | −3.1942 to −1.3774 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 1.042 | 0.075 | −92.8% | −1.4400 to −0.4934 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.8 | 0.3 | −89.3% | −5.6497 to +0.6497 | no |
| queue: job turnaround, submitted to done, mean (s) | 102.1 | 82.88 | −18.8% | −32.9633 to −5.5283 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.146 | −14.2% | −1.2875 to −0.4204 | yes: GAIN |
| node-hours | 2.511 | 2.152 | −14.3% | −0.5403 to −0.1784 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 271.9 | +0.0% | −0.7283 to +0.8534 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 245.2 | −9.8% | −40.5411 to −12.9129 | yes: GAIN |
| response time (ms), mean | 292.9 | 300.4 | +2.6% | −32.0342 to +47.0237 | no |
| response time (ms), 95th percentile | 938.8 | 1325 | +41.1% | +27.8828 to +743.5812 | yes: LOSS |
| response time (ms), 99th percentile | 1230 | 1740 | +41.4% | +121.7373 to +897.8839 | yes: LOSS |
| time over the response line (% of samples) | 11.19 | 10.32 | −7.8% | −5.2337 to +3.4864 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.8 | 8.1 | +19.1% | −0.4538 to +3.0538 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 47.9 | +47.900 (native is 0) | +30.8975 to +64.9025 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 8.11 | 20.26 | +149.8% | +3.3622 to +20.9278 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05974 | 0.06956 | +16.4% | +0.0053 to +0.0143 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.434 | 1.433 | −0.0% | −0.0303 to +0.0291 | no |
| Omni's own CPU (cores), mean | 0 | 0.07826 | +0.078 (native is 0) | +0.0722 to +0.0843 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.434 | 1.511 | +5.4% | +0.0435 to +0.1118 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 459.8 | 414 | −10.0% | −66.4047 to −25.3449 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.015 | 2.346 | +16.4% | +0.0784 to +0.5842 | yes: power given |
| pods started | 0 | 1.7 | +1.700 (native is 0) | +0.4361 to +2.9639 | yes: power given |
| pod start wait, total (s) | 0 | 3.5 | +3.500 (native is 0) | +0.7971 to +6.2029 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.395 | +1.395 (native is 0) | +0.6245 to +2.1655 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.52 | 47.28 | +13.9% | +4.7347 to +6.7841 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 806.4 | +4.7% | +5.9486 to +66.2514 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 4.274 | −28.8% | −2.5621 to −0.8893 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05 | 1.221 | +2341.7% | +0.5651 to +1.7765 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 3.7 | +825.0% | +0.2456 to +6.3544 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 74.85 | 111.3 | +48.7% | +11.0981 to +61.7603 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*