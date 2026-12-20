# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Read the original v26 AKS meter files offline. No controller or cloud access."""
import argparse
import csv
from hashlib import sha256
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean, stdev, quantiles

HERE = Path(__file__).resolve().parent
ARCHIVE = "31cd48b2a2f29367781c9819fcc4307879abb691"
RAW = "https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/" + ARCHIVE
FIELDS = ("in_time", "late", "failed", "sent")
NOTICE = (HERE.parents[1] / "README.md").read_text(encoding="utf-8").splitlines()[0]


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def arm(folder):
    sums = {}
    for line in (folder / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        sums[name.removeprefix("./")] = digest

    def read(name):
        data = (folder / name).read_bytes()
        ensure(sha256(data).hexdigest() == sums[name], str(folder / name))
        return data.decode("utf-8")

    m = json.loads(read("work_meter.json").strip().splitlines()[-1])
    c = m["total"]
    ensure(m["final"] and m["inflight"] == 0 and m["slo_ms"] == 500, str(folder))
    ensure(m["rate_steps"] == [2, 4, 6, 8, 10, 12, 16, 20], str(folder))
    ensure(c["not_sent"] == 0 and c["sent"] == 11700 == sum(c[k] for k in FIELDS[:3]), str(folder))
    for key in FIELDS:
        ensure(c[key] == sum(step[key] for step in m["steps"]), f"{folder}: {key}")
    start, end = [int(read(f"window_{mark}.txt").split()[0]) for mark in ("start", "end")]
    samples = [(int(r["epoch_s"]), int(r["machines"])) for r in
               csv.DictReader(read("billed_nodes.csv").splitlines()) if start <= int(r["epoch_s"]) <= end]
    ensure(len(samples) >= 2 and samples == sorted(samples), str(folder))
    hours = sum((b - a) * n for (a, n), (b, _) in zip(samples, samples[1:])) / 3600
    cost = hours * 0.096  # USD per worker hour in these three sets
    probe = list(csv.DictReader(read("latency.csv").splitlines()))
    ok = [float(r["latency_ms"]) for r in probe if r["ok"] == "1"]
    q = quantiles(ok, n=100, method="inclusive")
    return c, end - start, {
        "work per dollar": c["in_time"] / cost, "work inside": c["in_time"] / (end - start),
        "compute bill": cost, "machines billed": hours, "failed requests": 100 * (1 - len(ok) / len(probe)),
        "response time (ms), mean": mean(ok), "response time (ms), 95th": q[94],
        "response time (ms), 99th": q[98],
        "time over the response": 100 * (1 - sum(v <= 500 for v in ok) / len(probe)),
    }

def report(archive):
    meter = json.loads((HERE.parents[1] / "source/results/live/V26_AKS_WORK_METER.json").read_text())
    totals = {a: [0] * len(FIELDS) for a in ("native", "compass")}
    lines, changes, lengths = [], [], []
    for run in meter["runs"]:
        rid = "run-" + run["run"]
        agg = json.loads((HERE / rid / "live-reps-aks/LIVE_REPS.json").read_text())
        reps = agg["repetitions"]
        ids = sorted(set(reps["native"]) & set(reps["compass"]), key=int)
        ensure(len(ids) == run["paired_repetitions"] == 10, rid)
        values = {}
        for a in totals:
            data = [arm(archive / rid / f"aks-{i}" / f"bench-{a}-{i}") for i in ids]
            counts = [sum(c[k] for c, _, _ in data) for k in FIELDS]
            totals[a] = [x + y for x, y in zip(totals[a], counts)]
            lengths.extend(t for _, t, _ in data)
            values[a] = [v for _, _, v in data]
            label = "Native" if a == "native" else "Omni on native"
            lines.append(f"| [{run['tag']}]({RAW}/{rid}) | {label} | " + " | ".join(f"{x:,}" for x in counts) + " |")
        for name in values["native"][0]:
            row, = [v for k, v in agg["paired"]["compass"].items() if k.startswith(name)]
            n, o = [[v[name] for v in values[a]] for a in totals]
            d = [y - x for x, y in zip(n, o)]
            half = 2.262 * stdev(d) / sqrt(len(d))  # t(9), rounded as in the source
            computed = [mean(n), mean(o), mean(d), mean(d) - half, mean(d) + half]
            recorded = [row["native"], row["omni"], row["diff"], *row["ci95"]]
            for x, y in zip(computed, recorded):
                ensure(isclose(x, y, rel_tol=1e-10, abs_tol=1e-10), f"{rid} {name}: {x} vs {y}")
            if name == "work per dollar":
                changes.append(100 * (mean(o) / mean(n) - 1))
    for a, label in (("native", "Native"), ("compass", "Omni on native")):
        lines.append(f"| **Total** | **{label}** | " + " | ".join(f"**{x:,}**" for x in totals[a]) + " |")
    return "\n".join([
        NOTICE, "", "# Azure AKS · v26 · What happened to the requests?", "",
        f"With the same number sent to each arm, Omni-Compass returned **{totals['compass'][0]-totals['native'][0]:,} more "
        "successful responses within 500 ms**. These are counts across 30 matched pairs. They are not a rate or an invoice.", "",
        "| Set | Arm | Within 500 ms | Late | Failed | Sent |", "|---|---|---:|---:|---:|---:|", *lines, "",
        "Each arm received 11,700 requests per repetition. Late means a successful response after the target; "
        "failed means an error or timeout. No requests were left unsent. Count failures here separately from "
        "the sampled latency probe and from workflow failures.", "",
        f"**Work per list-price compute dollar:** {mean(changes):+.4f}% (equal mean of " +
        ", ".join(f"{x:+.4f}%" for x in changes) + "). Within each set, compare the two means of "
        "per-repetition counts divided by estimated cost. Price sampled worker time at $0.096 per hour. "
        f"The logged windows ranged from {min(lengths):,} to {max(lengths):,} seconds. "
        "Counts, counts per second and counts per dollar therefore answer different questions.", "",
        "[Exclusions, costs, adverse outcomes and paired intervals](../../EVIDENCE.md) · "
        "[All 27 gauges](../../source/results/live/V26_AKS_WORK_METER.md)", "",
        "## How to check", "",
        f"Use the three [archived run directories]({RAW}) linked above. From the repository root, run "
        "`python3 evidence/azure/recount.py /path/to/archive --check`. The directory must contain the three "
        "`run-…` folders. The verifier reads only local files. It checks each arm’s five inputs against its "
        "`SHA256SUMS.txt`: the final work meter, billed-node samples, both window markers and latency probe. "
        "It checks nine measures against each aggregate: useful rate, useful work per dollar, spend, hours, "
        "probe failures, mean, P95 and P99 latency, and time over target. Each check covers both means, "
        "the paired difference and its two 95% endpoints (Student t, 9 degrees of freedom, multiplier 2.262; "
        "absolute and relative arithmetic tolerances 1e-10). These tolerances compare computations, not outcomes.", "",
        "This is a recount of company records, not a new experiment or independent replication. The 30 pairs "
        "are the units of comparison; individual requests are not independent trials.", "",
        "[README](../../README.md) · [LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · "
        "[DISCLOSURES.md](../../DISCLOSURES.md)", "", NOTICE, ""
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = report(args.archive)
    if args.check:
        ensure(text == (HERE / "RECOUNT.md").read_text(encoding="utf-8"), "RECOUNT.md differs")
        print("PASS: 60 arms, 300 input hashes, 9 gauges per set and the published request counts.")
    else:
        print(text, end="")

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
