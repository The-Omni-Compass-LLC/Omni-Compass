#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Prove the C++ discovery (cpp/v28/discover.cpp) reports exactly what the Python (tools/discover_v28.py) reports.

  python3 tools/discover_v28_parity.py [--cases 500] [--facts recorded.txt ...] [--binary PATH]

Builds the C++ twin with g++ when no binary is given, then runs both on: every recorded facts file given (a live cluster's
facts, read by tools/discover_v28.py --record), the empty cluster, a cluster with every signal present, and --cases facts
sets drawn at random from the signals, the stack's scaled services in 1 to 100 copies, near misses (a namespace without a
copy number, a manager name inside another word, an API not Available) and noise. Every case must give the same bytes.
Writes results/organism_v28/DISCOVERY_PARITY.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import discover_v28 as py  # noqa: E402

SEED = 2812


def build(binary):
    if binary:
        return Path(binary)
    out = Path(tempfile.mkdtemp()) / "omni_discover"
    subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", str(ROOT / "cpp/v28/discover.cpp"),
                    "-o", str(out)], check=True)
    return out


def universe():
    sig = list(csv.DictReader((ROOT / "realms/discovery_v28.csv").open()))
    cat = list(csv.DictReader((ROOT / "realms/catalog_v28.csv").open()))
    services = []
    for r in cat:
        if r["family"].startswith("Standard stack"):
            app, rest = r["muscle"].split("/", 1)
            svc, _, knob = rest.rpartition(".")
            services.append((app, svc, "hpa" if knob == "hpa_cpu_target" else "scaledobject"))
    return sig, services


def fact_for(s, rng):
    k, p = s["signal"], s["pattern"]
    if k in ("crd", "host"):
        return f"{k} {p}"
    if k == "apiservice":
        return f"apiservice {p} {rng.choice(['True', 'True', 'False', ''])}".rstrip()
    if k == "nvml":
        return f"nvml {rng.choice([0, 1, 4, 8])}"
    if "/" in p:
        ns, _, frag = p.partition("/")
        return f"{k} {ns}/{rng.choice(['', 'x-'])}{frag or 'any'}{rng.choice(['', '-7f9c'])}"
    return f"{k} {rng.choice(['kube-system', 'ops', p])}/{rng.choice(['', 'my-'])}{p}{rng.choice(['', '-0', '-controller'])}"


def random_case(rng, sig, services):
    facts = set()
    for s in sig:
        if rng.random() < 0.35:
            facts.add(fact_for(s, rng))
    copies = rng.choice([0, 1, 2, 10, 100])
    for c in range(1, copies + 1):
        for app, svc, kind in services:
            if rng.random() < 0.97:
                facts.add(f"{kind} {app}-{c:03d}/{svc}")
    noise = ["deploy default/web", "lease kube-node-lease/node-1", "configmap default/app", "crd widgets.example.com",
             "hpa default/web", "hpa boutique/frontend", "hpa boutique-abc/frontend", "scaledobject functions-x1/aes",
             "pod kube-system/coredns-1", "ds kube-system/kube-proxy", "apiservice v1beta1.metrics.k8s.io False"]
    for n in noise:
        if rng.random() < 0.3:
            facts.add(n)
    return sorted(facts)


def run_cpp(binary, facts):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("".join(x + "\n" for x in facts))
        path = f.name
    r = subprocess.run([str(binary), "--realms", str(ROOT / "realms"), "--facts", path], capture_output=True, text=True,
                       check=True)
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cases", type=int, default=500)
    ap.add_argument("--facts", nargs="*", default=[])
    ap.add_argument("--binary")
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "DISCOVERY_PARITY.json"))
    a = ap.parse_args()
    binary = build(a.binary)
    sig, services = universe()
    rng = random.Random(SEED)
    cases = [("recorded:" + Path(p).name, sorted({x.strip() for x in Path(p).read_text().splitlines() if x.strip()}))
             for p in a.facts]
    cases.append(("empty cluster", []))
    everything = {fact_for(s, random.Random(0)) for s in sig}
    everything |= {f"apiservice {s['pattern']} True" for s in sig if s["signal"] == "apiservice"}
    everything |= {f"{k} {app}-001/{svc}" for app, svc, k in services}
    cases.append(("every signal", sorted(everything)))
    cases += [(f"random {i}", random_case(rng, sig, services)) for i in range(a.cases)]
    diffs = []
    h = hashlib.sha256()
    for name, facts in cases:
        want = py.dump(py.report(facts))
        got = run_cpp(binary, facts)
        h.update(want.encode())
        if want != got:
            diffs.append(name)
    doc = {"what": "the C++ discovery against the Python, byte for byte", "cases": len(cases),
           "identical": len(cases) - len(diffs), "differ": diffs[:20], "seed": SEED,
           "reports_sha256": h.hexdigest(), "recorded": [Path(p).name for p in a.facts]}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=2) + "\n")
    print(f"discovery parity: {doc['identical']} of {doc['cases']} cases identical" + (f"; differ: {diffs[:5]}" if diffs else ""))
    sys.exit(1 if diffs else 0)


if __name__ == "__main__":
    main()
