# Cross-agent Stamp 19 review priorities

Claude's Stamp 18 fingerprint 56437ff29ed5d8b6 was reported by the owner in chat; branch omni-v28-stamp18 was not visible in GitHub search at the time this note was written. Do not treat its reported changes as independently verified until the exact commit is available.

Do not merge this branch wholesale or reseal the Python-only governor hook. Keep the Stamp 18 source and its C++ twin as authority pending independent review. The original core and adapter are unchanged in this branch.

Potential overlap: required costs, duplicate metrics, conservative statistical qualification, failure protection. Reconcile these with Stamp 18 rather than installing redundant controllers or two competing verdicts.

Distinct candidates for review:
- Explicit offered versus independently validated completed work; never reject an improvement solely because completed work increased. A matched offered count is not proof of identical replay; require the workload identity.
- Declare total resource envelope in comparable physical units before each arm. Include actual memory, allocation/reservation and restart overlap where applicable. A primary resource reduction is not equal-resource proof.
- Ratio of batch resource totals to batch valid work, rather than equally weighting individual ratios. Predeclare a primary metric; avoid averaging correlated metrics into an arbitrary gain.
- Original core prediction residual test only when a physical measurement map is independently supplied; do not manufacture one from the core's simulated output.
- Generic bounded two-direction actuator discovery and provisional response qualification using verified readback and restoration; metadata/ownership is not inferred from field names.
- Kubernetes atomic resourceVersion + expected-value CAS adapter; test in isolated namespace before authorization. A version change (including status) may force safe abstention or require explicit cleanup; no overwrite of foreign state.
- Keep the native-abstention branch review separate; verify rejected or unknown wiring cannot re-enter via legacy hand control.
- No real-product gain is asserted by these 20 engineering tests; original core Python/C++ parity on 128 fixtures is not parity of the new experimental strict verdict.

Acceptance requires one integrated governing path, both twins, independently measured resource counters, new fingerprint, full parity/release checks, and isolated matched-workload execution. Preserve historical records and explain every remaining unqualified claim.