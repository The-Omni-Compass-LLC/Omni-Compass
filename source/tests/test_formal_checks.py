# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The machine-checked properties (tools/formal_checks.py) read as recorded: every property PROVED but one, the verdict
trial's ceiling outside its cover, which the solver shows by an example and which omni-v28 fixes (the fix itself PROVED);
and every situation the proofs speak of REACHABLE, so no proof is empty. A change to the law, the chip decision or the
verdict that breaks a property fails here. Needs the z3-solver package; without it the test says so and passes nothing.

Usage: python tests/test_formal_checks.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from tools import formal_checks as fc

# the card governor (omni_controller/gpu_compass.py, cpp/agent/src/agent.cpp), run by omni-v28 unchanged from omni-v27: its
# verdict trial is not clipped to the cover; the clip is proved in the row after it and waits on the founder's word
# (docs/audits/REFEREE_CONSENSUS_AUDIT_2026-12-25.md)
KNOWN_COUNTEREXAMPLES = {"a verdict trial's ceiling stays inside the cover too"}


def main():
    if fc.z3 is None:
        print("SKIP  formal checks: the z3-solver package is not installed here")
        return None
    rows = fc.law_checks() + fc.chip_checks() + fc.verdict_checks() + fc.reachable_checks()
    bad = [r for r in rows if not (r["result"] in ("PROVED", "REACHABLE") or
                                   (r["result"] == "COUNTEREXAMPLE" and r["property"] in KNOWN_COUNTEREXAMPLES))]
    assert not bad, "a property no longer holds as recorded:\n" + "\n".join(f"{r['result']}: {r['property']}" for r in bad)
    found = {r["property"] for r in rows if r["result"] == "COUNTEREXAMPLE"}
    assert found == KNOWN_COUNTEREXAMPLES, f"the known counterexample changed: {found}"
    n = sum(r["result"] == "PROVED" for r in rows)
    print(f"PASS  formal checks: {n} properties PROVED, {sum(r['result'] == 'REACHABLE' for r in rows)} situations REACHABLE, "
          f"one known counterexample (the verdict trial's cover; the omni-v28 fix PROVED)")
    return 0   # an exit code: the runner (tools/function_tests.py) reads any other number as a failure


if __name__ == "__main__":
    main()
