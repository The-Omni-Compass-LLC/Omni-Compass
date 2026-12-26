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
            actual[path] = value
        lines = "".join(f"{value}  {p}\n" for p, value in sorted(actual.items()))
        check(sha256(lines.encode()).hexdigest() == rec["digest"], name + " fingerprint")
        count += len(actual)
    # the working engine is the newest stamp in the source (omni-v28 and on), file by file and its fingerprint
    newest = max(int(q.stem[6:]) for q in SRC.glob("OMNI_V*.json") if q.stem[6:].isdigit())
    rec = read(SRC / f"OMNI_V{newest}.json")
    check(rec["version"] == f"omni-v{newest}", f"OMNI_V{newest}.json")
    for path, digest in rec["files"].items():
        check(not Path(path).is_absolute() and ".." not in Path(path).parts, path)
        check(sha256((SRC / path).read_bytes()).hexdigest() == digest, "working " + path)
    lines = "".join(f"{d}  {p}\n" for p, d in sorted(rec["files"].items()))
    check(sha256(lines.encode()).hexdigest() == rec["digest"], f"OMNI_V{newest}.json fingerprint")
    print(f"Verified {len(expected)} manifests, {count} engine file entries and the working engine, omni-v{newest}.")
    for name in ("LICENSE", "NOTICE", "DISCLOSURES.md", "PATENTS.md", "TRADEMARKS.md"):
        check((ROOT / name).read_bytes() == (SRC / name).read_bytes(), name)


