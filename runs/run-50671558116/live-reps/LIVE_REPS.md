# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.306 | 4.539 |
| node-hours | 2.514 | 2.521 | 1.805 | 1.9 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.3 | 271.6 | 270.1 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 272.3 | 218.3 | 224.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 268.4 | 257.3 | 284.5 | 270.4 |
| response time (ms), 95th percentile | 877.2 | 873.1 | 967.9 | 974 |
| response time (ms), 99th percentile | 1165 | 1201 | 1234 | 1262 |
| time over the response line (% of samples) | 10.64 | 8.898 | 11.77 | 9.754 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.4 | 6 | 6.5 | 6.4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 14.5 | 18 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 50 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.45 | 11.82 | 10.55 | 12.66 |
| utilisation (used / allocatable) | 0.05895 | 0.05885 | 0.08113 | 0.07205 |
| CPU used (cores), mean | 1.415 | 1.413 | 1.369 | 1.31 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.0563 | 0.06205 |
| CPU used with Omni's own (cores), mean | 1.415 | 1.413 | 1.425 | 1.372 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.1 | 468.8 | 382 | 419.1 |
| HPA replicas, mean | 2.022 | 2.044 | 2.238 | 2.291 |
| pods started | 0.2 | 0 | 1 | 1.1 |
| pod start wait, total (s) | 0.5 | 0 | 2.5 | 1.9 |
| pod start wait, mean (s) | 0.25 | 0 | 1.333 | 0.8333 |
| host CPU busy, the real machine under kind (%) | 40.81 | 41.37 | 42.73 | 43.49 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 770.3 | 774.1 | 775 | 778 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.352 | 3.48 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 0.1958 | 0.1167 | 0.2208 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.8 | 1 | 0.9 |
| queue: job turnaround, submitted to done, mean (s) | 75.94 | 82.04 | 79.59 | 84.9 |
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
| worker nodes in service, mean | 6 | 4.539 | −24.4% | −2.2355 to −0.6874 | yes: GAIN |
| node-hours | 2.521 | 1.9 | −24.6% | −0.9444 to −0.2980 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 270.1 | −0.8% | −3.7794 to −0.7269 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 224.1 | −17.7% | −73.5552 to −22.8303 | yes: GAIN |
| response time (ms), mean | 257.3 | 270.4 | +5.1% | −1.1549 to +27.1942 | no |
| response time (ms), 95th percentile | 873.1 | 974 | +11.6% | −9.5837 to +211.4067 | no |
| response time (ms), 99th percentile | 1201 | 1262 | +5.0% | +21.7111 to +98.9095 | yes: LOSS |
| time over the response line (% of samples) | 8.898 | 9.754 | +9.6% | +0.2150 to +1.4952 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6 | 6.4 | +6.7% | −0.1001 to +0.9001 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 18 | +18.000 (native is 0) | +12.9420 to +23.0580 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 12.66 | +7.1% | −1.4968 to +3.1834 | no |
| utilisation (used / allocatable) | 0.05885 | 0.07205 | +22.4% | +0.0065 to +0.0199 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.413 | 1.31 | −7.3% | −0.2009 to −0.0051 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06205 | +0.062 (native is 0) | +0.0542 to +0.0699 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.413 | 1.372 | −2.9% | −0.1460 to +0.0641 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.8 | 419.1 | −10.6% | −77.1282 to −22.1540 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.044 | 2.291 | +12.1% | −0.0291 to +0.5230 | no |
| pods started | 0 | 1.1 | +1.100 (native is 0) | +0.0634 to +2.1366 | yes: power given |
| pod start wait, total (s) | 0 | 1.9 | +1.900 (native is 0) | +0.0090 to +3.7910 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.8333 | +0.833 (native is 0) | +0.1589 to +1.5077 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.37 | 43.49 | +5.1% | +1.3594 to +2.8819 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 774.1 | 778 | +0.5% | −0.0819 to +7.8819 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.48 | −42.0% | −3.7814 to −1.2595 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1958 | 0.2208 | +12.8% | −0.0241 to +0.0741 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 0.9 | +12.5% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 82.04 | 84.9 | +3.5% | +0.1695 to +5.5472 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.514 | 2.521 | +0.3% | −0.0002 to +0.0146 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 272.3 | +0.2% | −0.1357 to +1.4025 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 272.3 | +0.2% | −0.1357 to +1.4025 | no |
| response time (ms), mean | 268.4 | 257.3 | −4.1% | −29.2113 to +7.0963 | no |
| response time (ms), 95th percentile | 877.2 | 873.1 | −0.5% | −92.9862 to +84.7322 | no |
| response time (ms), 99th percentile | 1165 | 1201 | +3.2% | −33.6231 to +107.1029 | no |
| time over the response line (% of samples) | 10.64 | 8.898 | −16.4% | −3.2520 to −0.2395 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.4 | 6 | −6.3% | −1.0911 to +0.2911 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.45 | 11.82 | +13.1% | −3.6465 to +6.3832 | no |
| utilisation (used / allocatable) | 0.05895 | 0.05885 | −0.2% | −0.0008 to +0.0006 | no |
| CPU used (cores), mean | 1.415 | 1.413 | −0.2% | −0.0190 to +0.0144 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.415 | 1.413 | −0.2% | −0.0190 to +0.0144 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.1 | 468.8 | +0.1% | −5.1427 to +6.4188 | no |
| HPA replicas, mean | 2.022 | 2.044 | +1.1% | −0.1288 to +0.1734 | no |
| pods started | 0.2 | 0 | −100.0% | −0.6524 to +0.2524 | no |
| pod start wait, total (s) | 0.5 | 0 | −100.0% | −1.6310 to +0.6310 | no |
| pod start wait, mean (s) | 0.25 | 0 | −100.0% | −0.8155 to +0.3155 | no |
| host CPU busy, the real machine under kind (%) | 40.81 | 41.37 | +1.4% | +0.1183 to +1.0003 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 774.1 | +0.5% | −1.1305 to +8.7305 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 0.1958 | +56.7% | −0.0564 to +0.1981 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.8 | +100.0% | −0.1001 to +0.9001 | no |
| queue: job turnaround, submitted to done, mean (s) | 75.94 | 82.04 | +8.0% | −0.6807 to +12.8807 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.306 | −28.2% | −2.5332 to −0.8545 | yes: GAIN |
| node-hours | 2.514 | 1.805 | −28.2% | −1.0578 to −0.3594 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.6 | −0.0% | −0.7288 to +0.5386 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 218.3 | −19.6% | −79.7895 to −26.9382 | yes: GAIN |
| response time (ms), mean | 268.4 | 284.5 | +6.0% | +0.2267 to +31.9903 | yes: LOSS |
| response time (ms), 95th percentile | 877.2 | 967.9 | +10.3% | +10.4162 to +170.9618 | yes: LOSS |
| response time (ms), 99th percentile | 1165 | 1234 | +6.0% | −40.2611 to +179.6657 | no |
| time over the response line (% of samples) | 10.64 | 11.77 | +10.6% | −0.5689 to +2.8270 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.4 | 6.5 | +1.6% | −0.7564 to +0.9564 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 14.5 | +14.500 (native is 0) | +9.9353 to +19.0647 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.45 | 10.55 | +1.0% | −1.4268 to +1.6402 | no |
| utilisation (used / allocatable) | 0.05895 | 0.08113 | +37.6% | +0.0108 to +0.0336 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.415 | 1.369 | −3.3% | −0.0854 to −0.0068 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0563 | +0.056 (native is 0) | +0.0482 to +0.0644 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.415 | 1.425 | +0.7% | −0.0356 to +0.0560 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.1 | 382 | −18.4% | −129.7784 to −42.4690 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.022 | 2.238 | +10.7% | +0.0062 to +0.4265 | yes: power given |
| pods started | 0.2 | 1 | +400.0% | −0.2556 to +1.8556 | no |
| pod start wait, total (s) | 0.5 | 2.5 | +400.0% | −0.6119 to +4.6119 | no |
| pod start wait, mean (s) | 0.25 | 1.333 | +433.3% | −0.2959 to +2.4625 | no |
| host CPU busy, the real machine under kind (%) | 40.81 | 42.73 | +4.7% | +1.1985 to +2.6318 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 775 | +0.6% | −1.4722 to +10.8722 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.352 | −44.1% | −3.7484 to −1.5479 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 0.1167 | −6.7% | −0.2232 to +0.2065 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 1 | +150.0% | −0.8385 to +2.0385 | no |
| queue: job turnaround, submitted to done, mean (s) | 75.94 | 79.59 | +4.8% | −1.4585 to +8.7669 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.306 | −28.2% | −2.5332 to −0.8545 | yes: GAIN |
| node-hours | 2.521 | 1.805 | −28.4% | −1.0683 to −0.3632 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 272.3 | 271.6 | −0.3% | −1.5559 to +0.0990 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 272.3 | 218.3 | −19.8% | −80.7971 to −27.1973 | yes: GAIN |
| response time (ms), mean | 257.3 | 284.5 | +10.6% | +0.9589 to +53.3732 | yes: LOSS |
| response time (ms), 95th percentile | 873.1 | 967.9 | +10.9% | +7.2954 to +182.3366 | yes: LOSS |
| response time (ms), 99th percentile | 1201 | 1234 | +2.7% | −53.4837 to +119.4085 | no |
| time over the response line (% of samples) | 8.898 | 11.77 | +32.3% | +0.2191 to +5.5305 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6 | 6.5 | +8.3% | −0.1952 to +1.1952 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 14.5 | +14.500 (native is 0) | +9.9353 to +19.0647 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.82 | 10.55 | −10.7% | −6.6181 to +4.0947 | no |
| utilisation (used / allocatable) | 0.05885 | 0.08113 | +37.8% | +0.0110 to +0.0335 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.413 | 1.369 | −3.1% | −0.0871 to −0.0006 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.0563 | +0.056 (native is 0) | +0.0482 to +0.0644 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.413 | 1.425 | +0.9% | −0.0372 to +0.0622 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.8 | 382 | −18.5% | −129.5534 to −43.9702 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.044 | 2.238 | +9.5% | −0.0061 to +0.3941 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | +0.1740 to +1.8260 | yes: power given |
| pod start wait, total (s) | 0 | 2.5 | +2.500 (native is 0) | +0.4698 to +4.5302 | yes: LOSS |
| pod start wait, mean (s) | 0 | 1.333 | +1.333 (native is 0) | +0.2364 to +2.4303 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 41.37 | 42.73 | +3.3% | +0.7463 to +1.9654 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 774.1 | 775 | +0.1% | −5.6857 to +7.4857 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.352 | −44.1% | −3.7484 to −1.5479 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1958 | 0.1167 | −40.4% | −0.1911 to +0.0327 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.8 | 1 | +25.0% | −1.3004 to +1.7004 | no |
| queue: job turnaround, submitted to done, mean (s) | 82.04 | 79.59 | −3.0% | −9.1117 to +4.2201 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.539 | −24.4% | −2.2355 to −0.6874 | yes: GAIN |
| node-hours | 2.514 | 1.9 | −24.4% | −0.9335 to −0.2946 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 270.1 | −0.6% | −2.9313 to −0.3083 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 224.1 | −17.5% | −72.5094 to −22.6094 | yes: GAIN |
| response time (ms), mean | 268.4 | 270.4 | +0.7% | −10.0276 to +13.9518 | no |
| response time (ms), 95th percentile | 877.2 | 974 | +11.0% | −29.0387 to +222.6077 | no |
| response time (ms), 99th percentile | 1165 | 1262 | +8.3% | +15.3448 to +178.7556 | yes: LOSS |
| time over the response line (% of samples) | 10.64 | 9.754 | −8.4% | −2.0996 to +0.3182 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 6.4 | 6.4 | ±0.0% | −0.5840 to +0.5840 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 18 | +18.000 (native is 0) | +12.9420 to +23.0580 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.45 | 12.66 | +21.2% | −1.7288 to +6.1521 | no |
| utilisation (used / allocatable) | 0.05895 | 0.07205 | +22.2% | +0.0066 to +0.0196 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.415 | 1.31 | −7.4% | −0.1962 to −0.0143 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06205 | +0.062 (native is 0) | +0.0542 to +0.0699 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.415 | 1.372 | −3.1% | −0.1415 to +0.0551 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 468.1 | 419.1 | −10.5% | −74.8482 to −23.1579 | yes, down (shown, not judged) |
| HPA replicas, mean | 2.022 | 2.291 | +13.3% | −0.0223 to +0.5608 | no |
| pods started | 0.2 | 1.1 | +450.0% | −0.3367 to +2.1367 | no |
| pod start wait, total (s) | 0.5 | 1.9 | +280.0% | −1.0362 to +3.8362 | no |
| pod start wait, mean (s) | 0.25 | 0.8333 | +233.3% | −0.4224 to +1.5891 | no |
| host CPU busy, the real machine under kind (%) | 40.81 | 43.49 | +6.6% | +1.7904 to +3.5696 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 770.3 | 778 | +1.0% | +1.6675 to +13.7325 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.48 | −42.0% | −3.7814 to −1.2595 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.125 | 0.2208 | +76.7% | −0.0201 to +0.2117 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.4 | 0.9 | +125.0% | +0.1230 to +0.8770 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 75.94 | 84.9 | +11.8% | +1.4013 to +16.5153 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*