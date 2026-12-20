# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The repository's own name, written once: every tool and script that names the repository (an API path, a link to a
run, the package's metadata) reads it here, so a rename is one line, not a search through the tree (27 October 2026:
the repository moved from The-Omni-Compass-LLC/The-Omni-Compass to The-Omni-Compass-LLC/The-Omni-Compass-LLC, and
eleven tools still named the old one).

  HOME   historical home of published runs and the already-built browser application
  WORKING   clean working repository; the source files are under source/
  NAME   GitHub API target: the running workflow's repository, elsewhere WORKING"""
from __future__ import annotations

import os

HOME = "The-Omni-Compass-LLC/The-Omni-Compass-LLC"
WORKING = "The-Omni-Compass-LLC/Omni-Compass"
NAME = os.environ.get("GITHUB_REPOSITORY") or WORKING
URL = f"https://github.com/{HOME}"
RUNS = f"{URL}/actions/runs/"
RAW = f"{URL}/blob/raw/"
RAW_MAIN = f"https://raw.githubusercontent.com/{HOME}/main/"   # a file on main as GitHub serves it to any page, the live engine's newest build
WORKING_URL = f"https://github.com/{WORKING}"
# The folders, from the top of this repository, that hold the signed receipts of runs made HERE (each signed under this
# repository's own workflow, which tools/verify_receipt.py checks); every other run named anywhere is the archive's,
# evidence/azure/ included (those receipts were made and signed in the archive).
WORKING_EVIDENCE = ("evidence/keda", "evidence/runs")


def _working_runs() -> frozenset:
    from pathlib import Path
    top = Path(__file__).resolve().parents[2]
    return frozenset(d.name.rsplit("run-", 1)[1] for rel in WORKING_EVIDENCE for d in (top / rel).glob("*run-*")
                     if d.is_dir() and d.name.rsplit("run-", 1)[1].isdigit())


def run_url(run) -> str:
    """A GitHub run's address: this repository's when its signed receipt is kept here (WORKING_EVIDENCE), else the
    archive's."""
    global _RUNS_HERE
    if _RUNS_HERE is None:
        _RUNS_HERE = _working_runs()
    return f"{WORKING_URL if str(run) in _RUNS_HERE else URL}/actions/runs/{run}"


_RUNS_HERE = None
