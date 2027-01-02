#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring: Omni-Compass sits on a body, feels everything under it, and wires what it can move.

  python3 tools/selfwire_v28.py sense --kubectl K --out DIR [--manuals FOLDER]
  python3 tools/selfwire_v28.py try   --kubectl K --out DIR
  python3 tools/selfwire_v28.py commission --kubectl K --out DIR --feed FEED.csv [--window 60] [--reps 3] [--pairs 4]
  python3 tools/selfwire_v28.py sign  --out DIR --key OPERATOR_KEY --cluster NAME [--hours 24]

sense  reads the body it sits on, never a list made for it: the managers the organism's tables know (discovery wires
       those) and everything else, with tools/unseen_v28.py: every object type and its maker's definition, every live
       object's values, every controller's flags, variables and its program's own manual, every ConfigMap's settings and
       settings documents. Every knob sensed becomes a wire of its own in DIR/SENSED_WIRES.csv and DIR/SENSED_OBJECTS.csv,
       in the wires table's own columns (its object, field, native value, a safe range inside the maker's limits, its
       guessed side), apart from the release's tables, which stay sealed.
try    reads each sensed wire's present value through the wire layer (nothing written) and sends its first write each way
       to the API server as a server-side dry-run: the object, the field, the permission, the schema and the cluster's
       own admission all judge it, and nothing changes. DIR/SENSED_TRIED.json: passed, refused (left native) or barred
       one way.
commission (nineteenth stamp) moves each wire that passed the dry-run one notch each way on the live body, native, notch,
       native, repeated, reading the body's work and cost from the governor's own feed, and keeps only the wires whose
       change clears the noise; then tests the pairs among the wires that moved most (the engine's mechanism,
       omni_v28/commission.py, through its Kubernetes plug, which writes with a patch that first tests the value it
       expects). Every wire is handed back. DIR/SENSED_COMMISSIONED.json: the wires that moved, those that moved nothing
       (left native), those it could not screen and why, and the pairs.
sign   the operator, with the key only the operator holds (the key that arms Omni-Compass, omni_v28/guard.py), signs the
       wires that passed the dry-run and moved the live body in commissioning (no commissioning, nothing is signed):
       DIR/SENSED_SIGNED.json names the cluster, an expiry (at most 24 hours), the SHA-256 of
       SENSED_WIRES.csv and SENSED_OBJECTS.csv and the muscles signed, with an HMAC over all of it. The AI never holds the key.

Then tools/wire_v28.py --sensed DIR (watch, recommend, commission, auto) and the governor read the sensed wires beside the
release's: watching needs no signature; any write to a sensed wire needs SENSED_SIGNED.json to verify with the arming key,
match the files byte for byte, name the cluster and be in date, and the muscle to be among those signed. Each sensed muscle
is then moved by the brain like any other: one trial at a time, measured to its end, kept only if the verdict keeps it,
handed back on the kill switch, by the watchdog and at the arming's end.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import unseen_v28 as U  # noqa: E402

WIRES, OBJECTS, TRIED, SIGNED = "SENSED_WIRES.csv", "SENSED_OBJECTS.csv", "SENSED_TRIED.json", "SENSED_SIGNED.json"
COMMISSIONED = "SENSED_COMMISSIONED.json"
CHAIN = "commission_chain.jsonl"


def canonical(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":"))


def proven(com):
    """(wires, pairs): the wires the report's own measurements show moving the body alone (every repeat read, the 95%
    interval of work or cost clear of zero), and the pairs its measurements show helping each other."""
    res = com.get("result") or {}
    singles = set()
    for r in res.get("screened", []):
        if r.get("refused") or not r.get("moved") or r.get("missing", 1) != 0 or (r.get("repeats") or 0) < 2:
            continue
        if any(iv and len(iv) == 3 and (iv[1] > 0.0 or iv[2] < 0.0) for iv in (r.get("work"), r.get("cost"))):
            singles.add(r["lever"].split("@", 1)[0])
    pairs = []
    for q in res.get("pairs", []):
        if q.get("refused") or q.get("missing", 1) != 0 or q.get("together") != "help each other":
            continue
        iw, ic = (q.get("work") or {}).get("I"), (q.get("cost") or {}).get("I")
        if (iw and iw[1] > 0.0) or (ic and ic[2] < 0.0):
            pairs.append(sorted(x.split("@", 1)[0] for x in q["pair"]))
    return singles, pairs


