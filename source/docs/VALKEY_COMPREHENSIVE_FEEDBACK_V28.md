# Omni-Compass V28 | Valkey comprehensive-feedback qualification

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
**SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0. Evaluation and Simulation use only.**
Any commercial use, commercialization, monetization, production use, redistribution or hosted service requires a signed, paid Omni-Compass Enterprise License or signed, paid pilot agreement. Preserve \`source/LICENSE\`, \`source/NOTICE\`, and \`source/DISCLOSURES.md\` with exports. Owner filing statement: All patents, copyrights and trademarks filed in the USA. https://www.omni-compass.com.

## Scientific status and experimental identity

**Scope:** An *unreleased V28 candidate*. Its sealed source fingerprint remains unchanged on main. First the exact V28 fingerprint and two prior candidate overlays (\`audit_tools/run5-repair.patch\`, \`audit_tools/required-feedback.patch\`) are verified; then the comprehensive executable overlay is applied under strict source anchors. The overlay's complete diff, SHA-256 values and candidate digest are emitted in the run artifact. Do not use the previous candidate's digest to identify this new code.

The preceding single-pair qualification, [Run 52680395417](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52680395417), is **historical**, not a predicted result of the present candidate. It reported +45.42% useful operations per combined CPU-second, −31.23% combined CPU per operation, −22.36% mean latency, −9.98% P95, −7.15% P99, −16.57% P99.9, −1.82% P99.99 and −0.94% maximum latency. Errors and deadline misses were zero. That benchmark also reported disk write activity 0.05254→0.06260 MB/s and host CPU I/O wait 0.03732%→0.04819%. Both of those last measurements are **host-environment observations without established application attribution**, not automatically product losses.

## Realization and feedback semantics

Let \(\mathcal O\) denote the identified organism; \(\Phi_{\mathcal O}\) map observed, dimensioned telemetry into the existing six-state governor's interface; and \(\Psi_{\mathcal O}\) translate authorized depth changes into native Valkey settings with readback and restoration. The **governing law and its gain, settling, guard and comparison constants are unchanged** by the comprehensive overlay.

The test's required feedback set is

\[
R=\{\overline{T},\ C_s/W,\ C_c/W,\ (C_s+C_c)/W,\
 D_r/W,\ D_w/W,\ I_\mathrm{host},\ Q\}.
\]

Here \(\overline{T}\) is mean customer response time (ms), \(W\) completed operations in the interval, \(C_s\) and \(C_c\) separately measured server/client CPU time, \(D_r,D_w\) Valkey-process I/O counters, \(I_\mathrm{host}\) host-wide CPU I/O wait (%), and \(Q\) observed backlog. No absent value is replaced with zero. Difference-based rates require valid monotonic counters and two observations, with the first interval treated as instrumentation warmup.

The underlying sensor provenance is recorded explicitly:

| Signal | Origin | Semantic role and limitation |
|---|---|---|
| Mean/P95/P99/P99.9/P99.99/max latency | Pinned kvbench open-loop service intervals | Customer response constraints; never suppress tail losses |
| Completed operations / rate / errors / misses / verification | Pinned kvbench | Customer service and correctness; failures cannot be averaged away |
| Server CPU | Valkey \`INFO cpu\`, a cumulative process counter | Attributable server CPU per completed operation; moving interval deltas |
| Client CPU | Live benchmark client PID \`/proc/<pid>/stat\` | Client CPU per operation; same sampler in native and Omni |
| Combined CPU | Server + client process CPU per operation | **Single CPU efficiency cost**; do not count component CPU twice as independent gains |
| Disk read/write | Valkey process \`/proc/1/io\` read_bytes/write_bytes | Direct process I/O, not host disk throughput; zero is valid if measured |
| Host CPU I/O wait | Runner \`/proc/stat\` deltas | **Environment-level safety/context**; required to be observed, not automatically a Valkey loss or gain |
| Backlog | Pinned kvbench interval measurement | Mandatory live safety input; absent/unsupported field means no authorization |
| Valkey resident memory | \`/proc/1/status\` VmRSS when present | Diagnostic; not assumed to be a cost or physical energy meter |
| Governor CPU | Live governor PID \`/proc/<pid>/stat\` | Overhead measurement and disclosure (not a substitute for physical electricity) |
| Node/pod/pending | Kubernetes API | Existing capacity feedback and safety inputs |
| Physical energy, actual cloud bill | No corresponding physical meter in this test | **Unavailable**, no inferred gains |

For the declared nonempty required set \(R\) and verified contemporaneous set \(V_t\), qualification requires \(C_\mathrm{wire}(t)=|R\cap V_t|/|R|=1\) at every post-warmup counted interval. Missing, nonfinite, negative, stale or inaccessible required gauges **invalidate full feedback**, trigger the preexisting native-restoration path and produce an adverse receipt. This does not assert universal sensor discovery.

### Deliberate exclusion of inappropriate objectives

The existing A/B/A whole-body verdict receives **mean response time**, **combined CPU per operation**, **Valkey-process read bytes per operation**, and **Valkey-process written bytes per operation** as dimensioned body costs. Positive numerical floors for zero-disk-byte cost are explicit (\(10^{-6}\) B/op), for logarithmic comparisons only. Server and client CPU components and whole-runner I/O wait are received as contextual/diagnostic measures and do **not** masquerade as independent product-wide objectives. The existing governing law decides; the overlay does not replace it with an optimization heuristic or suppress unfavorable outcomes.

**Host I/O wait cannot be attributed to Valkey solely because the benchmark runs on that host.** It is still required in the feedback contract; missing values prevent active governing. Attribution beyond host scope would require a dedicated isolation or causal experiment.

## Procedure and evidence

The Actions workflow first validates V28's original seal and candidate overlays, compiles the Python and C++ twins, checks their decisions on identical synthetic samples including missing-feedback cases, and emits a candidate-specific code digest. The executable benchmark then uses the pinned external workload, 8,000 operations/s, 90% GET / 10% write, uniform key selection, seed 127, 1,100 s of measured load per arm, and a native-only eligibility check. The same live CPU/I/O collector runs in each arm. It checks actual I/O-thread actuation, audit chain, signed arming, governor decisions and return to native settings. Every failed/rejected candidate and the final paired receipts are retained.

**Distinguish these gates:** (a) code build/parity; (b) wire completeness after warmup; (c) safe reversible actuation; (d) customer service noninferiority; (e) CPU efficiency; (f) statistical repetition. A completed GitHub job cannot silently imply all six are satisfied.

The regression and receipt modules are:

- \`audit_tools/valkey_feedback_runtime.py\`: process counters, host counters, explicit units/scopes.
- \`audit_tools/valkey_complete_feed.py\`: same live sampler in native and Omni; typed 5-second feed into governor.
- \`audit_tools/valkey_comprehensive_overlay.py\`: strict Python and C++ candidate source changes, fails on unknown anchors.
- \`audit_tools/test_valkey_comprehensive.py\`: missing-gauge handback and Python/C++ parity tests.
- \`audit_tools/valkey_wiring_verdict.py\`: independent completeness check, including host scope and disk provenance.
- \`.github/workflows/valkey-required-feedback.yml\`: executable GitHub control and benchmarking procedure.

No new Valkey benchmark number is asserted until this exact candidate's run produces a signed, retained receipt. The prior +45.42% is not copied into this candidate's measured column. The original 75 benchmark targets are preserved; Dragonfly is authorized as target 76 but remains on hold until Valkey is qualified.

## Known limits

A Valkey process's \`/proc/1/io\` counters may be unavailable because of kernel permissions or I/O accounting; this must result in **unavailable and fail closed**, not an invented zero. Client and governor PID sampling may be lost if the process exits; this is an invalid sample. A single CPU/IO cost cannot establish cloud billing or physical power, and one workload/seed is not a confidence interval. Host I/O wait is confounded by other runner processes. Some upstream kvbench interval fields may be missing; this candidate must surface those deficiencies rather than claim full feedback. Full statistical validation needs repeated matched pairs with balanced arm order.

**Release gate:** this is a qualification branch, not an authorization to overwrite V28's sealed release. Promote only a tested candidate, with all adverse receipts, parity, legal/security verification and explicit change-control.

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Commercial use requires a signed paid license. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0.