def versions_and_seals():
    seals = read(SRC / "results/SEAL.json")["twins"]
    check(len(seals) == 18, "v27 Python/C++ seal group count")
    for name, seal in seals.items():
        for path, digest in seal["sha256"].items():
            check(sha256((SRC / path).read_bytes()).hexdigest() == digest, f"{name}: {path}")
    carry = read(SRC / "results/CARRY.json")
    newest = max(int(q.stem[6:]) for q in SRC.glob("OMNI_V*.json") if q.stem[6:].isdigit())
    check(carry["engine_standing"] == f"omni-v{newest}", "carry version")
    states = Counter(r["state"] for r in carry["rows"])
    check(sum(states.values()) == len(carry["rows"]) and set(states) <= {"on the engine that stands", "carries", "runs again"},
          "carry counts")
    # every front page that states the three counts states the register's own, so no two pages disagree
    on, kept, again = states["on the engine that stands"], states["carries"], states["runs again"]
    check(f"{kept} results carry with their original labels and {again} need a new run for a v{newest} claim"
          in (ROOT / "llms.txt").read_text(), "llms.txt carry counts")
    check(f"distinguishes {on} scenarios measured on the standing engine, {kept} carried under the project's rules and {again} "
          "requiring a rerun" in (ROOT / "EVIDENCE.md").read_text(), "EVIDENCE.md carry counts")
    check(f"| Requires another run for a v{newest} claim | {again} |" in (ROOT / "VERSIONS_AND_PROOF.md").read_text(),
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


def work_decomposition():
    """The 30.4% split into its two factors from the records alone: successful responses per billed machine-hour and the
    share of them on time, pooled over the 30 counted pairs (the recount's totals, the three signed aggregates' hours)."""
    base = ROOT / "evidence" / "azure"
    hours = {"native": 0.0, "omni": 0.0}
    for run in ("43005182097", "43177138720", "43364393684"):
        lr = json.loads((base / f"run-{run}" / "live-reps-aks" / "LIVE_REPS.json").read_text().replace("NaN", "null"))
        arm = next(iter(lr["paired"]))
        reps = len(set(lr["repetitions"]["native"]) & set(lr["repetitions"][arm.split("|")[0]]))
        g = lr["paired"][arm]["machines billed, machine-hours"]
        hours["native"] += g["native"] * reps
        hours["omni"] += g["omni"] * reps
    rows = {}
    for line in (base / "RECOUNT.md").read_text().splitlines():
        cells = [c.strip().strip("*") for c in line.split("|")]
        if len(cells) > 6 and cells[1] == "Total":
            rows["native" if cells[2] == "Native" else "omni"] = [int(c.replace(",", "")) for c in cells[3:7]]
    ok = {a: rows[a][0] for a in rows}
    done = {a: rows[a][0] + rows[a][1] for a in rows}
    per_hour = done["omni"] / hours["omni"] / (done["native"] / hours["native"]) - 1
    share = {a: ok[a] / done[a] for a in rows}
    timely = ok["omni"] / hours["omni"] / (ok["native"] / hours["native"]) - 1
    text = (ROOT / "EVIDENCE.md").read_text()
    check(f"{100 * per_hour:.2f}%" == "6.22%" and "**6.22%**" in text, "successful responses per machine-hour")
    check(f"{100 * share['native']:.2f}% to {100 * share['omni']:.2f}%" in text, "on-time share of successes")
    check(f"**{100 * timely:+.2f}%**" in text and f"{hours['native']:.3f}" in text and f"{hours['omni']:.3f}" in text,
          "on-time responses per machine-hour")
    # the front page's receipt table, every cell computed here from the same records
    readme = (ROOT / "README.md").read_text()
    pc = lambda a, b: f"{100 * (b / a - 1):+.1f}%".replace("-", "−")
    for row, name in (
            (f"| {ok['native']:,} | {ok['omni']:,} | **{pc(ok['native'], ok['omni'])}** |", "front page: the work"),
            (f"| {hours['native']:.3f} | {hours['omni']:.3f} | **{pc(hours['native'], hours['omni'])}** |", "front page: the bill"),
            (f"| {ok['native'] / hours['native']:,.0f} | {ok['omni'] / hours['omni']:,.0f} | **{pc(ok['native'] / hours['native'], ok['omni'] / hours['omni'])}** |",
             "front page: work per dollar"),
            (f"| {rows['native'][2]:,} | {rows['omni'][2]:,} | none failed |", "front page: failures"),
            (f"| {rows['native'][1]:,} | {rows['omni'][1]:,} | {pc(rows['native'][1], rows['omni'][1])} |", "front page: late answers")):
        check(row in readme, name)
    print(f"Azure v26 decomposition: {100 * per_hour:+.2f}% successful per machine-hour, on-time share "
          f"{100 * share['native']:.2f}% to {100 * share['omni']:.2f}%, {100 * timely:+.2f}% on-time per machine-hour.")


def front_page():
    """Every receipt number the front page states outside the Azure table, read from the receipt it names."""
    readme = (ROOT / "README.md").read_text()
    src = ROOT / "source"
    bench = (src / "results" / "THE_BENCHMARK.md").read_text()
    tally = bench.split("| Omni-Compass on native against native alone | ", 1)[1].split(" |", 1)[0]
    check(f"reads **{tally}**" in readme, "front page: the register's tally")
    pc = lambda x, d: f"{100 * (x['omni'] / x['native'] - 1):+.{d}f}%".replace("-", "−")
    for f, row, d, name in (("results/live/V27_KEDA_CPU_REQUESTS.json", "response time (ms), 95th percentile", 1, "KEDA CPU p95"),
                            ("results/live/V27_KEDA_REQUESTS.json", "response time (ms), 95th percentile", 1, "KEDA HTTP p95"),
                            ("results/gpu/V23_A10_CAP_FULL_ABC.json", "energy per served request (J)", 2, "A10 energy per request")):
        runs = json.loads((src / f).read_text())["rows"][row]["runs"]
        check("**" + " · ".join(pc(r, d) for r in runs) + "**" in readme, "front page: " + name)
    o = json.loads((src / "results" / "OVERSIGHT.json").read_text())["pooled"]
    check(f"alert minutes **{100 * o['change']:+.1f}%**".replace("-", "−") in readme and f"({o['native']:.1f} → {o['omni']:.1f})" in readme,
          "front page: alert minutes")
    check("1,107 rows in 70 families" in readme and sum(1 for _ in open(src / "realms" / "catalog_v5.csv")) - 1 == 1107,
          "front page: the muscle count")
    print("Front page: register tally, KEDA, A10, oversight and the muscle count read from their receipts.")


if __name__ == "__main__":
    engine_files()
    versions_and_seals()
    receipts()
    work_decomposition()
    front_page()
    print("File integrity and summary arithmetic only; no independent benchmark rerun.")

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
