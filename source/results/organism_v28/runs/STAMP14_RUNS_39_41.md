# The first organism runs on omni-v28's fourteenth stamp: runs 39, 40 and 41 (27 December 2026)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The GitHub workflow `benchmark-reps.yml` on commit 07d1050 (the fourteenth v28 stamp, `91315f0fdf6976d7`), the standard organism
at 10 copies, a 24-hour jump-generator day at 200 s an hour (`STD_MC_BASE` 20261225), Omni-Compass's C++ governor on every
manager (`OMNI_MANAGERS` auto), native and Omni-Compass on top back to back on each runner, three runs A, B and C. Class S: the
managers and the control plane are the real programs, the machines KWOK records, the load modelled (`standard/plant.py`).
Machines were Ready at once on this stamp (preregistration 6v came after).

Each row is Omni-Compass against native, read in the direction that is better for Omni-Compass (a positive change is better,
a negative one worse; for machine-hours, dollars and energy a negative change means Omni-Compass used more, "power given"),
with its 95% interval over the three runs and the house's reading across them. Copied from each run's `standard-aggregate`
job log (the artifact `standard-score` holds the same). All 18 rows of each run are here; nothing is left out.

**What it says.** A loss on cost: on the small stack Omni-Compass paid 10.5% more machine-hours and 12.8% more dollars for the
same work, worse in all three runs; on the typical stack 9.9% more dollars and 6.3% more energy, worse in all three runs, the
response time and failures pointing different ways between runs. The cause was sensed in the runs' own logs: the brain kept
nothing, and the Kubernetes organ asked for more machines than it saw in 77 of its 83 decisions (run 39 A), outside the
brain's verdict. Fixed in the sixteenth stamp (`docs/OMNI_V28.md`, section 3h; the referee audit's finding F8). On the full
stack (run 41) the cost points the same way but within the noise (work per dollar -9.1% ±13.4), over-provisioning is worse
and scaling changes fewer in all three runs, and the functions' work is 10.8% lower: rows to read again on the sixteenth stamp.

## Run 39: the small stack ([run 52080147739](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52080147739))

| Row | Change (better for Omni-Compass +) | 95% interval ± | Reading | Across A, B and C |
|---|---|---|---|---|
| useful_work | -0.06% | 0.24 | STEADY | no difference beyond the noise |
| work_per_node_hour | -9.54% | 0.87 | LOSS | worse in every run, interval clear of zero |
| G | -11.34% | 6.05 | LOSS | worse in every run, interval clear of zero |
| node_hours | -10.48% | 1.33 | power given | worse in every run, interval clear of zero |
| dollars | -12.78% | 7.52 | power given | worse in every run, interval clear of zero |
| work_per_dollar | -11.34% | 6.05 | LOSS | worse in every run, interval clear of zero |
| energy_kwh | -8.15% | 5.05 | power given | worse in every run, interval clear of zero |
| p95_mean_ms | -0.92% | 9.92 | LOSS | the runs disagree |
| slo_time_share | -20.37% | 87.00 | LOSS | the runs disagree |
| failed_share | -16.31% | 103.66 | LOSS | the runs disagree |
| under_accuracy | +20.44% | 172.40 | GAIN | the runs disagree |
| over_accuracy | -25.58% | 23.60 | LOSS | worse in every run, interval clear of zero |
| under_time_share | +5.93% | 150.28 | GAIN | the runs disagree |
| over_time_share | +0.12% | 2.11 | STEADY | the runs disagree |
| jitter_per_h | -4.23% | 43.67 | LOSS | the runs disagree |
| pending_pod_min | -1.95% | 33.18 | LOSS | the runs disagree |
| stack_processor_s | -17.50% | 21.33 | LOSS | no difference beyond the noise |
| api_requests | -4.15% | 22.03 | LOSS | the runs disagree |

