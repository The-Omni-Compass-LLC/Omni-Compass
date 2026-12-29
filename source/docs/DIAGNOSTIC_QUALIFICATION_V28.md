# V28 diagnostic qualification before commissioning

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com


A single governing brain remains responsible for each organism. Native controllers keep their roles. The diagnostic layer observes the organism before the engine tries a setting. It does not add a scheduler, autoscaler or second controller.

## Existing integration

- `tools/discover_v28.py` locates known managers. `tools/unseen_v28.py` and `tools/selfwire_v28.py` inspect unfamiliar Kubernetes objects and propose candidate controls. The latter generates sensed wire tables, exercises server-side dry runs and requires an operator signature before writes.
- Both Python and C++ v28 consume the same wire snapshot and timed feed contract (`ticks.csv`, `apps.csv`). The existing Prometheus readers are already mapped to that contract. The diagnostic tool consumes these records without modifying them or either engine twin.
- The additional check finds shared resolved setting identities, overlapping JSON pointers, potential competing HPAs that target the same scalable object, ambiguous time joins, missing app labels and missing measurements. No controller is removed automatically. Native roles can interact without having duplicate settings; additional conflict classes require additional evidence.

## Use on an already configured evaluation environment

From `source/`, after obtaining the existing watch snapshot and feed:

```sh
kubectl get hpa -A -o json > hpas.json
python3 tools/qualify_diagnosis_v28.py \
  --snapshot WATCH/snapshot.json --hpas hpas.json \
  --feed FEED --feed-origin prometheus --expected-app api \
  --slo-ms 500 --fail-line 0.01 --out qualification.json
```

The SLO and failure share above are illustrative operator inputs, not universal engine thresholds. Add each expected application with another `--expected-app`. Without an authoritative app inventory, discovery coverage remains unverified. For a plant feed use `--feed-origin plant`; this does not establish whether the plant executed live software or a model. Inputs can also be supplied from archived receipts without a cluster. Hashes identify exactly the bytes parsed, including any ignored partial last record. The report identifies missing evidence without promoting it to zero or inferring a gain. Prometheus v28 feeds encode some unavailable values as zero and round per-app work rates; the reader cannot restore that lost precision. Do not use this report as a measurement of customer benefit. For a distributed report, use the existing `tools/legal.py --bundle` and retain source-commit provenance.

## Open-source boundary

OpenTelemetry [Python](https://github.com/open-telemetry/opentelemetry-python/blob/main/LICENSE) and [C++](https://github.com/open-telemetry/opentelemetry-cpp/blob/main/LICENSE), [Pixie](https://github.com/pixie-io/pixie/blob/main/LICENSE) and [Goldilocks](https://github.com/FairwindsOps/goldilocks/blob/master/LICENSE) have Apache-2.0 project licenses. They are candidates for read-only telemetry or recommendations, not additional controllers. They are not installed, copied or declared exercised by this change. OpenTelemetry-format metrics can be exposed to the existing Prometheus reader where the actual metric mapping has been qualified. Any future bundled dependency requires exact release/commit provenance, transitive license review and retention of its applicable notices. The diagnostic tool adds no third-party package. Omni-Compass original source retains its own evaluation terms; no ownership is claimed over external software.

## Evidence and next qualification gates

The report is a preflight diagnosis, not a proof of global discovery, universal self-wiring, or a measured performance gain. Capacity is workload-, resource-, service-target- and configuration-dependent. A defensible recoverable capacity estimate requires a controlled demand sweep at a fixed measured resource/cost budget, with request deadlines, failures and pending work included. The existing `tools/capacity_report.py` consumes those work-meter receipts. A new telemetry mapping first needs a live read contract, then dry-run and restore proof, and matched native/Omni trials under the existing brain's authority. Preserve prior versions and adverse rows. A change to the brain, rules, wire tables or sealed feeds requires the repository's engine change and model-gate process; this preflight adds no engine behavior.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
