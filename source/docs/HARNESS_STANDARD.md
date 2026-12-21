# The one harness, held to the industry's own rules

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The one button (`.github/workflows/one-engine.yml`) runs one engine through every place from one commit, with one harness.
Every place is native against Omni-Compass on native: Azure, Google and Amazon side by side, then the chip. The engine is its
Python and its C++, built and proven against each other on that commit before any paid step. This page sets that harness
beside the harnesses the industry publishes and audits, rule by rule. Each rule names who sets it, the file that carries it
here, and its reading: **MEETS**, **BUILT 21 DECEMBER** (met from this harness on; runs made before it do not carry it),
**DIFFERS** (met another way, the difference stated) or **NOT MET**.

## The harnesses read

- **MLPerf Inference, MLCommons.** One standard load generator (LoadGen), used unmodified. Every scenario runs at least
  600 s. An early-stopping rule with a stated confidence makes a shorter run valid at a penalty. The random seeds are fixed
  and announced four weeks before the deadline. Every result carries a system description (`<system_desc_id>.json`: nodes,
  processors, memory, accelerators, software stack, operating system), logs from the standard LoadGen, and source code for
  replication by commit hash. Compliance tests (TEST01, TEST04, TEST06) check that the system under test does not game the
  benchmark. Every submission is peer-reviewed. LoadGen's own log reads "Result is: VALID" only when its minimum duration,
  minimum queries and early stopping are satisfied.
- **SPECpower_ssj2008, SPEC.** Graduated load: ten levels from 100% down to 10% plus active idle, 240 s each. Each run
  calibrates the system's maximum throughput first. Power is read by an accepted analyzer through SPEC's PTDaemon, beside a
  temperature sensor, and results are reviewed before they are published.
- **TPC Pricing Specification, v2.9.0, TPC.** Every price-performance figure is built from a priced configuration at the
  price a customer would pay. The full disclosure report carries the pricing spreadsheet with its sources, and a certified
  auditor checks the result.
- **Kubernetes SIG Scalability (perf-tests, clusterloader2).** Official service-level indicators. Pod startup latency runs
  from the pod's creation to all its containers started, observed by watch, leaving out the image pull and init
  containers. Its objective: the 99th percentile per cluster-day at or under 5 s for stateless pods.

## Rule by rule

