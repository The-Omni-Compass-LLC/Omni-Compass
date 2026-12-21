# Repeated live runs on kind (native against omni: Omni-Compass on top of native)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

<!-- how to read this receipt (tools/readings.py) -->
**How to read this receipt.** Every judged row reads one of three words, decided by what its gauge is for and never by the plus or minus sign of its number. **GAIN**: the gauge moved toward its declared aim against native (more work done, a shorter wait, fewer misses or failures, or a resource cut). **STEADY**: native and Omni-Compass within 0.5% of each other (the mean of the three runs' changes under the 0.5% floor, or no change at all), or the knob is at its limit on native. **LOSS**: the gauge moved away from its aim (less work done, a longer wait, more misses or failures). A resource spent or held (energy, the power drawn and its peaks and swings, machines, memory, processor time, a bill, wear) that fell is a cut, a GAIN; one that rose is **power given**, what Omni-Compass put in to buy the work and the speed shown beside it, always shown and never called a loss; work bought with each unit of a resource (work per energy) that fell is power given too. So a minus can read GAIN (a response time cut) and a plus can read LOSS (failed requests up). A change of 0.5% or more, the mean of the three runs' changes, reads GAIN, LOSS or power given: **in all three of our runs** where A, B and C moved the same way with every interval clear of zero, otherwise **by the mean of our three runs**, with the count of runs beyond the noise beside it; **the runs disagree** names runs that moved 0.5% or more in opposite directions, a test unstable there; **shown, not judged** is a gauge declared shown only. The output follows the input: every reading is the result of the tune, the wiring and the load it names, and where a reading elsewhere differs the first presumption is the wiring (`DISCLOSURES.md`, section 4). The full key, letter by letter: `docs/HOW_TO_READ_THE_RESULTS.md`. Run and scored by The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.
<!-- end: how to read this receipt -->

## All columns, mean over repetitions

| Gauge | the organism alone (no orchestrator) | native | omni on the organism alone | omni |
|---|---:|---:|---:|---:|
| worker nodes in service, mean | 6 | 6 | 6 | 6 |
| node-hours | 1.514 | 1.517 | 1.512 | 1.51 |
| energy, parked workers still on at idle power (Wh, declared model) | 158.8 | 160.1 | 158.8 | 159.5 |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.8 | 160.1 | 158.8 | 159.5 |
| energy, the machine's own meter over the window (Wh; the processor's RAPL counters, class P) | nan | nan | nan | nan |
| energy Kepler attributes to the service's pods (Wh; its split of the meter by each pod's CPU time: shown, not judged) | nan | nan | nan | nan |
| energy, Kepler's reading of the same counters (Wh; Kepler 0.11.4: shown, not judged) | nan | nan | nan | nan |
| response time (ms), mean | 133.4 | 136 | 132.6 | 137.5 |
| response time (ms), 95th percentile | 271.7 | 273.2 | 266.8 | 272.8 |
| response time (ms), 99th percentile | 375.5 | 374.8 | 374.9 | 372.4 |
| time over the response line (% of samples) | 0.2296 | 0.1666 | 0.2035 | 0.1927 |
| failed requests (%) | 0 | 0 | 0 | 0 |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | 0 | 0 |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | 5.8 | 5.1 |
| governor's additions decided while the service was still inside its line (% of its additions) | nan | nan | 100 | 100 |
| pods with no machine to take them (unschedulable) | 0 | 0 | 0 | 0 |
| time pods had no machine to take them, pod-minutes | 0 | 0 | 0 | 0 |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1333 | 0.05167 | 0.4067 | 0.305 |
| utilisation (used / allocatable) | 0.03749 | 0.04219 | 0.03817 | 0.04234 |
| CPU used (cores), mean | 0.8998 | 1.013 | 0.9161 | 1.016 |
| Omni's own CPU (cores), mean | 0 | 0 | 0.02979 | 0.04598 |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.013 | 0.9458 | 1.062 |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 700.7 | 627.2 | 690.3 | 625.8 |
| HPA replicas, mean | 8.948 | 8.946 | 9.887 | 9.732 |
| pods started | 4.8 | 4.5 | 6.6 | 5.9 |
| pod start wait, total (s) | 7.1 | 7.6 | 9.5 | 9.8 |
| pod start wait, mean (s) | 1.447 | 1.695 | 1.404 | 1.451 |
| host CPU busy, the real machine under kind (%) | 27.5 | 31.47 | 28.96 | 33.31 |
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
| node-hours | 1.517 | 1.51 | −0.5% | −0.0149 to +0.0012 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 160.1 | 159.5 | −0.4% | −1.4962 to +0.1495 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.1 | 159.5 | −0.4% | −1.4962 to +0.1495 | no |
| response time (ms), mean | 136 | 137.5 | +1.1% | −1.8914 to +4.9967 | no |
| response time (ms), 95th percentile | 273.2 | 272.8 | −0.2% | −16.8397 to +15.9277 | no |
| response time (ms), 99th percentile | 374.8 | 372.4 | −0.6% | −28.0891 to +23.3443 | no |
| time over the response line (% of samples) | 0.1666 | 0.1927 | +15.7% | −0.0316 to +0.0838 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.1 | +5.100 (native is 0) | +4.0634 to +6.1366 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05167 | 0.305 | +490.3% | −0.0601 to +0.5668 | no |
| utilisation (used / allocatable) | 0.04219 | 0.04234 | +0.4% | −0.0004 to +0.0007 | no |
| CPU used (cores), mean | 1.013 | 1.016 | +0.4% | −0.0089 to +0.0161 | no |
| Omni's own CPU (cores), mean | 0 | 0.04598 | +0.046 (native is 0) | +0.0401 to +0.0518 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.013 | 1.062 | +4.9% | +0.0324 to +0.0667 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 627.2 | 625.8 | −0.2% | −8.6212 to +5.9027 | no |
| HPA replicas, mean | 8.946 | 9.732 | +8.8% | +0.0565 to +1.5150 | yes: power given |
| pods started | 4.5 | 5.9 | +31.1% | −0.7112 to +3.5112 | no |
| pod start wait, total (s) | 7.6 | 9.8 | +28.9% | −2.0759 to +6.4759 | no |
| pod start wait, mean (s) | 1.695 | 1.451 | −14.4% | −0.6817 to +0.1934 | no |
| host CPU busy, the real machine under kind (%) | 31.47 | 33.31 | +5.8% | +1.2715 to +2.4098 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## the orchestrator as shipped vs the organism alone (what the orchestrator does on its own), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | native | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.514 | 1.517 | +0.2% | −0.0072 to +0.0125 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.8 | 160.1 | +0.8% | +0.2026 to +2.4161 | yes: power given |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.8 | 160.1 | +0.8% | +0.2026 to +2.4161 | yes: power given |
| response time (ms), mean | 133.4 | 136 | +1.9% | −0.7372 to +5.8535 | no |
| response time (ms), 95th percentile | 271.7 | 273.2 | +0.5% | −14.6869 to +17.6129 | no |
| response time (ms), 99th percentile | 375.5 | 374.8 | −0.2% | −38.6972 to +37.1794 | no |
| time over the response line (% of samples) | 0.2296 | 0.1666 | −27.5% | −0.1857 to +0.0596 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1333 | 0.05167 | −61.2% | −0.2821 to +0.1188 | no |
| utilisation (used / allocatable) | 0.03749 | 0.04219 | +12.5% | +0.0041 to +0.0053 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8998 | 1.013 | +12.5% | +0.0973 to +0.1283 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.013 | +12.5% | +0.0973 to +0.1283 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 700.7 | 627.2 | −10.5% | −81.3533 to −65.6939 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.948 | 8.946 | −0.0% | −0.1331 to +0.1297 | no |
| pods started | 4.8 | 4.5 | −6.2% | −1.0578 to +0.4578 | no |
| pod start wait, total (s) | 7.1 | 7.6 | +7.0% | −1.5020 to +2.5020 | no |
| pod start wait, mean (s) | 1.447 | 1.695 | +17.2% | −0.0433 to +0.5399 | no |
| host CPU busy, the real machine under kind (%) | 27.5 | 31.47 | +14.4% | +3.4605 to +4.4808 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the organism alone (Omni-Compass without the orchestrator), 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.514 | 1.512 | −0.1% | −0.0088 to +0.0058 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.8 | 158.8 | −0.0% | −0.7497 to +0.7383 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.8 | 158.8 | −0.0% | −0.7497 to +0.7383 | no |
| response time (ms), mean | 133.4 | 132.6 | −0.6% | −3.9446 to +2.3058 | no |
| response time (ms), 95th percentile | 271.7 | 266.8 | −1.8% | −23.6861 to +13.7871 | no |
| response time (ms), 99th percentile | 375.5 | 374.9 | −0.2% | −24.9567 to +23.5993 | no |
| time over the response line (% of samples) | 0.2296 | 0.2035 | −11.4% | −0.1521 to +0.0999 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.8 | +5.800 (native is 0) | +4.1208 to +7.4792 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1333 | 0.4067 | +205.0% | −0.0776 to +0.6243 | no |
| utilisation (used / allocatable) | 0.03749 | 0.03817 | +1.8% | −0.0004 to +0.0017 | no |
| CPU used (cores), mean | 0.8998 | 0.9161 | +1.8% | −0.0084 to +0.0410 | no |
| Omni's own CPU (cores), mean | 0 | 0.02979 | +0.030 (native is 0) | +0.0260 to +0.0336 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8998 | 0.9458 | +5.1% | +0.0184 to +0.0738 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 700.7 | 690.3 | −1.5% | −27.5568 to +6.8387 | no |
| HPA replicas, mean | 8.948 | 9.887 | +10.5% | +0.1002 to +1.7771 | yes: power given |
| pods started | 4.8 | 6.6 | +37.5% | −0.2456 to +3.8456 | no |
| pod start wait, total (s) | 7.1 | 9.5 | +33.8% | −1.7736 to +6.5736 | no |
| pod start wait, mean (s) | 1.447 | 1.404 | −3.0% | −0.3528 to +0.2675 | no |
| host CPU busy, the real machine under kind (%) | 27.5 | 28.96 | +5.3% | +0.6642 to +2.2534 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on the organism alone vs the orchestrator as shipped, 10 paired repetitions

