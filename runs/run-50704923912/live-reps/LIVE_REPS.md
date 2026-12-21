# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 12 | 12 | 9.758 | 10.52 |
| node-hours | 5.025 | 5.034 | 4.093 | 4.405 |
| energy, parked workers still on at idle power (Wh, declared model) | 524.3 | 526.4 | 526 | 527.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.3 | 526.4 | 455.5 | 481 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 419 | 555.9 | 478.4 | 704.1 |
| response time (ms), 95th percentile | 1437 | 2140 | 1871 | 3125 |
| response time (ms), 99th percentile | 1895 | 3164 | 2491 | 4126 |
| time over the response line (% of samples) | 19.77 | 18.65 | 23.66 | 25.32 |
| failed requests (%) | 0 | 0 | 0.007194 | 0.008772 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 12.9 | 12.5 | 15.9 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 151.9 | 74.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 31.38 | 40.42 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.13 | 12.39 | 12.38 | 15.04 |
| utilisation (used / allocatable) | 0.03311 | 0.03463 | 0.04151 | 0.04262 |
| CPU used (cores), mean | 1.589 | 1.662 | 1.616 | 1.784 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.05413 | 0.04391 |
| CPU used with Omni's own (cores), mean | 1.589 | 1.662 | 1.67 | 1.828 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 804 | 776.6 | 679 | 649.9 |
| HPA replicas, mean | 4.12 | 4.107 | 4.472 | 4.26 |
| pods started | 0.6 | 0.1 | 2.4 | 1.4 |
| pod start wait, total (s) | 1.4 | 0.2 | 6.1 | 3.7 |
| pod start wait, mean (s) | 0.7 | 0.2 | 2.371 | 1.58 |
| host CPU busy, the real machine under kind (%) | 48.88 | 55.04 | 54.39 | 62.55 |
| host cores (the real machine under kind) | 4 | 4 | 4 | 4 |
| batch: queue finished (s) | 822.7 | 919 | 860 | 1017 |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | 7.71 | 8.986 |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.8917 | 0.15 | 6.404 |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 2.2 | 0.9 | 66.5 |
| queue: job turnaround, submitted to done, mean (s) | 135.3 | 222.3 | 169.3 | 315.6 |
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
| worker nodes in service, mean | 12 | 10.52 | −12.3% | −2.7540 to −0.2060 | yes: GAIN |
| node-hours | 5.034 | 4.405 | −12.5% | −1.1610 to −0.0978 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.4 | 527.5 | +0.2% | −0.9533 to +3.2457 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.4 | 481 | −8.6% | −85.1017 to −5.6143 | yes: GAIN |
| response time (ms), mean | 555.9 | 704.1 | +26.7% | +77.7075 to +218.8045 | yes: LOSS |
| response time (ms), 95th percentile | 2140 | 3125 | +46.0% | +522.8848 to +1447.6852 | yes: LOSS |
| response time (ms), 99th percentile | 3164 | 4126 | +30.4% | +402.3228 to +1522.2544 | yes: LOSS |
| time over the response line (% of samples) | 18.65 | 25.32 | +35.8% | +2.4449 to +10.8985 | yes: LOSS |
| failed requests (%) | 0 | 0.008772 | +0.009 (native is 0) | −0.0111 to +0.0286 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.9 | 15.9 | +23.3% | −0.3210 to +6.3210 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 74.7 | +74.700 (native is 0) | +18.0756 to +131.3244 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.39 | 15.04 | +21.4% | −0.4097 to +5.7164 | no |
| utilisation (used / allocatable) | 0.03463 | 0.04262 | +23.1% | +0.0031 to +0.0129 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.662 | 1.784 | +7.3% | +0.0545 to +0.1895 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04391 | +0.044 (native is 0) | +0.0379 to +0.0499 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.662 | 1.828 | +10.0% | +0.0974 to +0.2345 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 776.6 | 649.9 | −16.3% | −204.9921 to −48.3644 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.107 | 4.26 | +3.7% | −0.1797 to +0.4845 | no |
| pods started | 0.1 | 1.4 | +1300.0% | +0.1791 to +2.4209 | yes: power given |
| pod start wait, total (s) | 0.2 | 3.7 | +1750.0% | +0.3684 to +6.6316 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 1.58 | +690.0% | +0.3326 to +2.4274 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 55.04 | 62.55 | +13.6% | +5.7595 to +9.2599 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 919 | 1017 | +10.7% | +58.8254 to +137.1746 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.986 | −25.1% | −4.9687 to −1.0600 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8917 | 6.404 | +618.2% | −2.3864 to +13.4114 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.2 | 66.5 | +2922.7% | −31.3499 to +159.9499 | no |
| queue: job turnaround, submitted to done, mean (s) | 222.3 | 315.6 | +41.9% | +57.0421 to +129.4579 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 12 | 0.0% | raw −0.0000 to −0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 5.025 | 5.034 | +0.2% | −0.0014 to +0.0201 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 524.3 | 526.4 | +0.4% | +0.9554 to +3.0475 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.3 | 526.4 | +0.4% | +0.9554 to +3.0475 | yes: power given |
| response time (ms), mean | 419 | 555.9 | +32.7% | +13.1984 to +260.4611 | yes: LOSS |
| response time (ms), 95th percentile | 1437 | 2140 | +48.9% | +231.4495 to +1173.1825 | yes: LOSS |
| response time (ms), 99th percentile | 1895 | 3164 | +67.0% | +749.4865 to +1788.4587 | yes: LOSS |
| time over the response line (% of samples) | 19.77 | 18.65 | −5.7% | −2.9479 to +0.6996 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 12.9 | +13.2% | +0.2726 to +2.7274 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.13 | 12.39 | +11.3% | −1.4432 to +3.9565 | no |
| utilisation (used / allocatable) | 0.03311 | 0.03463 | +4.6% | +0.0005 to +0.0026 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.589 | 1.662 | +4.6% | +0.0223 to +0.1234 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 1.589 | 1.662 | +4.6% | +0.0223 to +0.1234 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 804 | 776.6 | −3.4% | −48.3234 to −6.4520 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.12 | 4.107 | −0.3% | −0.1893 to +0.1643 | no |
| pods started | 0.6 | 0.1 | −83.3% | −1.2726 to +0.2726 | no |
| pod start wait, total (s) | 1.4 | 0.2 | −85.7% | −3.1312 to +0.7312 | no |
| pod start wait, mean (s) | 0.7 | 0.2 | −71.4% | −1.5796 to +0.5796 | no |
| host CPU busy, the real machine under kind (%) | 48.88 | 55.04 | +12.6% | +4.5212 to +7.7960 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 822.7 | 919 | +11.7% | +46.7879 to +145.8121 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 12 | ±0.0% | ±0.0000 to ±0.0000 | no |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.8917 | +692.6% | +0.3736 to +1.1847 | yes: LOSS |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 2.2 | +340.0% | +0.8047 to +2.5953 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 135.3 | 222.3 | +64.3% | +43.2331 to +130.8336 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.758 | −18.7% | −3.4928 to −0.9912 | yes: GAIN |
| node-hours | 5.025 | 4.093 | −18.5% | −1.4503 to −0.4129 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.3 | 526 | +0.3% | +0.2043 to +3.0485 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.3 | 455.5 | −13.1% | −108.1069 to −29.6819 | yes: GAIN |
| response time (ms), mean | 419 | 478.4 | +14.2% | +9.0822 to +109.7235 | yes: LOSS |
| response time (ms), 95th percentile | 1437 | 1871 | +30.2% | +199.4537 to +668.8233 | yes: LOSS |
| response time (ms), 99th percentile | 1895 | 2491 | +31.5% | +293.9677 to +899.5919 | yes: LOSS |
| time over the response line (% of samples) | 19.77 | 23.66 | +19.6% | +1.7993 to +5.9700 | yes: LOSS |
| failed requests (%) | 0 | 0.007194 | +0.007 (native is 0) | −0.0091 to +0.0235 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 12.5 | +9.6% | +0.0100 to +2.1900 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 151.9 | +151.900 (native is 0) | +61.8215 to +241.9785 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.13 | 12.38 | +11.2% | −1.8187 to +4.3087 | no |
| utilisation (used / allocatable) | 0.03311 | 0.04151 | +25.4% | +0.0045 to +0.0123 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.589 | 1.616 | +1.7% | −0.0204 to +0.0742 | no |
| Omni's own CPU (cores), mean | 0 | 0.05413 | +0.054 (native is 0) | +0.0496 to +0.0587 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.589 | 1.67 | +5.1% | +0.0301 to +0.1319 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 804 | 679 | −15.5% | −183.7507 to −66.1673 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.12 | 4.472 | +8.6% | +0.0536 to +0.6509 | yes: power given |
| pods started | 0.6 | 2.4 | +300.0% | +0.7444 to +2.8556 | yes: power given |
| pod start wait, total (s) | 1.4 | 6.1 | +335.7% | +1.0363 to +8.3637 | yes: LOSS |
| pod start wait, mean (s) | 0.7 | 2.371 | +238.8% | +0.8987 to +2.4441 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.88 | 54.39 | +11.3% | +4.5617 to +6.4571 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 822.7 | 860 | +4.5% | +16.1421 to +58.4579 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 7.71 | −35.7% | −6.0830 to −2.4965 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 0.15 | +33.3% | −0.0374 to +0.1124 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 0.9 | +80.0% | +0.0306 to +0.7694 | yes: LOSS |
| queue: job turnaround, submitted to done, mean (s) | 135.3 | 169.3 | +25.1% | +19.3760 to +48.6740 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 9.758 | −18.7% | −3.4928 to −0.9912 | yes: GAIN |
| node-hours | 5.034 | 4.093 | −18.7% | −1.4642 to −0.4177 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 526.4 | 526 | −0.1% | −2.3520 to +1.6019 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 526.4 | 455.5 | −13.5% | −109.9164 to −31.8754 | yes: GAIN |
| response time (ms), mean | 555.9 | 478.4 | −13.9% | −156.1108 to +1.2570 | no |
| response time (ms), 95th percentile | 2140 | 1871 | −12.5% | −520.1754 to −16.1796 | yes: GAIN |
| response time (ms), 99th percentile | 3164 | 2491 | −21.2% | −1032.0830 to −312.3026 | yes: GAIN |
| time over the response line (% of samples) | 18.65 | 23.66 | +26.9% | +2.7429 to +7.2747 | yes: LOSS |
| failed requests (%) | 0 | 0.007194 | +0.007 (native is 0) | −0.0091 to +0.0235 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 12.9 | 12.5 | −3.1% | −2.3134 to +1.5134 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 151.9 | +151.900 (native is 0) | +61.8215 to +241.9785 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 12.39 | 12.38 | −0.1% | −1.9391 to +1.9158 | no |
| utilisation (used / allocatable) | 0.03463 | 0.04151 | +19.9% | +0.0022 to +0.0116 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.662 | 1.616 | −2.8% | −0.0689 to −0.0230 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.05413 | +0.054 (native is 0) | +0.0496 to +0.0587 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.662 | 1.67 | +0.5% | −0.0158 to +0.0322 | no |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 776.6 | 679 | −12.6% | −169.4277 to −25.7149 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.107 | 4.472 | +8.9% | +0.0685 to +0.6612 | yes: power given |
| pods started | 0.1 | 2.4 | +2300.0% | +0.9076 to +3.6924 | yes: power given |
| pod start wait, total (s) | 0.2 | 6.1 | +2950.0% | +1.9611 to +9.8389 | yes: LOSS |
| pod start wait, mean (s) | 0.2 | 2.371 | +1085.7% | +1.5535 to +2.7894 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 55.04 | 54.39 | −1.2% | −1.5437 to +0.2453 | no |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 919 | 860 | −6.4% | −88.1848 to −29.8152 | yes: GAIN |
| batch: worker machines in service after the queue finished, mean | 12 | 7.71 | −35.7% | −6.0830 to −2.4965 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.8917 | 0.15 | −83.2% | −1.1636 to −0.3197 | yes: GAIN |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 2.2 | 0.9 | −59.1% | −2.3144 to −0.2856 | yes: GAIN |
| queue: job turnaround, submitted to done, mean (s) | 222.3 | 169.3 | −23.8% | −83.2034 to −22.8132 | yes: GAIN |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 12 | 10.52 | −12.3% | −2.7540 to −0.2060 | yes: GAIN |
| node-hours | 5.025 | 4.405 | −12.3% | −1.1473 to −0.0928 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 524.3 | 527.5 | +0.6% | +1.2902 to +5.0050 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 524.3 | 481 | −8.3% | −83.2467 to −3.4664 | yes: GAIN |
| response time (ms), mean | 419 | 704.1 | +68.0% | +161.1764 to +408.9950 | yes: LOSS |
| response time (ms), 95th percentile | 1437 | 3125 | +117.4% | +1225.7922 to +2149.4098 | yes: LOSS |
| response time (ms), 99th percentile | 1895 | 4126 | +117.8% | +1627.4405 to +2835.0819 | yes: LOSS |
| time over the response line (% of samples) | 19.77 | 25.32 | +28.1% | +0.8392 to +10.2558 | yes: LOSS |
| failed requests (%) | 0 | 0.008772 | +0.009 (native is 0) | −0.0111 to +0.0286 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 11.4 | 15.9 | +39.5% | +1.9264 to +7.0736 | yes: LOSS |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 74.7 | +74.700 (native is 0) | +18.0756 to +131.3244 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 11.13 | 15.04 | +35.1% | +1.0718 to +6.7482 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.03311 | 0.04262 | +28.7% | +0.0054 to +0.0136 | yes, up (shown, not judged) |
| CPU used (cores), mean | 1.589 | 1.784 | +12.3% | +0.1309 to +0.2588 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04391 | +0.044 (native is 0) | +0.0379 to +0.0499 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.589 | 1.828 | +15.0% | +0.1703 to +0.3072 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 804 | 649.9 | −19.2% | −217.1814 to −90.9506 | yes, down (shown, not judged) |
| HPA replicas, mean | 4.12 | 4.26 | +3.4% | −0.1730 to +0.4527 | no |
| pods started | 0.6 | 1.4 | +133.3% | −0.4526 to +2.0526 | no |
| pod start wait, total (s) | 1.4 | 3.7 | +164.3% | −1.0896 to +5.6896 | no |
| pod start wait, mean (s) | 0.7 | 1.58 | +125.7% | +0.0338 to +1.7262 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 48.88 | 62.55 | +28.0% | +11.8639 to +15.4728 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |
| batch: queue finished (s) | 822.7 | 1017 | +23.6% | +140.6482 to +247.9518 | yes: LOSS |
| batch: worker machines in service after the queue finished, mean | 12 | 8.986 | −25.1% | −4.9687 to −1.0600 | yes: GAIN |
| queue: job wait, submitted to its first pod running, mean (s) | 0.1125 | 6.404 | +5592.6% | −1.9346 to +14.5179 | no |
| queue: job wait, submitted to its first pod running, 95th percentile (s) | 0.5 | 66.5 | +13200.0% | −30.3304 to +162.3304 | no |
| queue: job turnaround, submitted to done, mean (s) | 135.3 | 315.6 | +133.2% | +128.4378 to +232.1288 | yes: LOSS |
| queue: jobs unfinished at the window's end | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*