| Benchmark | Work, native → Omni-Compass | Change | Failed share, native → Omni-Compass | p95 ms, native → Omni-Compass |
|---|---|---|---|---|
| boutique | 81751442 → 81637347 | -0.14% | 0.0012 → 0.0026 | 201.7 → 206.8 |
| functions | 33654555 → 33646925 | -0.02% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| hotel | 67652231 → 67622927 | -0.04% | 0.0022 → 0.0027 | 202.5 → 202.5 |
| media | 117436107 → 117314268 | -0.10% | 0.0038 → 0.0049 | 208.7 → 212.4 |
| memtier | 29172912 → 29161674 | -0.04% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| omb | 67740875 → 67729950 | -0.02% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| pgbench | 29172019 → 29167005 | -0.02% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| social | 103049720 → 102855761 | -0.19% | 0.0025 → 0.0043 | 203.5 → 210.0 |
| sockshop | 60551756 → 60554270 | +0.00% | 0.0022 → 0.0022 | 202.8 → 198.9 |
| teastore | 34047356 → 34009005 | -0.11% | 0.0010 → 0.0021 | 198.6 → 201.1 |
| tpcc | 58344808 → 58331907 | -0.02% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| trainticket | 145045323 → 145019945 | -0.02% | 0.0048 → 0.0050 | 216.8 → 217.0 |
| ycsb | 29176062 → 29166292 | -0.03% | 0.0000 → 0.0000 | 0.0 → 0.0 |

## Run 40: the typical stack ([run 52080155033](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52080155033))

| Row | Change (better for Omni-Compass +) | 95% interval ± | Reading | Across A, B and C |
|---|---|---|---|---|
| useful_work | +0.14% | 0.56 | STEADY | no difference beyond the noise |
| work_per_node_hour | -5.53% | 13.73 | LOSS | no difference beyond the noise |
| G | -8.84% | 3.70 | LOSS | worse in every run, interval clear of zero |
| node_hours | -6.24% | 15.16 | power given | no difference beyond the noise |
| dollars | -9.88% | 3.86 | power given | worse in every run, interval clear of zero |
| work_per_dollar | -8.84% | 3.70 | LOSS | worse in every run, interval clear of zero |
| energy_kwh | -6.29% | 2.55 | power given | worse in every run, interval clear of zero |
| p95_mean_ms | +5.44% | 19.41 | GAIN | the runs disagree |
| slo_time_share | +25.17% | 112.41 | GAIN | the runs disagree |
| failed_share | +28.35% | 103.88 | GAIN | the runs disagree |
| under_accuracy | -9.76% | 42.16 | LOSS | the runs disagree |
| over_accuracy | -20.49% | 27.94 | LOSS | no difference beyond the noise |
| under_time_share | -13.91% | 77.73 | LOSS | the runs disagree |
| over_time_share | +0.30% | 1.14 | STEADY | no difference beyond the noise |
| jitter_per_h | +25.70% | 25.84 | GAIN | no difference beyond the noise |
| pending_pod_min | +4.54% | 33.04 | GAIN | the runs disagree |
| stack_processor_s | -27.88% | 46.09 | LOSS | no difference beyond the noise |
| api_requests | +0.95% | 10.83 | GAIN | the runs disagree |

| Benchmark | Work, native → Omni-Compass | Change | Failed share, native → Omni-Compass | p95 ms, native → Omni-Compass |
|---|---|---|---|---|
| boutique | 81500033 → 81570754 | +0.09% | 0.0043 → 0.0031 | 230.1 → 219.2 |
| functions | 31262119 → 33335855 | +6.63% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| hotel | 67328231 → 67448183 | +0.18% | 0.0071 → 0.0050 | 228.8 → 216.9 |
| media | 117056762 → 117023449 | -0.03% | 0.0071 → 0.0071 | 229.5 → 227.2 |
| memtier | 29163824 → 29163882 | +0.00% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| omb | 67740367 → 67735560 | -0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| pgbench | 29162803 → 29167083 | +0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| social | 102439474 → 102775079 | +0.33% | 0.0085 → 0.0049 | 237.2 → 217.3 |
| sockshop | 60297358 → 60438713 | +0.23% | 0.0065 → 0.0039 | 227.4 → 212.3 |
| teastore | 33972594 → 33979670 | +0.02% | 0.0033 → 0.0027 | 219.7 → 212.1 |
| tpcc | 58333121 → 58338039 | +0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| trainticket | 144448500 → 144828323 | +0.26% | 0.0090 → 0.0060 | 249.7 → 232.0 |
| ycsb | 29169570 → 29171934 | +0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |

## Run 41: the full stack ([run 52080162870](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52080162870))

