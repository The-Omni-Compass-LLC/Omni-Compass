# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.52 | 1.518 | 1.509 | 1.505 |
| energy, parked workers still on at idle power (Wh, declared model) | 159.6 | 160.3 | 158.5 | 159.2 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.6 | 160.3 | 158.5 | 159.2 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 145.1 | 152.8 | 144.9 | 150.2 |
| response time (ms), 95th percentile | 289.7 | 299.1 | 284.5 | 294 |
| response time (ms), 99th percentile | 423.5 | 424 | 392.9 | 419 |
| time over the response line (% of samples) | 0.3823 | 0.463 | 0.3058 | 0.3598 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | 0 | 0.1 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 6.1 | 6.7 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2917 | 0.05333 | 0.5 | 0.3083 |
| utilisation (used / allocatable) | 0.03817 | 0.04273 | 0.03875 | 0.04346 |
| CPU used (cores), mean | 0.916 | 1.026 | 0.9301 | 1.043 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.03123 | 0.04897 |
| CPU used with Omni's own (cores), mean | 0.916 | 1.026 | 0.9613 | 1.092 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 687.9 | 618.6 | 678.8 | 609.5 |
| HPA replicas, mean | 8.959 | 8.992 | 10.16 | 10.25 |
| pods started | 4.8 | 4.4 | 7 | 7 |
| pod start wait, total (s) | 6.7 | 8.1 | 10 | 12.4 |
| pod start wait, mean (s) | 1.405 | 1.832 | 1.401 | 1.812 |
| host CPU busy, the real machine under kind (%) | 27.82 | 31.78 | 29.29 | 34.07 |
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
| node-hours | 1.518 | 1.505 | −0.8% | −0.0154 to −0.0103 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 160.3 | 159.2 | −0.7% | −1.5799 to −0.7880 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.3 | 159.2 | −0.7% | −1.5799 to −0.7880 | yes: GAIN |
| response time (ms), mean | 152.8 | 150.2 | −1.7% | −5.3870 to +0.2235 | no |
| response time (ms), 95th percentile | 299.1 | 294 | −1.7% | −15.1201 to +4.9801 | no |
| response time (ms), 99th percentile | 424 | 419 | −1.2% | −29.2735 to +19.2483 | no |
| time over the response line (% of samples) | 0.463 | 0.3598 | −22.3% | −0.2739 to +0.0675 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0.1 | ±0.0% | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 6.7 | +6.700 (native is 0) | +4.6200 to +8.7800 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.3083 | +478.1% | +0.0186 to +0.4914 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.04273 | 0.04346 | +1.7% | −0.0000 to +0.0015 | no |
| CPU used (cores), mean | 1.026 | 1.043 | +1.7% | −0.0006 to +0.0353 | no |
| Omni's own CPU (cores), mean | 0 | 0.04897 | +0.049 (native is 0) | +0.0433 to +0.0547 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.026 | 1.092 | +6.5% | +0.0440 to +0.0886 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 618.6 | 609.5 | −1.5% | −18.9131 to +0.6833 | no |
| HPA replicas, mean | 8.992 | 10.25 | +13.9% | +0.4191 to +2.0874 | yes: power given |
| pods started | 4.4 | 7 | +59.1% | +0.6866 to +4.5134 | yes: power given |
| pod start wait, total (s) | 8.1 | 12.4 | +53.1% | +0.4992 to +8.1008 | yes: LOSS |
| pod start wait, mean (s) | 1.832 | 1.812 | −1.1% | −0.3156 to +0.2767 | no |
| host CPU busy, the real machine under kind (%) | 31.78 | 34.07 | +7.2% | +1.5822 to +2.9960 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.52 | 1.518 | −0.1% | −0.0108 to +0.0065 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 159.6 | 160.3 | +0.5% | −0.0693 to +1.6446 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.6 | 160.3 | +0.5% | −0.0693 to +1.6446 | no |
| response time (ms), mean | 145.1 | 152.8 | +5.3% | +2.3950 to +12.9000 | yes: LOSS |
| response time (ms), 95th percentile | 289.7 | 299.1 | +3.2% | −2.9792 to +21.7842 | no |
| response time (ms), 99th percentile | 423.5 | 424 | +0.1% | −28.0044 to +29.0910 | no |
| time over the response line (% of samples) | 0.3823 | 0.463 | +21.1% | −0.1538 to +0.3152 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2917 | 0.05333 | −81.7% | −0.4997 to +0.0230 | no |
| utilisation (used / allocatable) | 0.03817 | 0.04273 | +12.0% | +0.0040 to +0.0051 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.916 | 1.026 | +12.0% | +0.0958 to +0.1233 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.916 | 1.026 | +12.0% | +0.0958 to +0.1233 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 687.9 | 618.6 | −10.1% | −76.6762 to −61.9767 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.959 | 8.992 | +0.4% | −0.0799 to +0.1475 | no |
| pods started | 4.8 | 4.4 | −8.3% | −1.0032 to +0.2032 | no |
| pod start wait, total (s) | 6.7 | 8.1 | +20.9% | +0.2222 to +2.5778 | yes: LOSS |
| pod start wait, mean (s) | 1.405 | 1.832 | +30.4% | +0.1832 to +0.6701 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 27.82 | 31.78 | +14.2% | +3.5431 to +4.3747 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | ±0.0% | −0.0000 to +0.0000 | no |
| node-hours | 1.52 | 1.509 | −0.7% | −0.0209 to −0.0011 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 159.6 | 158.5 | −0.6% | −1.9879 to −0.0860 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.6 | 158.5 | −0.6% | −1.9879 to −0.0860 | yes: GAIN |
| response time (ms), mean | 145.1 | 144.9 | −0.2% | −3.5927 to +3.0964 | no |
| response time (ms), 95th percentile | 289.7 | 284.5 | −1.8% | −15.7744 to +5.5184 | no |
| response time (ms), 99th percentile | 423.5 | 392.9 | −7.2% | −58.6826 to −2.4534 | yes: GAIN |
| time over the response line (% of samples) | 0.3823 | 0.3058 | −20.0% | −0.3208 to +0.1677 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 6.1 | +6.100 (native is 0) | +5.0100 to +7.1900 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2917 | 0.5 | +71.4% | −0.0424 to +0.4591 | no |
| utilisation (used / allocatable) | 0.03817 | 0.03875 | +1.5% | −0.0003 to +0.0014 | no |
| CPU used (cores), mean | 0.916 | 0.9301 | +1.5% | −0.0066 to +0.0348 | no |
| Omni's own CPU (cores), mean | 0 | 0.03123 | +0.031 (native is 0) | +0.0282 to +0.0342 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.916 | 0.9613 | +4.9% | +0.0222 to +0.0684 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 687.9 | 678.8 | −1.3% | −23.5166 to +5.3684 | no |
| HPA replicas, mean | 8.959 | 10.16 | +13.4% | +0.4436 to +1.9521 | yes: power given |
| pods started | 4.8 | 7 | +45.8% | +0.8179 to +3.5821 | yes: power given |
| pod start wait, total (s) | 6.7 | 10 | +49.3% | +0.6653 to +5.9347 | yes: LOSS |
| pod start wait, mean (s) | 1.405 | 1.401 | −0.3% | −0.2309 to +0.2236 | no |
| host CPU busy, the real machine under kind (%) | 27.82 | 29.29 | +5.3% | +0.9393 to +1.9933 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.518 | 1.509 | −0.6% | −0.0142 to −0.0034 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 160.3 | 158.5 | −1.1% | −2.4308 to −1.2183 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.3 | 158.5 | −1.1% | −2.4308 to −1.2183 | yes: GAIN |
| response time (ms), mean | 152.8 | 144.9 | −5.2% | −12.8068 to −2.9844 | yes: GAIN |
| response time (ms), 95th percentile | 299.1 | 284.5 | −4.9% | −27.1942 to −1.8668 | yes: GAIN |
| response time (ms), 99th percentile | 424 | 392.9 | −7.3% | −53.3094 to −8.9132 | yes: GAIN |
| time over the response line (% of samples) | 0.463 | 0.3058 | −34.0% | −0.3637 to +0.0493 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0.1 | 0 | −100.0% | −0.3262 to +0.1262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 6.1 | +6.100 (native is 0) | +5.0100 to +7.1900 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05333 | 0.5 | +837.5% | +0.2057 to +0.6876 | yes, up (shown, not judged) |
| utilisation (used / allocatable) | 0.04273 | 0.03875 | −9.3% | −0.0047 to −0.0033 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.026 | 0.9301 | −9.3% | −0.1128 to −0.0782 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.03123 | +0.031 (native is 0) | +0.0282 to +0.0342 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.026 | 0.9613 | −6.3% | −0.0830 to −0.0455 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 618.6 | 678.8 | +9.7% | +47.7951 to +72.7095 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.992 | 10.16 | +12.9% | +0.4126 to +1.9154 | yes: power given |
| pods started | 4.4 | 7 | +59.1% | +1.3293 to +3.8707 | yes: power given |
| pod start wait, total (s) | 8.1 | 10 | +23.5% | −1.3597 to +5.1597 | no |
| pod start wait, mean (s) | 1.832 | 1.401 | −23.5% | −0.7903 to −0.0703 | yes: GAIN |
| host CPU busy, the real machine under kind (%) | 31.78 | 29.29 | −7.8% | −2.9750 to −2.0103 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.52 | 1.505 | −1.0% | −0.0215 to −0.0085 | yes: GAIN |
| energy, parked workers still on at idle power (Wh, declared model) | 159.6 | 159.2 | −0.2% | −0.9122 to +0.1195 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 159.6 | 159.2 | −0.2% | −0.9122 to +0.1195 | no |
| response time (ms), mean | 145.1 | 150.2 | +3.5% | +2.1577 to +7.9738 | yes: LOSS |
| response time (ms), 95th percentile | 289.7 | 294 | +1.5% | −2.1021 to +10.7671 | no |
| response time (ms), 99th percentile | 423.5 | 419 | −1.1% | −27.3810 to +18.4424 | no |
| time over the response line (% of samples) | 0.3823 | 0.3598 | −5.9% | −0.2800 to +0.2351 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0.1 | +0.100 (native is 0) | −0.1262 to +0.3262 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 6.7 | +6.700 (native is 0) | +4.6200 to +8.7800 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.2917 | 0.3083 | +5.7% | −0.2828 to +0.3162 | no |
| utilisation (used / allocatable) | 0.03817 | 0.04346 | +13.9% | +0.0043 to +0.0063 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.916 | 1.043 | +13.9% | +0.1033 to +0.1506 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04897 | +0.049 (native is 0) | +0.0433 to +0.0547 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.916 | 1.092 | +19.2% | +0.1472 to +0.2046 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 687.9 | 609.5 | −11.4% | −90.6530 to −66.2297 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.959 | 10.25 | +14.4% | +0.4804 to +2.0937 | yes: power given |
| pods started | 4.8 | 7 | +45.8% | +0.1268 to +4.2732 | yes: power given |
| pod start wait, total (s) | 6.7 | 12.4 | +85.1% | +2.3953 to +9.0047 | yes: LOSS |
| pod start wait, mean (s) | 1.405 | 1.812 | +29.0% | +0.1563 to +0.6580 | yes: LOSS |
| host CPU busy, the real machine under kind (%) | 27.82 | 34.07 | +22.5% | +5.2758 to +7.2202 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*