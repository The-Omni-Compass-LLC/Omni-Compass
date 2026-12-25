# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The embedded-document wire, both twins: the same patch, byte for byte, for every document and change.

  python3 tools/wire_v28_embedtest.py --binary BUILD/omni_wire [--cases 4000] [--out results/organism_v28/EMBED_PARITY.json]

A setting inside a JSON document held in a ConfigMap key (the cluster-proportional-autoscaler's "linear", Koordinator's
slo-controller-config) is written by reading the document, setting the one field, and writing the whole document back
(omni_v28/wires.py embed_patch; the C++ twin's embed_patch in cpp/v28/omni_wire.cpp). This test generates documents with
numbers in every spelling (1, -0, 1.50, 2e3, 1E-2), strings with escapes and non-ASCII letters, booleans, nulls, nested
objects and lists, and changes of every kind: an existing field, a new field, a missing parent, a list item, a removal;
new values as integers, decimals and strings; with and without a resourceVersion. Every number not changed must keep
its own text. Both twins must write the same bytes for every case. Writes the report as JSON.
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.wires import NOT_SET, embed_patch  # noqa: E402

NUMS = ["0", "1", "-1", "-0", "256", "16", "1.50", "0.5", "2e3", "1E-2", "-3.25", "65", "100.0", "12345678901"]
STRS = ["usage", "maxUsageRequest", "a \"quoted\" word", "back\\slash", "line\nbreak", "tab\there", "café", "ünï",
        "", "60s", "binpack"]


def num(r):
    return r.choice(NUMS)


def write(v, r):
    """JSON text of a generated value, with spacing that varies (both twins write it back compact)."""
    sp = r.choice(["", " ", "\n  "])
    if isinstance(v, tuple):                       # ("num", text)
        return v[1]
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=r.random() < 0.5)
    if isinstance(v, list):
        return "[" + ("," + sp).join(write(x, r) for x in v) + "]"
    return "{" + sp + ("," + sp).join(json.dumps(k) + ":" + sp + write(x, r) for k, x in v.items()) + sp + "}"


def gen(r, depth=0):
    kind = r.random()
    if depth < 2 and kind < 0.15:
        return {f"k{r.randint(0, 9)}{i}": gen(r, depth + 1) for i in range(r.randint(0, 4))}
    if depth < 2 and kind < 0.22:
        return [gen(r, depth + 1) for _ in range(r.randint(1, 3))]
    if kind < 0.6:
        return ("num", num(r))
    if kind < 0.8:
        return r.choice(STRS)
    return r.choice([True, False, None])


def paths(v, pre=""):
    out = []
    if isinstance(v, dict):
        for k, x in v.items():
            out.append((pre + "/" + k, x))
            out += paths(x, pre + "/" + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            out.append((f"{pre}/{i}", x))
            out += paths(x, f"{pre}/{i}")
    return out


def case(r):
    doc = {"coresPerReplica": ("num", "256"), "nodesPerReplica": ("num", "16"), "min": ("num", "1")}
    for i in range(r.randint(0, 5)):
        doc[f"f{i}"] = gen(r)
    text = write(doc, r) if r.random() > 0.05 else r.choice(["", "  ", "{}"])
    existing = [p for p, _ in paths(doc)] if text.strip() not in ("", "{}") else []
    pick = r.random()
    if existing and pick < 0.55:
        pointer = r.choice(existing)
    elif pick < 0.8:
        pointer = "/new" + str(r.randint(0, 99))
    else:
        pointer = "/missing" + str(r.randint(0, 9)) + "/inner"
    nk = r.random()
    if nk < 0.4:
        new = r.randint(-5, 600)
    elif nk < 0.65:
        new = round(r.uniform(-10, 100), r.randint(0, 3)) + 0.0     # never minus zero: the planner writes zero as 0
    elif nk < 0.85:
        new = r.choice(STRS)
    else:
        new = NOT_SET
    rv = str(r.randint(1, 10 ** 6)) if r.random() < 0.7 else ""
    return {"key": r.choice(["linear", "colocation-config", "resource-threshold-config"]), "text": text,
            "pointer": pointer, "new": new, "rv": rv}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--binary", required=True)
    ap.add_argument("--cases", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=2828)
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "EMBED_PARITY.json"))
    a = ap.parse_args()
    r = random.Random(a.seed)
    cases = [case(r) for _ in range(a.cases)]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False)
        path = f.name
    cpp = subprocess.run([a.binary, "--embed-test", path], capture_output=True, text=True, timeout=600)
    Path(path).unlink()
    got = cpp.stdout.splitlines()
    want = [embed_patch(c["key"], c["text"], c["pointer"], c["new"], c["rv"]) for c in cases]
    differ = [{"case": c, "python": w, "cpp": g} for c, w, g in zip(cases, want, got) if w != g]
    same = sum(1 for w, g in zip(want, got) if w == g)
    report = {"what": "the embedded-document patches, C++ against Python, byte for byte", "cases": len(cases),
              "identical": same if len(got) == len(want) else 0, "lines from C++": len(got), "seed": a.seed,
              "first differences": differ[:5], "cpp exit": cpp.returncode, "cpp said": cpp.stderr[-300:]}
    report["all identical"] = report["identical"] == len(cases) and cpp.returncode == 0
    Path(a.out).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    print(f"embed parity: {report['identical']} of {len(cases)} cases identical")
    return 0 if report["all identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
