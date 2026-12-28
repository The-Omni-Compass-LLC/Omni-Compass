# V28 — wiring, hierarchy and release acceptance manual

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com


Status: acceptance specification, not an implemented change to actuator behavior. Existing runtime authority: OMNI_V28_OPERATOR_MANUAL.md.

## Existing mechanism
Discovery: cpp/v28/discover.cpp and v28/discovery_v28.csv. Executor: cpp/v28/omni_wire.cpp, plan.hpp, brain.hpp, guard.hpp. Python reference: omni_v28/ and tools/govern_v28.py. Shared wiring data: v28/wires_v28.csv, wire_objects_v28.csv, wire_tests_v28.csv. Installer: tools/install_v28.py. Fingerprint: OMNI_V28.json. Score: standard/score.py. Ownership: standard/owners.py. Inspect actual revision before changes; catalogued, discovered, wired, live-tested and active are distinct populations.

## Closed-loop contract
Observe -> validate freshness and units -> discover scope -> resolve ownership -> compute bounded candidate -> check arming, range, rate, permissions and original snapshot -> dry run -> authorized trial -> settle -> independently measure -> accept only on preregistered gain and protected metric criteria, otherwise restore -> read back -> append evidence. Missing feed, ambiguous owner, broken seal or failed restoration blocks further writes. Native remains available. Do not equate bounded action with proof of closed-loop stability.

Each wire must identify stable ID, manager/version, object and field, scope, units, native value, bounds, direction of capacity change, discovery predicate, owner, read/write method, settling interval, rollback, verification test and evidence reference. No guessed actuator or proprietary interface. One effective writer per variable; coordinate local and collective authority. Scope changes require revalidation.

## Hierarchical capacity
Pod demand and machine readiness are separate signals. Pod requests do not imply available machines. Test scale-up under bursts, scale-down after demand falls, pending pods, quotas, startup delays, drain and eviction protections, and recovery. Test quiet batch pool while checkout remains busy, both shared and isolated capacity. Verify local release is not unnecessarily blocked by unrelated global pressure; verify shared-resource release cannot harm another department. Test competing writers, stale telemetry, lost API, local governor failure, collective governor failure, kill switch, hard kill and watchdog hand-back. Preserve native controller behavior when Omni abstains. Do not change the existing global-calm release condition until its actual code and safety implications are reviewed.

## Release gates
1. Pin engine and catalog; reconcile counts against actual active inventory.
2. Verify every intended wire and ownership conflict; record exclusions.
3. Execute Python/C++ parity and live write/readback/rollback tests on the same fingerprint.
4. Verify scorecard semantics, missingness, zero baselines, latency aggregation and paired inference.
5. Run individual, collective and hierarchical matched experiments, including asynchronous release and faults.
6. Run physical cloud/GPU workloads only with explicit resource budget and authorization; meter physical energy.
7. Generate version-specific receipts, preserve failures and tuning cases, verify integrity and reproduce independently.
8. Publish only supported claims; no proprietary competitor claims or official benchmark marks without authorization.

No gate is marked passed by this manual. No changes to mathematical law, actuator code, release fingerprint, historical receipts or production configuration are authorized by the document itself.

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
