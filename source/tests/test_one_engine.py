# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The one button (.github/workflows/one-engine.yml) and the place workflows it calls: the plan refuses a commit that is
not the engine named and a run above its ceiling; the receipt reads a place's own files to the digit (omni-v26's Azure run A,
work per dollar +28.3%); the checker reads a receipt VALID, INCOMPLETE or INVALID and catches a number changed after the run,
an arm on another commit and a file changed after its sums; the carried workflows are what source/tools/carry_workflows.py
makes from their source."""
from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from tools import carry_workflows, one_engine  # noqa: E402

AZURE_A = HERE.parent / "evidence" / "azure" / "run-43005182097" / "live-reps-aks" / "LIVE_REPS.json"


def run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = one_engine.main(argv)
    return rc, buf.getvalue()


class Plan(unittest.TestCase):
    def setUp(self):
        self.engine = one_engine.engine_of_commit().split(" ")[0]
        self.assertTrue(self.engine.startswith("omni-v"), self.engine)

    def test_refuses_another_engine(self):
        rc, out = run(["plan", "--engine", "omni-v1", "--go", "run"])
        self.assertEqual(rc, 1)
        self.assertIn("Refused: this commit is not omni-v1", out)

    def test_ceiling(self):
        rc, out = run(["plan", "--engine", self.engine, "--go", "run", "--chip", "1card:cap 8card:pooled", "--max-usd", "150"])
        self.assertEqual(rc, 1)
        self.assertIn("above the ceiling", out)
        rc, out = run(["plan", "--engine", self.engine, "--go", "run"])
        self.assertEqual(rc, 0)
        self.assertIn("The most this run can cost: $141.60", out)

    def test_check_never_refused_for_cost(self):
        rc, _ = run(["plan", "--engine", self.engine, "--go", "check", "--chip", "1card:cap 8card:pooled", "--max-usd", "1"])
        self.assertEqual(rc, 0)

    def test_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "out"
            run(["plan", "--engine", self.engine, "--places", "azure chip", "--github-output", str(f)])
            got = dict(line.split("=", 1) for line in f.read_text().splitlines())
        self.assertEqual((got["azure"], got["google"], got["amazon"]), ("true", "false", "false"))
        self.assertEqual((got["chip_1card"], got["chip_1card_mode"], got["chip_1card_max"]), ("true", "cap", "10"))
        self.assertEqual(got["chip_8card"], "false")

    def test_bad_chip(self):
        with self.assertRaises(SystemExit):
            run(["plan", "--engine", self.engine, "--chip", "1card:cap 1card:fast"])


@unittest.skipUnless(AZURE_A.is_file(), "omni-v26's Azure run A receipt is not in this checkout")
class Receipt(unittest.TestCase):
    def test_reads_a_place_to_the_digit(self):
        with tempfile.TemporaryDirectory() as d:
            one = Path(d) / "one" / "azure" / "live-reps"
            one.mkdir(parents=True)
            shutil.copy(AZURE_A, one / "LIVE_REPS.json")
            (Path(d) / "one" / "google").mkdir()
            rc, out = run(["receipt", str(Path(d) / "one"), "--engine", "omni-v26", "--letter", "A", "--out", str(Path(d) / "r")])
            self.assertEqual(rc, 0)
            rec = json.loads((Path(d) / "r" / "ONE_ENGINE.json").read_text())
        az = rec["places"]["azure"]
        self.assertTrue(az["read"])
        self.assertAlmostEqual(az["G_pct"], 28.3, delta=0.05)
        self.assertEqual(az["word"], "GAIN, clear of the noise")
        self.assertFalse(rec["places"]["google"]["read"])
        self.assertIn("never added", out)


COMMIT = "0e489fe0ca22f200a754f2f16881b9ef68a0b157"   # the commit every arm of omni-v26's Azure run A recorded


def build_receipt(root: Path, arm_commits=(COMMIT, COMMIT), sums=False) -> Path:
    """A one-engine receipt laid out as the button's receipt job lays it out: the place's receipt files, its raw files
    packed, the twins, the one receipt, the sums."""
    import hashlib
    import tarfile
    one = root / "one"
    (one / "azure" / "live-reps").mkdir(parents=True)
    shutil.copy(AZURE_A, one / "azure" / "live-reps" / "LIVE_REPS.json")
    node = {"name": "aks-work0-1", "instance_type": "Standard_D2s_v4", "zone": "eastus-1", "cpu": "2", "memory": "8130000Ki",
            "node_info": {"kernelVersion": "5.15.0", "osImage": "Ubuntu 22.04.5 LTS", "kubeletVersion": "v1.33.1",
                          "containerRuntimeVersion": "containerd://1.7.27", "architecture": "amd64"}}
    for arm, c in zip(("native", "compass"), arm_commits):
        a = one / "azure" / "reps" / f"bench-{arm}-3"
        a.mkdir(parents=True)
        (a / "preflight.txt").write_text(f"arm={arm}\ngit_commit={c}\n")
        (a / "system.json").write_text(json.dumps({"server": "v1.33.1", "nodes": [node]}))
    (one / "twins").mkdir()
    (one / "twins" / "TWINS.json").write_text(json.dumps({"engine": "omni-v26", "failed": 0, "twins": [{"twin": "verdict", "reading": "PASS"}]}))
    r = root / "receipt"
    (r / "azure" / "live-reps").mkdir(parents=True)
    (r / "twins").mkdir()
    shutil.copy(one / "twins" / "TWINS.json", r / "twins" / "TWINS.json")
    shutil.copy(AZURE_A, r / "azure" / "live-reps" / "LIVE_REPS.json")
    with tarfile.open(r / "azure" / "raw.tar.xz", "w:xz") as t:
        for name in ("live-reps", "reps"):
            t.add(one / "azure" / name, arcname=name)
    rc, _ = run(["receipt", str(one), "--engine", "omni-v26", "--letter", "A", "--commit", COMMIT, "--out", str(r)])
    assert rc == 0
    if sums:
        lines = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  ./{f.relative_to(r).as_posix()}"
                 for f in sorted(r.rglob("*")) if f.is_file()]
        (r / "SHA256SUMS_ALL.txt").write_text("\n".join(lines) + "\n")
    return r


class Check(unittest.TestCase):
    """The receipt checker reads every check again from the receipt's own files, as MLPerf's checker reads a submission."""

    def readings(self, out: str) -> dict[str, str]:
        return {c[0]: c[1] for c in (ln.strip("| ").split(" | ") for ln in out.splitlines() if ln.startswith("| ") and " | " in ln)}

    def setUp(self):
        self.engine = one_engine.engine_of_commit().split(" ")[0]

    def test_a_whole_receipt_reads_every_check_it_can_run(self):
        with tempfile.TemporaryDirectory() as d:
            r = build_receipt(Path(d))
            md = (r / "ONE_ENGINE.md").read_text()
            rc, out = run(["check", str(r), "--stage", "presign", "--quick"])
        self.assertIn("Standard_D2s_v4, 2 processors", md)                       # the system description, read
        self.assertIn("## The priced configuration", md)                        # run A's receipt predates the priced record
        self.assertIn("not recorded by this receipt (made before 21 December)", md)
        got = self.readings(out)
        self.assertEqual(got["Azure (AKS): the one equation computed again from its receipt"], "PASS")
        self.assertEqual(got["Azure (AKS): every arm ran the receipt's commit"], "PASS")
        self.assertEqual(got["Azure (AKS): a system description from every arm"], "PASS")
        self.assertEqual(got["The twins: the C++ against its Python on the commit"], "PASS")
        self.assertEqual(got["The commit's fingerprint, read again here from the commit"], "NOT RUN HERE")   # not in this clone
        want = "PASS" if self.engine == "omni-v26" else "FAIL"                     # the tree under test is the commit
        self.assertEqual(got["The commit's fingerprint is the engine named"], want)
        self.assertIn("INVALID" if want == "FAIL" else "INCOMPLETE", out)
        self.assertEqual(rc, 1 if want == "FAIL" else 2)

    def test_a_number_changed_after_the_run_is_caught(self):
        with tempfile.TemporaryDirectory() as d:
            r = build_receipt(Path(d))
            rec = json.loads((r / "ONE_ENGINE.json").read_text())
            rec["places"]["azure"]["G_pct"] += 1.0
            (r / "ONE_ENGINE.json").write_text(json.dumps(rec))
            rc, out = run(["check", str(r), "--stage", "presign", "--quick"])
        self.assertEqual(rc, 1)
        self.assertEqual(self.readings(out)["Azure (AKS): the one equation computed again from its receipt"], "FAIL")

    def test_an_arm_on_another_commit_is_caught(self):
        with tempfile.TemporaryDirectory() as d:
            r = build_receipt(Path(d), arm_commits=(COMMIT, "1" * 40))
            rc, out = run(["check", str(r), "--stage", "presign", "--quick"])
        self.assertEqual(rc, 1)
        self.assertEqual(self.readings(out)["Azure (AKS): every arm ran the receipt's commit"], "FAIL")

    def test_a_file_changed_after_its_sums_is_caught_and_unsigned_sums_never_pass(self):
        with tempfile.TemporaryDirectory() as d:
            r = build_receipt(Path(d), sums=True)
            rc, out = run(["check", str(r), "--quick"])
            got = self.readings(out)
            self.assertEqual(got["Every file against SHA256SUMS_ALL.txt"], "PASS")
            self.assertEqual(got["The signature (Sigstore, under GitHub's identity for this workflow)"], "FAIL")
            (r / "azure" / "live-reps" / "LIVE_REPS.json").write_text("{}")
            rc, out = run(["check", str(r), "--quick"])
        self.assertEqual(rc, 1)
        self.assertEqual(self.readings(out)["Every file against SHA256SUMS_ALL.txt"], "FAIL")


class Carried(unittest.TestCase):
    def test_carried_workflows_match_their_source(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(carry_workflows.main(["--check"]), 0, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