def toward(notch, orig):
    """+1 where the trial's notch stood above the setting's own value, -1 below, None where no order is read (a switch
    reads yes above no; anything else must be a plain number, as every screened setting is)."""
    from omni_v28.commission import num

    def rank(v):
        t = str(v).strip().lower()
        return {"yes": 1.0, "true": 1.0, "no": 0.0, "false": 0.0}.get(t, num(v))
    a, b = rank(notch), rank(orig)
    if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)) or a == b:
        return None
    return 1 if a > b else -1


def joint_of(com):
    """The pairs the report's own measurements show helping each other, each wire with the way it moved in the trial that
    proved it ([[wire, 1 or -1], [wire, 1 or -1]], sorted): the twenty-first stamp's joint wires, governed as one muscle,
    both moved at once, each its own way. Only a pair with a wire that moved nothing alone (it helps only with its
    partner): two wires that each move the body alone stay single, tried and kept one by one, so neither loses its own
    move. Two levers of one wire (a wire over a whole type, on two objects) are not a pair; a pair read both ways on
    different objects is left out (no one way holds); a wire is in one joint at most (the first in sorted order keeps
    it)."""
    res = com.get("result") or {}
    singles, _ = proven(com)
    found = {}
    for q in res.get("pairs", []):
        if q.get("refused") or q.get("missing", 1) != 0 or q.get("together") != "help each other":
            continue
        iw, ic = (q.get("work") or {}).get("I"), (q.get("cost") or {}).get("I")
        if not ((iw and iw[1] > 0.0) or (ic and ic[2] < 0.0)):
            continue
        wires = [x.split("@", 1)[0] for x in q.get("pair", [])]
        ways = [toward(n, o) for n, o in zip(q.get("notches") or [], q.get("from") or [])]
        if len(wires) != 2 or wires[0] == wires[1] or len(ways) != 2 or None in ways or set(wires) <= singles:
            continue
        g = sorted([w, d] for w, d in zip(wires, ways))
        key = tuple(w for w, _ in g)
        found[key] = g if found.get(key, g) == g else None
    out, used = [], set()
    for key in sorted(found):
        g = found[key]
        if g is None or used & set(key):
            continue
        used |= set(key)
        out.append(g)
    return out


def joint_text(joint):
    return ";".join(sorted(",".join(f"{m}{'+' if d > 0 else '-'}" for m, d in sorted(g)) for g in joint))


def joint_problem(joint, muscles):
    """Why a signature's joint wires cannot be read, or "": each a list of at least two distinct signed wires, each with
    1 or -1, no wire in two."""
    if not isinstance(joint, list):
        return "the joint wires are not a list"
    seen = set()
    for g in joint:
        if not (isinstance(g, list) and len(g) >= 2 and all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], str)
                                                           and type(x[1]) is int and x[1] in (1, -1) for x in g)):
            return "a joint wire is malformed"
        ms = [x[0] for x in g]
        if len(set(ms)) != len(ms) or seen & set(ms) or not set(ms) <= set(muscles):
            return "a joint wire names a wire twice, or one not signed"
        seen |= set(ms)
    return ""


def commission_problems(out, com, key, cluster, now=None):
    """Why a commissioning report cannot be signed, or nothing (the outside audit's second pass, finding 6): it must be
    the armed run's own (its mac verifies with the arming key), on these tables, this cluster, less than a day old, its
    signed write log intact and ending where the report says, and every wire or pair it claims shown by its own
    measurements."""
    from omni_v28 import guard
    body = {k: v for k, v in com.items() if k != "mac"}
    if not hmac.compare_digest(guard.mac(key, canonical(body)), str(com.get("mac", ""))):
        return ["the report is not signed by an armed commissioning run (its mac does not verify with the arming key)"]
    why = []
    from omni_v28.commission import engine_sealed
    engine, unsealed = engine_sealed()
    if unsealed or com.get("engine") != engine:
        why.append("the report was not made by this sealed engine")
    if com.get("tables_sha256") != tables_sha(out):
        why.append("the sensed tables changed after commissioning")
    if com.get("cluster") != cluster:
        why.append(f"commissioned on another cluster ({com.get('cluster')})")
    t = now or time.time()
    if not (t - 24 * 3600 <= float(com.get("at", 0)) <= t + 60):
        why.append("the commissioning is more than a day old")
    p = out / CHAIN
    ok = guard.verify_chain(p, key) if p.exists() else (False, 0, "missing")
    last = p.read_text().splitlines()[-1] if p.exists() and p.read_text().strip() else ""
    if not ok[0] or hashlib.sha256(last.encode()).hexdigest() != com.get("chain_sha"):
        why.append("the commissioning's signed write log is missing, altered or not the one the report names")
    singles, pairs = proven(com)
    for m in sorted(set(com.get("moved", [])) - singles):
        why.append(f"{m} is claimed to move the body with no measurement that shows it")
    for pr in com.get("together", []):
        if sorted(pr) not in pairs:
            why.append(f"{pr} is claimed to help together with no measurement that shows it")
    return why
