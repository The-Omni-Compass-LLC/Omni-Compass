> **2027-01-01 correction — do not apply candidate.patch alone.** The blanket positive-cost test wrongly rejects the legacy no-meter energy=0 sentinel. Claude identified this real candidate regression; [reproduction, revised candidate and limitations](energy-sentinel-reassessment/READ_ME.md). Original results below are retained as historical evidence, not verified operational readiness.

# V28 general-governance qualification — 2026-12-31
Source: v28-dragonfly-selfwire-v4 at 43c0fadc421e23b0f1fe5177a36c615a4bda1fdd9e4e4307de0cf087dae33987.
This is a reproducible **synthetic software qualification**, not a live Dragonfly, cloud, GPU, energy, security or economic benchmark. It uses the production Python commissioning and governor source with generated fixtures. The patch is a candidate only, not merged or applied to operational files.

Run at repository root (Python 3 with PyYAML):
```sh
python source/tools/qualify_general_governance_v28.py > /tmp/receipt.json
sha256sum /tmp/receipt.json
# In an isolated disposable checkout only:
git apply --directory=source audit/v28-governance/candidate.patch
python source/tools/qualify_general_governance_v28.py > /tmp/candidate_receipt.json
sha256sum /tmp/candidate_receipt.json
```

The original and candidate executions were each repeated byte-for-byte in the local evaluation environment. Expected SHA-256 of formatted output:
- original: 8394197bc7d0e57fd7bb1dafbbbf27e7add0670cafee3d19a3883f9dec744fa4
- candidate: 67e1d646aa7320df8f3bb12ce43f3e2f2abbe3a6802813d7f1dff1aa23d6ab72

## Result
- Original 801/1000 generated fixtures passed; candidate 1000/1000. Ten scenario families of 100, not 1000 independent technologies. Name-dependent protective rules mean one bounded fixture was already abstained before probes.
- Reversed direction: original 100/100 incorrectly mapped, candidate 100/100 correctly mapped. A lexical direction must yield to consistent measured service feedback. No general empirical identifiability proof.
- Explicit range grammar: original 198 attempted out-of-bounds writes (all rejected by mock); candidate zero. The candidate recognizes only the specific explicit "allowed N to N" grammar, not arbitrary constraints or every platform API.
- Missing or zero speed at the direct verdict boundary: original kept the energy-gain trial despite missing usable speed; candidate refused both. Does not establish complete end-to-end telemetry completeness; batch aggregation and never-present required metrics need further work.
- Brain composition: all five scales 1, 5, 10, 100 and 1000 prequalified controls kept the programmed beneficial movement and all restored native on a synthetic safety-wall trip. Ten harmful and ten neutral wires were each refused after split trials. Seven of seven cases pass both versions.
- All 1000 native fixture values restored in each version. Protected and undocumented fixtures were not written.
- The governor did not discover the prequalified composition descriptors; their discovery and safe semantic binding are separate from control. No performance percentage is derived from these fixtures.

## Formal acceptance
For a discovered control, require verified semantics, a permitted action envelope, required telemetry and rollback. Accept an intervention only under a matched comparison and a preregistered protected-metric policy, otherwise abstain. A finite fixture suite cannot establish universality across unknown plants: two systems may have identical observable histories while responding to the same proposed intervention in opposite ways. Proof must be conditional on observability, identifiability, safe actuation and measurement adequacy; runtime qualification must detect unsupported cases.

Next evidence gates: independent randomized families and conditional interactions; transport and telemetry failures including partially missing batches and never-present required measurements; startup/restart and Kubernetes wiring paths; actual live Dragonfly and independently selected heterogeneous systems with unmodified native comparisons and full receipts. No cloud/GPU run or production merge was performed here.
