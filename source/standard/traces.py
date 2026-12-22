# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The four public demand recordings that drive the standard organism (docs/STANDARD_ORGANISM_PREREGISTRATION.md).

Each recording gives 24 hourly counts of its first day; the counts are turned into the day's load by the rule the
repository already uses for real traffic (tools/trace_schedule.py: placed on levels 1..8 by min and max, then one step a
bin toward the trace's level, never skipping). The load multiplier of bin k is steps[k] / 8.

  wikipedia  English Wikipedia page views by people, hourly, 1 July 2019 (UTC), Wikimedia's public API.
             Drives the seven web applications.
  azure2019  Microsoft Azure Functions trace 2019, day 1: invocations of all functions per minute, summed per hour.
             Drives the functions layer.
  alibaba2018 Alibaba cluster trace 2018, batch_task: tasks started per hour of the first day.  Drives the batch layer.
  google2011 Google cluster-usage trace 2011, jobs submitted per hour of the first day (the receipt already in
             results/traces/google2011, derived by tools/trace_schedule.py).  Drives the databases and the queue.

Usage: python3 standard/traces.py --out DIR [--cache DIR]      writes DIR/TRACES.json (sources, SHA-256, counts, steps)
Nothing is ever substituted: a recording that cannot be read stops the run.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from trace_schedule import levels, one_step  # noqa: E402  the repository's own rule, unchanged

UA = {"User-Agent": "omni-compass-benchmark/1.0 (public trace reader)"}
WIKI_URL = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access/user/hourly/"
            "2019070100/2019070200")
# Microsoft's own download (AzurePublicDataset/AzureFunctionsDataset2019.md): its release on GitHub; the older blob address
# refuses public access since 2026
AZURE_URL = ("https://github.com/Azure/AzurePublicDataset/releases/download/dataset-functions-2019/"
             "azurefunctions_dataset2019_azurefunctions-dataset2019.tar.xz")
AZURE_MEMBER = "invocations_per_function_md.anon.d01.csv"
ALIBABA_URL = "http://aliopentrace.oss-cn-beijing.aliyuncs.com/v2018Traces/batch_task.tar.gz"   # alibaba/clusterdata fetchData.sh
ALIBABA_SHA256 = "7c4b32361bd1ec2083647a8f52a6854a03bc125ca5c202652316c499fbf978c6"          # its published checksum (trace_2018.md)
GOOGLE_RECEIPT = ROOT / "results" / "traces" / "google2011" / "schedule.json"
LAYER = {"wikipedia": "web", "azure2019": "functions", "alibaba2018": "batch", "google2011": "data"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch(url: str, dest: Path, tries: int = 4, timeout: float = 900.0) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    for t in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r, open(str(dest) + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            Path(str(dest) + ".part").rename(dest)
            return dest
        except Exception as e:  # noqa: BLE001  reported and retried, then the run stops
            print(f"fetch {url}: try {t} failed: {e}", file=sys.stderr)
            if t == tries:
                raise SystemExit(f"recording not readable, the run stops (nothing is substituted): {url}")
            time.sleep(10 * t)
    return dest


def wikipedia(cache: Path):
    p = fetch(WIKI_URL, cache / "wikipedia_2019-07-01.json")
    items = json.loads(p.read_text())["items"]
    counts = [int(i["views"]) for i in items][:24]
    if len(counts) != 24:
        raise SystemExit(f"wikipedia: {len(counts)} hours, 24 expected")
    return counts, [{"url": WIKI_URL, "file": p.name, "sha256": sha256(p)}]


def azure(cache: Path):
    p = fetch(AZURE_URL, cache / "azurefunctions-dataset2019.tar.xz")
    per_min = [0] * 1440
    with tarfile.open(p, "r:xz") as tf:
        m = next((x for x in tf.getmembers() if x.name.endswith(AZURE_MEMBER)), None)
        if m is None:
            raise SystemExit(f"azure2019: {AZURE_MEMBER} not in the archive")
        f = tf.extractfile(m)
        rd = csv.reader(io.TextIOWrapper(f, encoding="utf-8"))
        head = next(rd)
        first = head.index("1")
        for row in rd:
            for j in range(1440):
                v = row[first + j]
                if v:
                    per_min[j] += int(v)
    counts = [sum(per_min[h * 60:(h + 1) * 60]) for h in range(24)]
    return counts, [{"url": AZURE_URL, "member": AZURE_MEMBER, "file": p.name, "sha256": sha256(p)}]


def alibaba(cache: Path):
    p = fetch(ALIBABA_URL, cache / "alibaba2018_batch_task.tar.gz")
    if sha256(p) != ALIBABA_SHA256:
        raise SystemExit(f"alibaba2018: batch_task.tar.gz is {sha256(p)}, Alibaba publishes {ALIBABA_SHA256}; the run stops")
    counts = [0] * 24
    with tarfile.open(p, "r:gz") as tf:
        m = next(x for x in tf.getmembers() if x.isfile())
        rd = csv.reader(io.TextIOWrapper(tf.extractfile(m), encoding="utf-8"))
        for row in rd:  # task_name, instance_num, job_name, task_type, status, start_time, end_time, plan_cpu, plan_mem
            try:
                s = int(row[5])
            except (ValueError, IndexError):
                continue
            if 0 < s < 86400:          # stamped 0: started before the trace, not counted (the Google rule)
                counts[s // 3600] += 1
    return counts, [{"url": ALIBABA_URL, "member": m.name, "file": p.name, "sha256": sha256(p)}]


def google(_cache: Path):
    rec = json.loads(GOOGLE_RECEIPT.read_text())
    return list(rec["submits"]), [{"receipt": str(GOOGLE_RECEIPT.relative_to(ROOT)), "parts": rec.get("parts", []),
                                   "sha256": sha256(GOOGLE_RECEIPT)}]


READERS = {"wikipedia": wikipedia, "azure2019": azure, "alibaba2018": alibaba, "google2011": google}


def shape(counts):
    raw = levels(counts, 1, 8)
    steps = one_step(raw)
    return raw, steps, [round(s / 8.0, 4) for s in steps]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="")
    ap.add_argument("--only", default="", help="comma list of recordings (default: all four)")
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cache = Path(a.cache) if a.cache else out / "cache"
    want = [x for x in (a.only.split(",") if a.only else READERS) if x]
    rec = {"rule": "levels 1..8 by min and max, one step a bin toward the level (tools/trace_schedule.py); multiplier = step/8",
           "bins": 24, "traces": {}}
    for name in want:
        counts, sources = READERS[name](cache)
        raw, steps, mult = shape(counts)
        rec["traces"][name] = {"layer": LAYER[name], "counts": counts, "levels_raw": raw, "steps": steps,
                               "multiplier": mult, "sources": sources}
        print(f"{name:12s} {LAYER[name]:9s} steps {' '.join(map(str, steps))}")
    (out / "TRACES.json").write_text(json.dumps(rec, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