PACING = re.compile(r"(second|period|window|interval|delay|timeout|duration|backoff)", re.I)
WIRE_COLS = ["muscle_id", "group", "software", "body", "object", "field", "unit", "native_default", "low", "high",
             "more_capacity", "write_as", "found_by", "in_stack_today", "engine_wire_today", "kin_in_tower", "restore", "note"]
OBJECT_COLS = ["object", "body", "resource", "namespace", "name", "prefix", "embed", "key"]
RESTORE = "read before the first write, kept on disk, written back on reset, on the kill switch and by the watchdog"


def brace(path):
    """A key holding a dot or a colon written as one key (the wire notation's braces)."""
    return ".".join("{" + k + "}" if re.search(r"[.:]", k) else k for k in path.split("\x00"))


def plain(v):
    if isinstance(v, str):
        return re.sub(r"\s*\(the maker's default\)$", "", v.strip())
    return "" if v is None else json.dumps(v) if isinstance(v, (dict, list)) else str(v)


def to_wire(c):
    """One sensed knob as (a wires-table row, an object-table row), or None when it cannot be wired by a kind of wiring
    the wire layer has (a requirement's list of values; a knob with no range to move in)."""
    rng = c.get("range")
    if not rng or c.get("type") == "requirement":
        return None
    native = plain(c.get("native_value"))
    if "choices" in rng:
        ch = [str(x) for x in rng["choices"]]
        low, high = ch[0], ch[-1]
    else:
        # the wire layer's own rule (omni_v28/wires.py bound, as the release's tables write it): half to twice the value each
        # object holds at the snapshot, so every object's range holds where it stands; the maker's limits are the API
        # server's to enforce (the dry-run bars a direction that crosses them). A knob at zero keeps the reader's range.
        m = re.match(r"^(-?\d+(?:\.\d+)?)", native)
        if m and float(m.group(1)) > 0:
            low, high = "stack x 0.5", "stack x 2"
        else:
            low, high = str(rng["low"]), str(rng["high"])
    if c.get("embed") in ("args", "env"):
        obj = f"sensed {c['resource']} {c['namespace']}/{c['name']} {c['embed']}:{c['container']}"
        orow = {"object": obj, "body": "sensed", "resource": c["resource"], "namespace": c["namespace"], "name": c["name"],
                "prefix": "", "embed": c["embed"], "key": c["container"]}
        field = c["field"]
    elif c.get("resource") == "configmaps" and c.get("embed") == "yaml":
        obj = f"sensed configmaps {c['namespace']}/{c['name']} yaml:{c['doc_key']}"
        orow = {"object": obj, "body": "sensed", "resource": "configmaps", "namespace": c["namespace"], "name": c["name"],
                "prefix": "data.", "embed": "yaml", "key": c["doc_key"]}
        field = c["doc_field"]
    elif c.get("resource") == "configmaps":
        obj = f"sensed configmaps {c['namespace']}/{c['name']}"
        orow = {"object": obj, "body": "sensed", "resource": "configmaps", "namespace": c["namespace"], "name": c["name"],
                "prefix": "data.", "embed": "", "key": ""}
        field = brace(c["field"])
    else:                                                    # a field of an object type: every live object of the type
        obj = f"sensed {c['object']}"
        orow = {"object": obj, "body": "sensed", "resource": c["object"], "namespace": "", "name": "", "prefix": "",
                "embed": "", "key": ""}
        field = c["field"]
    mid = "B28-" + hashlib.sha256(f"{obj}|{field}".encode()).hexdigest()[:10]
    unit = re.sub(r"^-?\d+(\.\d+)?", "", native) if U.value_kind(native) in ("duration", "quantity") else ""
    wrow = {"muscle_id": mid, "group": "sensed setting", "software": f"sensed on the body: {c['where']}", "body": "sensed",
            "object": obj, "field": field, "unit": unit, "native_default": native or "not set", "low": low, "high": high,
            "more_capacity": c.get("more_capacity_guess", "choice"),
            "write_as": "string" if isinstance(c.get("native_value"), str) else "",
            "found_by": f"self-wiring: {c.get('read_from', 'the body as it stands')}", "in_stack_today": "sensed",
            "engine_wire_today": "sensed (signed by the operator before any write)", "kin_in_tower": "", "restore": RESTORE,
            "note": (c.get("maker_says") or "")[:200]}
    return wrow, orow


