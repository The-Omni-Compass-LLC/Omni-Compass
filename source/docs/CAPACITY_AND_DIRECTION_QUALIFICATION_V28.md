# V28 sustained capacity and direction qualification

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

These two read-only qualification tools supplement the existing engine and diagnostic harness. They add no controller, engine setting, feed or third-party dependency. They are not evidence of universal discovery or performance across 30 benchmarks. Each benchmark needs its own verified interface, demand identity and source receipts.

## Sustained capacity

`python3 tools/capacity_qualification_v28.py --input ladder.json --out capacity.json`

The input contains `contract` and `measurements`. Freeze the contract before comparison: ascending positive `rates`, `duration_s`, `interval_s`, `min_reps`, `p95_limit_ms`, `max_errors`, `max_misses`, `max_backlog`, `max_correctness_failures`, `evidence_class` (P/L/S), `work_unit`, `workload_sha256` and `budget_sha256`. The budget identity must identify the actual resource constraints; it does not itself meter cost or energy. Each measurement includes the applicable contract identities, `arm` (native or omni), `pair_id`, `rate`, `demand_sha256`, `receipt_sha256`, `duration_s`, `interval_count`, `max_interval_p95_ms`, `errors`, `misses`, `correctness_failures`, `final_backlog`, `work_completed`, and boolean `target_rate_met`, `client_saturated`, `receipt_complete`. The adapter is responsible for extracting those fields from actual receipts without inventing precision or silently filling missing samples.

A passing rung must sustain the target demand over the whole interval under all declared guardrails. Missing, invalid and adverse rows break the contiguous passing ladder; they are retained. A matched native/Omni comparison requires all planned rungs and matching demand identities and repetition counts. Its observed difference is the difference of the two highest contiguous passing offered rates on that finite grid. The physical ceiling and capacity beyond the observed grid remain unknown. A brief successful burst cannot qualify a longer sustained run. No causal attribution, uncertainty interval, total bill reduction or extrapolation is produced by this tool.

## Direction and restore

`python3 tools/qualify_wiring_directions_v28.py --receipt LIVE_WIRE_RECEIPT --out directions.json`

Read five existing snapshots: s0 (native), mid1 (after commanded MORE), s3 (after first restore), mid2 (after commanded LESS), s4 (after final restore). Each resolved setting must have a unique readback for all phases. The tool reports two distinct non-native readbacks and the restoration of the original setting separately. A missing or ambiguous target is unqualified. The labels describe operator-commanded phases; the sign of useful capacity and attribution require separate signed action logs and the setting semantics. A read-only or unsupported direction is not a failure of service and is not evidence that the direction was exercised. A successful forced commissioning test does not qualify autonomous governing. The subsequent AUTO trial must independently establish actual writes, service effects, give-back where demand falls, and restoration.

## Qualification order

1. Inventory and reconcile resolved settings and native ownership; flag conflicts without removing native managers.
2. Commission supported directions and restoration on an isolated target; preserve untested directions.
3. Derive and freeze an eligible sustained native workload without using Omni outcomes to select it.
4. Run matched trials, retaining the entire arms, adverse rows and resource use; separately report actual AUTO decisions and actuation.
5. Requalify earlier workloads after shared harness or engine changes. The current tools are reusable evidence gates; an adapter and actual results are required for each of the 30 intended workloads.

---

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
