#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every receipt that exists, each on the engine it ran on (the founder's order of 5 December: "You don't have to use the
most newest benchmark. You have to use the receipts ... build all the receipts exist ... hierarchically").

One page, results/RECEIPTS.md, in one order: the software on GitHub's machines (Kubernetes, the governors and
orchestrators, Omni-Compass's own orchestrator, the data stores, the grid, the batteries and the robots), then through the
cloud, then the chip, then what is wired and not yet run. Each row is one benchmark's standing three-run table: its engine,
its runs A, B and C (each run's files signed, on the archive's branch raw or here under evidence/keda/), every judged
reading counted, LOSS and the runs that
disagree included. Nothing is read across engines: a row is its own engine's record, whichever engine stands on main.
Written from the records the repository already keeps (results/THE_BENCHMARK.json, results/CHIPS_BOARD.json,
results/live/AZURE_RECORD.json and each table's own file); nothing is typed by hand.

  python3 tools/receipts_index.py          write results/RECEIPTS.md and results/RECEIPTS.json
  python3 tools/receipts_index.py --check  exit 1 if either differs from what the records give
"""
from __future__ import annotations

import argparse, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import legal  # noqa: E402
from tools.repo import run_url  # noqa: E402  (a run's address, here or in the archive, written once)

OUT_MD, OUT_JSON = ROOT / "results" / "RECEIPTS.md", ROOT / "results" / "RECEIPTS.json"
ORDER = ("Kubernetes (class L)", "the governors and orchestrators on Kubernetes (class L)",
         "Omni-Compass's own orchestrator (class L)", "the data stores (class L)",
         "the grid, the batteries and the robots (class L)", "through the cloud (class L: the cloud's own bill)",
         "the chip (class P: the card's own meter)")
CLOUD_NAMES = {"alibaba": "Alibaba Cloud", "amazon": "Amazon Web Services", "digitalocean": "DigitalOcean",
               "google": "Google Cloud", "ibm": "IBM Cloud", "linode": "Linode", "oracle": "Oracle Cloud"}
WORDS = ("GAIN", "STEADY", "LOSS", "power given", "the runs disagree")


def _engine_key(e: str) -> int:
    m = re.search(r"(\d+)", e or "")
    return int(m.group(1)) if m else 0


def _load(rel: str):
    p = ROOT / rel
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _title(table: str, data) -> str:
    if isinstance(data, dict) and isinstance(data.get("title"), str):
        return data["title"]
    md = ROOT / re.sub(r"\.json$", ".md", table)
    try:
        m = re.search(r"^# +(.+)$", md.read_text(encoding="utf-8"), re.M)
        return m.group(1).strip() if m else Path(table).stem
    except OSError:
        return Path(table).stem


def _runs(data) -> list:
    runs = data.get("runs") if isinstance(data, dict) else None
    out = []
    for r in runs or []:
        rid = r.get("run") if isinstance(r, dict) else r
        if rid is not None and re.fullmatch(r"\d{6,}", str(rid)):
            out.append(str(rid))
    return out


def gather() -> dict:
    bench = json.loads((ROOT / "results" / "THE_BENCHMARK.json").read_text(encoding="utf-8"))
    places = bench["places"]
    order = [p for p in ORDER if p in places] + sorted(p for p in places if p not in ORDER)
    groups = []
    for place in order:
        rows = []
        for r in places[place]:
            data = _load(r["table"])
            judged = r.get("judged") or {}
            rows.append({"benchmark": r["benchmark"], "title": _title(r["table"], data), "engine": r["engine"],
                         "table": re.sub(r"\.json$", ".md", r["table"]) if (ROOT / re.sub(r"\.json$", ".md", r["table"])).exists()
                         else r["table"], "runs": _runs(data),
                         "judged": {w: int(judged.get(w, 0)) for w in WORDS if judged.get(w)}})
        rows.sort(key=lambda x: (-_engine_key(x["engine"]), x["title"].lower()))
        groups.append({"place": place, "rows": rows})
    chips = json.loads((ROOT / "results" / "CHIPS_BOARD.json").read_text(encoding="utf-8"))["register"]
    azure = json.loads((ROOT / "results" / "live" / "AZURE_RECORD.json").read_text(encoding="utf-8"))["runs"]
    counted = [{"run": str(a["id"]), "engine": a.get("engine") or "no declared engine", "set": a.get("set", ""),
                "repetitions": a.get("paired_repetitions")} for a in azure if a.get("counts") == "counted set"]
    counted.sort(key=lambda a: (-_engine_key(a["engine"]), a["run"]))
    waiting = bench.get("waiting") or {}
    by_engine = Counter(r["engine"] for g in groups for r in g["rows"])
    return {"engine_on_main": bench["engine"]["version"], "groups": groups,
            "receipts_by_engine": dict(sorted(by_engine.items(), key=lambda kv: -_engine_key(kv[0]))),
            "chips": [{"chip": c["chip"], "where": c["where"], "status": c["status"], "engines": c.get("engines") or [],
                       "tables": c.get("tables") or []} for c in chips],
            "azure_counted_sets": counted,
            "not_yet_run": {"clouds": [c["cloud"] for c in waiting.get("clouds", []) if c["cloud"] != "azure"],
                            "chips": [c["chip"] for c in chips if c["status"] != "run"]}}


def cell(s) -> str:
    return str(s).replace("|", "\\|")


def judged(d: dict) -> str:
    return ", ".join(f"{w} {d[w]}" for w in WORDS if d.get(w)) or "shown, not judged"


def runs_cell(runs: list) -> str:
    if not runs:
        return "its table names them"
    return ", ".join(f"[{t}]({run_url(r)})" for t, r in zip("ABCDEFGHIJ", runs))


def page(rec: dict) -> str:
    n = sum(len(g["rows"]) for g in rec["groups"])
    L = ["# Every receipt, on the engine it ran on", "",
         f"Every benchmark with a three-run receipt, **{n}** of them, each on the engine its runs were made on. The engine on "
         f"main is **{rec['engine_on_main']}**; a receipt made on an earlier engine stands as that engine's own record and is "
         "never read as another's. Each row is the benchmark's standing table: its runs A, B and C (each run's own GitHub "
         "page; its files are kept, signed, on the archive's branch `raw`, or, for a run made in this repository, under "
         "`evidence/keda/`; `tools/verify_receipt.py` checks them), and every "
         "reading its table judges, counted by the one key (`tools/readings.py`): GAIN, STEADY, LOSS, power given (a "
         "resource spent that rose), and the runs that disagree. Every LOSS row is counted here and shown in its table.", "",
         "Run and scored by Dubra Software Inc. / The Omni-Compass LLC's own code. No outside party has reviewed or approved "
         "these results.", "",
         "## Receipts by engine", "", "| Engine | Benchmarks whose standing receipt is on it |", "|---|---:|"]
    for e, k in rec["receipts_by_engine"].items():
        L.append(f"| {e} | {k} |")
    for i, g in enumerate(rec["groups"], 1):
        L += ["", f"## {i}. {g['place'][0].upper() + g['place'][1:]}", "",
              "| Benchmark | Engine | Runs | Readings | Table |", "|---|---|---|---|---|"]
        for r in g["rows"]:
            L.append(f"| {cell(r['title'])} | {r['engine']} | {runs_cell(r['runs'])} | {judged(r['judged'])} | "
                     f"[`{Path(r['table']).name}`]({Path(r['table']).relative_to('results') if r['table'].startswith('results/') else '../' + r['table']}) |")
    k = len(rec["groups"]) + 1
    L += ["", f"## {k}. Every Azure counted set, each on its engine", "",
          "Every Azure run that handed in a receipt is in [`live/AZURE_RECORD.md`](live/AZURE_RECORD.md), the tuning cases "
          "beside the counted sets; the counted sets:", "", "| Run | Engine | Set | Paired repetitions |", "|---|---|---|---:|"]
    for a in rec["azure_counted_sets"]:
        L.append(f"| [{a['run']}]({run_url(a['run'])}) | {a['engine']} | {cell(a['set'])} | {a['repetitions']} |")
    L += ["", f"## {k + 1}. Every chip, each on its engine", "",
          "Each chip is its own benchmark ([`CHIPS_BOARD.md`](CHIPS_BOARD.md)):", "",
          "| Chip | Where | Status | Engines | Tables |", "|---|---|---|---|---|"]
    for c in rec["chips"]:
        tabs = ", ".join(f"[`{Path(t).name}`]({Path(t).relative_to('results')})" for t in c["tables"]) or "none"
        L.append(f"| {cell(c['chip'])} | {c['where']} | {c['status']} | {', '.join(c['engines']) or 'none'} | {tabs} |")
    nr = rec["not_yet_run"]
    L += ["", f"## {k + 2}. Wired and not yet run", "",
          f"- **Clouds:** {'; '.join(CLOUD_NAMES.get(c, c) for c in nr['clouds'])}: each wired as Azure's sets run, its queue "
          "switched off; no number stands for any of them.",
          f"- **Chips:** {'; '.join(nr['chips'])}: each wired, never run; no number stands for any of them.", "",
          "Written by `tools/receipts_index.py` from `results/THE_BENCHMARK.json`, `results/CHIPS_BOARD.json`, "
          "`results/live/AZURE_RECORD.json` and each table's own file; `--check` (run by `verify.py`) fails a push where this "
          "page differs from them."]
    return "\n".join(legal.stamp(L)) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    rec = gather()
    text_json = json.dumps(rec, indent=1, ensure_ascii=False) + "\n"
    text_md = page(rec)
    if a.check:
        ok = (OUT_JSON.exists() and OUT_JSON.read_text(encoding="utf-8") == text_json
              and OUT_MD.exists() and OUT_MD.read_text(encoding="utf-8") == text_md)
        print("receipts: results/RECEIPTS.md " + ("is what its records give" if ok else "is stale; run python3 tools/receipts_index.py"))
        return 0 if ok else 1
    OUT_JSON.write_text(text_json, encoding="utf-8")
    OUT_MD.write_text(text_md, encoding="utf-8")
    n = sum(len(g["rows"]) for g in rec["groups"])
    print(f"receipts: {n} benchmarks on {len(rec['receipts_by_engine'])} engines, {len(rec['azure_counted_sets'])} Azure counted "
          f"sets, {len(rec['chips'])} chips")
    return 0


if __name__ == "__main__":
    sys.exit(main())