def sense(a):
    U.BLIND = a.blind                                       # --blind: the organism's tables hidden (the proof test)
    facts = U.collect(a.kubectl)
    if a.manuals:
        for f in sorted(Path(a.manuals).glob("*.txt")):
            ns, name, cont = f.stem.split("_", 2)
            facts.setdefault("help", {})[f"{ns}/{name}/{cont}"] = f.read_text()
    rep = U.report(facts)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "SENSED.json").write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    wires, objects, skipped = {}, {}, 0
    for c in rep["candidates"]:
        if not c.get("acts_now"):
            continue
        w = to_wire(c)
        if w is None:
            skipped += 1
            continue
        wires[w[0]["muscle_id"]] = w[0]
        objects[w[1]["object"]] = w[1]
    for name, cols, rows in ((WIRES, WIRE_COLS, wires.values()), (OBJECTS, OBJECT_COLS, objects.values())):
        with (out / name).open("w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=cols)
            wr.writeheader()
            wr.writerows(sorted(rows, key=lambda r: (r.get("muscle_id") or r["object"])))
    print(f"sense: {rep['object_types']['served']} object types read, {rep['object_types']['unseen']} beyond the tables; "
          f"{len(wires)} knobs sensed to wire on {len(objects)} objects ({skipped} sensed but with no kind of wiring or no "
          f"range yet); set aside with a reason: {len(rep['set_aside'])}")
    return 0


def tables_sha(out):
    h = hashlib.sha256()
    for name in (WIRES, OBJECTS):
        h.update(name.encode() + b"\0" + (out / name).read_bytes() + b"\0")
    return h.hexdigest()


def try_(a):
    out = Path(a.out)
    env_args = ["--sensed", str(out)]
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "wire_v28.py"), "--managers", "sensed", "--mode", "commission",
                        "--state", str(out / "try"), "--kubectl", a.kubectl, *env_args], capture_output=True, text=True)
    print(r.stdout.strip()[-2000:])
    if r.returncode != 0:
        print(r.stderr.strip()[-2000:], file=sys.stderr)
        return r.returncode
    recs = json.loads((out / "try" / "commission.json").read_text())
    (out / TRIED).write_text(json.dumps({"tables_sha256": tables_sha(out), "muscles": recs}, indent=1) + "\n")
    return 0


def field_pointer(prefix, field):
    """A sensed wire's field as a JSON pointer, or None where it is not one plain field (a list item chosen by a
    selector, a setting inside a document): those are wired by the wire layer, not screened yet."""
    segs, cur, depth = [], "", 0
    for ch in field:
        if ch == "{":
            depth += 1
            continue
        if ch == "}":
            depth -= 1
            continue
        if ch == "." and depth == 0:
            segs.append(cur)
            cur = ""
            continue
        cur += ch
    segs.append(cur)
    if any("[" in g or not g for g in segs):
        return None
    esc = [g.replace("~", "~0").replace("/", "~1") for g in segs]
    if prefix == "data.":
        return "/data/" + "/".join(esc)
    if prefix == "" and segs[0] in ("spec", "data"):
        return "/" + "/".join(esc)
    return None


