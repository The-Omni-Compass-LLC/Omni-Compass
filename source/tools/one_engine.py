# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""One engine, every place, one commit: the plan before anything starts, and the one receipt after.

The founder's question of 21 December: one engine sold and licensed, with its receipts in the three clouds and on the chip
from one run of one harness, rather than receipts gathered across versions. .github/workflows/one-engine.yml is the button;
this is its arithmetic.

plan     reads the engine from the commit's own fingerprint (tools/omni_version.py) and refuses to go on unless it is the
         engine named; checks every input; prints, per place, the most the run can cost at the list prices the setup pages
         carry (docs/AZURE_SETUP.md, GOOGLE_SETUP.md, AMAZON_SETUP.md, LAMBDA_SETUP.md); and refuses a run whose top is above
         its ceiling. The figures are ceilings from list prices, never a bill: each place's own bill is the record.
receipt  reads each place's own receipt from the run's files (a cloud's LIVE_REPS.json and .md, tools/live_reps.py; the
         card's GPU_REPS.json, tools/gpu_reps.py) and writes ONE_ENGINE.md and ONE_ENGINE.json: per place the work W, the
         bill B and the work for each dollar E = W / B, native against Omni-Compass on native, with G = E(omni) / E(native) − 1,
         and every row that place's receipt reads LOSS. The places are never added or set against each other: the same work
         carries a different bill in each (results/TWO_BILLS.md, "The one equation").

Usage: python3 tools/one_engine.py plan --engine omni-v26 --go check|run --letter A --places "azure google amazon chip"
                                        --reps 12 --stop-looks 10 --chip "1card:cap" --max-usd 150 [--github-output FILE]
       python3 tools/one_engine.py receipt DIR --engine omni-v26 --letter A --run-id N --commit SHA --out OUTDIR
Our own code; no outside party has reviewed it. Evidence classes: a cloud's receipt L (live software on the cloud's own
machines, its bill at list price), the card's P (its own meter).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

CLOUDS = ("azure", "google", "amazon")
PLACES = CLOUDS + ("chip",)
NAMES = {"azure": "Azure (AKS)", "google": "Google (GKE)", "amazon": "Amazon (EKS)"}
# the most one paired repetition of the work-meter set can cost, in US dollars at list price, for each cloud: two arms of
# 1,200 s plus the clusters' build and teardown (about 80 minutes a pair on Azure, omni-v26's runs of 11 to 14 November), up to
# 4 workers of 2 processors and the control plane; read from each setup page's own cost line and taken at its top
PAIR_TOP_USD = {"azure": 1.50, "google": 3.50, "amazon": 6.00}
PAIR_BASIS = {"azure": "Standard_D2s_v4 $0.096 an hour, the standard tier about $0.10 an hour a cluster (docs/AZURE_SETUP.md)",
              "google": "e2-standard-2 $0.067 an hour, about $1 to $3 a repetition (docs/GOOGLE_SETUP.md, section 7)",
              "amazon": "m5.large $0.096 an hour, the control plane $0.10, about $2 to $5 a repetition (docs/AMAZON_SETUP.md, section 4)"}
# the chip: lambda-gpu.yml's own hour budget for each test and mode (given back at the budget plus one hour) and the top of
# the hourly price the setup page records (docs/LAMBDA_SETUP.md: one A10 $1.29 on 24 October; eight A100s $22.32 on 1 November)
CHIP_HOURS = {("1card", "cap"): 5, ("1card", "fast"): 8, ("1card", "full"): 32, ("1card", "stacks"): 32,
              ("1card", "stacks-full"): 32, ("8card", "pooled"): 10.5, ("8card", "fast"): 4, ("8card", "full"): 26}
CHIP_PRICE_TOP = {"1card": 1.60, "8card": 24.00}
CHIP_NAMES = {"1card": "one A10", "8card": "eight A100s"}
METER = {"loadgen": "meter", "rate_steps": "2 4 6 8 10 12 16 20", "duration_s": "1200", "dial": "max"}

WORK = "work inside the response line (requests a second; the capacity test's own gauge)"
BILL = "compute bill at list price ($)"
WORK_DOLLAR = "work per dollar of the bill (answers inside the line for each $; the cloud's judged number)"
CARD_WORK = "requests served"


def engine_of_commit() -> str:
    out = subprocess.run([sys.executable, "tools/omni_version.py"], cwd=HERE, capture_output=True, text=True)
    return (out.stdout.strip().splitlines() or [""])[0] if out.returncode == 0 else ""


