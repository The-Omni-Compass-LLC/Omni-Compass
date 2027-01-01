# Retraction and correction: no-meter sentinel regression
Claude correctly identified a flaw in the previous **unmerged** candidate.patch: the original common engine emits energy=0 when no meter is available. The candidate's blanket positive-cost requirement suppressed a legitimate CPU-saving action even when latency was observed and protected.

The executable receipt compares original V28, flawed candidate, and a revised candidate. In a simulated common-Brain tick sequence without a meter, the original keeps one valid CPU-saving control, the flawed candidate keeps none, and the revision keeps one. Original direct judge accepts missing latency and missing energy after measurement begins, which is also incorrect. The revision preserves abstention on those failures. It excludes the energy metric only when the legacy input reports zero consistently in every batch (or omits it consistently), never reports an energy benefit without a measurement, and retains positive latency as required.

This is a narrowly scoped **Python-only candidate correction**, not an engine release. It is not sufficient for real meter failures that report zero for a whole trial, silent partial-batch dropout, or missing metrics across every phase. Real release must use a typed frozen per-workload metric contract (unavailable vs valid vs invalid), verify entire batch coverage, implement identical C++ behavior, and rerun parity and live benchmark qualification. Do not apply the original candidate.patch alone; the subsequent follow-up is only for evaluation. PR #3 did not modify the common Brain and is unaffected by this particular defect.

Reproduce from the source root mirror with original source, a copy with candidate.patch applied, and a copy with the followup patch applied after candidate.patch. Run:
python test_energy_contract.py ORIGINAL_SOURCE CANDIDATE_SOURCE REVISED_SOURCE

The 1,000 generated wiring fixtures, seven modeled composition cases and three direct judge cases also still pass in the revised candidate. These are synthetic tests, not a physical performance guarantee.