def commission(a):
    """Screen every wire that passed the dry-run on the live body, then the pairs; SENSED_COMMISSIONED.json."""
    from omnicompass import master
    from omni_v28 import guard
    from omni_v28.commission import Foreign, HandBack, Stopped, engine_sealed, feed_window, screen
    from omni_v28.commission_kube import KUBE_KINDS, KubePlug
    out = Path(a.out)
    engine, unsealed = engine_sealed()
    if unsealed:
        raise SystemExit(f"commission: the engine's commissioning code differs from its fingerprint ({', '.join(unsealed)}): "
                         "an unsealed engine writes nothing")
    tried = json.loads((out / TRIED).read_text())
    sha = tables_sha(out)
    if tried["tables_sha256"] != sha:
        raise SystemExit("commission: the sensed tables changed after they were tried; try them again first")
    if (out / SIGNED).exists():
        raise SystemExit("commission: the wires are already signed; commission before the operator signs")
    passed = {m["muscle_id"] for m in tried["muscles"] if m.get("result") == "passed"}
    objects = {o["object"]: o for o in csv.DictReader((out / OBJECTS).open())}
    run = getattr(a, "run", None) or subprocess.run
    knobs, not_screened = [], []
    for w in csv.DictReader((out / WIRES).open()):
        if w["muscle_id"] not in passed:
            continue
        o = objects.get(w["object"], {})
        ptr = field_pointer(o.get("prefix", ""), w["field"]) if not o.get("embed") else None
        kind = "pacing" if PACING.search(w["field"]) else "capacity"
        if o.get("embed") in ("args", "env") and o.get("namespace") and o.get("name"):
            # a start-up setting (the twenty-second stamp): trying it rolls the workload's pods out, so only where the
            # operator grants restarts; every write tests the container's whole list at the source
            if not getattr(a, "restarts", False):
                not_screened.append({"muscle_id": w["muscle_id"], "why": "a start-up setting: trying it restarts its "
                                     "workload's pods, and the operator has not granted restarts (--restarts)"})
            else:
                knobs.append({"lever": w["muscle_id"], "kind": kind, "form": o["embed"], "resource": o["resource"],
                              "namespace": o["namespace"], "name": o["name"], "container": o["key"], "item": w["field"]})
        elif o.get("embed") == "yaml" and o.get("resource") == "configmaps" and o.get("namespace") and o.get("name"):
            # a setting inside a settings document in a ConfigMap (the twenty-second stamp): the document tested whole at
            # the source; a program that reads its file only at its start moves nothing, and stays native. Some programs
            # restart themselves when their file changes (kube-proxy does), so these too only where restarts are granted
            if not getattr(a, "restarts", False):
                not_screened.append({"muscle_id": w["muscle_id"], "why": "a setting in a settings file: a program may "
                                     "restart when its file changes, and the operator has not granted restarts "
                                     "(--restarts)"})
            else:
                knobs.append({"lever": w["muscle_id"], "kind": kind, "form": "doc", "resource": "configmaps",
                              "namespace": o["namespace"], "name": o["name"], "key": o["key"].partition("@")[0],
                              "field": w["field"]})
        elif o.get("embed"):
            not_screened.append({"muscle_id": w["muscle_id"], "why": f"a setting wired as {o['embed']}: wired by the "
                                 "wire layer, not screened yet"})
        elif not (o.get("namespace") and o.get("name")):
            # a wire over every object of a type: screened on its live objects one at a time (at most three, which
            # bounds the trials); each is its own lever, named wire@namespace/name, and the wire counts as moved when
            # any of them moved the body
            live = []
            if ptr is not None and o.get("resource"):
                r = run([a.kubectl, "get", o["resource"], "-A", "-o", "json"], capture_output=True, text=True,
                        timeout=30, check=False)
                if r.returncode == 0:
                    live = [(i["metadata"].get("namespace", ""), i["metadata"]["name"])
                            for i in json.loads(r.stdout).get("items", [])][:3]
            if ptr is None or not live:
                not_screened.append({"muscle_id": w["muscle_id"], "why": "a wire over every object of a type with no "
                                     "live object of it, or not one plain field"})
            for ns, nm in live:
                knobs.append({"lever": f"{w['muscle_id']}@{ns}/{nm}",
                              "kind": "pacing" if PACING.search(w["field"]) else "capacity",
                              "resource": o["resource"], "namespace": ns, "name": nm, "pointer": ptr})
        elif ptr is None:
            not_screened.append({"muscle_id": w["muscle_id"], "why": "not one plain field (a list item chosen by a "
                                 "selector): wired by the wire layer, not screened yet"})
        else:
            knobs.append({"lever": w["muscle_id"], "kind": kind,
                          "resource": o["resource"], "namespace": o["namespace"], "name": o["name"], "pointer": ptr})
    plug = KubePlug(knobs, kubectl=a.kubectl, run=run, rollout_s=getattr(a, "rollout", 300),
                    settle_s=getattr(a, "settle", 15.0), doc_settle_s=getattr(a, "doc_settle", 90.0),
                    sleep=getattr(a, "sleep", None) or time.sleep)
    key = guard.read_key(a.key)                   # the operator's arming key: commissioning writes live, so it is armed
    if (out / CHAIN).exists():
        (out / CHAIN).unlink()                    # a fresh write log for this run: its last line is bound to the report
    chain = guard.Chain(out / CHAIN, key)
    chain.append({"commissioning": "start", "engine": engine, "cluster": a.cluster, "tables_sha256": sha,
                  "levers": len(knobs), "restarts_granted": bool(getattr(a, "restarts", False))})
    # (the log always exists, so "nothing to wire" signs cleanly; the restart grant is written in it)
    measure = getattr(a, "measure", None) or (lambda: feed_window(a.feed, a.window, a.cost))

    def write(lever, value, expect=None):
        ok = plug.write(lever, value, expect)
        chain.append({"muscle": lever, "to": str(value), "expected": str(expect), "taken": ok})
        return ok

    levers = plug.levers()
    budget = getattr(a, "budget", None)               # seconds: no new try begins after it (the twenty-third stamp)
    try:
        res = screen(levers, plug.read, write, measure, max(2, a.reps), max(0, a.pairs), kinds=KUBE_KINDS,
                     stop=getattr(a, "stop", None) or master.is_off,
                     deadline=(time.time() + budget) if budget else None)
    except HandBack as e:                              # Omni's own value the system would not take back
        res = {"stopped": f"{e}: the system refused Omni's hand-back; the value named is Omni's: hand it back by "
                          "hand", "hand_back_refused": str(e), "moved": []}
    except Foreign as e:
        res = {"stopped": f"{e}: found at a value Omni did not write; left alone, nothing overwritten", "moved": []}
    except Stopped as e:
        res = {"stopped": f"the master switch went OFF at {e}: nothing new tried, every wire handed back", "moved": []}
    late = {u["lever"] for u in res.get("untried", []) if "lever" in u}
    for x in levers:
        if not any(r["lever"] == x["lever"] for r in res.get("screened", [])):
            not_screened.append({"muscle_id": x["lever"].split("@", 1)[0],
                                 "why": ("the time budget ran out before it was tried" if x["lever"] in late
                                         else f"no step to try from its value {x['value']!r}")})
    wire = lambda lv: lv.split("@", 1)[0]               # noqa: E731  (a lever on one object belongs to its wire)
    moved = sorted({wire(x) for x in res.get("moved", [])})
    report = {"tables_sha256": sha, "engine": engine, "cluster": a.cluster, "at": time.time(), "chain_sha": chain.prev,
              "restarts_granted": bool(getattr(a, "restarts", False)),
              "moved": moved,
              "together": sorted({tuple(sorted(wire(x) for x in pr)) for pr in res.get("together", [])}),
              "moved_nothing": sorted({wire(r["lever"]) for r in res.get("screened", [])} - set(moved)),
              "not_screened": not_screened, "result": res}
    report["mac"] = guard.mac(key, canonical(report))
    (out / COMMISSIONED).write_text(json.dumps(report, indent=1) + "\n")
    print(f"commission: {len(knobs)} wires screened on the live body, {len(moved)} moved it alone, "
          f"{len(report['together'])} pairs help each other, "
          f"{len(not_screened)} not screened{'; ' + res['stopped'] if res.get('stopped') else ''}")
    return 3 if res.get("hand_back_refused") else 0   # a value of Omni's left in the system: the operator must act


