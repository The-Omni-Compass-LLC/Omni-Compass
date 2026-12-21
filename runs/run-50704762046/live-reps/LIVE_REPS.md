# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 4.398 | 4.648 |
| node-hours | 2.517 | 2.512 | 1.844 | 1.951 |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.3 | 271.1 | 271.9 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 271.3 | 220.7 | 229.4 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 273.5 | 309.4 | 262.1 | 282.6 |
| response time (ms), 95th percentile | 899.5 | 1219 | 1006 | 1263 |
| response time (ms), 99th percentile | 1174 | 1561 | 1312 | 1599 |
| time over the response line (% of samples) | 10.61 | 9.602 | 10.77 | 9.066 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 7.2 | 5.8 | 7.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 145.7 | 91.3 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 75 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.955 | 16.74 | 8.887 | 18.84 |
| utilisation (used / allocatable) | 0.05732 | 0.05723 | 0.07672 | 0.07428 |
| CPU used (cores), mean | 1.376 | 1.374 | 1.325 | 1.361 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.06935 | 0.07454 |
| CPU used with Omni's own (cores), mean | 1.376 | 1.374 | 1.394 | 1.435 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 483.7 | 488.3 | 402.2 | 407.5 |
| HPA replicas, mean | 1.957 | 1.969 | 2.143 | 2.114 |
| pods started | 0 | 0.2 | 1 | 0.3 |
| pod start wait, total (s) | 0 | 0.4 | 2.1 | 0.6 |
| pod start wait, mean (s) | 0 | 0.4 | 0.875 | 0.6 |
| host CPU busy, the real machine under kind (%) | 39.56 | 41.88 | 42.52 | 44.95 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 767.6 | 791.4 | 775.2 | 800 |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | 3.585 | 3.751 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.8958 | 0.0375 | 1.254 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 2.3 | 0.2 | 3.4 |
| queue: job turnaround, submitted to done, mean (s) | 72 | 97.98 | 78.93 | 104.9 |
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
| worker nodes in service, mean | 6 | 4.648 | −22.5% | −2.1400 to −0.5639 | yes: GAIN |
| node-hours | 2.512 | 1.951 | −22.4% | −0.8935 to −0.2295 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.3 | 271.9 | +0.2% | −0.2130 to +1.5383 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.3 | 229.4 | −15.5% | −67.0543 to −16.7746 | yes: GAIN |
| response time (ms), mean | 309.4 | 282.6 | −8.7% | −39.3926 to −14.2701 | yes: GAIN |
| response time (ms), 95th percentile | 1219 | 1263 | +3.6% | −34.7067 to +122.5147 | no |
| response time (ms), 99th percentile | 1561 | 1599 | +2.4% | −71.3585 to +145.9037 | no |
| time over the response line (% of samples) | 9.602 | 9.066 | −5.6% | −1.7607 to +0.6889 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.2 | 7.2 | ±0.0% | −1.3903 to +1.3903 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 91.3 | +91.300 (native is 0) | +43.6533 to +138.9467 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.74 | 18.84 | +12.6% | −1.6826 to +5.8859 | no |
| utilisation (used / allocatable) | 0.05723 | 0.07428 | +29.8% | +0.0063 to +0.0278 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.374 | 1.361 | −0.9% | −0.0356 to +0.0101 | no |
| Omni's own CPU (cores), mean | 0 | 0.07454 | +0.075 (native is 0) | +0.0660 to +0.0831 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.374 | 1.435 | +4.5% | +0.0316 to +0.0919 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 488.3 | 407.5 | −16.5% | −132.9456 to −28.6199 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.969 | 2.114 | +7.4% | −0.0230 to +0.3136 | no |
| pods started | 0.2 | 0.3 | +50.0% | −0.4278 to +0.6278 | no |
| pod start wait, total (s) | 0.4 | 0.6 | +50.0% | −0.9081 to +1.3081 | no |
| pod start wait, mean (s) | 0.4 | 0.6 | +50.0% | −0.9081 to +1.3081 | no |
| host CPU busy, the real machine under kind (%) | 41.88 | 44.95 | +7.3% | +2.3714 to +3.7720 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791.4 | 800 | +1.1% | −0.6665 to +17.8665 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.751 | −37.5% | −3.1974 to −1.3012 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8958 | 1.254 | +40.0% | −0.1442 to +0.8608 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.3 | 3.4 | +47.8% | −1.3421 to +3.5421 | no |
| queue: job turnaround, submitted to done, mean (s) | 97.98 | 104.9 | +7.1% | +0.2653 to +13.6264 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 2.517 | 2.512 | −0.2% | −0.0147 to +0.0054 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.3 | −0.1% | −1.5435 to +0.7603 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 271.3 | −0.1% | −1.5435 to +0.7603 | no |
| response time (ms), mean | 273.5 | 309.4 | +13.1% | −7.6514 to +79.4732 | no |
| response time (ms), 95th percentile | 899.5 | 1219 | +35.5% | −20.8277 to +660.1367 | no |
| response time (ms), 99th percentile | 1174 | 1561 | +33.0% | +35.5361 to +738.8887 | yes: LOSS |
| time over the response line (% of samples) | 10.61 | 9.602 | −9.5% | −3.9058 to +1.8804 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 7.2 | +33.3% | −0.1892 to +3.7892 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.955 | 16.74 | +110.4% | +3.1973 to +14.3627 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05732 | 0.05723 | −0.1% | −0.0014 to +0.0013 | no |
| CPU used (cores), mean | 1.376 | 1.374 | −0.1% | −0.0340 to +0.0300 | no |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.376 | 1.374 | −0.1% | −0.0340 to +0.0300 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 483.7 | 488.3 | +0.9% | −7.2239 to +16.3510 | no |
| HPA replicas, mean | 1.957 | 1.969 | +0.6% | −0.1403 to +0.1646 | no |
| pods started | 0 | 0.2 | +0.200 (native is 0) | −0.1016 to +0.5016 | no |
| pod start wait, total (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| pod start wait, mean (s) | 0 | 0.4 | +0.400 (native is 0) | −0.2032 to +1.0032 | no |
| host CPU busy, the real machine under kind (%) | 39.56 | 41.88 | +5.9% | +1.2675 to +3.3688 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 767.6 | 791.4 | +3.1% | +1.2560 to +46.3440 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 6 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.8958 | +1435.7% | +0.6169 to +1.0581 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 2.3 | +666.7% | +0.3829 to +3.6171 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 72 | 97.98 | +36.1% | +4.0254 to +47.9246 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.398 | −26.7% | −2.4977 to −0.7064 | yes: GAIN |
| node-hours | 2.517 | 1.844 | −26.7% | −1.0491 to −0.2956 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.1 | −0.2% | −1.5482 to +0.4434 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 220.7 | −18.8% | −79.8477 to −22.0613 | yes: GAIN |
| response time (ms), mean | 273.5 | 262.1 | −4.2% | −30.7624 to +7.8551 | no |
| response time (ms), 95th percentile | 899.5 | 1006 | +11.9% | −18.2284 to +232.0034 | no |
| response time (ms), 99th percentile | 1174 | 1312 | +11.8% | −20.0362 to +296.8212 | no |
| time over the response line (% of samples) | 10.61 | 10.77 | +1.4% | −0.2678 to +0.5744 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 5.8 | +7.4% | −0.4396 to +1.2396 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.7 | +145.700 (native is 0) | +65.4849 to +225.9151 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.955 | 8.887 | +11.7% | −1.3601 to +3.2235 | no |
| utilisation (used / allocatable) | 0.05732 | 0.07672 | +33.9% | +0.0084 to +0.0304 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.376 | 1.325 | −3.7% | −0.1042 to +0.0021 | no |
| Omni's own CPU (cores), mean | 0 | 0.06935 | +0.069 (native is 0) | +0.0627 to +0.0760 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.376 | 1.394 | +1.3% | −0.0404 to +0.0770 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 483.7 | 402.2 | −16.9% | −124.4654 to −38.6250 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.957 | 2.143 | +9.5% | −0.1008 to +0.4731 | no |
| pods started | 0 | 1 | +1.000 (native is 0) | −0.0116 to +2.0116 | no |
| pod start wait, total (s) | 0 | 2.1 | +2.100 (native is 0) | +0.0923 to +4.1077 | yes: LOSS |
| pod start wait, mean (s) | 0 | 0.875 | +0.875 (native is 0) | +0.0523 to +1.6977 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 39.56 | 42.52 | +7.5% | +2.2572 to +3.6749 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 767.6 | 775.2 | +1.0% | −0.6335 to +15.8335 | no |
| batch: worker machines in service after the queue finished, mean | 6 | 3.585 | −40.2% | −3.6122 to −1.2174 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 0.0375 | −35.7% | −0.0560 to +0.0143 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 0.2 | −33.3% | −0.5060 to +0.3060 | no |
| queue: job turnaround, submitted to done, mean (s) | 72 | 78.93 | +9.6% | −1.0160 to +14.8743 | no |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.398 | −26.7% | −2.4977 to −0.7064 | yes: GAIN |
| node-hours | 2.512 | 1.844 | −26.6% | −1.0455 to −0.2898 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.3 | 271.1 | −0.1% | −1.0300 to +0.7085 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.3 | 220.7 | −18.6% | −79.2293 to −21.8964 | yes: GAIN |
| response time (ms), mean | 309.4 | 262.1 | −15.3% | −74.3846 to −20.3444 | yes: GAIN |
| response time (ms), 95th percentile | 1219 | 1006 | −17.5% | −438.2809 to +12.7469 | no |
| response time (ms), 99th percentile | 1561 | 1312 | −15.9% | −481.7050 to −15.9348 | yes: GAIN |
| time over the response line (% of samples) | 9.602 | 10.77 | +12.1% | −1.8758 to +4.2078 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 7.2 | 5.8 | −19.4% | −3.3720 to +0.5720 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 145.7 | +145.700 (native is 0) | +65.4849 to +225.9151 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 16.74 | 8.887 | −46.9% | −13.8220 to −1.8746 | yes, down (shown, not judged) |
| utilisation (used / allocatable) | 0.05723 | 0.07672 | +34.1% | +0.0074 to +0.0316 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.374 | 1.325 | −3.6% | −0.0873 to −0.0108 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.06935 | +0.069 (native is 0) | +0.0627 to +0.0760 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.374 | 1.394 | +1.5% | −0.0226 to +0.0632 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 488.3 | 402.2 | −17.6% | −138.2306 to −33.9869 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.969 | 2.143 | +8.8% | −0.0728 to +0.4208 | no |
| pods started | 0.2 | 1 | +400.0% | −0.2556 to +1.8556 | no |
| pod start wait, total (s) | 0.4 | 2.1 | +425.0% | −0.4072 to +3.8072 | no |
| pod start wait, mean (s) | 0.4 | 0.875 | +118.7% | −0.5169 to +1.4669 | no |
| host CPU busy, the real machine under kind (%) | 41.88 | 42.52 | +1.5% | +0.1706 to +1.1252 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 791.4 | 775.2 | −2.0% | −30.6634 to −1.7366 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 6 | 3.585 | −40.2% | −3.6122 to −1.2174 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8958 | 0.0375 | −95.8% | −1.1030 to −0.6137 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.3 | 0.2 | −91.3% | −3.9299 to −0.2701 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 97.98 | 78.93 | −19.4% | −33.3827 to −4.7090 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 4.648 | −22.5% | −2.1400 to −0.5639 | yes: GAIN |
| node-hours | 2.517 | 1.951 | −22.5% | −0.8965 to −0.2358 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 271.7 | 271.9 | +0.1% | −0.6191 to +1.1611 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 271.7 | 229.4 | −15.6% | −67.5661 to −17.0461 | yes: GAIN |
| response time (ms), mean | 273.5 | 282.6 | +3.3% | −35.9164 to +54.0754 | no |
| response time (ms), 95th percentile | 899.5 | 1263 | +40.4% | −42.3401 to +769.4571 | no |
| response time (ms), 99th percentile | 1174 | 1599 | +36.2% | +14.5861 to +834.3839 | yes: LOSS |
| time over the response line (% of samples) | 10.61 | 9.066 | −14.6% | −4.9053 to +1.8080 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 5.4 | 7.2 | +33.3% | +0.0221 to +3.5779 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 91.3 | +91.300 (native is 0) | +43.6533 to +138.9467 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 7.955 | 18.84 | +136.8% | +3.3309 to +18.4324 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.05732 | 0.07428 | +29.6% | +0.0070 to +0.0270 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.376 | 1.361 | −1.1% | −0.0591 to +0.0296 | no |
| Omni's own CPU (cores), mean | 0 | 0.07454 | +0.075 (native is 0) | +0.0660 to +0.0831 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.376 | 1.435 | +4.3% | +0.0080 to +0.1116 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 483.7 | 407.5 | −15.8% | −121.0227 to −31.4158 | yes, down (shown, not judged) |
| HPA replicas, mean | 1.957 | 2.114 | +8.0% | −0.0259 to +0.3407 | no |
| pods started | 0 | 0.3 | +0.300 (native is 0) | −0.0455 to +0.6455 | no |
| pod start wait, total (s) | 0 | 0.6 | +0.600 (native is 0) | −0.1689 to +1.3689 | no |
| pod start wait, mean (s) | 0 | 0.6 | +0.600 (native is 0) | −0.1689 to +1.3689 | no |
| host CPU busy, the real machine under kind (%) | 39.56 | 44.95 | +13.6% | +3.9258 to +6.8539 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 767.6 | 800 | +4.2% | +2.6591 to +62.1409 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 6 | 3.751 | −37.5% | −3.1974 to −1.3012 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.05833 | 1.254 | +2050.0% | +0.5717 to +1.8199 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.3 | 3.4 | +1033.3% | +0.3720 to +5.8280 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 72 | 104.9 | +45.7% | +5.7900 to +60.0516 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*