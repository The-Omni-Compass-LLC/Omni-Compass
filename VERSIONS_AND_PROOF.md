> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# What carries forward to v27?

**The code can inherit a fix. The result stays with the experiment.** The current Python engine is [omni-v27](source/OMNI_V27.json). Its 65-file fingerprint is `34548e45437a05bda602fcefaaffbcab8270991c5202c62ddb3e1bf6656d76f5`. The Git commit identifies the entire repository snapshot, including documentation; the engine fingerprint identifies only its named files.

[Find a version](versions/README.md) · [Inspect the benchmark decisions](source/results/CARRY.md) · [Read results and losses](EVIDENCE.md) · [Open the implementation](source/)

## Choose the record for the question

**To inspect the Azure result, use v26. No new engine or retuning is needed.** The [v26 directory](versions/v26/) contains the frozen files, not a complete standalone checkout. For each run, use the original full source including its launcher, dependencies and workflow. The counted arms used a 60-second Omni interval. A new run can test reproducibility, but cannot guarantee identical output.

| Set | Complete original checkout | Aggregate | Matched IDs |
|---|---|---|---|
| A | [0e489fe0ca22](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/0e489fe0ca22f200a754f2f16881b9ef68a0b157) | [43005182097](evidence/azure/run-43005182097/live-reps-aks/LIVE_REPS.json) | 3–12 |
| B | [2438623f09a9](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/2438623f09a9fe1adad16ef665813866e383d763) | [43177138720](evidence/azure/run-43177138720/live-reps-aks/LIVE_REPS.json) | 1–10 |
| C | [db8ccfcc9d1d](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/db8ccfcc9d1d4377973d7901b7b2b2a5d989649a) | [43364393684](evidence/azure/run-43364393684/live-reps-aks/LIVE_REPS.json) | 1, 3–11 |

**To study later changes, use v27.** The [ten-second tuning run](evidence/azure/STARTUP.md) used an override on a separate branch. It was neither a new engine version nor a controlled comparison of ten versus sixty seconds. There is no requirement to migrate to it to preserve v26’s results.

**Correction to the original v27 design note:** its 295.3%, 233.6% and 295.4% series is pending pod-minutes. The [measured count of unschedulable pods](source/results/live/V26_AKS_WORK_METER.md) rose 335.7%, 310.7% and 369.0%. These are distinct from both the startup score and request latency.

## 1. What changed in the software?

Compare the SHA-256 values at matching paths in each [frozen manifest](versions/README.md). All the earlier paths below are present in v27. “Identical” means the entire file matches; a revised file can retain much of its earlier behavior. **These counts are not percentages of mathematical equivalence or expected benefit.**

| Compared with v27 | Identical files | Revised files | Paths added since that version |
|---|---:|---:|---:|
| [v18](versions/v18/OMNI_V18.json) | 51 | 11 | 3 |
| [v21](versions/v21/OMNI_V21.json) | 56 | 7 | 2 |
| [v23](versions/v23/OMNI_V23.json) | 62 | 3 | 0 |
| [v25](versions/v25/OMNI_V25.json) | 63 | 2 | 0 |
| [v26](versions/v26/OMNI_V26.json) | 63 | 2 | 0 |