# the six-state organ (the twenty-fourth stamp): the engine's Kubernetes governor (omni_controller/controller.py, the
# Governor of omnicompass/adapter.py over the six-state core omnicompass/core.py) takes an autoscaler whose pod-count
# wires commissioning proved move the live body; the operator's signature names each autoscaler it may write
ORGAN_HPA_TYPE = "sensed horizontalpodautoscalers.autoscaling"
ORGAN_FIELDS = ("spec.minReplicas", "spec.maxReplicas")
ORGAN_NAME = re.compile(r"^[a-z0-9]([-a-z0-9.]*[a-z0-9])?/[a-z0-9]([-a-z0-9.]*[a-z0-9])?$")


def organ_covered(wires, muscles):
    """The signed wires the organ takes over from the ladder brain: an autoscaler's floor and ceiling of copies."""
    return sorted(m for m, w in wires.items() if m in muscles and w.get("object") == ORGAN_HPA_TYPE
                  and w.get("field") in ORGAN_FIELDS)


def organ_grant(com, covered):
    """{"k8s": [namespace/name, ...]}: each live autoscaler on which a covered wire moved the body in commissioning, by the
    report's own measurements (every repeat read, the 95% interval of work or cost clear of zero the right way)."""
    hpas = set()
    for r in (com.get("result") or {}).get("screened", []):
        lever = r.get("lever", "")
        if "@" not in lever or lever.split("@", 1)[0] not in covered:
            continue
        if r.get("refused") or not r.get("moved") or r.get("missing", 1) != 0 or (r.get("repeats") or 0) < 2:
            continue
        if any(iv and len(iv) == 3 and (iv[1] > 0.0 or iv[2] < 0.0) for iv in (r.get("work"), r.get("cost"))):
            name = lever.split("@", 1)[1]
            if ORGAN_NAME.fullmatch(name):
                hpas.add(name)
    return {"k8s": sorted(hpas)} if hpas else {}


