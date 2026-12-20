# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The repository's own name, written once: every tool and script that names the repository (an API path, a link to a
run, the package's metadata) reads it here, so a rename is one line, not a search through the tree (27 October 2026:
the repository moved from The-Omni-Compass-LLC/The-Omni-Compass to The-Omni-Compass-LLC/The-Omni-Compass-LLC, and
eleven tools still named the old one).

  HOME     the archive: every GitHub Actions run, the branch raw and the original history (read only)
  WORKING  the working project; its files are under source/, and the live engine updates itself from its main
  NAME     GitHub API target: the running workflow's repository, elsewhere WORKING
  LIVE     the live benchmark engine as published, the link a reader opens (20 December 2026: "link it to its link")"""
from __future__ import annotations

import os

HOME = "The-Omni-Compass-LLC/The-Omni-Compass-LLC"
WORKING = "The-Omni-Compass-LLC/Omni-Compass"
NAME = os.environ.get("GITHUB_REPOSITORY") or WORKING
URL = f"https://github.com/{HOME}"                 # runs and raw receipts live here
RUNS = f"{URL}/actions/runs/"
RAW = f"{URL}/blob/raw/"
WORKING_URL = f"https://github.com/{WORKING}"
SOURCE = f"{WORKING_URL}/blob/main/source/"         # a file of the working project as GitHub shows it
SOURCE_TREE = f"{WORKING_URL}/tree/main/source/"    # a folder of the working project
RAW_MAIN = f"https://raw.githubusercontent.com/{WORKING}/main/source/"   # a file on the working project's main as GitHub serves it to any page, the live engine's newest build
LIVE = "https://claude.ai/artifact/PmGS8ogFLMQiuyjU2YEFn3"   # the live benchmark engine, published
