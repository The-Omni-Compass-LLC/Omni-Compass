# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The four public demand recordings that drive the standard organism (docs/STANDARD_ORGANISM_PREREGISTRATION.md, 6t).

Each recording gives 24 hourly counts of its first day; the counts are turned into the day's load by the rule the
repository already uses for real traffic (tools/trace_schedule.py: placed on levels 1..8 by min and max, then one step a
bin toward the trace's level, never skipping). The load multiplier of bin k is steps[k] / 8. On the founder's order of 27
December 2026 every recording is from 2024 to 2026 (the 2011 to 2019 ones are kept below for the earlier receipts only):

  wikipedia2026 English Wikipedia page views by people, hourly, 1 December 2026 (UTC), Wikimedia's public API (CC0).
             Drives the seven web applications.
  azurellm2024 Azure LLM inference trace 2024 (code), the requests to large language models of its first day, per hour
             (10 May 2024; Azure Public Dataset, CC BY 4.0). Drives the functions layer.
  azurepods2026 Azure Pod Trace 2026, the AKS pods created in each hour of its first day (Azure Public Dataset, CC BY 4.0;
             Yu et al., SIGOPS ATC 2026). Drives the batch layer.
  azurelmm2024 Azure LMM inference trace 2025, the requests to a multimodal model in each hour of its first day (15 to 16
             October 2024; Azure Public Dataset, CC BY 4.0; Qiu et al., SoCC 2025). Drives the databases and the queue.

The large ones are read as a stream and only their first day is read; the record keeps the bytes read and their SHA-256.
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
LAYER = {"wikipedia": "web", "azure2019": "functions", "alibaba2018": "batch", "google2011": "data",
         "wikipedia2026": "web", "azurellm2024": "functions", "azurepods2026": "batch", "azurelmm2024": "data"}
WIKI26_URL = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/en.wikipedia/all-access/user/hourly/"
              "2026120100/2026120200")
LLM24_URL = "https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024/AzureLLMInferenceTrace_code_1week.csv"
PODS26_URL = "https://github.com/Azure/AzurePublicDataset/releases/download/dataset-pods-2026/AzurePodDataset2026.tar.gz"
LMM24_URL = "https://raw.githubusercontent.com/Azure/AzurePublicDataset/master/data/AzureLMMInferenceTrace_multimodal.csv.gz"
CURRENT = ["wikipedia2026", "azurellm2024", "azurepods2026", "azurelmm2024"]    # the plant's order: web, functions, batch, data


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


class _Hashed(io.RawIOBase):
    """A response read as a stream, its bytes counted and hashed as they pass."""

    def __init__(self, r):
        super().__init__()
        self.r, self.h, self.n = r, hashlib.sha256(), 0

    def readable(self):
        return True

    def readinto(self, buf):
        data = self.r.read(len(buf))
        n = len(data)
        buf[:n] = data
        self.h.update(data)
        self.n += n
        return n


def _stream(url, use, tries=4, timeout=900.0):
    """use(stream) -> result, retried from the start on a broken read; returns (result, bytes read, their SHA-256)."""
    for t in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                hs = _Hashed(r)
                return use(io.BufferedReader(hs, 1 << 20)), hs.n, hs.h.hexdigest()
        except Exception as e:  # noqa: BLE001
            print(f"stream {url}: try {t} failed: {e}", file=sys.stderr)
            if t == tries:
                raise SystemExit(f"recording not readable, the run stops (nothing is substituted): {url}")
            time.sleep(10 * t)
    return None


def _first_day_hours(stamps):
    """24 hourly counts of the first 24 hours from the first stamp (seconds), stopping at the first stamp past them."""
    counts, t0 = [0] * 24, None
    for t in stamps:
        if t0 is None:
            t0 = t - (t % 3600.0)                     # hour 0 begins on the hour of the first stamp
        k = int((t - t0) // 3600.0)
        if k >= 24:
            break
        if k >= 0:
            counts[k] += 1
    return counts


def _iso_stamps(text_lines):
    from datetime import datetime  # noqa: PLC0415
    next(text_lines)                                  # the header
    for line in text_lines:
        ts = line.split(",", 1)[0].strip()
        if ts:
            yield datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def wikipedia2026(cache: Path):
    p = fetch(WIKI26_URL, cache / "wikipedia_2026-12-01.json")
    items = json.loads(p.read_text())["items"]
    counts = [int(it["views"]) for it in items][:24]
    if len(counts) != 24:
        raise SystemExit(f"wikipedia 2026-12-01: {len(counts)} hours, not 24 (the run stops)")
    return counts, [{"url": WIKI26_URL, "file": p.name, "sha256": sha256(p), "licence": "CC0 (Wikimedia pageview data)"}]


def azurellm2024(_cache: Path):
    def use(hs):
        return _first_day_hours(_iso_stamps(io.TextIOWrapper(hs, encoding="utf-8", newline="")))
    counts, n, h = _stream(LLM24_URL, use)
    return counts, [{"url": LLM24_URL, "read": "the first day, as a stream", "bytes_read": n, "sha256_of_bytes_read": h,
                     "licence": "CC BY 4.0 (Azure Public Dataset)"}]


def azurepods2026(_cache: Path):
    def use(hs):
        counts = [0] * 24
        with tarfile.open(fileobj=hs, mode="r|gz") as tf:
            for m in tf:
                if not (m.name.startswith("part_") and m.name.endswith(".csv")):
                    continue
                if int(m.name[5:9]) >= 96:            # 96 windows of 15 minutes: the first day
                    break
                f, rest, first = tf.extractfile(m), b"", True
                while True:                           # lines by hand: a stream member cannot be wrapped as text
                    chunk = f.read(1 << 20)
                    if not chunk:
                        lines = [rest] if rest else []
                    else:
                        lines = (rest + chunk).split(b"\n")
                        rest = lines.pop()
                    for line in lines:
                        if first:                     # each shard's header
                            first = False
                            continue
                        parts = line.split(b",", 4)
                        if len(parts) > 3 and parts[3]:
                            k = int(parts[3]) // 3_600_000
                            if 0 <= k < 24:
                                counts[k] += 1
                    if not chunk:
                        break
        return counts
    counts, n, h = _stream(PODS26_URL, use)
    return counts, [{"url": PODS26_URL, "read": "members part_0000.csv to part_0095.csv (the first day), as a stream",
                     "bytes_read": n, "sha256_of_bytes_read": h, "licence": "CC BY 4.0 (Azure Public Dataset)"}]


def azurelmm2024(cache: Path):
    import gzip  # noqa: PLC0415
    p = fetch(LMM24_URL, cache / "AzureLMMInferenceTrace_multimodal.csv.gz")
    with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
        counts = _first_day_hours(_iso_stamps(f))
    return counts, [{"url": LMM24_URL, "file": p.name, "sha256": sha256(p), "licence": "CC BY 4.0 (Azure Public Dataset)"}]


READERS = {"wikipedia": wikipedia, "azure2019": azure, "alibaba2018": alibaba, "google2011": google,
           "wikipedia2026": wikipedia2026, "azurellm2024": azurellm2024, "azurepods2026": azurepods2026,
           "azurelmm2024": azurelmm2024}


def shape(counts):
    raw = levels(counts, 1, 8)
    steps = one_step(raw)
    return raw, steps, [round(s / 8.0, 4) for s in steps]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--cache", default="")
    ap.add_argument("--only", default="", help="comma list of recordings (default: the four current ones, 2024 to 2026)")
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cache = Path(a.cache) if a.cache else out / "cache"
    want = [x for x in (a.only.split(",") if a.only else CURRENT) if x]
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
