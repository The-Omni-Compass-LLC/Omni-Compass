# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 3.836 | 3.379 |
| node-hours | 2.517 | 2.509 | 1.609 | 1.414 |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 269.1 | 269.6 | 269.4 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 269.1 | 201.6 | 187.1 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 140.6 | 132.5 | 122.4 | 109.3 |
| response time (ms), 95th percentile | 319.4 | 301 | 361.7 | 300.3 |
| response time (ms), 99th percentile | 431.9 | 425.3 | 493.2 | 413.4 |
| time over the response line (% of samples) | 0.5642 | 0.5394 | 1.238 | 0.4101 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1 | 0.6 | 2.6 | 0.4 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 190.8 | 146.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 46.92 | 81.85 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.428 | 7.488 | 7.3 | 6.737 |
| utilisation (used / allocatable) | 0.05271 | 0.05237 | 0.08207 | 0.09119 |
| CPU used (cores), mean | 1.265 | 1.257 | 1.234 | 1.226 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.07365 | 0.06818 |
| CPU used with Omni's own (cores), mean | 1.265 | 1.257 | 1.307 | 1.294 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.8 | 514.5 | 389.5 | 365.4 |
| HPA replicas, mean | 1.881 | 1.976 | 2.037 | 2.017 |
| pods started | 0 | 0.2 | 0.6 | 0.4 |
| pod start wait, total (s) | 0 | 0.4 | 1.5 | 0.5 |
| pod start wait, mean (s) | 0 | 0.4 | 1 | 0.3 |
| host CPU busy, the real machine under kind (%) | 36.74 | 36.68 | 39.98 | 39.27 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 724.5 | 726.9 | 727.1 | 727.2 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 2.594 | 2.164 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02083 | 0.0375 | 0.02083 | 0.02917 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.3 | 0.2 | 0.1 |
| queue: job turnaround, submitted to done, mean (s) | 30.29 | 32.37 | 32.29 | 31.84 |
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
| worker nodes in service, mean | 6 | 3.379 | −43.7% | −2.8786 to −2.3637 | yes: GAIN |
| node-hours | 2.509 | 1.414 | −43.6% | −1.2009 to −0.9878 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.1 | 269.4 | +0.1% | −0.4138 to +1.1135 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.1 | 187.1 | −30.5% | −89.9560 to −73.9193 | yes: GAIN |
| response time (ms), mean | 132.5 | 109.3 | −17.5% | −27.6126 to −18.8471 | yes: GAIN |
| response time (ms), 95th percentile | 301 | 300.3 | −0.2% | −26.2795 to +24.8935 | no |
| response time (ms), 99th percentile | 425.3 | 413.4 | −2.8% | −82.7892 to +58.8712 | no |
| time over the response line (% of samples) | 0.5394 | 0.4101 | −24.0% | −0.6442 to +0.3857 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.6 | 0.4 | −33.3% | −0.9388 to +0.5388 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 146.3 | +146.300 (native is 0) | +99.9035 to +192.6965 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.488 | 6.737 | −10.0% | −2.4324 to +0.9291 | no |
| utilisation (used / allocatable) | 0.05237 | 0.09119 | +74.1% | +0.0335 to +0.0442 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.257 | 1.226 | −2.5% | −0.0649 to +0.0027 | no |
| Omni's own CPU (cores), mean | 0 | 0.06818 | +0.068 (native is 0) | +0.0623 to +0.0740 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.257 | 1.294 | +2.9% | +0.0032 to +0.0710 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 514.5 | 365.4 | −29.0% | −171.7716 to −126.3728 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.976 | 2.017 | +2.1% | −0.1604 to +0.2426 | no |
| pods started | 0.2 | 0.4 | +100.0% | −0.6121 to +1.0121 | no |
| pod start wait, total (s) | 0.4 | 0.5 | +25.0% | −0.9900 to +1.1900 | no |
| pod start wait, mean (s) | 0.4 | 0.3 | −25.0% | −0.9564 to +0.7564 | no |
| host CPU busy, the real machine under kind (%) | 36.68 | 39.27 | +7.1% | +2.3020 to +2.8812 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 726.9 | 727.2 | +0.0% | −0.0455 to +0.6455 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.164 | −63.9% | −4.0132 to −3.6581 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0375 | 0.02917 | −22.2% | −0.0318 to +0.0152 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.1 | −66.7% | −0.6524 to +0.2524 | no |
| queue: job turnaround, submitted to done, mean (s) | 32.37 | 31.84 | −1.6% | −2.6012 to +1.5429 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.509 | −0.3% | −0.0123 to −0.0037 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 269.1 | −0.3% | −1.5997 to −0.1301 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 269.1 | −0.3% | −1.5997 to −0.1301 | yes: GAIN |
| response time (ms), mean | 140.6 | 132.5 | −5.7% | −14.6997 to −1.4417 | yes: GAIN |
| response time (ms), 95th percentile | 319.4 | 301 | −5.8% | −48.9609 to +12.0599 | no |
| response time (ms), 99th percentile | 431.9 | 425.3 | −1.5% | −79.4717 to +66.2811 | no |
| time over the response line (% of samples) | 0.5642 | 0.5394 | −4.4% | −0.7017 to +0.6520 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1 | 0.6 | −40.0% | −2.1586 to +1.3586 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.428 | 7.488 | +16.5% | −0.7084 to +2.8284 | no |
| utilisation (used / allocatable) | 0.05271 | 0.05237 | −0.6% | −0.0014 to +0.0007 | no |
| CPU used (cores), mean | 1.265 | 1.257 | −0.6% | −0.0325 to +0.0163 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.265 | 1.257 | −0.6% | −0.0325 to +0.0163 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.8 | 514.5 | +0.7% | −7.2708 to +14.7531 | no |
| HPA replicas, mean | 1.881 | 1.976 | +5.1% | −0.0363 to +0.2271 | no |
| pods started | 0 | 0.2 | +0.200 (native is 0) | −0.1016 to +0.5016 | no |
| pod start wait, total (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| host CPU busy, the real machine under kind (%) | 36.74 | 36.68 | −0.2% | −0.4847 to +0.3494 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 724.5 | 726.9 | +0.3% | +0.7073 to +4.0927 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02083 | 0.0375 | +80.0% | −0.0154 to +0.0487 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.3 | +200.0% | −0.1016 to +0.5016 | no |
| queue: job turnaround, submitted to done, mean (s) | 30.29 | 32.37 | +6.9% | −0.1450 to +4.3033 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 3.836 | −36.1% | −2.6636 to −1.6640 | yes: GAIN |
| node-hours | 2.517 | 1.609 | −36.1% | −1.1185 to −0.6962 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 269.6 | −0.1% | −1.0696 to +0.4603 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 201.6 | −25.3% | −84.2031 to −52.4312 | yes: GAIN |
| response time (ms), mean | 140.6 | 122.4 | −13.0% | −26.0620 to −10.3516 | yes: GAIN |
| response time (ms), 95th percentile | 319.4 | 361.7 | +13.2% | +26.5888 to +58.0542 | yes: LOSS |
| response time (ms), 99th percentile | 431.9 | 493.2 | +14.2% | +31.4287 to +91.2137 | yes: LOSS |
| time over the response line (% of samples) | 0.5642 | 1.238 | +119.4% | +0.2019 to +1.1457 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1 | 2.6 | +160.0% | +0.1225 to +3.0775 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 190.8 | +190.800 (native is 0) | +142.7698 to +238.8302 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.428 | 7.3 | +13.6% | −0.4888 to +2.2322 | no |
| utilisation (used / allocatable) | 0.05271 | 0.08207 | +55.7% | +0.0203 to +0.0384 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.265 | 1.234 | −2.5% | −0.0526 to −0.0105 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.07365 | +0.074 (native is 0) | +0.0655 to +0.0818 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.265 | 1.307 | +3.3% | +0.0232 to +0.0610 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.8 | 389.5 | −23.7% | −154.7329 to −87.7812 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.881 | 2.037 | +8.3% | −0.0037 to +0.3166 | no |
| pods started | 0 | 0.6 | +0.600 (native is 0) | −0.0032 to +1.2032 | no |
| pod start wait, total (s) | 0 | 1.5 | +1.500 (native is 0) | −0.0174 to +3.0174 | no |
| pod start wait, mean (s) | 0 | 1 | +1.000 (native is 0) | +0.0613 to +1.9387 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 36.74 | 39.98 | +8.8% | +2.6410 to +3.8415 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 724.5 | 727.1 | +0.4% | +0.5712 to +4.6288 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 2.594 | −56.8% | −3.9311 to −2.8807 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02083 | 0.02083 | 0.0% | raw −0.0507 to +0.0507 | STEADY, the same (to nine decimal places) |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.2 | +100.0% | −0.3060 to +0.5060 | no |
| queue: job turnaround, submitted to done, mean (s) | 30.29 | 32.29 | +6.6% | −0.6248 to +4.6165 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 3.836 | −36.1% | −2.6636 to −1.6640 | yes: GAIN |
| node-hours | 2.509 | 1.609 | −35.9% | −1.1115 to −0.6872 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.1 | 269.6 | +0.2% | −0.1693 to +1.2898 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.1 | 201.6 | −25.1% | −83.4919 to −51.4126 | yes: GAIN |
| response time (ms), mean | 132.5 | 122.4 | −7.6% | −13.1879 to −7.0843 | yes: GAIN |
| response time (ms), 95th percentile | 301 | 361.7 | +20.2% | +35.8989 to +85.6451 | yes: LOSS |
| response time (ms), 99th percentile | 425.3 | 493.2 | +16.0% | +17.4304 to +118.4026 | yes: LOSS |
| time over the response line (% of samples) | 0.5394 | 1.238 | +129.5% | +0.1029 to +1.2944 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.6 | 2.6 | +333.3% | +0.2157 to +3.7843 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 190.8 | +190.800 (native is 0) | +142.7698 to +238.8302 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.488 | 7.3 | −2.5% | −1.6830 to +1.3064 | no |
| utilisation (used / allocatable) | 0.05237 | 0.08207 | +56.7% | +0.0207 to +0.0387 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.257 | 1.234 | −1.9% | −0.0629 to +0.0159 | no |
| Omni's own CPU (cores), mean | 0 | 0.07365 | +0.074 (native is 0) | +0.0655 to +0.0818 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.257 | 1.307 | +4.0% | +0.0125 to +0.0878 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 514.5 | 389.5 | −24.3% | −160.6751 to −89.3214 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.976 | 2.037 | +3.1% | −0.1022 to +0.2244 | no |
| pods started | 0.2 | 0.6 | +200.0% | −0.2032 to +1.0032 | no |
| pod start wait, total (s) | 0.4 | 1.5 | +275.0% | −0.3871 to +2.5871 | no |
| pod start wait, mean (s) | 0.4 | 1 | +150.0% | −0.4636 to +1.6636 | no |
| host CPU busy, the real machine under kind (%) | 36.68 | 39.98 | +9.0% | +2.9519 to +3.6659 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 726.9 | 727.1 | +0.0% | −1.6714 to +2.0714 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 2.594 | −56.8% | −3.9311 to −2.8807 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0375 | 0.02083 | −44.4% | −0.0544 to +0.0210 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.2 | −33.3% | −0.5060 to +0.3060 | no |
| queue: job turnaround, submitted to done, mean (s) | 32.37 | 32.29 | −0.3% | −0.6495 to +0.4829 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 3.379 | −43.7% | −2.8786 to −2.3637 | yes: GAIN |
| node-hours | 2.517 | 1.414 | −43.8% | −1.2072 to −0.9974 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 269.9 | 269.4 | −0.2% | −1.1216 to +0.0915 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 269.9 | 187.1 | −30.7% | −90.5881 to −75.0170 | yes: GAIN |
| response time (ms), mean | 140.6 | 109.3 | −22.3% | −38.5360 to −24.0652 | yes: GAIN |
| response time (ms), 95th percentile | 319.4 | 300.3 | −6.0% | −34.6926 to −3.5944 | yes: GAIN |
| response time (ms), 99th percentile | 431.9 | 413.4 | −4.3% | −43.0368 to +5.9282 | no |
| time over the response line (% of samples) | 0.5642 | 0.4101 | −27.3% | −0.4753 to +0.1671 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 1 | 0.4 | −60.0% | −1.9985 to +0.7985 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 146.3 | +146.300 (native is 0) | +99.9035 to +192.6965 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 6.428 | 6.737 | +4.8% | −1.4745 to +2.0912 | no |
| utilisation (used / allocatable) | 0.05271 | 0.09119 | +73.0% | +0.0331 to +0.0439 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.265 | 1.226 | −3.1% | −0.0593 to −0.0190 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06818 | +0.068 (native is 0) | +0.0623 to +0.0740 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.265 | 1.294 | +2.3% | +0.0082 to +0.0498 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 510.8 | 365.4 | −28.5% | −165.2978 to −125.3642 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.881 | 2.017 | +7.3% | −0.0617 to +0.3348 | no |
| pods started | 0 | 0.4 | +0.400 (native is 0) | −0.2911 to +1.0911 | no |
| pod start wait, total (s) | 0 | 0.5 | +0.500 (native is 0) | −0.2726 to +1.2726 | no |
| pod start wait, mean (s) | 0 | 0.3 | +0.300 (native is 0) | −0.1828 to +0.7828 | no |
| host CPU busy, the real machine under kind (%) | 36.74 | 39.27 | +6.9% | +2.1486 to +2.8994 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 724.5 | 727.2 | +0.4% | +1.0811 to +4.3189 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 2.164 | −63.9% | −4.0132 to −3.6581 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.02083 | 0.02917 | +40.0% | −0.0309 to +0.0476 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.1 | 0.1 | ±0.0% | −0.3372 to +0.3372 | no |
| queue: job turnaround, submitted to done, mean (s) | 30.29 | 31.84 | +5.1% | +1.0937 to +2.0063 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*