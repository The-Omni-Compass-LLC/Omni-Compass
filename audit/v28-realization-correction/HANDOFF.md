# Omni-Compass V28 — mathematical realization and autonomous feedback correction (candidate)

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Commercial use requires a signed, paid license or pilot agreement. See repository LICENSE, NOTICE and DISCLOSURES.md.

Base snapshot: d556ede99cbdb972fc9664ad7dfea1acf57f8300e871b57f0c44bdacc7c7ca99. No changes to existing historical receipts, main, original core or existing C++ engine. New candidate is not a performance receipt.

## Corrected architectural finding
The six-state core is already executed by omnicompass/adapter.py (assimilation, macro_step with uncontrolled evolution, control_command for allocation). omni_controller/controller.py imports Governor. omni_controller/gpu_compass.py imports CompassLaw; omni_v28/brain.py uses CompassLaw plus collective A/B/A judgments. The CPU/cluster path can therefore execute original equations; it is wrong to say no operational path uses the core. However, the adapter's observation weights and allocation constants are implementation choices, and neither these nor a shared tanh establish a general physical realization theorem for every device.

Mathematical source mapping:
- Original E,U,I_U,S,B,B_dot derivatives and RK4: source/omnicompass/core.py / source/cpp/src/core.cpp with source/cpp/include/omnicompass/core.hpp.
- Core control command: bounded drift cancellation; under unsaturated control U' = KP(target-U) for fixed target. S and B subsystem is not directly controlled by u under fixed parameters.
- Existing realization approximation: source/omnicompass/adapter.py, observe_vector, assimilate, Governor.step; source/omnicompass/nervous_system.py authority. These are not derived as universally valid physical mappings.
- Existing collective governor: source/omni_v28/brain.py and source/cpp/v28/brain.hpp.
- Existing actuator implementation: source/tools/govern_v28.py and existing repository wire registry.
- New independent model consistency check: source/omni_v28/realization.py, realization_step. Explicit independent state observations, measurement-map ID, per-state scale, uncertainty, bounded input, convergent numerical refinement; it does not certify the map and does not invent one. The original core is untouched.
- New strict experimental decision brain: source/omni_v28/realization.py, StrictBrain. Native on incomplete evidence, explicit mandatory resource ceilings, independent offered and valid work, primary resource divided by correct completed work, both native reference windows, separate failure/work/latency protections, no averaging unrelated resource metrics into a favorable composite. Underlying V28 trial selection retained.
- New feedback qualification: source/omni_v28/feedback_wiring.py. Discovers advertised capabilities, tests legal bounded neighboring values in both available directions, requires a fixed replay hash and correct outcomes, estimates cross-metric finite-difference response, detects reference drift; no efficacy assumption. Unknown/unapproved capability stays native. Compare-and-set required; stops on foreign writer or failed restoration. It cannot prove global identifiability or authorize arbitrary parameters.
- New Kubernetes conditional actuator transport: source/omni_v28/kube_feedback.py. Isolated namespace, externally approved numeric spec binding registry, resourceVersion and value tests in atomic JSON Patch. Refuses version change, including possible status updates. Test double only; on real API, a rejected restoration must trigger explicit rig cleanup/operator resolution, not an overwrite.
- New hook: source/tools/govern_v28.py. Strict mode is opt-in via --evidence-resource and --evidence-limits, and uses the existing guard and handback. No legacy fallback upon bad evidence. Strict mode requires explicit independently measured offered_work, valid_work, resource_NAME per-window columns. These are not currently emitted by existing feed automatically; do not substitute served_m or proxy values. Example resource names for a CPU run: cpu_seconds, memory_byte_seconds; limits have the corresponding units per window, including all applicable resource dimensions. They must be defined from the actual rig configuration and identical across arms. Current live feed and the new C++ strict-decision twin are not complete.

## Verification
Run from source: python -m unittest discover -s tests -p 'test_v28_*.py' -v.
20 local unit/contract checks, including 128 original-core Python/C++ fixtures (12 scalar values each; relative/absolute tolerance 1e-11). Fixtures and transport doubles are not physical workload benchmarks.

## Remaining before live qualification
1. Map an actual plant's independent observables to original six-state coordinates with units, time scaling, uncertainty, identifiability and held-out residual evidence. Do not infer equivalence from code parity.
2. Add measured feed counters for each real rig; certify equal entitlement and account for intervention overhead, restart overlap and actual resource usage throughout the experiment. Counter validity is not guaranteed by schema alone.
3. Integrate capability metadata from existing authorized wire registry; safe behavior and measured effect must be qualified; no blind writes. Commission product adapters and verify behavior on isolated real instances.
4. Port the strict eligibility/decision contract to the C++ live governor and compare replay decisions. Existing original-core parity does not establish parity of this new strict brain.
5. Test real cluster transport, watchdog/handback under API faults, and end-to-end real organism. The strict contract presently supports positive per-window offered/valid work without backlog carryover; other workload classes require a separate valid accounting contract. No resource/latency gain is claimed.
6. Preserve older receipts, invalidate unsupported claim interpretations, no benchmark publication from this candidate.

Published only to audit/v28-realization-correction-20270102 for Claude’s review; no main or release changes and no paid infrastructure. Do not merge the Python-only hook as-is. Stamp 18 must be compared before incorporating any overlapping rule.