def chip_tests(spec: str) -> list[tuple[str, str]]:
    tests = []
    for item in spec.split():
        test, _, mode = item.partition(":")
        if (test, mode) not in CHIP_HOURS:
            raise SystemExit(f"chip: {item} is not a test lambda-gpu.yml runs ({', '.join(f'{t}:{m}' for t, m in CHIP_HOURS)})")
        if any(t == test for t, _ in tests):
            raise SystemExit(f"chip: one mode per test in one run ({test} twice)")
        tests.append((test, mode))
    return tests


def plan(a) -> int:
    lines, outputs = [], {}
    engine = engine_of_commit()
    lines += [f"## One engine, every place, one commit: run {a.letter}", "",
              f"- The commit's own fingerprint: **{engine or 'unreadable'}**; asked for: **{a.engine}**."]
    if not engine.startswith(a.engine + " "):
        lines += ["", f"Refused: this commit is not {a.engine}. Dispatch the button on the commit that carries it "
                      f"(the branch named for it); nothing started."]
        print("\n".join(lines))
        return 1
    places = a.places.split()
    unknown = [p for p in places if p not in PLACES]
    if unknown or not places:
        raise SystemExit(f"places: {' '.join(unknown) or '(none)'}; use any of {' '.join(PLACES)}")
    if a.go not in ("check", "run"):
        raise SystemExit("go: check (the $0 check, nothing built or rented) or run (the paid sets)")
    if a.letter not in ("A", "B", "C"):
        raise SystemExit("letter: A, B or C")
    reps = int(a.reps)
    if not 1 <= reps <= 100:
        raise SystemExit("reps: 1 to 100 (the paid ceiling of 12 October)")
    looks = [int(x) for x in a.stop_looks.replace(",", " ").split()] if a.stop_looks.strip() else []
    chips = chip_tests(a.chip) if "chip" in places else []
    lines += [f"- {'The $0 check: keys, logins, plans, quotas and the price; nothing is built, nothing is rented.' if a.go == 'check' else 'The paid sets: the clouds first, the chip once every cloud named has finished clean.'}",
              f"- Every cloud: the work meter (rates {METER['rate_steps']} a second, {METER['duration_s']} s an arm), dial {METER['dial']}, "
              f"up to {reps} paired repetitions, the stopping rule's looks at {', '.join(map(str, looks)) or 'none (every repetition runs)'}.",
              "", "| Place | What runs | The most it can cost (list price) | Basis |", "|---|---|---:|---|"]
    top = 0.0
    for p in CLOUDS:
        on = p in places
        outputs[p] = "true" if on else "false"
        if on:
            usd = reps * PAIR_TOP_USD[p]
            top += usd
            lines.append(f"| {NAMES[p]} | {reps} pairs at most, native and Omni-Compass on native | ${usd:,.2f} | {PAIR_BASIS[p]}; ${PAIR_TOP_USD[p]:.2f} a pair at most |")
    for t in ("1card", "8card"):
        mode = next((m for tt, m in chips if tt == t), "")
        outputs[f"chip_{t}"] = "true" if mode else "false"
        outputs[f"chip_{t}_mode"] = mode
        if mode:
            hours = CHIP_HOURS[(t, mode)] + 1
            usd = hours * CHIP_PRICE_TOP[t]
            outputs[f"chip_{t}_max"] = str(int(math.ceil(usd)))
            top += usd
            lines.append(f"| The chip, {CHIP_NAMES[t]} | lambda-gpu {t} {mode}, given back by {hours:g} hours | ${usd:,.2f} | "
                         f"${CHIP_PRICE_TOP[t]:.2f} an hour at most; Lambda's own price is read before renting and refused above ${int(math.ceil(usd))} |")
        else:
            outputs[f"chip_{t}_max"] = "0"
    lines += ["", f"**The most this run can cost: ${top:,.2f}** against its ceiling of ${float(a.max_usd):,.2f}"
                  f"{' (the check itself costs $0)' if a.go == 'check' else ''}. Each place's own bill is the record; these are ceilings."]
    refused = a.go == "run" and top > float(a.max_usd)
    if refused:
        lines += ["", f"Refused: ${top:,.2f} is above the ceiling. Raise max_usd or name fewer places; nothing started."]
    outputs.update({"go": a.go, "engine": engine, "top_usd": f"{top:.2f}"})
    print("\n".join(lines))
    if a.github_output:
        with open(a.github_output, "a") as f:
            for k, v in outputs.items():
                f.write(f"{k}={v}\n")
    return 1 if refused else 0


