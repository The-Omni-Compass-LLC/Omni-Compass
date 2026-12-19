# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Offline integrity and arithmetic checks. No network, simulations, or controller calls."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import geometric_mean, mean

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source"


def check(ok, description):
    if not ok:
        raise SystemExit("Mismatch: " + description)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def engine_files():
    count = 0
    expected = set(range(1, 28)) - {4}
    for n in sorted(expected):
        folder = ROOT / "versions" / f"v{n}"
        name = f"OMNI_V{n}.json"
        rec = read(folder / name)
        check(rec == read(SRC / name) and rec["version"] == f"omni-v{n}", name)
        actual = {}
        for path, digest in rec["files"].items():
            check(not Path(path).is_absolute() and ".." not in Path(path).parts, path)
            value = sha256((folder / path).read_bytes()).hexdigest()
            check(value == digest, f"v{n}/{path}")
            if n == 27:
                check(sha256((SRC / path).read_bytes()).hexdigest() == digest, "working " + path)
            actual[path] = value
        lines = "".join(f"{value}  {p}\n" for p, value in sorted(actual.items()))
        check(sha256(lines.encode()).hexdigest() == rec["digest"], name + " fingerprint")
        count += len(actual)
    print(f"Verified {len(expected)} manifests, {count} engine file entries and working v27.")
    for name in ("LICENSE", "NOTICE", "DISCLOSURES.md", "PATENTS.md", "TRADEMARKS.md"):
        check((ROOT / name).read_bytes() == (SRC / name).read_bytes(), name)


def receipts():
    base = ROOT / "evidence" / "azure"
    sums = (base / "SHA256SUMS").read_text().splitlines()
    check(len(sums) == 35, "Azure aggregate count")
    for line in sums:
        digest, name = line.split("  ", 1)
        check(sha256((base / name).read_bytes()).hexdigest() == digest, name)
    table = read(SRC / "results/live/V26_AKS_WORK_METER.json")
    rows = table["rows"]
    check(len(table["runs"]) == 3, "three counted Azure sets")
    for i, run in enumerate(table["runs"]):
        raw = read(base / ("run-" + run["run"]) / "live-reps-aks/LIVE_REPS.json")
        reps = raw["repetitions"]
        paired = set(reps["native"]) & set(reps["compass"])
        check(len(paired) == run["paired_repetitions"] == 10, run["run"])
        check(run["engine"].startswith("omni-v26 "), run["engine"])
        for key, row in rows.items():
            origin = raw["paired"]["compass"][key]
            result = row["runs"][i]
            for field in ("native", "omni", "diff", "ci95"):
                check(origin[field] == result[field], f"{run['run']}: {key}/{field}")
    def changes(prefix):
        key, = [k for k in rows if k.startswith(prefix)]
        return [100 * r["diff"] / r["native"] for r in rows[key]["runs"]]
    print(f"Verified {len(sums)} Azure aggregates and all {len(rows)} counted v26 rows against A/B/C.")
    for name in ("work per dollar", "work inside", "compute bill", "response time (ms), 99th",
                 "pods with no machine", "time pods had no machine", "pod start wait, total", "pod start wait, mean"):
        values = changes(name)
        print(f"{name}: {mean(values):+.4f}% (equal mean of run changes)")
    index = read(SRC / "results/OMNI_INDEX.json")
    for key, score in (("categories", "headline_pct"), ("service_categories", "service_headline_pct")):
        ratios = [1 + x / 100 for x in index[key].values()]
        value = 100 * (geometric_mean(ratios) - 1)
        check(round(value, 8) == round(index[score], 8), score)
        print(f"v26 {score}: {value:+.4f}% (from {len(ratios)} published category ratios)")


if __name__ == "__main__":
    engine_files()
    receipts()
    print("File integrity and summary arithmetic only; no independent benchmark rerun.")

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
