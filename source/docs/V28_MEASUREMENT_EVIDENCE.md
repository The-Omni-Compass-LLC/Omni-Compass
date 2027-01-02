# V28 — measurement and evidence manual

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com


## Layer 4: measurement contract
Existing source: standard/score.py. Inputs ticks.csv, apps.csv, RUN.json, optional static.json; output SCORE.json. The following 18 comparative fields are implemented in the inspected scorecard, not necessarily populated in every run.

| Channel | Existing keys | Required extensions or checks |
|---|---|---|
| Work | useful_work, work_per_node_hour | physical successful transactions, throughput, correctness |
| Time | p95_mean_ms, slo_time_share, pending_pod_min | request-level P95/P99, customer deadline counts, startup lifecycle including deletion |
| Cost | dollars, node_hours, work_per_dollar, G | actual billing reconciliation, fixed-work cost |
| Energy | energy_kwh | physical meter integration, work/kWh, measurement boundary |
| Capacity | under_accuracy, over_accuracy, under_time_share, over_time_share | per-pool capacity and readiness |
| Failure | failed_share | errors by class, incomplete work, conflicts |
| Recovery | no dedicated field in inspected scorecard | recovery duration, rollback and healthy time |
| Stability | jitter_per_h | oscillation and intervention frequency; conditional proofs |
| Hardware health | no dedicated field in inspected scorecard | temperature, throttling, saturation |
| Overhead | stack_processor_s, api_requests | memory and loop execution time |

Class S modelled work is demand-millicore-seconds, not measured completed requests. Modelled kWh and price-menu dollars are not physical electricity or actual invoices. Mean time-weighted P95 is not pooled request-level P95. Pending pod-minutes are not customer latency. Missing data is unknown, not zero. Distinguish successful work from offered demand; count failed and censored work. Independent measurement means instrumentation and scoring separated from intervention authority; independent third-party verification is a further requirement.

For positive denominators, efficiency = W/C, W/E, W/T; relative efficiency gain = (W_omni/C_omni)/(W_native/C_native)-1. Report absolute values and units first. Zero denominators yield undefined relative changes. Compare identical windows and quality requirements. Record both customer request and instance lifecycle clocks. Predeclare noninferiority margins and multiplicity handling. A confidence interval on the mean does not establish every pair improved. Report both separately. Do not hide losses in a composite.

## Layer 5: evidence contract
| Evidence family | Existing location or documented output | Acceptance requirement |
|---|---|---|
| Mathematics | OMNI_V28.md, operator manual | assumptions, proofs and limitations |
| Code | OMNI_V28.json, tools/omni_version.py | exact engine fingerprint, dependencies and commit |
| Protocol | STANDARD_ORGANISM_PREREGISTRATION.md | matched arms, seed, version, warmup, stopping rule |
| Raw data | ticks.csv, apps.csv, RUN.json, static.json | immutable raw observations and units |
| Statistics | standard/score.py, SCORE.json | paired effects, uncertainty, missingness and all losses |
| Physical | results/CHIPS_BOARD.json, results/live/AZURE_RECORD.json | device identity, meter boundary, calibration, actual vs estimated cost |
| Integrity | tools/verify_receipt.py, audit_chain.jsonl | verify hashes and signatures; hash alone is not truth |
| Operations | documented snapshot, decisions, writes and hand-back records | readback, authority, rollback and fault evidence |
| Reproduction | standard/, pinned sources, tools | executable commands, exact environment, independent rerun |
| Accountability | results/RECEIPTS.md, tools/receipts_index.py, tools/readings.py | evidence class, version, negative results, limitations |

Historical registry reported 118 standing receipts when inspected; do not hard-code this as a live count. V28 standing performance evidence must be established by its own qualifying runs. Engineering parity and tuning cases are not standing performance receipts. Class S = modelled outcome; L = live software observation; P = physical measurement. Classify individual gauges when mixed. Preserve source registry rather than rewriting historical results. Website should link generated registry and exact receipt; no claim is promoted merely because a document exists.

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
