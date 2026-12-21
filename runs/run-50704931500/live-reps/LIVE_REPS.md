# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.21 | 10.33 |
| node-hours | 5.029 | 5.028 | 3.867 | 4.327 |
| energy, parked workers still on at idle power (Wh, declared model) | 523.8 | 524.7 | 525.1 | 526.8 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.8 | 524.7 | 437.4 | 474.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 371 | 531.6 | 413.2 | 672.2 |
| response time (ms), 95th percentile | 1268 | 1800 | 1551 | 2462 |
| response time (ms), 99th percentile | 1691 | 2278 | 2051 | 3171 |
| time over the response line (% of samples) | 14.48 | 22.13 | 18.07 | 31.63 |
| failed requests (%) | 0 | 0 | 0 | 0.008197 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.5 | 12.5 | 10.4 | 15.2 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 206.2 | 142.9 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 29.91 | 30.83 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.58 | 10.7 | 12.25 | 16.96 |
| utilisation (used / allocatable) | 0.0318 | 0.03356 | 0.04215 | 0.04196 |
| CPU used (cores), mean | 1.526 | 1.611 | 1.535 | 1.732 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05623 | 0.05747 |
| CPU used with Omni's own (cores), mean | 1.526 | 1.611 | 1.592 | 1.79 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 840.1 | 800.2 | 686.3 | 660.8 |
| HPA replicas, mean | 4.019 | 4.019 | 4.652 | 4.674 |
| pods started | 0.3 | 0.1 | 2.4 | 2.7 |
| pod start wait, total (s) | 0.5 | 0.4 | 7 | 9.4 |
| pod start wait, mean (s) | 0.4 | 0.4 | 1.767 | 2.393 |
| host CPU busy, the real machine under kind (%) | 47.81 | 53.52 | 52.96 | 61.39 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 805.7 | 887.3 | 833.1 | 971.6 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 7.277 | 8.447 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0875 | 6.629 | 0.1125 | 13.65 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 51.1 | 0.7 | 84.4 |
| queue: job turnaround, submitted to done, mean (s) | 115.8 | 168.6 | 141.7 | 247.7 |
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
| worker nodes in service, mean | 12 | 10.33 | −13.9% | −2.7857 to −0.5570 | yes: GAIN |
| node-hours | 5.028 | 4.327 | −13.9% | −1.1578 to −0.2438 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.7 | 526.8 | +0.4% | +0.1687 to +4.1607 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.7 | 474.2 | −9.6% | −84.3095 to −16.5819 | yes: GAIN |
| response time (ms), mean | 531.6 | 672.2 | +26.4% | +35.1792 to +245.9392 | yes: LOSS |
| response time (ms), 95th percentile | 1800 | 2462 | +36.8% | +304.5799 to +1020.3691 | yes: LOSS |
| response time (ms), 99th percentile | 2278 | 3171 | +39.2% | +487.8275 to +1297.1507 | yes: LOSS |
| time over the response line (% of samples) | 22.13 | 31.63 | +43.0% | +2.6120 to +16.3968 | yes: LOSS |
| failed requests (%) | 0 | 0.008197 | +0.008 (native is 0) | −0.0103 to +0.0267 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.5 | 15.2 | +21.6% | +0.6475 to +4.7525 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 142.9 | +142.900 (native is 0) | +46.8501 to +238.9499 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.7 | 16.96 | +58.5% | +4.2367 to +8.2767 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03356 | 0.04196 | +25.0% | +0.0042 to +0.0125 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.611 | 1.732 | +7.6% | +0.0725 to +0.1708 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05747 | +0.057 (native is 0) | +0.0514 to +0.0635 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.611 | 1.79 | +11.1% | +0.1350 to +0.2232 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 800.2 | 660.8 | −17.4% | −210.3445 to −68.5521 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.019 | 4.674 | +16.3% | +0.2538 to +1.0575 | yes: power given |
| pods started | 0.1 | 2.7 | +2600.0% | +0.7469 to +4.4531 | yes: power given |
| pod start wait, total (s) | 0.4 | 9.4 | +2250.0% | +0.7817 to +17.2183 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 2.393 | +498.3% | +0.7638 to +3.2229 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.52 | 61.39 | +14.7% | +6.9137 to +8.8215 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 887.3 | 971.6 | +9.5% | +55.2264 to +113.3736 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.447 | −29.6% | −5.6362 to −1.4691 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 6.629 | 13.65 | +106.0% | −11.2450 to +25.2950 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 51.1 | 84.4 | +65.2% | −64.8765 to +131.4765 | no |
| queue: job turnaround, submitted to done, mean (s) | 168.6 | 247.7 | +46.9% | +50.7627 to +107.2873 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.029 | 5.028 | −0.0% | −0.0197 to +0.0164 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 523.8 | 524.7 | +0.2% | −1.1852 to +2.9570 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.8 | 524.7 | +0.2% | −1.1852 to +2.9570 | no |
| response time (ms), mean | 371 | 531.6 | +43.3% | +20.4077 to +300.9220 | yes: LOSS |
| response time (ms), 95th percentile | 1268 | 1800 | +42.0% | +203.6709 to +860.2161 | yes: LOSS |
| response time (ms), 99th percentile | 1691 | 2278 | +34.7% | +215.7368 to +958.4280 | yes: LOSS |
| time over the response line (% of samples) | 14.48 | 22.13 | +52.8% | +4.0954 to +11.1947 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.5 | 12.5 | +47.1% | +1.7633 to +6.2367 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.58 | 10.7 | +1.1% | −2.2713 to +2.5146 | no |
| utilisation (used / allocatable) | 0.0318 | 0.03356 | +5.5% | +0.0009 to +0.0026 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.526 | 1.611 | +5.5% | +0.0456 to +0.1230 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.526 | 1.611 | +5.5% | +0.0456 to +0.1230 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 840.1 | 800.2 | −4.7% | −54.5339 to −25.2194 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.019 | 4.019 | −0.0% | −0.2016 to +0.2006 | no |
| pods started | 0.3 | 0.1 | −66.7% | −0.7642 to +0.3642 | no |
| pod start wait, total (s) | 0.5 | 0.4 | −20.0% | −1.3818 to +1.1818 | no |
| pod start wait, mean (s) | 0.4 | 0.4 | ±0.0% | −1.2158 to +1.2158 | no |
| host CPU busy, the real machine under kind (%) | 47.81 | 53.52 | +11.9% | +3.9686 to +7.4501 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 805.7 | 887.3 | +10.1% | +21.1621 to +142.0379 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0875 | 6.629 | +7476.2% | −7.6593 to +20.7427 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 51.1 | +7200.0% | −62.3492 to +163.1492 | no |
| queue: job turnaround, submitted to done, mean (s) | 115.8 | 168.6 | +45.6% | +17.9347 to +87.7236 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.21 | −23.2% | −4.3358 to −1.2434 | yes: GAIN |
| node-hours | 5.029 | 3.867 | −23.1% | −1.8175 to −0.5071 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.8 | 525.1 | +0.3% | −0.9251 to +3.5507 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.8 | 437.4 | −16.5% | −136.3361 to −36.4341 | yes: GAIN |
| response time (ms), mean | 371 | 413.2 | +11.4% | −15.1168 to +99.5935 | no |
| response time (ms), 95th percentile | 1268 | 1551 | +22.3% | +96.9557 to +468.6033 | yes: LOSS |
| response time (ms), 99th percentile | 1691 | 2051 | +21.3% | +82.7166 to +637.1816 | yes: LOSS |
| time over the response line (% of samples) | 14.48 | 18.07 | +24.8% | +1.6921 to +5.4857 | yes: LOSS |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.5 | 10.4 | +22.4% | +0.2327 to +3.5673 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.2 | +206.200 (native is 0) | +111.3051 to +301.0949 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.58 | 12.26 | +15.8% | −1.0289 to +4.3755 | no |
| utilisation (used / allocatable) | 0.0318 | 0.04215 | +32.5% | +0.0049 to +0.0157 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.526 | 1.535 | +0.6% | −0.0488 to +0.0665 | no |
| Omni's own CPU (cores), mean | 0 | 0.05623 | +0.056 (native is 0) | +0.0525 to +0.0600 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.526 | 1.592 | +4.3% | +0.0051 to +0.1251 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 840.1 | 686.3 | −18.3% | −232.7919 to −74.7165 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.019 | 4.652 | +15.7% | +0.1380 to +1.1279 | yes: power given |
| pods started | 0.3 | 2.4 | +700.0% | +0.5023 to +3.6977 | yes: power given |
| pod start wait, total (s) | 0.5 | 7 | +1300.0% | +0.3352 to +12.6648 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 1.767 | +341.7% | −0.0921 to +2.8255 | no |
| host CPU busy, the real machine under kind (%) | 47.81 | 52.96 | +10.8% | +3.9109 to +6.3962 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 805.7 | 833.1 | +3.4% | +1.5625 to +53.2375 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 7.277 | −39.4% | −6.8100 to −2.6357 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0875 | 0.1125 | +28.6% | −0.0412 to +0.0912 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 0.7 | ±0.0% | −0.5840 to +0.5840 | no |
| queue: job turnaround, submitted to done, mean (s) | 115.8 | 141.7 | +22.4% | +4.6260 to +47.2324 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.21 | −23.2% | −4.3358 to −1.2434 | yes: GAIN |
| node-hours | 5.028 | 3.867 | −23.1% | −1.8086 to −0.5127 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.7 | 525.1 | +0.1% | −1.8776 to +2.7314 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.7 | 437.4 | −16.6% | −136.1483 to −38.3937 | yes: GAIN |
| response time (ms), mean | 531.6 | 413.2 | −22.3% | −206.4188 to −30.4342 | yes: GAIN |
| response time (ms), 95th percentile | 1800 | 1551 | −13.8% | −451.7190 to −46.6090 | yes: GAIN |
| response time (ms), 99th percentile | 2278 | 2051 | −10.0% | −482.6374 to +28.3708 | no |
| time over the response line (% of samples) | 22.13 | 18.07 | −18.3% | −6.7365 to −1.3758 | yes: GAIN |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.5 | 10.4 | −16.8% | −4.4471 to +0.2471 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 206.2 | +206.200 (native is 0) | +111.3051 to +301.0949 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.7 | 12.26 | +14.5% | −1.1059 to +4.2092 | no |
| utilisation (used / allocatable) | 0.03356 | 0.04215 | +25.6% | +0.0029 to +0.0143 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.611 | 1.535 | −4.7% | −0.1202 to −0.0306 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05623 | +0.056 (native is 0) | +0.0525 to +0.0600 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.611 | 1.592 | −1.2% | −0.0663 to +0.0279 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 800.2 | 686.3 | −14.2% | −189.7119 to −38.0432 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.019 | 4.652 | +15.8% | +0.1355 to +1.1314 | yes: power given |
| pods started | 0.1 | 2.4 | +2300.0% | +0.6463 to +3.9537 | yes: power given |
| pod start wait, total (s) | 0.4 | 7 | +1650.0% | +0.6707 to +12.5293 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 1.767 | +341.7% | +0.1961 to +2.5372 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 53.52 | 52.96 | −1.0% | −1.8191 to +0.7074 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 887.3 | 833.1 | −6.1% | −91.6379 to −16.7621 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 7.277 | −39.4% | −6.8100 to −2.6357 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 6.629 | 0.1125 | −98.3% | −20.7238 to +7.6904 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 51.1 | 0.7 | −98.6% | −163.1492 to +62.3492 | no |
| queue: job turnaround, submitted to done, mean (s) | 168.6 | 141.7 | −16.0% | −45.2249 to −8.5751 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.33 | −13.9% | −2.7857 to −0.5570 | yes: GAIN |
| node-hours | 5.029 | 4.327 | −14.0% | −1.1654 to −0.2396 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 523.8 | 526.8 | +0.6% | +1.7437 to +4.3575 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 523.8 | 474.2 | −9.5% | −84.4226 to −14.6970 | yes: GAIN |
| response time (ms), mean | 371 | 672.2 | +81.2% | +181.6871 to +420.7611 | yes: LOSS |
| response time (ms), 95th percentile | 1268 | 2462 | +94.2% | +762.4217 to +1626.4143 | yes: LOSS |
| response time (ms), 99th percentile | 1691 | 3171 | +87.5% | +981.0907 to +1978.0523 | yes: LOSS |
| time over the response line (% of samples) | 14.48 | 31.63 | +118.4% | +11.2160 to +23.0829 | yes: LOSS |
| failed requests (%) | 0 | 0.008197 | +0.008 (native is 0) | −0.0103 to +0.0267 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 8.5 | 15.2 | +78.8% | +4.0225 to +9.3775 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 142.9 | +142.900 (native is 0) | +46.8501 to +238.9499 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 10.58 | 16.96 | +60.3% | +4.6776 to +8.0791 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.0318 | 0.04196 | +31.9% | +0.0064 to +0.0139 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.526 | 1.732 | +13.5% | +0.1459 to +0.2660 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05747 | +0.057 (native is 0) | +0.0514 to +0.0635 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.526 | 1.79 | +17.3% | +0.2063 to +0.3205 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 840.1 | 660.8 | −21.3% | −253.1341 to −105.5159 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.019 | 4.674 | +16.3% | +0.2841 to +1.0261 | yes: power given |
| pods started | 0.3 | 2.7 | +800.0% | +0.3712 to +4.4288 | yes: power given |
| pod start wait, total (s) | 0.5 | 9.4 | +1780.0% | +0.2408 to +17.5592 | yes: LOSS |
| pod start wait, mean (s) | 0.4 | 2.393 | +498.3% | +0.3987 to +3.5879 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 47.81 | 61.39 | +28.4% | +12.0924 to +15.0615 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 805.7 | 971.6 | +20.6% | +99.6411 to +232.1589 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.447 | −29.6% | −5.6362 to −1.4691 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.0875 | 13.65 | +15504.8% | −6.7707 to +33.9041 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.7 | 84.4 | +11957.1% | −41.2053 to +208.6053 | no |
| queue: job turnaround, submitted to done, mean (s) | 115.8 | 247.7 | +113.8% | +89.8457 to +173.8626 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*