| Gauge | native | omni on the organism alone | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.517 | 1.512 | −0.3% | −0.0120 to +0.0037 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 160.1 | 158.8 | −0.8% | −2.1492 to −0.4810 | yes: GAIN |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 160.1 | 158.8 | −0.8% | −2.1492 to −0.4810 | yes: GAIN |
| response time (ms), mean | 136 | 132.6 | −2.5% | −7.8595 to +1.1045 | no |
| response time (ms), 95th percentile | 273.2 | 266.8 | −2.3% | −21.4657 to +8.6407 | no |
| response time (ms), 99th percentile | 374.8 | 374.9 | +0.0% | −24.1748 to +24.3352 | no |
| time over the response line (% of samples) | 0.1666 | 0.2035 | +22.2% | −0.1048 to +0.1786 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.8 | +5.800 (native is 0) | +4.1208 to +7.4792 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.05167 | 0.4067 | +687.1% | −0.0739 to +0.7839 | no |
| utilisation (used / allocatable) | 0.04219 | 0.03817 | −9.5% | −0.0047 to −0.0034 | yes, down (shown, not judged) |
| CPU used (cores), mean | 1.013 | 0.9161 | −9.5% | −0.1120 to −0.0811 | yes, down (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.02979 | +0.030 (native is 0) | +0.0260 to +0.0336 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 1.013 | 0.9458 | −6.6% | −0.0841 to −0.0493 | yes, down (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 627.2 | 690.3 | +10.1% | +50.8181 to +75.5110 | yes, up (shown, not judged) |
| HPA replicas, mean | 8.946 | 9.887 | +10.5% | +0.1100 to +1.7707 | yes: power given |
| pods started | 4.5 | 6.6 | +46.7% | +0.5023 to +3.6977 | yes: power given |
| pod start wait, total (s) | 7.6 | 9.5 | +25.0% | −2.1104 to +5.9104 | no |
| pod start wait, mean (s) | 1.695 | 1.404 | −17.2% | −0.6810 to +0.0990 | no |
| host CPU busy, the real machine under kind (%) | 31.47 | 28.96 | −8.0% | −2.9660 to −2.0577 | yes, down (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

## omni on top of the orchestrator vs the organism alone, 10 paired repetitions

| Gauge | the organism alone (no orchestrator) | omni | Change | 95% interval of the difference | Significant |
|---|---:|---:|---:|---:|---|
| worker nodes in service, mean | 6 | 6 | 0.0% | raw −0.0000 to +0.0000 | STEADY, the same (to nine decimal places) |
| node-hours | 1.514 | 1.51 | −0.3% | −0.0104 to +0.0020 | no |
| energy, parked workers still on at idle power (Wh, declared model) | 158.8 | 159.5 | +0.4% | −0.1737 to +1.4458 | no |
| energy, parked workers at 25 W standby (Wh, declared model; kind never does this) | 158.8 | 159.5 | +0.4% | −0.1737 to +1.4458 | no |
| response time (ms), mean | 133.4 | 137.5 | +3.1% | −0.1222 to +8.3438 | no |
| response time (ms), 95th percentile | 271.7 | 272.8 | +0.4% | −14.9504 to +16.9644 | no |
| response time (ms), 99th percentile | 375.5 | 372.4 | −0.8% | −30.3303 to +24.0677 | no |
| time over the response line (% of samples) | 0.2296 | 0.1927 | −16.1% | −0.1512 to +0.0774 | no |
| failed requests (%) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| alert minutes (whole minutes whose 95th percentile, failed requests counted over, was over the line) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| settings commands the governor wrote on its own (no person touched either arm) | 0 | 5.1 | +5.100 (native is 0) | +4.0634 to +6.1366 | yes, up (shown, not judged) |
| pods with no machine to take them (unschedulable) | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| time pods had no machine to take them, pod-minutes | 0 | 0 | ±0.000 (native is 0) | ±0.0000 to ±0.0000 | no |
| pending pods in a 15 s snapshot, pod-minutes (a pod being started counts too: shown, not judged) | 0.1333 | 0.305 | +128.8% | −0.0373 to +0.3807 | no |
| utilisation (used / allocatable) | 0.03749 | 0.04234 | +12.9% | +0.0039 to +0.0058 | yes, up (shown, not judged) |
| CPU used (cores), mean | 0.8998 | 1.016 | +12.9% | +0.0931 to +0.1397 | yes, up (shown, not judged) |
| Omni's own CPU (cores), mean | 0 | 0.04598 | +0.046 (native is 0) | +0.0401 to +0.0518 | yes, up (shown, not judged) |
| CPU used with Omni's own (cores), mean | 0.8998 | 1.062 | +18.0% | +0.1339 to +0.1909 | yes, up (shown, not judged) |
| energy per core-hour (Wh, the 25 W standby model; a ratio over CPU used: shown, not judged) | 700.7 | 625.8 | −10.7% | −86.2130 to −63.5527 | yes, down (shown, not judged) |
| HPA replicas, mean | 8.948 | 9.732 | +8.8% | +0.1097 to +1.4584 | yes: power given |
| pods started | 4.8 | 5.9 | +22.9% | −1.0970 to +3.2970 | no |
| pod start wait, total (s) | 7.1 | 9.8 | +38.0% | −1.8372 to +7.2372 | no |
| pod start wait, mean (s) | 1.447 | 1.451 | +0.3% | −0.4479 to +0.4562 | no |
| host CPU busy, the real machine under kind (%) | 27.5 | 33.31 | +21.1% | +4.8294 to +6.7932 | yes, up (shown, not judged) |
| host cores (the real machine under kind) | 4 | 4 | ±0.0% | ±0.0000 to ±0.0000 | no |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*