| Rule | Set by | Here | Reading |
|---|---|---|---|
| The rules are frozen before the run; a tuning case sets them; untouched cases test them | MLPerf, SPEC, TPC | `docs/K8S_COMPASS_PREREGISTRATION.md`, `docs/GPU_PREREGISTRATION.md`; the engine's factory tune, unchanged in every place | MEETS |
| One load generator, unmodified, apart from the system under test | MLPerf (LoadGen) | the work meter (`deploy/kind/loadgen-meter.yaml`, `LOADGEN=meter`), the same file in both arms, on the system pool's machine, off the measured workers, in every cloud; the governor never reads its schedule | MEETS |
| A minimum run duration | MLPerf (600 s) | 1,200 s an arm (`duration_s`) | MEETS |
| Graduated load | SPECpower (ten levels and idle) | 2, 4, 6, 8, 10, 12, 16 and 20 requests a second, every arm | DIFFERS: the rates are frozen once on a tuning case, not calibrated again in each set |
| A stopping rule with a stated confidence | MLPerf (early stopping) | `tools/stop_rule.py`: looks at 10, 20, 40 and 70 paired repetitions with 99% intervals, at most 100; it stops once the bill is read, never on a LOSS | MEETS |
| Paired arms, the order balanced | standard experimental design | native and Omni-Compass on native in every repetition, the arm that runs first alternating (`scripts/aks_paired.sh`, `gke_paired.sh`, `eks_paired.sh`; on the card, `gpu_paired.sh` rotates three arms) | MEETS |
| Fixed seeds | MLPerf | development seeds 101 to 108 and untouched seeds in the model gate; in the clouds the work meter's schedule is the same in both arms | MEETS |
| Source code for replication by commit hash | MLPerf | one commit, in a public repository; every arm writes the commit it ran (`preflight.txt`, the card's `FREEZE.json`), and the checker holds every arm to the receipt's commit | MEETS |
| A system description beside every result | MLPerf (`system_desc` JSON) | the card: `receipt.json` (card, driver, VBIOS, kernel). The clouds: `system.json` in every arm (`scripts/kind_bench.sh`: each node's machine type, zone, processors, memory, kernel, operating system, kubelet and runtime) | BUILT 21 DECEMBER for the clouds; omni-v26's Azure sets before it do not carry one |
| A checker that reads a result VALID or not | MLPerf (submission checker; LoadGen's VALID) | `tools/one_engine.py check`: VALID, INCOMPLETE (a check that could not run, named) or INVALID (a check that failed, named); its page, `CHECK.md`, is inside every signed receipt | BUILT 21 DECEMBER |
| The record cannot be changed after the run | TPC (full disclosure report); MLPerf (logs) | `SHA256SUMS_ALL.txt` over every file; its Sigstore signature under GitHub's identity for this workflow; the commit the certificate vouches for held to the receipt's commit (`tools/verify_receipt.py`) | MEETS; the commit binding BUILT 21 DECEMBER |
| Quality held beside speed | MLPerf (accuracy mode) | the work counted only inside the response line; failed requests a judged gauge | MEETS |
| A priced configuration with its sources | TPC Pricing | every cloud receipt records the list price a machine-hour it billed at and the page that sources it (`tools/live_reps.py`, `priced`); on the card both arms run one window in the same rented hour, so ΔB = 0 | BUILT 21 DECEMBER; DIFFERS: the list price for the measured window, not a three-year total cost and not the cloud's invoice |
| Power read by an accepted analyzer | SPECpower (PTDaemon); MLPerf Power | the card's own energy counter, read through `nvidia-smi` | DIFFERS: the device's meter, no external analyzer |
| Pod startup measured as Kubernetes defines it | Kubernetes SIG Scalability | creation to Ready, from the API server's own record (`pilot/bench_report.py`, `pod_starts`), the served image pulled onto every worker before each arm | DIFFERS: the user's whole wait, Ready included, longer than the official indicator; the 5 s objective is not applied |
| The engine's two implementations agree | none (this harness's own) | the twin gate (`tools/twin_gate.py`): 16 twins, the C++ against its Python, built and read on the commit before any paid step; one that fails holds every paid set | MEETS |
| Compliance: the system under test cannot detect or game the benchmark | MLPerf (TEST01, TEST04, TEST06) | the native arm on the same machines; the governor reads the cluster, never the load schedule; the arms alternate | DIFFERS: no automated test yet reads the governor's inputs for the load schedule |
| Independent review or audit | MLPerf (peer review); SPEC (review); TPC (certified auditor) | none. Every receipt states it: no outside party has reviewed or approved these results. The checker lets any reader run every check again | NOT MET |
| The harness itself is secure | OpenSSF practice (zizmor) | every workflow scanned by zizmor 1.33.1 on every push (`verify-record.yml`); no finding stands; a run's inputs reach a shell only through its environment; each place is handed only the secrets its own workflow reads | MEETS |

## How it runs

1. **The $0 check** (`go: check`): each place's keys, login, plan, quotas and price are read; nothing is built, nothing is
   rented.
2. **Run A** (`go: run`, `letter: A`), in order:
   - The plan refuses a commit whose own fingerprint is not the engine named, and a run whose ceiling exceeds `max_usd`.
   - The twins: the C++ is built and every twin is proven against its Python.
   - The three clouds run side by side, each its paired work-meter set.
   - The chip runs once every cloud named has finished clean.
   - The receipt: each place's own receipt and raw files, `CHECK.md`, the sums and their signature. It is saved on the
     branch `receipts`, never on main.
3. **Run B, then run C**, the same way. The three-run reading comes from A, B and C together (`tools/confirm_abc.py`).

## What one receipt shows

- Each place: W the work, B the bill, E = W / B the work for each dollar, and G = (1 + ΔW) / (1 + ΔB) − 1, with intervals
  and the place's own word. The places are never added.
- The systems every arm ran on, and the commit every arm recorded.
- The priced configuration.
- The twins.
- Every row any place reads LOSS.
- The checker's page.

Check one yourself, from a clone at the receipt's commit:
`cd source && python3 tools/one_engine.py check <receipt folder>`.

## What the checker read on omni-v26's Azure run A

Omni-v26's Azure run A was laid out as this harness lays out a receipt, from its signed raw files on the archive's branch
`raw` (run 43005182097), and checked:

- Every one of its 24 arms recorded the same commit (`0e489fe0ca`).
- Rebuilt from its raw files, the judged numbers come out to the digit: work per dollar 8.978e+04 → 1.152e+05, G +28.3%.
- 24 of its 27 gauges come out the same. The three pod-start gauges differ because the pod-start scoring was corrected on
  21 December, which counts a pod deleted before it was Ready to its deletion, not to the window's end;
  `tools/rescore_starts.py` reads every kept run both ways.
- It has no system description, because its arms predate one.
- It reads INVALID, by name, on these two rows and on the signature, which only GitHub's job can make.

A run of the one button on omni-v26 carries all three.

## Sources

- MLCommons, MLPerf Inference rules: https://github.com/mlcommons/inference_policies/blob/master/inference_rules.adoc
- MLCommons, MLPerf general submission rules: https://github.com/mlcommons/policies/blob/master/submission_rules.adoc
- SPEC, SPECpower_ssj2008 run and reporting rules: https://www.spec.org/power/docs/SPECpower_ssj2008-Run_Reporting_Rules.html
- TPC, TPC Pricing Specification v2.9.0: https://www.tpc.org/TPC_Documents_Current_Versions/pdf/TPC-Pricing_v2.9.0.pdf
- Kubernetes SIG Scalability, pod startup latency SLI and SLO:
  https://github.com/kubernetes/community/blob/master/sig-scalability/slos/pod_startup_latency.md
- Kubernetes perf-tests, clusterloader2: https://github.com/kubernetes/perf-tests/tree/master/clusterloader2
- zizmor audits: https://docs.zizmor.sh/audits/

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
