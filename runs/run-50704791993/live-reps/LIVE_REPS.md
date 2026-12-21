# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.12 | 4.172 |
| node-hours | 2.516 | 2.52 | 1.728 | 1.749 |
| energy, parked workers still on at idle power (Wh, declared model) | 270.2 | 270.5 | 270.1 | 269.6 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.2 | 270.5 | 211 | 212.3 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 184.4 | 142.9 | 164.1 | 125.9 |
| response time (ms), 95th percentile | 509.9 | 350.5 | 567.5 | 443.5 |
| response time (ms), 99th percentile | 686.7 | 546.5 | 744.2 | 611.3 |
| time over the response line (% of samples) | 3.812 | 1.592 | 4.313 | 1.655 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 1.2 | 3.2 | 1.3 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 191.1 | 136.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 60 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 10.63 | 7.198 | 10.09 |
| utilisation (used / allocatable) | 0.05384 | 0.05313 | 0.07854 | 0.0756 |
| CPU used (cores), mean | 1.292 | 1.275 | 1.253 | 1.244 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06989 | 0.06991 |
| CPU used with Omni's own (cores), mean | 1.292 | 1.275 | 1.322 | 1.314 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 508.5 | 512.7 | 403.3 | 411.5 |
| HPA replicas, mean | 1.958 | 2.02 | 2.082 | 2.24 |
| pods started | 0.4 | 0.2 | 0.5 | 0.8 |
| pod start wait, total (s) | 0.6 | 0.3 | 1.3 | 2.4 |
| pod start wait, mean (s) | 0.3 | 0.3 | 0.75 | 0.6 |
| host CPU busy, the real machine under kind (%) | 37.14 | 37.64 | 40.15 | 40.74 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 739.8 | 743.4 | 742.1 | 746.7 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.177 | 3 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.65 | 0.04167 | 0.6667 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 1.2 | 0.2 | 1.3 |
| queue: job turnaround, submitted to done, mean (s) | 44.38 | 49.2 | 46.57 | 52.41 |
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
| worker nodes in service, mean | 6 | 4.172 | −30.5% | −2.4548 to −1.2006 | yes: GAIN |
| node-hours | 2.52 | 1.749 | −30.6% | −1.0360 to −0.5076 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 269.6 | −0.3% | −1.8746 to +0.2365 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 212.3 | −21.5% | −78.5231 to −37.8858 | yes: GAIN |
| response time (ms), mean | 142.9 | 125.9 | −11.8% | −38.0867 to +4.2507 | no |
| response time (ms), 95th percentile | 350.5 | 443.5 | +26.5% | −134.9484 to +320.8954 | no |
| response time (ms), 99th percentile | 546.5 | 611.3 | +11.9% | −94.2713 to +223.9275 | no |
| time over the response line (% of samples) | 1.592 | 1.655 | +4.0% | −0.2267 to +0.3528 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.2 | 1.3 | +8.3% | −0.6872 to +0.8872 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 136.7 | +136.700 (native is 0) | +82.6323 to +190.7677 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.63 | 10.09 | −5.1% | −3.4330 to +2.3530 | no |
| utilisation (used / allocatable) | 0.05313 | 0.0756 | +42.3% | +0.0137 to +0.0312 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.275 | 1.244 | −2.4% | −0.0775 to +0.0161 | no |
| Omni's own CPU (cores), mean | 0 | 0.06991 | +0.070 (native is 0) | +0.0631 to +0.0767 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.275 | 1.314 | +3.1% | −0.0115 to +0.0900 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 512.7 | 411.5 | −19.7% | −133.6620 to −68.6469 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.02 | 2.24 | +10.9% | −0.0893 to +0.5301 | no |
| pods started | 0.2 | 0.8 | +300.0% | −1.0242 to +2.2242 | no |
| pod start wait, total (s) | 0.3 | 2.4 | +700.0% | −2.6978 to +6.8978 | no |
| pod start wait, mean (s) | 0.3 | 0.6 | +100.0% | −0.6567 to +1.2567 | no |
| host CPU busy, the real machine under kind (%) | 37.64 | 40.74 | +8.2% | +2.5244 to +3.6690 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 743.4 | 746.7 | +0.4% | −1.5049 to +8.1049 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3 | −50.0% | −3.6852 to −2.3153 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.65 | 0.6667 | +2.6% | −0.1550 to +0.1883 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.2 | 1.3 | +8.3% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 49.2 | 52.41 | +6.5% | −2.0709 to +8.5042 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.516 | 2.52 | +0.2% | −0.0040 to +0.0123 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 270.2 | 270.5 | +0.1% | −0.5315 to +0.9717 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.2 | 270.5 | +0.1% | −0.5315 to +0.9717 | no |
| response time (ms), mean | 184.4 | 142.9 | −22.5% | −85.9424 to +2.8600 | no |
| response time (ms), 95th percentile | 509.9 | 350.5 | −31.3% | −238.5792 to −80.2228 | yes: GAIN |
| response time (ms), 99th percentile | 686.7 | 546.5 | −20.4% | −206.6526 to −73.9248 | yes: GAIN |
| time over the response line (% of samples) | 3.812 | 1.592 | −58.2% | −6.2350 to +1.7952 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 1.2 | −40.0% | −2.0064 to +0.4064 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 10.63 | +40.5% | +1.8343 to +4.2990 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05384 | 0.05313 | −1.3% | −0.0020 to +0.0006 | no |
| CPU used (cores), mean | 1.292 | 1.275 | −1.3% | −0.0483 to +0.0138 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.292 | 1.275 | −1.3% | −0.0483 to +0.0138 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 508.5 | 512.7 | +0.8% | −10.1914 to +18.5282 | no |
| HPA replicas, mean | 1.958 | 2.02 | +3.2% | −0.0908 to +0.2149 | no |
| pods started | 0.4 | 0.2 | −50.0% | −0.9388 to +0.5388 | no |
| pod start wait, total (s) | 0.6 | 0.3 | −50.0% | −1.4705 to +0.8705 | no |
| pod start wait, mean (s) | 0.3 | 0.3 | ±0.0% | −0.7540 to +0.7540 | no |
| host CPU busy, the real machine under kind (%) | 37.14 | 37.64 | +1.3% | −0.0510 to +1.0518 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 739.8 | 743.4 | +0.5% | −2.6559 to +9.8559 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.65 | +1460.0% | +0.5573 to +0.6594 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 1.2 | +500.0% | +0.6628 to +1.3372 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 44.38 | 49.2 | +10.9% | −2.4768 to +12.1184 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.12 | −31.3% | −2.6864 to −1.0741 | yes: GAIN |
| node-hours | 2.516 | 1.728 | −31.3% | −1.1258 to −0.4507 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.2 | 270.1 | −0.0% | −0.7936 to +0.5727 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.2 | 211 | −21.9% | −84.5796 to −33.9746 | yes: GAIN |
| response time (ms), mean | 184.4 | 164.1 | −11.0% | −26.8933 to −13.6262 | yes: GAIN |
| response time (ms), 95th percentile | 509.9 | 567.5 | +11.3% | −8.8065 to +123.9885 | no |
| response time (ms), 99th percentile | 686.7 | 744.2 | +8.4% | −24.2829 to +139.1895 | no |
| time over the response line (% of samples) | 3.812 | 4.313 | +13.1% | +0.1964 to +0.8056 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 3.2 | +60.0% | +0.1997 to +2.2003 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 191.1 | +191.100 (native is 0) | +136.2448 to +245.9552 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 7.198 | −4.9% | −2.0240 to +1.2873 | no |
| utilisation (used / allocatable) | 0.05384 | 0.07854 | +45.9% | +0.0127 to +0.0367 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.292 | 1.253 | −3.1% | −0.0603 to −0.0191 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06989 | +0.070 (native is 0) | +0.0631 to +0.0767 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.292 | 1.322 | +2.3% | +0.0084 to +0.0519 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 508.5 | 403.3 | −20.7% | −155.8482 to −54.5780 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.958 | 2.082 | +6.4% | −0.0315 to +0.2802 | no |
| pods started | 0.4 | 0.5 | +25.0% | −0.6113 to +0.8113 | no |
| pod start wait, total (s) | 0.6 | 1.3 | +116.7% | −1.0210 to +2.4210 | no |
| pod start wait, mean (s) | 0.3 | 0.75 | +150.0% | −0.4804 to +1.3804 | no |
| host CPU busy, the real machine under kind (%) | 37.14 | 40.15 | +8.1% | +2.6409 to +3.3632 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 739.8 | 742.1 | +0.3% | −1.6331 to +6.2331 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.177 | −47.0% | −3.9355 to −1.7100 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.04167 | 0.0% | raw −0.0344 to +0.0344 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 0.2 | ±0.0% | −0.3372 to +0.3372 | no |
| queue: job turnaround, submitted to done, mean (s) | 44.38 | 46.57 | +4.9% | −1.3737 to +5.7653 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.12 | −31.3% | −2.6864 to −1.0741 | yes: GAIN |
| node-hours | 2.52 | 1.728 | −31.4% | −1.1293 to −0.4555 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.5 | 270.1 | −0.1% | −1.5141 to +0.8531 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.5 | 211 | −22.0% | −84.9627 to −34.0316 | yes: GAIN |
| response time (ms), mean | 142.9 | 164.1 | +14.9% | −27.3446 to +69.9075 | no |
| response time (ms), 95th percentile | 350.5 | 567.5 | +61.9% | +74.7393 to +359.2447 | yes: LOSS |
| response time (ms), 99th percentile | 546.5 | 744.2 | +36.2% | +130.8887 to +264.5953 | yes: LOSS |
| time over the response line (% of samples) | 1.592 | 4.313 | +170.9% | −1.5086 to +6.9503 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1.2 | 3.2 | +166.7% | +0.6512 to +3.3488 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 191.1 | +191.100 (native is 0) | +136.2448 to +245.9552 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.63 | 7.198 | −32.3% | −5.3370 to −1.5330 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05313 | 0.07854 | +47.8% | +0.0137 to +0.0371 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.275 | 1.253 | −1.8% | −0.0613 to +0.0163 | no |
| Omni's own CPU (cores), mean | 0 | 0.06989 | +0.070 (native is 0) | +0.0631 to +0.0767 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.275 | 1.322 | +3.7% | +0.0046 to +0.0902 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 512.7 | 403.3 | −21.3% | −153.7954 to −64.9677 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.02 | 2.082 | +3.1% | −0.1140 to +0.2386 | no |
| pods started | 0.2 | 0.5 | +150.0% | −0.4578 to +1.0578 | no |
| pod start wait, total (s) | 0.3 | 1.3 | +333.3% | −0.9075 to +2.9075 | no |
| pod start wait, mean (s) | 0.3 | 0.75 | +150.0% | −0.6991 to +1.5991 | no |
| host CPU busy, the real machine under kind (%) | 37.64 | 40.15 | +6.6% | +1.9633 to +3.0399 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 743.4 | 742.1 | −0.2% | −4.4461 to +1.8461 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.177 | −47.0% | −3.9355 to −1.7100 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.65 | 0.04167 | −93.6% | −0.6532 to −0.5635 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 1.2 | 0.2 | −83.3% | −1.3372 to −0.6628 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 49.2 | 46.57 | −5.3% | −6.3690 to +1.1190 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.172 | −30.5% | −2.4548 to −1.2006 | yes: GAIN |
| node-hours | 2.516 | 1.749 | −30.5% | −1.0330 to −0.5023 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 270.2 | 269.6 | −0.2% | −1.8468 to +0.6489 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 270.2 | 212.3 | −21.5% | −78.0709 to −37.8979 | yes: GAIN |
| response time (ms), mean | 184.4 | 125.9 | −31.7% | −83.6731 to −33.2453 | yes: GAIN |
| response time (ms), 95th percentile | 509.9 | 443.5 | −13.0% | −221.7301 to +88.8751 | no |
| response time (ms), 99th percentile | 686.7 | 611.3 | −11.0% | −264.2515 to +113.3303 | no |
| time over the response line (% of samples) | 3.812 | 1.655 | −56.6% | −5.9299 to +1.6163 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 2 | 1.3 | −35.0% | −1.2889 to −0.1111 | yes: GAIN |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 136.7 | +136.700 (native is 0) | +82.6323 to +190.7677 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.567 | 10.09 | +33.4% | −0.0046 to +5.0580 | no |
| utilisation (used / allocatable) | 0.05384 | 0.0756 | +40.4% | +0.0123 to +0.0312 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.292 | 1.244 | −3.7% | −0.0733 to −0.0225 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06991 | +0.070 (native is 0) | +0.0631 to +0.0767 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.292 | 1.314 | +1.7% | −0.0076 to +0.0516 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 508.5 | 411.5 | −19.1% | −137.5859 to −56.3862 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.958 | 2.24 | +14.4% | −0.0430 to +0.6079 | no |
| pods started | 0.4 | 0.8 | +100.0% | −1.3907 to +2.1907 | no |
| pod start wait, total (s) | 0.6 | 2.4 | +300.0% | −3.1878 to +6.7878 | no |
| pod start wait, mean (s) | 0.3 | 0.6 | +100.0% | −0.8209 to +1.4209 | no |
| host CPU busy, the real machine under kind (%) | 37.14 | 40.74 | +9.7% | +2.8576 to +4.3367 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 739.8 | 746.7 | +0.9% | −3.3469 to +17.1469 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3 | −50.0% | −3.6852 to −2.3153 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.04167 | 0.6667 | +1500.0% | +0.4278 to +0.8222 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.2 | 1.3 | +550.0% | +0.6940 to +1.5060 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 44.38 | 52.41 | +18.1% | −4.5293 to +20.6043 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*