def organs_text(organs):
    return ";".join(f"{k}=" + ",".join(sorted(v)) for k, v in sorted(organs.items()) if v)


def organs_problem(organs, covered):
    """Why a signature's organ grant cannot be read, or "": only the Kubernetes organ, each autoscaler named once as
    namespace/name, and only beside a signed floor or ceiling of copies it takes over."""
    if not isinstance(organs, dict) or set(organs) - {"k8s"}:
        return "the organ grant is malformed"
    names = organs.get("k8s", [])
    if not isinstance(names, list) or not all(isinstance(x, str) and ORGAN_NAME.fullmatch(x) for x in names) \
            or len(set(names)) != len(names):
        return "the organ grant is malformed"
    if names and not covered:
        return "an organ grant with no signed floor or ceiling of copies under it"
    return ""


def sign_text(cluster, not_after, sha, muscles, joint=(), organs=None):
    """The text the arming key signs: the first form while no joint wire is signed, the second (joint wires appended)
    otherwise, so a joint wire added to or taken from a signed file breaks its signature; an organ grant is appended
    after them (the twenty-fourth stamp), so an autoscaler added to or taken from it breaks the signature too."""
    text = f"omni-v28-sensed:v1:{cluster}:{not_after}:{sha}:" + ",".join(sorted(muscles))
    if joint:
        text = text.replace(":v1:", ":v2:", 1) + ":" + joint_text(joint)
    if organs and organs_text(organs):
        text += ":organs:" + organs_text(organs)
    return text


def sign(a):
    from omni_v28 import guard
    out = Path(a.out)
    tried = json.loads((out / TRIED).read_text())
    sha = tables_sha(out)
    if tried["tables_sha256"] != sha:
        raise SystemExit("sign: the sensed tables changed after they were tried; try them again first")
    muscles = [m["muscle_id"] for m in tried["muscles"] if m.get("result") == "passed"]
    if not (out / COMMISSIONED).exists():         # the outside audit's finding 6: commissioning is not optional
        raise SystemExit("sign: the wires have not been commissioned on the live body; commission them first "
                         "(tools/selfwire_v28.py commission): only wires that move the body are signed")
    key = guard.read_key(a.key)
    com = json.loads((out / COMMISSIONED).read_text())
    why = commission_problems(out, com, key, a.cluster)
    if why:
        raise SystemExit("sign: the commissioning evidence does not hold: " + "; ".join(why[:6]))
    singles, pairs = proven(com)
    keep = singles | {m for pr in pairs for m in pr}     # a pair that helps only together is signed as a pair
    if True:
        left = sorted(set(muscles) - keep)
        muscles = [m for m in muscles if m in keep]
        print(f"sign: {len(left)} wires that passed the dry-run moved nothing on the live body (or were not screened): "
              f"left native")
    joint = [g for g in joint_of(com) if all(m in muscles for m, _ in g)]   # pairs proven only together: moved as one
    with (out / WIRES).open() as f:
        wires = {w["muscle_id"]: w for w in csv.DictReader(f)}
    covered = organ_covered(wires, muscles)
    organs = {} if getattr(a, "no_organs", False) else organ_grant(com, covered)
    not_after = int(time.time() + min(a.hours, 24) * 3600)
    text = sign_text(a.cluster, not_after, sha, muscles, joint, organs)
    (out / SIGNED).write_text(json.dumps({"cluster": a.cluster, "not_after": not_after, "tables_sha256": sha,
                                          "muscles": sorted(muscles), "joint": joint, "organs": organs,
                                          "mac": guard.mac(key, text)}, indent=1) + "\n")
    print(f"sign: {len(muscles)} sensed muscles signed for {a.cluster} until {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(not_after))}"
          + (f"; {len(joint)} pair(s) of them governed together, as one muscle" if joint else ""))
    if organs:
        print(f"sign: the six-state Kubernetes organ signed onto {len(organs['k8s'])} autoscaler(s) "
              f"({', '.join(organs['k8s'])}): their copies and processor target, under the brain's switch")
    return 0