- **Retained:** the [Kafka runner](source/tools/run_kafka.py) matches v25. The [v26 controller](versions/v26/omni_controller/controller.py) introduced a hold when other workloads wait. In [v27](source/omni_controller/controller.py), the decision still calls `_others_waiting` and `_hold_for_waiting`. The surrounding decision logic changed.
- **Revised:** [controller.py](source/omni_controller/controller.py) checks available room, can withdraw excess requests while pods wait and anticipates capacity needs. [muscles.py](source/omni_controller/muscles.py) accounts for Koordinator’s reclaimed CPU requests. These are the two changed v26 paths. They do not guarantee zero waiting. [Design, rejected alternatives and tests](source/docs/OMNI_V27.md).
- **Settings:** the [controller defaults](source/omni_controller/controller.py#L158-L183) choose 10 seconds on site and 60 seconds on a recognized public cloud, with a conservative fallback. An explicit interval overrides this. The [five-second fast check](source/omni_controller/controller.py#L1968-L1975) is a different control loop. Record both settings and the actual run configuration before comparing results.

## 2. Which results apply?

The [register](source/results/THE_BENCHMARK.md) covers 118 scenarios, **not 118 v28 experiments**.

| Status | Count | Interpretation |
|---|---:|---|
| Measured on v28 | 0 | No scenario has a standing omni-v28 table yet; the standard organism's runs on GitHub's machines (class S) are the first. The 13 measured on v27 (all-four, batch, fairness, faults, KEDA, Kueue, Volcano, steady) stay v27 records under their own label. |
| Carries under the project’s rule | 18 | No changed fingerprinted file was found in the traced runner path. Keep the original engine label. Examples include Kafka and Redis. |
| Requires another run for a v28 claim | 100 | The traced path changed (omni-v28 moved files every runner imports, the kill switch among them). Earlier results remain valid records of their own experiments. |

[The carry check](source/tools/carry.py) follows statically identifiable imports within the fingerprint. It cannot establish equality of runtime settings, external libraries, drivers, hardware, dynamic imports or load. The v26 Azure work meter crosses **both** changed files. The v23 capped A10 path crosses **muscles.py**. That flags a reason to retest, not proof that any particular output changed. The [v27 Azure tuning pair](source/results/live/AZURE_RECORD.md#run-45500458659) is excluded from the v26 estimate and does not replace an A/B/C test.

## 3. What the C++ harness reproduces

[SEAL.json](source/results/SEAL.json) identifies 18 comparison groups and lists the Python-only responsibilities. A seal checks file identity. A parity test compares outputs for supplied inputs. Neither recreates a customer's deployment.

| Question | Evidence | What it cannot show |
|---|---|---|
| Is the core implemented twice? | [Python](source/omnicompass/core.py) · [C++](source/cpp/src/core.cpp) · [500 reference inputs](source/fixtures/current_500_inputs.csv) | Agreement on these inputs is not a proof over all floating-point states. |
| Did v27 reach C++? | The [look-ahead implementation](source/cpp/src/lookahead.cpp) and [comparison](source/tests/test_cpp_lookahead_parity.py) cover slope, horizon, delivery estimates and stand-in count. | C++ does not schedule a real cluster in this test. [Python](source/omni_controller/controller.py) reads Kubernetes state and issues permitted writes. |
| Do the same seeded inputs give the same decisions? | [Engine comparison](source/tests/test_cpp_engine_runs_parity.py) and [GPU rule checks](source/tests/test_cpp_twins_parity.py) compare implementations. | A GPU power-limit decision is not a physical energy measurement. Device reads and writes are [Python operations](source/omni_controller/gpu_governor.py). |
| Does running the harness replay all receipts? | No. It tests named calculations. [Stored browser results](source/docs/engine/) replay recorded data; live models calculate new simulated values. | None substitutes for customer traffic, actual hardware, a billing account or independent reproduction. |

## 4. Where the mathematical argument stops

[CompassLaw.force](source/omnicompass/compass_law.py) uses a normalized reading $p=(x-l)/(h-l)$ for $h>l$, a center $c$, a filtered rate $v$ and authority $A>0$. Before the guard rules, the command is

$$f=A\tanh\left(\frac{k_p(p-c)+k_d v}{A}\right).$$

For finite real inputs, $|f|\leq A$. The implementation can jump to full positive authority at the upper wall and can suppress a negative command. Thus the **command is bounded**, but the entire switching rule is not globally smooth. Clipping a setting constrains the request. It does not bound the temperature, delay or power that the physical system will attain.

[The loop proof](source/docs/ENGINE_PROOFS.md#1b-the-compass-loop-one-decision-a-beat-model-m1) assumes the specified plant response and no damping. A sampled controller with lag and default damping needs its own stability argument. The [formal status](source/docs/FORMAL_STATUS.md) distinguishes analytic results, machine-checked bounds and finite tests. The energy coordinate in a model is not a reading in joules. Class **P** requires a physical meter, **L** denotes running software and **S** denotes a model.

## 5. Recheck without a cloud account

From the repository root:

```sh
python3 verify_archive.py
cd source
python3 tools/omni_version.py
python3 tools/seal.py --check
python3 tools/carry.py --check
```

These checks read stored evidence. For a fresh local parity comparison, use a C++20 compiler and the project's Python dependencies. From `source/`, `python3 -c "from tools.seal import prove; prove()"` builds temporary comparison binaries and runs the [parity suite](source/tools/seal.py) without writing a new seal. Do not confuse this with a new benchmark.

For a v27 performance claim, select the intended workload first. Match the original comparator, workload, service target, capacity limits, tuning, software and hardware as closely as possible. Record every difference. Publish paired outcomes and intervals, rejected repetitions, costs and guardrail breaches. Do not add a v23 card percentage to a v26 Azure result.

[README](README.md) · [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
