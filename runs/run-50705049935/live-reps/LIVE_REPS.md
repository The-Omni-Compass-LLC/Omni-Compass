# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.51 | 1.518 | 1.51 | 1.506 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.4 | 160.2 | 158.4 | 159.1 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.4 | 160.2 | 158.4 | 159.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 134.6 | 141.1 | 137.1 | 139.7 |
| response time (ms), 95th percentile | 274 | 286.1 | 269.6 | 276.5 |
| response time (ms), 99th percentile | 389.8 | 392.4 | 377.4 | 386.4 |
| time over the response line (% of samples) | 0.2948 | 0.2844 | 0.2835 | 0.2199 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | 0.1 | 0.1 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 5.9 | 5.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2433 | 0.05333 | 0.48 | 0.3217 |
| utilisation (used / allocatable) | 0.03749 | 0.04202 | 0.03777 | 0.04214 |
| CPU used (cores), mean | 0.8998 | 1.008 | 0.9065 | 1.011 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.02923 | 0.04601 |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.008 | 0.9357 | 1.057 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 701.3 | 629.7 | 696.9 | 629 |
| HPA replicas, mean | 8.886 | 8.905 | 9.8 | 9.574 |
| pods started | 4.7 | 5 | 6.2 | 6.4 |
| pod start wait, total (s) | 6.6 | 7.3 | 9.4 | 9.5 |
| pod start wait, mean (s) | 1.382 | 1.46 | 1.541 | 1.472 |
| host CPU busy, the real machine under kind (%) | 27.26 | 31.1 | 28.52 | 32.98 |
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
| node-hours | 1.518 | 1.506 | −0.7% | −0.0171 to −0.0056 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 160.2 | 159.1 | −0.7% | −1.7311 to −0.5398 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.2 | 159.1 | −0.7% | −1.7311 to −0.5398 | yes: GAIN |
| response time (ms), mean | 141.1 | 139.7 | −1.0% | −3.4669 to +0.7827 | no |
| response time (ms), 95th percentile | 286.1 | 276.5 | −3.4% | −24.0734 to +4.7194 | no |
| response time (ms), 99th percentile | 392.4 | 386.4 | −1.5% | −40.6295 to +28.5765 | no |
| time over the response line (% of samples) | 0.2844 | 0.2199 | −22.7% | −0.3908 to +0.2617 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.7 | +5.700 (native is 0) | +3.8210 to +7.5790 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.3217 | +503.1% | −0.0318 to +0.5685 | no |
| utilisation (used / allocatable) | 0.04202 | 0.04214 | +0.3% | −0.0006 to +0.0009 | no |
| CPU used (cores), mean | 1.008 | 1.011 | +0.3% | −0.0153 to +0.0210 | no |
| Omni's own CPU (cores), mean | 0 | 0.04601 | +0.046 (native is 0) | +0.0384 to +0.0536 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.008 | 1.057 | +4.8% | +0.0255 to +0.0723 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 629.7 | 629 | −0.1% | −11.7506 to +10.4043 | no |
| HPA replicas, mean | 8.905 | 9.574 | +7.5% | −0.0253 to +1.3637 | no |
| pods started | 5 | 6.4 | +28.0% | −0.3260 to +3.1260 | no |
| pod start wait, total (s) | 7.3 | 9.5 | +30.1% | −0.8310 to +5.2310 | no |
| pod start wait, mean (s) | 1.46 | 1.472 | +0.8% | −0.2780 to +0.3019 | no |
| host CPU busy, the real machine under kind (%) | 31.1 | 32.98 | +6.1% | +1.1911 to +2.5863 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 1.51 | 1.518 | +0.5% | −0.0011 to +0.0161 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.4 | 160.2 | +1.1% | +0.9208 to +2.6317 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.4 | 160.2 | +1.1% | +0.9208 to +2.6317 | yes: power given |
| response time (ms), mean | 134.6 | 141.1 | +4.8% | +2.5034 to +10.4180 | yes: LOSS |
| response time (ms), 95th percentile | 274 | 286.1 | +4.4% | −2.0523 to +26.2853 | no |
| response time (ms), 99th percentile | 389.8 | 392.4 | +0.7% | −12.7902 to +18.0272 | no |
| time over the response line (% of samples) | 0.2948 | 0.2844 | −3.5% | −0.1619 to +0.1409 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2433 | 0.05333 | −78.1% | −0.4696 to +0.0896 | no |
| utilisation (used / allocatable) | 0.03749 | 0.04202 | +12.1% | +0.0037 to +0.0054 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8998 | 1.008 | +12.1% | +0.0877 to +0.1296 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.008 | +12.1% | +0.0877 to +0.1296 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 701.3 | 629.7 | −10.2% | −84.9441 to −58.2253 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.886 | 8.905 | +0.2% | −0.1032 to +0.1405 | no |
| pods started | 4.7 | 5 | +6.4% | −0.2889 to +0.8889 | no |
| pod start wait, total (s) | 6.6 | 7.3 | +10.6% | −0.5639 to +1.9639 | no |
| pod start wait, mean (s) | 1.382 | 1.46 | +5.7% | −0.1608 to +0.3174 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 31.1 | +14.1% | +3.3334 to +4.3466 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.51 | 1.51 | −0.0% | −0.0069 to +0.0059 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.4 | 158.4 | −0.0% | −0.6065 to +0.5658 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.4 | 158.4 | −0.0% | −0.6065 to +0.5658 | no |
| response time (ms), mean | 134.6 | 137.1 | +1.9% | −4.2816 to +9.2675 | no |
| response time (ms), 95th percentile | 274 | 269.6 | −1.6% | −26.1930 to +17.3730 | no |
| response time (ms), 99th percentile | 389.8 | 377.4 | −3.2% | −32.1093 to +7.4113 | no |
| time over the response line (% of samples) | 0.2948 | 0.2835 | −3.8% | −0.1898 to +0.1672 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.0701 to +7.7299 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2433 | 0.48 | +97.3% | −0.1580 to +0.6314 | no |
| utilisation (used / allocatable) | 0.03749 | 0.03777 | +0.7% | −0.0004 to +0.0010 | no |
| CPU used (cores), mean | 0.8998 | 0.9065 | +0.7% | −0.0106 to +0.0239 | no |
| Omni's own CPU (cores), mean | 0 | 0.02923 | +0.029 (native is 0) | +0.0251 to +0.0334 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8998 | 0.9357 | +4.0% | +0.0163 to +0.0555 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 701.3 | 696.9 | −0.6% | −17.1241 to +8.3175 | no |
| HPA replicas, mean | 8.886 | 9.8 | +10.3% | +0.1903 to +1.6385 | yes: power given |
| pods started | 4.7 | 6.2 | +31.9% | +0.2726 to +2.7274 | yes: power given |
| pod start wait, total (s) | 6.6 | 9.4 | +42.4% | +0.2587 to +5.3413 | yes: LOSS |
| pod start wait, mean (s) | 1.382 | 1.541 | +11.5% | −0.1475 to +0.4665 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 28.52 | +4.6% | +0.7574 to +1.7742 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.518 | 1.51 | −0.5% | −0.0151 to −0.0009 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 160.2 | 158.4 | −1.1% | −2.5956 to −0.9976 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.2 | 158.4 | −1.1% | −2.5956 to −0.9976 | yes: GAIN |
| response time (ms), mean | 141.1 | 137.1 | −2.8% | −8.7029 to +0.7674 | no |
| response time (ms), 95th percentile | 286.1 | 269.6 | −5.8% | −40.0687 to +7.0157 | no |
| response time (ms), 99th percentile | 392.4 | 377.4 | −3.8% | −32.3646 to +2.4296 | no |
| time over the response line (% of samples) | 0.2844 | 0.2835 | −0.3% | −0.1635 to +0.1618 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.9 | +5.900 (native is 0) | +4.0701 to +7.7299 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.48 | +800.0% | +0.1692 to +0.6842 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.04202 | 0.03777 | −10.1% | −0.0048 to −0.0037 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.008 | 0.9065 | −10.1% | −0.1162 to −0.0878 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02923 | +0.029 (native is 0) | +0.0251 to +0.0334 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.008 | 0.9357 | −7.2% | −0.0879 to −0.0576 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 629.7 | 696.9 | +10.7% | +56.4913 to +77.8716 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.905 | 9.8 | +10.1% | +0.1823 to +1.6093 | yes: power given |
| pods started | 5 | 6.2 | +24.0% | −0.1403 to +2.5403 | no |
| pod start wait, total (s) | 7.3 | 9.4 | +28.8% | −0.7702 to +4.9702 | no |
| pod start wait, mean (s) | 1.46 | 1.541 | +5.6% | −0.2427 to +0.4050 | no |
| host CPU busy, the real machine under kind (%) | 31.1 | 28.52 | −8.3% | −2.8258 to −2.3226 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.51 | 1.506 | −0.3% | −0.0100 to +0.0023 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.4 | 159.1 | +0.4% | +0.0012 to +1.2805 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.4 | 159.1 | +0.4% | +0.0012 to +1.2805 | yes: power given |
| response time (ms), mean | 134.6 | 139.7 | +3.8% | +1.5156 to +8.7216 | yes: LOSS |
| response time (ms), 95th percentile | 274 | 276.5 | +0.9% | −11.4694 to +16.3484 | no |
| response time (ms), 99th percentile | 389.8 | 386.4 | −0.9% | −30.5652 to +23.7492 | no |
| time over the response line (% of samples) | 0.2948 | 0.2199 | −25.4% | −0.2910 to +0.1411 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.7 | +5.700 (native is 0) | +3.8210 to +7.5790 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2433 | 0.3217 | +32.2% | −0.3717 to +0.5283 | no |
| utilisation (used / allocatable) | 0.03749 | 0.04214 | +12.4% | +0.0039 to +0.0054 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8998 | 1.011 | +12.4% | +0.0937 to +0.1293 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04601 | +0.046 (native is 0) | +0.0384 to +0.0536 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.057 | +17.5% | +0.1329 to +0.1821 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 701.3 | 629 | −10.3% | −80.2025 to −64.3132 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.886 | 9.574 | +7.7% | −0.0018 to +1.3773 | no |
| pods started | 4.7 | 6.4 | +36.2% | +0.2674 to +3.1326 | yes: power given |
| pod start wait, total (s) | 6.6 | 9.5 | +43.9% | +0.3220 to +5.4780 | yes: LOSS |
| pod start wait, mean (s) | 1.382 | 1.472 | +6.5% | −0.1512 to +0.3318 | no |
| host CPU busy, the real machine under kind (%) | 27.26 | 32.98 | +21.0% | +4.7219 to +6.7356 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*