def signed_full(out, key, cluster, now=None):
    """(muscles, joint wires, organ grant, why): the sensed muscles the operator signed for this cluster, the pairs among
    them to be moved as one and the autoscalers given to the six-state organ, if SENSED_SIGNED.json verifies with the
    arming key, matches the sensed tables byte for byte and is in date; else nothing and the reason."""
    from omni_v28 import guard
    out = Path(out)
    p = out / SIGNED
    if not p.exists():
        return set(), [], {}, "no signature: the sensed wires are watched, never written"
    s = json.loads(p.read_text())
    if s.get("cluster") != cluster:
        return set(), [], {}, f"signed for another cluster ({s.get('cluster')})"
    if (now or time.time()) > s.get("not_after", 0):
        return set(), [], {}, "the signature has expired"
    if s.get("tables_sha256") != tables_sha(out):
        return set(), [], {}, "the sensed tables differ from what was signed"
    joint = s.get("joint", [])
    why = joint_problem(joint, s.get("muscles", []))
    if why:
        return set(), [], {}, why
    organs = s.get("organs", {})
    with (out / WIRES).open() as f:
        wires = {w["muscle_id"]: w for w in csv.DictReader(f)}
    why = organs_problem(organs, organ_covered(wires, set(s.get("muscles", []))))
    if why:
        return set(), [], {}, why
    text = sign_text(cluster, s["not_after"], s["tables_sha256"], s["muscles"], joint, organs)
    if not hmac.compare_digest(guard.mac(key, text), s.get("mac", "")):
        return set(), [], {}, "the signature does not verify with the arming key"
    return set(s["muscles"]), joint, {k: list(v) for k, v in organs.items() if v}, ""


def signed(out, key, cluster, now=None):
    """(muscles, joint wires, why): signed_full without the organ grant."""
    ok, joint, _, why = signed_full(out, key, cluster, now)
    return ok, joint, why


def signed_muscles(out, key, cluster, now=None):
    """The sensed muscles the operator signed (signed above), and the reason when none."""
    ok, _, why = signed(out, key, cluster, now)
    return ok, why


def main():
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted():
        print(N.NOTICE)
        return 0
    N.announce("omni-v28 self-wiring")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sense")
    p.add_argument("--kubectl", default="kubectl")
    p.add_argument("--out", required=True)
    p.add_argument("--manuals", help="programs' own manuals, NAMESPACE_NAME_CONTAINER.txt, where a pod cannot be asked")
    p.add_argument("--blind", action="store_true", help="hide the organism's tables: everything on the body is sensed")
    p = sub.add_parser("try")
    p.add_argument("--kubectl", default="kubectl")
    p.add_argument("--out", required=True)
    p = sub.add_parser("commission")
    p.add_argument("--kubectl", default="kubectl")
    p.add_argument("--out", required=True)
    p.add_argument("--key", required=True, help="the operator's arming key file: commissioning writes live, so it is armed")
    p.add_argument("--cluster", required=True, help="the cluster this runs on (the signature must name the same)")
    p.add_argument("--feed", required=True, help="the governor's feed CSV (work and cost every tick)")
    p.add_argument("--window", type=float, default=60.0)
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--pairs", type=int, default=4)
    p.add_argument("--cost", default="nodes")
    p.add_argument("--restarts", action="store_true", help="grant restarts: start-up settings (a container's flags and "
                   "environment) are tried, each try rolling the workload's pods out, and settings in settings files (a "
                   "program may restart when its file changes); without it they stay native")
    p.add_argument("--budget", type=float, default=None, help="seconds: no new try begins after this; every try begun "
                   "runs to its end and hands back (a run given a fixed time is never cut off mid-try)")
    p.add_argument("--rollout", type=int, default=300, help="seconds a rollout may take before the try is refused")
    p.add_argument("--settle", type=float, default=15.0, help="seconds after a rollout before the body is measured")
    p.add_argument("--doc-settle", type=float, default=90.0, help="seconds after a settings document is written before "
                   "the body is measured (a mounted file reaches the pods within about a minute)")
    p = sub.add_parser("sign")
    p.add_argument("--out", required=True)
    p.add_argument("--key", required=True, help="the operator's arming key file (the AI never holds it)")
    p.add_argument("--cluster", required=True)
    p.add_argument("--hours", type=float, default=24.0)
    p.add_argument("--no-organs", action="store_true", help="sign the wires only: no autoscaler given to the six-state "
                   "Kubernetes organ")
    a = ap.parse_args()
    return {"sense": sense, "try": try_, "commission": commission, "sign": sign}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
