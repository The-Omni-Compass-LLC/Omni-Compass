# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.372 | 5.981 |
| node-hours | 2.515 | 2.516 | 1.832 | 2.507 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.9 | 271.3 | 271.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 271.9 | 220.1 | 270.9 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 234.4 | 120.3 | 232.4 | 124.4 |
| response time (ms), 95th percentile | 712.4 | 197.5 | 838.7 | 210.7 |
| response time (ms), 99th percentile | 975.2 | 258.2 | 1133 | 269.8 |
| time over the response line (% of samples) | 9.571 | 0 | 11.33 | 0.02317 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.3 | 0 | 6.8 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 135 | 35.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 95.83 | nan |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 1183 | 8.962 | 1193 |
| utilisation (used / allocatable) | 0.05719 | 0.05879 | 0.07761 | 0.05799 |
| CPU used (cores), mean | 1.372 | 1.411 | 1.343 | 1.388 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.0744 | 0.06594 |
| CPU used with Omni's own (cores), mean | 1.372 | 1.411 | 1.417 | 1.454 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 479.8 | 460.1 | 394.1 | 466.2 |
| HPA replicas, mean | 2.008 | 2.083 | 2.203 | 2.032 |
| pods started | 0.1 | 0.1 | 1.2 | 0.5 |
| pod start wait, total (s) | 0.3 | 0.3 | 3.3 | 1.4 |
| pod start wait, mean (s) | 0.3 | 0.3 | 1.067 | 0.5333 |
| host CPU busy, the real machine under kind (%) | 39.89 | 44.42 | 43.08 | 46.44 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 754.4 | 1480 | 764.3 | 1480 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.192 | 5 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 145.8 | 0.02917 | 150.2 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 641.7 | 0.1 | 649.3 |
| queue: job turnaround, submitted to done, mean (s) | 60.03 | 871.8 | 70.12 | 879 |
| queue: jobs unfinished at the window's end | 0 | 12.3 | 0 | 12 |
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
| worker nodes in service, mean | 6 | 5.981 | −0.3% | −0.0635 to +0.0246 | no |
| node-hours | 2.516 | 2.507 | −0.3% | −0.0269 to +0.0096 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 271.5 | −0.1% | −1.6984 to +0.9296 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 270.9 | −0.4% | −2.6999 to +0.7060 | no |
| response time (ms), mean | 120.3 | 124.4 | +3.4% | +0.9483 to +7.3280 | yes: LOSS |
| response time (ms), 95th percentile | 197.5 | 210.7 | +6.7% | +3.0319 to +23.3781 | yes: LOSS |
| response time (ms), 99th percentile | 258.2 | 269.8 | +4.5% | −2.0654 to +25.2700 | no |
| time over the response line (% of samples) | 0 | 0.02317 | +0.023 (native is 0) | −0.0035 to +0.0498 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 35.9 | +35.900 (native is 0) | +8.0398 to +63.7602 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1183 | 1193 | +0.9% | −58.6577 to +78.9010 | no |
| utilisation (used / allocatable) | 0.05879 | 0.05799 | −1.3% | −0.0017 to +0.0001 | no |
| CPU used (cores), mean | 1.411 | 1.388 | −1.6% | −0.0437 to −0.0027 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06594 | +0.066 (native is 0) | +0.0602 to +0.0716 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.411 | 1.454 | +3.0% | +0.0200 to +0.0655 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 460.1 | 466.2 | +1.3% | −0.3190 to +12.6300 | no |
| HPA replicas, mean | 2.083 | 2.032 | −2.4% | −0.3064 to +0.2060 | no |
| pods started | 0.1 | 0.5 | +400.0% | −0.4396 to +1.2396 | no |
| pod start wait, total (s) | 0.3 | 1.4 | +366.7% | −1.4335 to +3.6335 | no |
| pod start wait, mean (s) | 0.3 | 0.5333 | +77.8% | −0.9242 to +1.3908 | no |
| host CPU busy, the real machine under kind (%) | 44.42 | 46.44 | +4.6% | +1.4822 to +2.5695 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1480 | 1480 | +0.0% | −6.2215 to +6.4215 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 5 | −16.7% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 145.8 | 150.2 | +3.1% | −33.6528 to +42.5862 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 641.7 | 649.3 | +1.2% | −172.6250 to +187.8250 | no |
| queue: job turnaround, submitted to done, mean (s) | 871.8 | 879 | +0.8% | −53.9651 to +68.2901 | no |
| queue: jobs unfinished at the window's end | 12.3 | 12 | −2.4% | −2.7327 to +2.1327 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.515 | 2.516 | +0.1% | −0.0083 to +0.0113 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.9 | +0.2% | −1.2437 to +2.2536 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 271.9 | +0.2% | −1.2437 to +2.2536 | no |
| response time (ms), mean | 234.4 | 120.3 | −48.7% | −207.8158 to −20.4722 | yes: GAIN |
| response time (ms), 95th percentile | 712.4 | 197.5 | −72.3% | −935.2735 to −94.4055 | yes: GAIN |
| response time (ms), 99th percentile | 975.2 | 258.2 | −73.5% | −1295.0768 to −138.7450 | yes: GAIN |
| time over the response line (% of samples) | 9.571 | 0 | −100.0% | −19.6748 to +0.5323 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.3 | 0 | −100.0% | −9.7358 to −0.8642 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 1183 | +15533.2% | +962.8995 to +1387.7972 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05719 | 0.05879 | +2.8% | −0.0033 to +0.0065 | no |
| CPU used (cores), mean | 1.372 | 1.411 | +2.8% | −0.0803 to +0.1571 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.372 | 1.411 | +2.8% | −0.0803 to +0.1571 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 479.8 | 460.1 | −4.1% | −57.2264 to +17.7835 | no |
| HPA replicas, mean | 2.008 | 2.083 | +3.7% | −0.1874 to +0.3362 | no |
| pods started | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| pod start wait, total (s) | 0.3 | 0.3 | ±0.0% | −1.0116 to +1.0116 | no |
| pod start wait, mean (s) | 0.3 | 0.3 | ±0.0% | −1.0116 to +1.0116 | no |
| host CPU busy, the real machine under kind (%) | 39.89 | 44.42 | +11.4% | +1.7413 to +7.3169 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 754.4 | 1480 | +96.2% | +656.2658 to +794.5342 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 145.8 | +349750.0% | +114.1393 to +177.3190 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 641.7 | +213800.0% | +511.3376 to +771.4624 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 60.03 | 871.8 | +1352.2% | +696.7971 to +926.7612 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 12.3 | +12.300 (native is 0) | +7.7503 to +16.8497 | yes: LOSS |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.372 | −27.1% | −2.2951 to −0.9604 | yes: GAIN |
| node-hours | 2.515 | 1.832 | −27.1% | −0.9600 to −0.4042 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.3 | −0.0% | −1.2583 to +1.0870 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 220.1 | −18.9% | −72.4242 to −30.1138 | yes: GAIN |
| response time (ms), mean | 234.4 | 232.4 | −0.8% | −22.4063 to +18.4345 | no |
| response time (ms), 95th percentile | 712.4 | 838.7 | +17.7% | +12.3041 to +240.2529 | yes: LOSS |
| response time (ms), 99th percentile | 975.2 | 1133 | +16.1% | +38.1357 to +276.7027 | yes: LOSS |
| time over the response line (% of samples) | 9.571 | 11.33 | +18.4% | −0.6114 to +4.1350 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.3 | 6.8 | +28.3% | −0.5302 to +3.5302 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135 | +135.000 (native is 0) | +55.4839 to +214.5161 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 8.962 | +18.4% | −0.8381 to +3.6281 | no |
| utilisation (used / allocatable) | 0.05719 | 0.07761 | +35.7% | +0.0119 to +0.0290 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.372 | 1.343 | −2.2% | −0.0685 to +0.0088 | no |
| Omni's own CPU (cores), mean | 0 | 0.0744 | +0.074 (native is 0) | +0.0683 to +0.0805 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.372 | 1.417 | +3.2% | +0.0017 to +0.0874 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 479.8 | 394.1 | −17.9% | −122.0706 to −49.3527 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.008 | 2.203 | +9.7% | −0.0642 to +0.4536 | no |
| pods started | 0.1 | 1.2 | +1100.0% | −0.1367 to +2.3367 | no |
| pod start wait, total (s) | 0.3 | 3.3 | +1000.0% | −0.5686 to +6.5686 | no |
| pod start wait, mean (s) | 0.3 | 1.067 | +255.6% | −0.5870 to +2.1204 | no |
| host CPU busy, the real machine under kind (%) | 39.89 | 43.08 | +8.0% | +2.7209 to +3.6502 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 754.4 | 764.3 | +1.3% | +0.7866 to +19.0134 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.192 | −46.8% | −3.7355 to −1.8805 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.02917 | −30.0% | −0.0441 to +0.0191 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.1 | −66.7% | −0.5016 to +0.1016 | no |
| queue: job turnaround, submitted to done, mean (s) | 60.03 | 70.12 | +16.8% | +0.4028 to +19.7805 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.372 | −27.1% | −2.2951 to −0.9604 | yes: GAIN |
| node-hours | 2.516 | 1.832 | −27.2% | −0.9618 to −0.4054 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.9 | 271.3 | −0.2% | −2.7894 to +1.6081 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.9 | 220.1 | −19.0% | −74.5141 to −29.0338 | yes: GAIN |
| response time (ms), mean | 120.3 | 232.4 | +93.3% | +7.5508 to +216.7654 | yes: LOSS |
| response time (ms), 95th percentile | 197.5 | 838.7 | +324.5% | +156.0921 to +1126.1439 | yes: LOSS |
| response time (ms), 99th percentile | 258.2 | 1133 | +338.6% | +209.3433 to +1539.3169 | yes: LOSS |
| time over the response line (% of samples) | 0 | 11.33 | +11.333 (native is 0) | +1.0257 to +21.6404 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 6.8 | +6.800 (native is 0) | +2.3674 to +11.2326 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 135 | +135.000 (native is 0) | +55.4839 to +214.5161 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 1183 | 8.962 | −99.2% | −1385.4375 to −962.4692 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05879 | 0.07761 | +32.0% | +0.0127 to +0.0250 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.411 | 1.343 | −4.8% | −0.2160 to +0.0796 | no |
| Omni's own CPU (cores), mean | 0 | 0.0744 | +0.074 (native is 0) | +0.0683 to +0.0805 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.411 | 1.417 | +0.4% | −0.1444 to +0.1568 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 460.1 | 394.1 | −14.3% | −85.9315 to −46.0489 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.083 | 2.203 | +5.8% | −0.1719 to +0.4125 | no |
| pods started | 0.1 | 1.2 | +1100.0% | −0.1367 to +2.3367 | no |
| pod start wait, total (s) | 0.3 | 3.3 | +1000.0% | −0.5686 to +6.5686 | no |
| pod start wait, mean (s) | 0.3 | 1.067 | +255.6% | −0.5870 to +2.1204 | no |
| host CPU busy, the real machine under kind (%) | 44.42 | 43.08 | −3.0% | −4.4238 to +1.7366 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 1480 | 764.3 | −48.4% | −784.5149 to −646.4851 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 2 | −66.7% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 145.8 | 0.02917 | −100.0% | −177.3273 to −114.1561 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 641.7 | 0.1 | −100.0% | −771.7183 to −511.4817 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 871.8 | 70.12 | −92.0% | −913.7756 to −689.5994 | yes: GAIN |
| queue: jobs unfinished at the window's end | 12.3 | 0 | −100.0% | −16.8497 to −7.7503 | yes: GAIN |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 5.981 | −0.3% | −0.0635 to +0.0246 | no |
| node-hours | 2.515 | 2.507 | −0.3% | −0.0274 to +0.0130 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.4 | 271.5 | +0.0% | −2.1249 to +2.3660 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.4 | 270.9 | −0.2% | −2.8118 to +1.8279 | no |
| response time (ms), mean | 234.4 | 124.4 | −46.9% | −202.6620 to −17.3498 | yes: GAIN |
| response time (ms), 95th percentile | 712.4 | 210.7 | −70.4% | −919.1532 to −84.1158 | yes: GAIN |
| response time (ms), 99th percentile | 975.2 | 269.8 | −72.3% | −1271.6151 to −139.0021 | yes: GAIN |
| time over the response line (% of samples) | 9.571 | 0.02317 | −99.8% | −19.6250 to +0.5289 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.3 | 0 | −100.0% | −9.7358 to −0.8642 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 35.9 | +35.900 (native is 0) | +8.0398 to +63.7602 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 1193 | +15667.0% | +973.9932 to +1396.9468 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05719 | 0.05799 | +1.4% | −0.0045 to +0.0061 | no |
| CPU used (cores), mean | 1.372 | 1.388 | +1.1% | −0.1088 to +0.1392 | no |
| Omni's own CPU (cores), mean | 0 | 0.06594 | +0.066 (native is 0) | +0.0602 to +0.0716 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.372 | 1.454 | +5.9% | −0.0392 to +0.2014 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 479.8 | 466.2 | −2.8% | −54.1073 to +26.9753 | no |
| HPA replicas, mean | 2.008 | 2.032 | +1.2% | −0.2169 to +0.2653 | no |
| pods started | 0.1 | 0.5 | +400.0% | −0.4396 to +1.2396 | no |
| pod start wait, total (s) | 0.3 | 1.4 | +366.7% | −1.4335 to +3.6335 | no |
| pod start wait, mean (s) | 0.3 | 0.5333 | +77.8% | −0.9242 to +1.3908 | no |
| host CPU busy, the real machine under kind (%) | 39.89 | 46.44 | +16.4% | +3.8137 to +9.2963 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 754.4 | 1480 | +96.2% | +657.3672 to +793.6328 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 5 | −16.7% | ±nan to ±nan | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 150.2 | +360470.0% | +112.0103 to +188.3814 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 649.3 | +216333.3% | +484.3923 to +813.6077 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 60.03 | 879 | +1364.1% | +701.9921 to +935.8912 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 12 | +12.000 (native is 0) | +6.8198 to +17.1802 | yes: LOSS |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*