def _row_cell(md: Path, gauge: str) -> str:
    """The receipt's own word for a gauge, as LIVE_REPS.md prints it: the last cell of the gauge's line in the paired table
    (its means table, printed first, carries only the two arms' numbers and no word)."""
    if not md.is_file():
        return ""
    for line in md.read_text().splitlines():
        if line.startswith(f"| {gauge} |"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 6 and re.search(r"GAIN|LOSS|STEADY|EVEN|power given|disagree", cells[-1]):
                return cells[-1]
    return ""


def _word(c: dict | None) -> str:
    """The one key on a gauge whose aim is more (the work, the work for each dollar), for a receipt with no table row."""
    from tools.readings import GAIN, LOSS, STEADY, SIZE_FLOOR
    if not c:
        return ""
    ch, ci = c["change_pct"] / 100, c.get("ci95_pct")
    if abs(ch) < SIZE_FLOOR:
        return f"{STEADY}, under the floor"
    clear = bool(ci) and (ci[0] > 0 or ci[1] < 0)
    return f"{GAIN if ch > 0 else LOSS}, {'clear of the noise' if clear else 'not beyond the noise'}"


def _bill_word(c: dict | None) -> str:
    """The one key on the bill, a resource: a rise is power given, a fall a cut (GAIN)."""
    from tools.readings import GAIN, GIVEN, STEADY, SIZE_FLOOR
    if not c:
        return ""
    ch = c["change_pct"] / 100
    return f"{STEADY}, under the floor" if abs(ch) < SIZE_FLOOR else (GIVEN if ch > 0 else f"a cut, {GAIN}")


def _losses(md: Path) -> list[str]:
    if not md.is_file():
        return []
    return [ln.strip() for ln in md.read_text().splitlines() if ln.startswith("| ") and re.search(r"\bLOSS\b", ln)]


def _change(row: dict | None) -> dict | None:
    if not row or row.get("native") in (None, 0) or row.get("omni") is None:
        return None
    n, o = float(row["native"]), float(row["omni"])
    lo, hi = (row.get("ci95") or [None, None])[:2]
    return {"native": n, "omni": o, "change_pct": (o / n - 1) * 100,
            "ci95_pct": [lo / n * 100, hi / n * 100] if lo is not None and hi is not None else None}


def _pct(c: dict | None) -> str:
    if not c:
        return "not read"
    ci = f" (95%: {c['ci95_pct'][0]:+.1f}% to {c['ci95_pct'][1]:+.1f}%)" if c.get("ci95_pct") else ""
    return f"{c['native']:.4g} → {c['omni']:.4g}, {c['change_pct']:+.1f}%{ci}"


def cloud_place(d: Path) -> dict:
    js = next(iter(sorted(d.rglob("LIVE_REPS.json"))), None)
    if js is None:
        return {"read": False, "why": "no LIVE_REPS.json in this run's files (the set did not finish, or did not start)"}
    md = js.with_suffix(".md")
    rec = json.loads(js.read_text())
    arm = "compass" if "compass" in rec.get("paired", {}) else next(iter(rec.get("paired", {})), None)
    rows = rec.get("paired", {}).get(arm, {}) if arm else {}
    pairs = len((rec.get("repetitions") or {}).get("native", []))
    w, b, e = _change(rows.get(WORK)), _change(rows.get(BILL)), _change(rows.get(WORK_DOLLAR))
    if e is None:
        return {"read": False, "pairs": pairs, "losses": _losses(md),
                "why": "its receipt has no work-per-dollar row (not a work-meter set)"}
    return {"read": True, "pairs": pairs, "W": w, "B": b, "E": e,
            "G_pct": e["change_pct"] if e else None, "word": _row_cell(md, WORK_DOLLAR) or _word(e),
            "losses": _losses(md), "files": str(js.parent)}


def chip_place(d: Path) -> dict:
    found = sorted(d.rglob("GPU_REPS.json"))
    if not found:
        return {"read": False, "why": "no GPU_REPS.json in this run's files (the card's run did not finish, or did not start)"}
    parts = []
    for js in found:
        rec = json.loads(js.read_text())
        rows = (rec.get("paired") or {}).get("omni", {})
        w = _change(rows.get(CARD_WORK))
        losses = [f"{g}: {r.get('verdict')}" for g, r in rows.items() if re.search(r"\bLOSS\b", str(r.get("verdict", "")))]
        parts.append({"run": js.parent.name, "W": w, "B": {"change_pct": 0.0, "why": "the same window in both arms at the card's hourly price"},
                      "G_pct": w["change_pct"] if w else None, "losses": losses, "files": str(js.parent)})
    return {"read": any(p["G_pct"] is not None for p in parts), "parts": parts}


def _commit_of(text: str) -> str:
    m = re.search(r"^git_commit=(\S+)", text, re.M)
    return m.group(1) if m else "unread"


def system_of(d: Path) -> dict:
    """The machines a place ran on, from every arm's own files: the rig's system.json and preflight.txt (scripts/kind_bench.sh)
    and the card's receipt.json and FREEZE.json (scripts/gpu_paired.sh). MLPerf asks a system description beside every
    result (its submission rules, "<system_desc_id>.json metadata"); this is ours, read, never typed."""
    nodes, servers, commits, arms, unread, cards = {}, set(), [], 0, 0, set()
    for f in sorted(d.rglob("system.json")):
        try:
            sysd = json.loads(f.read_text())
        except (OSError, ValueError):
            sysd = {}
        if not isinstance(sysd.get("nodes"), list):
            unread += 1
            continue
        arms += 1
        servers.add(sysd.get("server") or "unread")
        for n in sysd["nodes"]:
            ni = n.get("node_info") or {}
            key = (n.get("instance_type") or "unlabelled", str(n.get("cpu")), str(n.get("memory")), str(ni.get("kernelVersion")),
                   str(ni.get("osImage")), str(ni.get("kubeletVersion")), str(ni.get("containerRuntimeVersion")), str(ni.get("architecture")))
            nodes.setdefault(key, set()).add(n.get("zone") or n.get("region") or "no zone label")
    for f in sorted(d.rglob("preflight.txt")):
        commits.append(_commit_of(f.read_text(errors="replace")))
    for f in sorted(d.rglob("FREEZE.json")):
        try:
            r = json.loads(f.read_text())
            commits.append(str(r.get("commit") or "unread") + (" (uncommitted changes)" if r.get("dirty") else ""))
        except (OSError, ValueError):
            commits.append("unread")
    for f in sorted(d.rglob("receipt.json")):
        try:
            r = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(r, dict) and r.get("gpu_name"):
            cards.add((r.get("gpu_name"), r.get("driver"), r.get("vbios"), r.get("kernel")))
    return {"arms_described": arms, "arms_unread": unread, "kubernetes": sorted(servers),
            "machines": [{"instance_type": k[0], "cpu": k[1], "memory": k[2], "kernel": k[3], "os": k[4], "kubelet": k[5],
                          "runtime": k[6], "arch": k[7], "zones": sorted(v)} for k, v in sorted(nodes.items())],
            "cards": [{"gpu": c[0], "driver": c[1], "vbios": c[2], "kernel": c[3]} for c in sorted(cards, key=str)],
            "commits": sorted(set(commits)), "arms_with_commit": len(commits)}


def priced_of(d: Path, place: str) -> dict:
    """The priced configuration (TPC's pricing rules: every price-performance figure with the prices it is built from and
    their source): the list price each machine-hour of the bill was priced at, as the place's own receipt records it."""
    if place.startswith("chip"):
        return {"basis": "Lambda's own list price an hour, read before renting and refused above the plan's ceiling (the rent "
                         "step's log); both arms run one fixed window each on the same card, so the bill is the same in both "
                         "arms (ΔB = 0) and G = ΔW"}
    js = next(iter(sorted(d.rglob("LIVE_REPS.json"))), None)
    rec = json.loads(js.read_text()) if js else {}
    pr = rec.get("priced") or {}
    return {"price_per_node_hour_usd": pr.get("price_per_node_hour_usd"), "pool_prices_usd": pr.get("pool_prices_usd", ""),
            "source": PAIR_BASIS.get(place, ""), "basis": pr.get("basis") or "not recorded by this receipt (made before 21 December)"}


def receipt(a) -> int:
    root, out = Path(a.dir), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    from tools.legal import NOTICE  # the notice, written once
    places = {p: cloud_place(root / p) for p in CLOUDS if (root / p).is_dir()}
    for t in ("1card", "8card"):
        if (root / f"chip-{t}").is_dir():
            places[f"chip-{t}"] = chip_place(root / f"chip-{t}")
    L = [f"# One engine, every place: {a.engine}, run {a.letter}", "", f"> {NOTICE}", "",
         f"Engine **{a.engine}**, commit `{a.commit}`, workflow run {a.run_id}, run {a.letter} of A, B and C. Every place ran from "
         "this one commit and this one harness (.github/workflows/one-engine.yml). Run and scored by Dubra Software Inc. / The "
         "Omni-Compass LLC's own code. No outside party has reviewed or approved these results.", "",
         "In each place: W the work done, B the bill, E = W / B the work for each dollar, native against Omni-Compass on native; "
         "G = E(omni) / E(native) − 1 = (1 + ΔW) / (1 + ΔB) − 1. The places are never added or set against each other: the same "
         "work carries a different bill in each. A place's word is its own receipt's, by the one key (tools/readings.py); the "
         "three-run reading comes from runs A, B and C together (tools/confirm_abc.py).", "",
         "| Place | Pairs | W, the work | B, the bill | E, the work for each dollar | G | Its receipt's word |",
         "|---|---:|---|---|---|---:|---|"]
    for p, r in places.items():
        if p in CLOUDS:
            if not r["read"]:
                L.append(f"| {NAMES[p]} | — | not read | not read | not read | — | {r.get('why', '')} |")
                continue
            L.append(f"| {NAMES[p]} | {r['pairs']} | {_pct(r['W'])}; {_word(r['W'])} | {_pct(r['B'])}; {_bill_word(r['B'])} | {_pct(r['E'])} | {r['G_pct']:+.1f}% | {r['word'] or '—'} |")
        else:
            label = f"The chip, {CHIP_NAMES[p.split('-')[1]]}"
            if not r["read"]:
                L.append(f"| {label} | — | not read | not read | not read | — | {r.get('why', '')} |")
                continue
            for part in r["parts"]:
                g = f"{part['G_pct']:+.1f}%" if part["G_pct"] is not None else "—"
                L.append(f"| {label}, {part['run']} | — | {_pct(part['W'])} (requests served) | the same in both arms "
                         f"(one window each at the hour's price) | E moves with W | {g} | {_word(part['W']) or '—'}; the card's meter, class P |")
    systems = {p: system_of(root / p) for p in places}
    priced = {p: priced_of(root / p, p) for p in places}
    L += ["", "## The systems", "", "Read from every arm's own files (the rig's system.json and preflight.txt; the card's receipt.json "
          "and FREEZE.json), as MLPerf asks a system description beside every result. The commit column lists every commit "
          "any arm recorded: one commit, the one above, is the whole claim.", "",
          "| Place | Arms described | Machines (type, processors, memory, zones) | Software on the nodes | Commit every arm ran |",
          "|---|---:|---|---|---|"]
    for p, sy in systems.items():
        mach = "; ".join(f"{m['instance_type']}, {m['cpu']} processors, {m['memory']} memory, {', '.join(m['zones'])}" for m in sy["machines"])
        soft = "; ".join(sorted({f"Kubernetes {', '.join(sy['kubernetes'])}, kubelet {m['kubelet']}, {m['runtime']}, {m['os']}, kernel "
                                 f"{m['kernel']}, {m['arch']}" for m in sy["machines"]}))
        if sy["cards"]:
            mach = "; ".join(f"{c['gpu']}, driver {c['driver']}, VBIOS {c['vbios']}" for c in sy["cards"]) + (f"; {mach}" if mach else "")
            soft = soft or "; ".join(sorted({f"kernel {c['kernel']}" for c in sy["cards"]}))
        commits = ", ".join(f"`{c}`" for c in sy["commits"]) or "none recorded"
        L.append(f"| {NAMES.get(p, p)} | {sy['arms_described'] or len(sy['cards'])} | {mach or 'not recorded'} | {soft or 'not recorded'} | {commits} |")
    L += ["", "## The priced configuration", "", "Every bill is priced from the list prices below (TPC's pricing rules ask every "
          "price-performance figure to show the prices it is built from and their source). The cloud's own invoice for the "
          "same hours is the cloud's record; these are the prices the receipt computes with.", "",
          "| Place | Price | Source | How the bill is built |", "|---|---|---|---|"]
    for p, pr in priced.items():
        price = (f"${pr['price_per_node_hour_usd']:.4f} a machine-hour" if isinstance(pr.get("price_per_node_hour_usd"), (int, float))
                 else "—") + (f"; pools {pr['pool_prices_usd']}" if pr.get("pool_prices_usd") else "")
        L.append(f"| {NAMES.get(p, p)} | {price} | {pr.get('source') or '—'} | {pr['basis']} |")
    tw = root / "twins" / "TWINS.md"
    if not tw.is_file():
        tw = next(iter(sorted((root / "twins").rglob("TWINS.md"))), tw) if (root / "twins").is_dir() else tw
    L += [""] + (tw.read_text().rstrip().splitlines() if tw.is_file() else
                 ["## The twins", "", "Not read: the twin gate's files are not in this run (tools/twin_gate.py)."])
    L += ["", "## Every row a place's receipt reads LOSS", ""]
    any_loss = False
    for p, r in places.items():
        rows = r.get("losses", []) if p in CLOUDS else [x for part in r.get("parts", []) for x in part["losses"]]
        if rows:
            any_loss = True
            L += [f"**{NAMES.get(p, p)}**", ""] + [f"- {x}" for x in rows] + [""]
    if not any_loss:
        L += ["No row of any place's receipt reads LOSS.", ""]
    L += ["## Each place's own receipt", "", "Each place's files are beside this page, as the place's workflow handed them in; "
          "`SHA256SUMS_ALL.txt` covers every file here and its Sigstore signature signs it under this workflow "
          "(check with `cd source && python3 tools/verify_receipt.py ../<this folder>`).", "",
          "## Check it yourself", "", "From a clone at the commit above: `cd source && python3 tools/one_engine.py check <this folder>`. "
          "It checks every file against the sums, the signature against GitHub's identity for this workflow and this commit, "
          "the commit's own fingerprint against the engine named, the commit every arm recorded, the twins, every place's "
          "receipt rebuilt from its raw files and the one equation computed again, and prints VALID, INCOMPLETE (a check it "
          "could not run, named) or INVALID (a check that failed, named), as MLPerf's checker reads a submission.", "",
          "---", "", f"*{NOTICE}*", ""]
    (out / "ONE_ENGINE.md").write_text("\n".join(L))
    (out / "ONE_ENGINE.json").write_text(json.dumps({"engine": a.engine, "fingerprint": engine_of_commit(), "letter": a.letter,
                                                     "run_id": a.run_id, "commit": a.commit, "places": places,
                                                     "systems": systems, "priced": priced}, indent=1, default=str) + "\n")
    print("\n".join(L))
    return 0


def _same(a, b, tol=1e-6) -> bool:
    """Two readings of one change in percent agree (the same code on the same files gives the same number)."""
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def _readings(place: dict) -> dict:
    """The numbers a place's line in the one receipt is built from."""
    if "parts" in place:
        return {part.get("run", str(i)): part.get("G_pct") for i, part in enumerate(place["parts"])}
    return {k: (place.get(k) or {}).get("change_pct") for k in ("W", "B", "E")} | {"G": place.get("G_pct")}


def check(a) -> int:
    """MLPerf's submission checker reads a submission and says whether it is valid; this reads a one-engine receipt the same
    way, every check run again here from the receipt's own files: VALID (every check passed), INCOMPLETE (no check failed,
    one or more could not run here, each named) or INVALID (a check failed, named). Exit 0, 2 or 1."""
    import os
    import shutil
    import tarfile
    import tempfile
    from tools import verify_receipt as vr
    d = Path(a.dir).resolve()
    rows: list[tuple[str, bool | None, str]] = []
    add = lambda name, ok, note="": rows.append((name, ok, note))
    try:
        meta = json.loads((d / "ONE_ENGINE.json").read_text())
    except (OSError, ValueError) as e:
        meta = None
        add("The receipt's own record (ONE_ENGINE.json)", False, f"unreadable: {e}")
    if meta is not None:
        commit, engine = str(meta.get("commit") or ""), str(meta.get("engine") or "")
        if a.stage == "full":
            try:
                add("Every file against SHA256SUMS_ALL.txt", True, f"{vr.check_files(d)} files, every one listed and matching")
            except vr.ReceiptError as e:
                add("Every file against SHA256SUMS_ALL.txt", False, str(e))
            if (d / vr.BUNDLE).exists():
                fields: dict = {}
                try:
                    run = vr.check_signature(d, a.offline, fields)
                    add("The signature (Sigstore, under GitHub's identity for this workflow)", True, f"{fields.get('signer', '')}, run {run}")
                    dig = fields.get("digest", "")
                    add("The commit the signature vouches for is the receipt's", (dig == commit) if dig else None,
                        f"the certificate: {dig or 'no commit'}; the receipt: {commit}")
                except vr.ReceiptError as e:
                    add("The signature (Sigstore, under GitHub's identity for this workflow)",
                        None if "needs the sigstore package" in str(e) else False, str(e))
            else:
                add("The signature (Sigstore, under GitHub's identity for this workflow)", False, "no signature file: the sums are unsigned")
        fp = str(meta.get("fingerprint") or "")
        add("The commit's fingerprint is the engine named", fp.startswith(engine + " ") if fp else False, fp or "not recorded")
        if commit and subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=HERE, capture_output=True).returncode == 0:
            out = subprocess.run([sys.executable, "tools/omni_version.py", "--commit", commit], cwd=HERE, capture_output=True, text=True)
            line = (out.stdout.strip().splitlines() or [""])[0]
            add("The commit's fingerprint, read again here from the commit", line.startswith(engine + " ") and line == fp,
                line or out.stderr.strip()[:200])
        else:
            add("The commit's fingerprint, read again here from the commit", None,
                f"commit {commit or '(none named)'} is not in this clone: fetch it, then check again")
        tj = next(iter(sorted((d / "twins").rglob("TWINS.json"))), None) if (d / "twins").is_dir() else None
        if tj is None:
            add("The twins: the C++ against its Python on the commit", False, "no TWINS.json: the twin gate did not hand its files in")
        else:
            tw = json.loads(tj.read_text())
            read = [t.get("reading") for t in tw.get("twins", [])]
            add("The twins: the C++ against its Python on the commit", bool(read) and "FAIL" not in read and not tw.get("failed"),
                f"{read.count('PASS')} PASS, {read.count('FAIL')} FAIL, {read.count('not this engine')} not this engine; {tw.get('engine', '')}")
        for p, place in (meta.get("places") or {}).items():
            label = NAMES.get(p, p)
            if not place.get("read"):
                add(f"{label}: read", None, place.get("why") or "this place was not read")
            pd = d / p
            now = cloud_place(pd) if p in CLOUDS else chip_place(pd)
            add(f"{label}: the one equation computed again from its receipt", all(_same(x, y) for x, y in
                zip(_readings(now).values(), _readings(place).values())) if place.get("read") else None,
                ", ".join(f"{k} {v:+.3f}%" for k, v in _readings(now).items() if v is not None) or "nothing to compute")
            tarf = pd / "raw.tar.xz"
            if not tarf.is_file():
                add(f"{label}: its raw files", False, "no raw.tar.xz beside its receipt")
                continue
            with tempfile.TemporaryDirectory() as tmp:
                T = Path(tmp)
                try:
                    with tarfile.open(tarf, "r:xz") as t:
                        t.extractall(T, filter="data")
                except (tarfile.TarError, OSError) as e:
                    add(f"{label}: its raw files", False, f"raw.tar.xz does not open: {e}")
                    continue
                sy = system_of(T)
                add(f"{label}: every arm ran the receipt's commit", sy["commits"] == [commit] if sy["commits"] else False,
                    f"{sy['arms_with_commit']} arms recorded {', '.join(sy['commits']) or 'no commit'}")
                if p in CLOUDS:
                    add(f"{label}: a system description from every arm", sy["arms_described"] > 0 and sy["arms_unread"] == 0,
                        f"{sy['arms_described']} arms described, {sy['arms_unread']} unread")
                if not place.get("read") or a.quick:
                    if a.quick and place.get("read"):
                        add(f"{label}: its receipt rebuilt from the raw files", None, "skipped (--quick)")
                    continue
                if p in CLOUDS:
                    reps = T / "reps"
                    pr = (meta.get("priced") or {}).get(p) or {}
                    env = dict(os.environ, POOL_PRICES=str(pr.get("pool_prices_usd") or ""))
                    if isinstance(pr.get("price_per_node_hour_usd"), (int, float)):
                        env["PRICE_PER_NODE_HOUR"] = repr(pr["price_per_node_hour_usd"])
                    for old in reps.glob("LIVE_REPS.*"):
                        old.unlink()
                    out = subprocess.run([sys.executable, "tools/live_reps.py", str(reps)], cwd=HERE, env=env, capture_output=True, text=True)
                    fresh = T / "fresh"
                    fresh.mkdir()
                    for f in reps.glob("LIVE_REPS.*"):
                        shutil.copy(f, fresh / f.name)
                    again = cloud_place(fresh) if out.returncode == 0 else {}
                    if again:                                 # every gauge, both arms, against the place's signed receipt
                        mine = next(iter(sorted(pd.rglob("LIVE_REPS.json"))), None)
                        signed = json.loads(mine.read_text()).get("paired", {}) if mine else {}
                        rebuilt = json.loads((fresh / "LIVE_REPS.json").read_text()).get("paired", {})
                        nums = lambda r: [r.get(k) for k in ("native", "omni", "diff") if isinstance(r.get(k), (int, float))]
                        diff = sorted(f"{arm}: {g}" for arm, rows in signed.items() for g, r in rows.items()
                                      if not all(math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12) for x, y in
                                                 zip(nums(r), nums((rebuilt.get(arm) or {}).get(g) or {}))))
                        n = sum(len(rows) for rows in signed.values())
                        add(f"{label}: every gauge of its receipt rebuilt from the raw files", not diff and n > 0,
                            f"{n - len(diff)} of {n} gauges the same" + (f"; differ: {'; '.join(diff)}" if diff else "")
                            + " (this clone's tools; check from the receipt's commit)")
                else:
                    out = subprocess.CompletedProcess([], 0, "", "")
                    for js in sorted(T.rglob("GPU_REPS.json")):
                        js.unlink()
                        out = subprocess.run([sys.executable, "tools/gpu_reps.py", str(js.parent)], cwd=HERE, capture_output=True, text=True)
                    again = chip_place(T)
                ok = bool(again) and all(_same(x, y) for x, y in zip(_readings(again).values(), _readings(place).values()))
                add(f"{label}: its receipt rebuilt from the raw files, the one equation the same", ok,
                    (", ".join(f"{k} {v:+.3f}%" for k, v in _readings(again).items() if v is not None) if again else
                     f"the rebuild failed: {out.stderr.strip()[-200:]}") + " (this clone's tools; check from the receipt's commit)")
    fails = [r for r in rows if r[1] is False]
    unrun = [r for r in rows if r[1] is None]
    verdict = "INVALID" if fails or not rows else "INCOMPLETE" if unrun else "VALID"
    mark = {True: "PASS", False: "FAIL", None: "NOT RUN HERE"}
    from tools.legal import NOTICE
    L = [f"# The one receipt, checked: {d.name}", "", f"> {NOTICE}", "", f"Result is: **{verdict}**", "",
         "| Check | Reading | What it read |", "|---|---|---|"]
    L += [f"| {n} | {mark[ok]} | {note.replace('|', '/')} |" for n, ok, note in rows]
    L += ["", f"Checked by tools/one_engine.py check ({'before the sums and their signature were made' if a.stage == 'presign' else 'every check'}). "
          "Run and scored by Dubra Software Inc. / The Omni-Compass LLC's own code. No outside party has reviewed or approved "
          "these results.", "", "---", "", f"*{NOTICE}*", ""]
    text = "\n".join(L)
    if a.out:
        Path(a.out).write_text(text)
    print(text)
    return 1 if verdict == "INVALID" else 2 if verdict == "INCOMPLETE" else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--engine", required=True)
    p.add_argument("--go", default="check")
    p.add_argument("--letter", default="A")
    p.add_argument("--places", default=" ".join(PLACES))
    p.add_argument("--reps", default="12")
    p.add_argument("--stop-looks", default="10")
    p.add_argument("--chip", default="1card:cap")
    p.add_argument("--max-usd", default="150")
    p.add_argument("--github-output", default="")
    r = sub.add_parser("receipt")
    r.add_argument("dir")
    r.add_argument("--engine", required=True)
    r.add_argument("--letter", required=True)
    r.add_argument("--run-id", default="")
    r.add_argument("--commit", default="")
    r.add_argument("--out", required=True)
    c = sub.add_parser("check", help="check a one-engine receipt: VALID, INCOMPLETE or INVALID, every check named")
    c.add_argument("dir")
    c.add_argument("--stage", choices=("full", "presign"), default="full",
                   help="presign: every check but the sums and the signature (the receipt job, before it makes them)")
    c.add_argument("--offline", action="store_true", help="verify the signature with the log proof it carries, no network")
    c.add_argument("--quick", action="store_true", help="skip rebuilding each place's receipt from its raw files")
    c.add_argument("--out", default="")
    a = ap.parse_args(argv)
    return plan(a) if a.cmd == "plan" else receipt(a) if a.cmd == "receipt" else check(a)


if __name__ == "__main__":
    sys.exit(main())
