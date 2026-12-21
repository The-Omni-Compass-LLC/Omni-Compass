# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Offline integrity and arithmetic checks. No network, simulations, or controller calls."""
from collections import Counter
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


def versions_and_seals():
    seals = read(SRC / "results/SEAL.json")["twins"]
    check(len(seals) == 18, "v27 Python/C++ seal group count")
    for name, seal in seals.items():
        for path, digest in seal["sha256"].items():
            check(sha256((SRC / path).read_bytes()).hexdigest() == digest, f"{name}: {path}")
    carry = read(SRC / "results/CARRY.json")
    check(carry["engine_standing"] == "omni-v27", "carry version")
    states = Counter(r["state"] for r in carry["rows"])
    check(states == {"on the engine that stands": 13, "carries": 18, "runs again": 87}, "carry counts")
    # every front page that states the three counts states the register's own, so no two pages disagree
    on, kept, again = states["on the engine that stands"], states["carries"], states["runs again"]
    check(f"{on} v27 scenarios; {kept} carried with original labels; {again} need a new run" in (ROOT / "llms.txt").read_text(),
          "llms.txt carry counts")
    check(f"distinguishes {on} scenarios measured on the standing engine, {kept} carried under the project's rules and {again} "
          "requiring a rerun" in (ROOT / "EVIDENCE.md").read_text(), "EVIDENCE.md carry counts")
    check(f"| Requires another run for a v27 claim | {again} |" in (ROOT / "VERSIONS_AND_PROOF.md").read_text(),
          "VERSIONS_AND_PROOF.md carry counts")
    old = read(SRC / "OMNI_V26.json")["files"]
    new = read(SRC / "OMNI_V27.json")["files"]
    changed = {p for p in old.keys() | new.keys() if old.get(p) != new.get(p)}
    check(changed == {"omni_controller/controller.py", "omni_controller/muscles.py"}, "v26 to v27")
    print("Verified 18 seal groups, 118 carry decisions by status and both revised v27 paths.")


def receipts():
    base = ROOT / "evidence" / "azure"
    sums = (base / "SHA256SUMS").read_text().splitlines()
    check(len(sums) == 35, "Azure aggregate count")
    for line in sums:
        digest, name = line.split("  ", 1)
        check(sha256((base / name).read_bytes()).hexdigest() == digest, name)
    table = read(SRC / "results/live/V26_AKS_WORK_METER.json")
    rows = table["rows"]
    selected = {"43005182097": set(range(3, 13)), "43177138720": set(range(1, 11)),
                "43364393684": {1, *range(3, 12)}}
    check(len(rows) == 27, "Azure gauge count")
    check([run["run"] for run in table["runs"]] == list(selected), "Azure run identities and order")
    for i, run in enumerate(table["runs"]):
        raw = read(base / ("run-" + run["run"]) / "live-reps-aks/LIVE_REPS.json")
        reps = raw["repetitions"]
        paired = set(reps["native"]) & set(reps["compass"])
        check(set(map(int, paired)) == selected[run["run"]], "matched IDs for " + run["run"])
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
    versions_and_seals()
    receipts()
    print("File integrity and summary arithmetic only; no independent benchmark rerun.")

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
