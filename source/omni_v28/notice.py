# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The owners' notice, built into the engine: every omni-v28 program carries it, prints it on --notice, writes it to the
log it starts and to its state directory (NOTICE.txt), so no copy of the engine runs without saying whose it is and on
what terms. The words are tools/legal.py's own (PLAIN: the notice without Markdown); tests/test_notice_v28.py holds this
copy and the C++ twin's (cpp/v28/notice.hpp) to them, word for word."""
from __future__ import annotations

import sys
from pathlib import Path

OWNER = "Dubra Software Inc. / The Omni-Compass LLC"
LICENSE_ID = "LicenseRef-OmniCompass-Evaluation-1.0"     # the SPDX identifier license scanners read
NOTICE = "© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com"
FILES = "LICENSE, NOTICE and DISCLOSURES.md travel with every copy; www.omni-compass.com"


def notice_wanted(argv=None) -> bool:
    """--notice anywhere on the command line: print the notice and stop."""
    return "--notice" in (sys.argv[1:] if argv is None else argv)


def announce(program: str, state_dir=None) -> None:
    """The notice at a program's start: one line on its log (standard error, never the output a caller reads) and, given
    its state directory, NOTICE.txt there."""
    print(f"{program}: {NOTICE}", file=sys.stderr, flush=True)
    if state_dir is not None:
        d = Path(state_dir)
        d.mkdir(parents=True, exist_ok=True)
        (d / "NOTICE.txt").write_text(f"{NOTICE}\n\nOwner: {OWNER}. License: {LICENSE_ID}. {FILES}\n", encoding="utf-8")