Runs A and C ran to the end, but their artifacts could not be uploaded (the node body's kubelet check had written a key as
root; fixed in `standard/rehearsal.sh` on 27 December), so the aggregate job read run B alone. The three runs' own
scorecards, printed in each job's log, are combined here with the scorer's own rule (`standard/score.py`, `reading`); the
printed changes are rounded to 0.01 points.

| Row | Change (better for Omni-Compass +) | 95% interval ± | Reading | Across A, B and C | A / B / C |
|---|---|---|---|---|---|
| useful_work | -0.18% | 0.42 | STEADY | no difference beyond the noise | -0.32% / -0.22% / +0.01% |
| work_per_node_hour | -3.52% | 6.45 | LOSS | no difference beyond the noise | -6.52% / -2.07% / -1.98% |
| G | -9.08% | 13.37 | LOSS | no difference beyond the noise | -14.14% / -3.43% / -9.68% |
| node_hours | -3.52% | 6.71 | power given | no difference beyond the noise | -6.64% / -1.89% / -2.03% |
| dollars | -10.05% | 15.94 | power given | no difference beyond the noise | -16.10% / -3.32% / -10.73% |
| work_per_dollar | -9.08% | 13.37 | LOSS | no difference beyond the noise | -14.14% / -3.43% / -9.68% |
| energy_kwh | -6.56% | 10.67 | power given | no difference beyond the noise | -10.75% / -2.17% / -6.77% |
| p95_mean_ms | -6.62% | 18.88 | LOSS | the runs disagree | -14.16% / -6.73% / +1.04% |
| slo_time_share | -22.16% | 134.92 | LOSS | the runs disagree | -46.65% / -59.91% / +40.08% |
| failed_share | -59.88% | 167.78 | LOSS | the runs disagree | -130.00% / -54.36% / +4.73% |
| under_accuracy | +31.00% | 120.11 | GAIN | the runs disagree | +8.92% / -2.37% / +86.44% |
| over_accuracy | -16.26% | 11.33 | LOSS | worse in every run, interval clear of zero | -21.08% / -12.01% / -15.70% |
| under_time_share | +25.65% | 80.58 | GAIN | no difference beyond the noise | +12.72% / +1.67% / +62.55% |
| over_time_share | -0.48% | 1.07 | STEADY | no difference beyond the noise | -0.88% / -0.02% / -0.53% |
| jitter_per_h | +19.16% | 8.01 | GAIN | better in every run, interval clear of zero | +15.48% / +20.51% / +21.49% |
| pending_pod_min | -0.24% | 40.05 | STEADY | the runs disagree | +8.63% / -18.85% / +9.49% |
| stack_processor_s | -5.09% | 13.80 | LOSS | no difference beyond the noise | +0.10% / -4.42% / -10.95% |
| api_requests | +2.47% | 2.48 | GAIN | no difference beyond the noise | +2.61% / +3.39% / +1.41% |

| Benchmark | Work, native → Omni-Compass | Change | Failed share, native → Omni-Compass | p95 ms, native → Omni-Compass |
|---|---|---|---|---|
| boutique | 81618532 → 81569896 | -0.06% | 0.0024 → 0.0032 | 214.3 → 222.5 |
| functions | 32470099 → 28966969 | -10.79% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| hotel | 67588568 → 67394412 | -0.29% | 0.0030 → 0.0058 | 208.0 → 222.1 |
| media | 117165789 → 116967535 | -0.17% | 0.0059 → 0.0075 | 219.3 → 230.7 |
| memtier | 29163327 → 29159563 | -0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| omb | 67734128 → 67734869 | +0.00% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| pgbench | 29165428 → 29165654 | +0.00% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| social | 102748042 → 102533134 | -0.21% | 0.0051 → 0.0072 | 218.0 → 229.9 |
| sockshop | 60508019 → 60243582 | -0.44% | 0.0027 → 0.0072 | 208.1 → 231.6 |
| teastore | 34041977 → 33973952 | -0.20% | 0.0008 → 0.0030 | 199.4 → 215.9 |
| tpcc | 58320290 → 58324029 | +0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |
| trainticket | 145068950 → 144620537 | -0.31% | 0.0043 → 0.0075 | 223.6 → 242.5 |
| ycsb | 29169665 → 29165933 | -0.01% | 0.0000 → 0.0000 | 0.0 → 0.0 |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
