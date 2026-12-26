#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The self-wiring proof test: the organism's tables hidden, does the unseen-stack reader find on its own what they hold?

  python3 tools/unseen_v28_blindtest.py --facts FACTS.json --managers cloudnative-pg,strimzi,... --out DIR

FACTS.json is what tools/unseen_v28.py read from a live cluster (--record). The reader is run blind (tools/unseen_v28.py
--blind: no table tells it which object types, controllers or settings exist), twice: as first built, and reading the
keys inside maps the maker leaves open. Every setting the wires table holds for the named managers, on an object the
cluster serves, is then looked up in what the reader proposed:

  found      proposed as a knob, on the same object and field
  set aside  named and set aside with its reason (failure handling, an on/off switch, start-up only, an identity)
  missed     not named at all; the reason is given (not set on any live object and not named in the maker's schema, ...)

and every knob the reader proposed that the tables do not hold is listed too (beyond the tables). Writes DIR/BLIND_TEST.json
and DIR/BLIND_TEST.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import unseen_v28 as U  # noqa: E402
import wire_v28 as W  # noqa: E402
from tools.legal import stamp as legal_stamp  # noqa: E402


def norm(path):
    """A field as both sides can compare it: braces off, a named list item read as every item."""
    return re.sub(r"\[[^\]]*\]", "[]", path.replace("{", "").replace("}", ""))


def expected(row):
    """(how it is read, the object or controller it lives on, the field) for one wires-table row, or None."""
    wh = W.where(row)
    if not wh or W.not_built(wh):
        return None
    if wh.get("embed") in ("args", "env"):
        return ("controller", wh["name"].lstrip("~"), row["field"])
    if wh["resource"] == "configmaps" and not wh.get("embed"):
        return ("configmap", f"ConfigMap {wh['namespace']}/{wh['name']}", row["field"])
    if wh.get("embed") in ("yaml", "json") and wh["resource"] == "configmaps":   # a settings document in a ConfigMap key
        key, _, under = wh.get("key", "").split("@", 1)[0].partition("#")
        inner = f"{under}.{row['field']}" if under else row["field"]
        return ("configmap", f"ConfigMap {wh['namespace']}/{wh['name']}", f"{key}:{inner}")
    if wh.get("embed"):
        return None                                        # a kind of wiring the reader has no reading for
    return ("type", wh["resource"], norm(wh.get("prefix", "") + W.field_path(row["object"], row["field"])
                                          if hasattr(W, "field_path") else wh.get("prefix", "") + row["field"]))


def lookup(exp, rep, raw=""):
    how, obj, field = exp
    for c in rep["candidates"]:
        if how == "type" and c["object"] == obj and c.get("type") == "requirement":
            if raw and raw.replace("{", "").replace("}", "") == c["field"]:   # a requirement: the entry its key names
                return "found", c
            continue
        if how == "type" and c["object"] == obj and norm(c["field"]) == field:
            return "found", c
        if how == "controller" and obj in c["object"] and c["field"] == field:
            return "found", c
        if how == "configmap" and c["object"] == obj and c["field"] == field:
            return "found", c
    for a in rep["set_aside"]:
        w = a["where"]
        if how == "type" and f"({obj}," in w and (norm(w.split(") ", 1)[1]).endswith(field) or
                                                   norm(w.split(") ", 1)[1].replace(" key ", ".")) == field):
            return "set aside", a
        if how == "controller" and obj in w and (w.endswith(f"flag {field}") or w.endswith(f"env {field}")):
            return "set aside", a
        if how == "configmap" and (w == f"{obj} key {field}" or w == f"{obj} key {field.replace(':', ' ', 1)}"):
            return "set aside", a
    return "missed", None


def held(exp, facts):
    """What the live cluster holds at the setting now, or None: the objects' values, the controller's flag or variable, the
    ConfigMap's key."""
    how, obj, field = exp
    if how == "type":
        vals = []
        for ob in facts["objects"].get(obj, []):
            node, ok = ob.get("spec", {}), True
            rest = field[len("spec."):]
            while rest and ok:
                if isinstance(node, dict) and rest in node:
                    node, rest = node[rest], ""
                    break
                k = next((k for k in (node or {}) if isinstance(node, dict) and rest.startswith(k + ".")), None)
                if k is None:
                    ok = False
                    break
                node, rest = node[k], rest[len(k) + 1:]
            if ok and not rest and not isinstance(node, (dict, list)):
                vals.append(node)
        return vals or None
    if how == "controller":
        for c in facts["controllers"]:
            if obj in c["name"]:
                for ct in c["containers"]:
                    for e in ct.get("env") or []:
                        if e["name"] == field:
                            return [e["value"]]
                    for a in list(ct.get("command") or []) + list(ct.get("args") or []):
                        if str(a).startswith(field + "="):
                            return [str(a).split("=", 1)[1]]
        return None
    for cm in facts["configmaps"]:
        if f"ConfigMap {cm['namespace']}/{cm['name']}" == obj and field in cm["data"]:
            return [cm["data"][field]]
    return None


def why_missed(exp, facts):
    how, obj, field = exp
    h = held(exp, facts)
    if h is not None:
        return (f"the cluster holds it ({h[0]!s}), but neither its name nor its maker's words tell the reader it moves "
                f"capacity, pace, placement or admission")
    if how == "type":
        crd = next((c for c in facts["crds"] if c["name"] == obj), None)
        if crd is None:
            return "the type is not served in this cluster"
        maps = []
        for v in crd["versions"]:
            spec = (v["schema"].get("properties") or {}).get("spec") or {}
            maps += [f"spec.{m}" for m in U.open_maps(spec)]
        inside = next((m for m in maps if field.startswith(m + ".")), None)
        if inside:
            return (f"a key inside {inside}, a map the maker leaves open: no live object sets it, and the cluster does "
                    f"not name it (the maker's own manual does)")
        return "not a field the reader proposes from the maker's schema (its name and description say nothing it moves)"
    if how == "controller":
        return "the controller does not run with this flag or variable set: the cluster does not show it"
    return "the ConfigMap does not hold this key"


def run(facts, open_maps, managers):
    U.BLIND, U.OPEN_MAPS = True, open_maps
    rep = U.report(facts)
    rows = []
    with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["body"] not in managers:
                continue
            exp = expected(r)
            if exp is None:
                continue
            if exp[0] == "type" and exp[1] not in facts["objects"]:
                continue
            wh = W.where(r) or {}
            state, hit = lookup(exp, rep, (wh.get("prefix", "") + r["field"]) if exp[0] == "type" else "")
            rows.append({"muscle_id": r["muscle_id"], "manager": r["body"], "object": exp[1], "field": exp[2],
                         "result": state, "reason": (hit or {}).get("why") if state == "set aside" else
                         (why_missed(exp, facts) if state == "missed" else ""),
                         "reader_range": (hit or {}).get("range") if state == "found" else None})
    known = {(r["object"], r["field"]) for r in rows}
    beyond = [c for c in rep["candidates"] if (c["object"], norm(c["field"])) not in known
              and not any(r["object"] in c["object"] and r["field"] == c["field"] for r in rows)]
    count = {k: sum(1 for r in rows if r["result"] == k) for k in ("found", "set aside", "missed")}
    return {"open_maps": open_maps, "settings_in_the_tables": len(rows), **count, "beyond_the_tables": len(beyond),
            "rows": rows, "beyond": [{"where": c["where"], "moves": c["moves"], "native": c["native"],
                                      "range": c["range"]} for c in beyond]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--facts", required=True)
    ap.add_argument("--managers", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--manuals", help="the programs' own manuals, NAMESPACE_NAME_CONTAINER.txt (as tools/unseen_v28.py)")
    a = ap.parse_args()
    facts = json.loads(Path(a.facts).read_text())
    if a.manuals:
        for f in sorted(Path(a.manuals).glob("*.txt")):
            ns, name, cont = f.stem.split("_", 2)
            facts.setdefault("help", {})[f"{ns}/{name}/{cont}"] = f.read_text()
    managers = set(a.managers.split(","))
    first, now = run(facts, False, managers), run(facts, True, managers)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rep = {"what": "the self-wiring proof test: the organism's tables hidden, what the unseen-stack reader finds on its own",
           "managers": sorted(managers), "facts": a.facts, "manuals": a.manuals, "as_first_built": first, "reading_open_maps": now}
    (out / "BLIND_TEST.json").write_text(json.dumps(rep, indent=1) + "\n")
    lines = [f"# {rep['what']}", "", f"Managers: {', '.join(rep['managers'])}. Facts read from a live cluster: `{a.facts}`.", "",
             "| Reader | Settings the tables hold | Found as knobs | Set aside with a reason | Missed | Knobs beyond the tables |",
             "|---|---|---|---|---|---|"]
    for name, r in (("as first built", first), ("reading open maps", now)):
        lines.append(f"| {name} | {r['settings_in_the_tables']} | {r['found']} | {r['set aside']} | {r['missed']} | "
                     f"{r['beyond_the_tables']} |")
    lines += ["", "## Every setting, the reader reading open maps", "", "| Setting | Manager | Field | Result | Reason |",
              "|---|---|---|---|---|"]
    for r in now["rows"]:
        lines.append(f"| {r['muscle_id']} | {r['manager']} | `{r['field']}` | {r['result']} | {r['reason'] or ''} |")
    (out / "BLIND_TEST.md").write_text("\n".join(legal_stamp(lines)) + "\n")
    for name, r in (("as first built", first), ("reading open maps", now)):
        print(f"{name}: {r['settings_in_the_tables']} settings in the tables; found {r['found']}, set aside "
              f"{r['set aside']}, missed {r['missed']}; {r['beyond_the_tables']} knobs beyond the tables")
    return 0


if __name__ == "__main__":
    sys.exit(main())
