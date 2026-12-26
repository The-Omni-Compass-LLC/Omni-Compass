#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every llm-d scheduler configuration the wires wrote, read by a full YAML reader: the proof that each one is still the
same configuration but for the governed values, and that each governed value is inside llm-d's own limits.

  python3 tools/llmd_v28_check.py --original FILE --versions DIR [--out FILE]

For each kept version (DIR/config_NNN.yaml): it must load as YAML (PyYAML's safe loader, a reader apart from the wire's
own); its tree must equal the original's at every place but the governed ones (the scorers' weights in the scheduling
profiles, the prefix-cache affinity filters' affinityThreshold and maxTTFTPenaltyMs), where a key the original lacked
may have been added; and each governed value must pass llm-d v1.1.0's own checks: a weight a number (pkg/epp/config/
loader: weight float64), affinityThreshold in [0, 1] and maxTTFTPenaltyMs at least 0 (pkg/epp/framework/plugins/
scheduling/filter/prefixcacheaffinity/plugin.go validate). Writes the result as JSON.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import legal  # noqa: E402

GOVERNED = {("weight",), ("parameters", "affinityThreshold"), ("parameters", "maxTTFTPenaltyMs")}


def strip_governed(doc):
    """The configuration with every governed value taken out (and a parameters map left empty by that, too)."""
    d = copy.deepcopy(doc)
    for p in d.get("plugins") or []:
        if isinstance(p, dict) and p.get("type") == "prefix-cache-affinity-filter" and isinstance(p.get("parameters"), dict):
            p["parameters"].pop("affinityThreshold", None)
            p["parameters"].pop("maxTTFTPenaltyMs", None)
            if not p["parameters"]:
                p.pop("parameters")
    for prof in d.get("schedulingProfiles") or []:
        for r in (prof or {}).get("plugins") or []:
            if isinstance(r, dict) and r.get("pluginRef") in ("prefix-cache-scorer", "kv-cache-utilization-scorer", "queue-scorer"):
                r.pop("weight", None)
    return d


def limits(doc):
    """Each governed value against llm-d's own checks: a list of what fails."""
    bad = []
    for p in doc.get("plugins") or []:
        if isinstance(p, dict) and p.get("type") == "prefix-cache-affinity-filter":
            prm = p.get("parameters") or {}
            a, m = prm.get("affinityThreshold"), prm.get("maxTTFTPenaltyMs")
            if a is not None and not (isinstance(a, (int, float)) and 0 <= a <= 1):
                bad.append(f"{p.get('name', p['type'])}: affinityThreshold {a!r} outside [0, 1]")
            if m is not None and not (isinstance(m, (int, float)) and m >= 0):
                bad.append(f"{p.get('name', p['type'])}: maxTTFTPenaltyMs {m!r} below 0")
    for prof in doc.get("schedulingProfiles") or []:
        for r in (prof or {}).get("plugins") or []:
            if isinstance(r, dict) and "weight" in r and not isinstance(r["weight"], (int, float)):
                bad.append(f"{r.get('pluginRef')}: weight {r['weight']!r} not a number")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--original", required=True)
    ap.add_argument("--versions", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    orig = yaml.safe_load(Path(a.original).read_text(encoding="utf-8"))
    base = strip_governed(orig)
    rows = []
    for f in sorted(Path(a.versions).glob("config_*.yaml")):
        text = f.read_text(encoding="utf-8")
        row = {"config": f.name}
        try:
            doc = yaml.safe_load(text)
        except yaml.YAMLError as e:
            rows.append({**row, "result": "failed", "why": f"not YAML: {e}"})
            continue
        same = strip_governed(doc) == base
        bad = limits(doc)
        row.update({"loads": True, "the rest unchanged": same, "outside llm-d's limits": bad,
                    "result": "passed" if same and not bad else "failed"})
        rows.append(row)
        print(f"  {f.name}: {row['result']}")
    doc = {"notice": legal.NOTICE, "what": "every llm-d scheduler configuration the wires wrote, read by PyYAML and held "
           "to llm-d v1.1.0's own limits", "configs": len(rows), "passed": sum(1 for r in rows if r["result"] == "passed"),
           "rows": rows}
    doc["all passed"] = bool(rows) and doc["passed"] == len(rows)
    doc["notice (end)"] = legal.NOTICE
    if a.out:
        Path(a.out).write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"llm-d check: {doc['passed']} of {len(rows)} configurations the same but for the governed values, inside llm-d's limits")
    return 0 if doc["all passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
