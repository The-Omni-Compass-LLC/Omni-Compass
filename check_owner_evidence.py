#!/usr/bin/env python3
# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Validate the owner evidence register. No engine, network or workload execution."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEX64 = re.compile(r"[0-9a-f]{64}")
CLASSES = {"P", "L", "S"}
PRIORITIES = {"P0", "P1", "P2", "P3"}


def validate(doc, root):
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)

    require(doc.get("schema_version") == 1, "unsupported schema")
    require(isinstance(doc.get("notice"), str) and doc.get("notice") == doc.get("notice_end"),
            "opening and closing notice must match")
    require(bool(HEX64.fullmatch(str(doc.get("source_commit", "")))), "invalid source commit")
    require(bool(HEX64.fullmatch(str(doc.get("engine_fingerprint", "")))), "invalid engine fingerprint")
    require(isinstance(doc.get("engine_version"), int) and doc["engine_version"] > 0,
            "invalid engine version")
    tracks = doc.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        return errors + ["missing tracks"]
    ids = set()
    for track in tracks:
        if not isinstance(track, dict):
            errors.append("track is not an object")
            continue
        ident = track.get("id")
        require(isinstance(ident, str) and bool(re.fullmatch(r"[0-9]{2}", ident)), "invalid track ID")
        if not isinstance(ident, str):
            continue
        require(ident not in ids, f"{ident}: duplicate ID")
        ids.add(ident)
        require(track.get("priority") in PRIORITIES, f"{ident}: invalid priority")
        classes = str(track.get("evidence_class", "")).split("/")
        require(bool(classes) and all(c in CLASSES for c in classes), f"{ident}: invalid evidence class")
        for field in ("name", "status", "experiment", "acceptance", "source"):
            require(isinstance(track.get(field), str) and bool(track[field].strip()),
                    f"{ident}: missing {field}")
        source = track.get("source", "")
        if isinstance(source, str):
            candidate = (root / source).resolve()
            require(candidate.is_relative_to(root.resolve()) and candidate.is_file(),
                    f"{ident}: local source missing or outside repository")
        require("accepted_current_result" in track, f"{ident}: missing result state")
        require(track.get("accepted_current_result") is None,
                f"{ident}: readiness register cannot accept a new result; publish through receipt gates first")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", type=Path, default=ROOT / "OWNER_EVIDENCE_PROGRAM.json")
    args = parser.parse_args()
    try:
        doc = json.loads(args.register.read_text(encoding="utf-8"))
        errors = validate(doc, ROOT) if isinstance(doc, dict) else ["register must be an object"]
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    if errors:
        for error in errors:
            print("FAIL:", error)
        return 1
    print(f"PASS: {len(doc['tracks'])} readiness tracks; no new accepted current results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
