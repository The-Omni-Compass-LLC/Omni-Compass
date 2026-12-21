# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twin gate: the engine's C++ built and proven against its Python on the commit a campaign runs, before anything is paid.

tools/seal.py proves every twin and locks their hashes for the engine that stands on main. A campaign commit can carry
another engine (one-engine.yml runs the engine named on the commit it is pressed on), so this gate proves the twins again
there, one by one, with the same parity tests and the same counts as the seal: each twin reads

  PASS              its C++ gave its Python's answers on every case (the parity test's own tolerance, most to the last bit)
  FAIL              they differed, or the C++ did not build: the gate fails and the campaign starts nothing paid
  not this engine   its Python side does not exist on this commit (the look-ahead and stand-ins came with omni-v27), so
                    there is nothing to twin: named, never counted as a pass

and writes TWINS.md and TWINS.json beside the receipt. Our own code; no outside party has reviewed it.

Usage: python3 tools/twin_gate.py [--out DIR]     exit 1 when any twin fails
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def proofs(b: Path, tmp: Path):
    """Each twin's proof, in the seal's order and with its counts (tools/seal.py, prove)."""
    def core():
        subprocess.run([str(b / "oc_run_fixture"), str(ROOT / "fixtures/current_500_inputs.csv"), str(tmp / "cpp.csv")], check=True)
        subprocess.run([sys.executable, str(ROOT / "cpp/scripts/compare_results.py"), str(ROOT / "fixtures/current_500_expected.csv"),
                        str(tmp / "cpp.csv"), str(tmp / "cpp.json")], check=True, capture_output=True)
        assert json.loads((tmp / "cpp.json").read_text())["pass"], "the C++ differs from the 500 fixtures"

    def governor():
        from tests import test_cpp_governor_parity as t
        for m in ("power_protect", "throughput", "fleet", "fleet_balanced", "fleet_wear"):
            t.main(str(b / "oc_governor"), 20, m)

    def immune():
        from tests import test_cpp_immune_parity as t
        for seed in range(200):
            lines = t.script(seed)
            assert t.py_answers(lines) == t.cpp_answers(b / "oc_immune", lines), f"seed {seed}"

    def conveyance():
        from tests import test_cpp_conveyance_parity as t
        assert t.main(str(b / "oc_conveyance"), 200) < 1e-9

    def simple(module, binary, *args):
        def run():
            t = __import__(f"tests.{module}", fromlist=["main"])
            t.main(str(b / binary), *args)
        return run

    return [
        ("core engine (six-state equations)", core),
        ("governor (allocation laws)", governor),
        ("shield", simple("test_cpp_shield_parity", "oc_shield", 8)),
        ("pod autoscaler rule (hpa)", simple("test_cpp_hpa_parity", "oc_hpa", (901,))),
        ("closure", simple("test_cpp_closure_parity", "oc_closure", 1)),
        ("conveyance", conveyance),
        ("nervous system, compass, GPU rules", simple("test_cpp_twins_parity", "oc_twins", 2000)),
        ("compass law", simple("test_cpp_compass_law_parity", "oc_compass_law", 300)),
        ("verdict", simple("test_cpp_verdict_parity", "oc_verdict", 300)),
        ("edge", simple("test_cpp_edge_parity", "oc_edge", 400)),
        ("Student t", simple("test_cpp_student_t_parity", "oc_student_t", 2000)),
        ("orchestrator brain", simple("test_cpp_orchestrator_brain_parity", "oc_orchestrator_brain", 300)),
        ("immune system", immune),
        ("look-ahead and stand-ins", simple("test_cpp_lookahead_parity", "oc_lookahead", 300)),
        ("the engine's seeded runs", simple("test_cpp_engine_runs_parity", "oc_engine_runs", 100)),
        ("the core's Monte Carlo", simple("test_cpp_core_runs_parity", "oc_core_runs", 100)),
    ]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    engine = subprocess.run([sys.executable, "tools/omni_version.py"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rows, failed = [], 0
    tmp = Path(tempfile.mkdtemp())
    try:
        import verify
        b = verify.build_cpp(tmp)
        built = "built"
    except Exception as e:  # the C++ did not build: every twin fails
        b, built = None, f"did not build: {e}"
    for name, proof in (proofs(b, tmp) if b else []):
        try:
            proof()
            rows.append((name, "PASS", ""))
        except ImportError as e:            # the Python side is not on this commit: nothing to twin
            rows.append((name, "not this engine", str(e).splitlines()[0][:160]))
        except BaseException as e:          # a parity test's assertion, a crash, or its own exit
            failed += 1
            why = (str(e) or type(e).__name__).splitlines()[0][:200]
            rows.append((name, "FAIL", why))
            traceback.print_exc()
    if b is None:
        failed = 1
    L = [f"## The twins: the engine's C++ against its Python on this commit", "",
         f"Engine {engine or 'unreadable'}; the C++ {built}. "
         f"{sum(r[1] == 'PASS' for r in rows)} of {len(rows)} twins PASS, {failed} FAIL, "
         f"{sum(r[1] == 'not this engine' for r in rows)} not this engine.", "",
         "| Twin | Reading | Note |", "|---|---|---|"] + [f"| {n} | {r} | {w} |" for n, r, w in rows]
    print("\n".join(L))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        (out / "TWINS.md").write_text("\n".join(L) + "\n")
        (out / "TWINS.json").write_text(json.dumps({"engine": engine, "cpp": built, "failed": failed,
                                                    "twins": [{"twin": n, "reading": r, "note": w} for n, r, w in rows]}, indent=1) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
