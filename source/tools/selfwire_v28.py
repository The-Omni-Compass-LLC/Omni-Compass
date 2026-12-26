#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring: Omni-Compass sits on a body, feels everything under it, and wires what it can move.

  python3 tools/selfwire_v28.py sense --kubectl K --out DIR [--manuals FOLDER]
  python3 tools/selfwire_v28.py try   --kubectl K --out DIR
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
sign   the operator, with the key only the operator holds (the key that arms Omni-Compass, omni_v28/guard.py), signs the
       wires that passed: DIR/SENSED_SIGNED.json names the cluster, an expiry (at most 24 hours), the SHA-256 of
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


def sign_text(cluster, not_after, sha, muscles):
    return f"omni-v28-sensed:v1:{cluster}:{not_after}:{sha}:" + ",".join(sorted(muscles))


def sign(a):
    from omni_v28 import guard
    out = Path(a.out)
    tried = json.loads((out / TRIED).read_text())
    sha = tables_sha(out)
    if tried["tables_sha256"] != sha:
        raise SystemExit("sign: the sensed tables changed after they were tried; try them again first")
    muscles = [m["muscle_id"] for m in tried["muscles"] if m.get("result") == "passed"]
    not_after = int(time.time() + min(a.hours, 24) * 3600)
    key = guard.read_key(a.key)
    text = sign_text(a.cluster, not_after, sha, muscles)
    (out / SIGNED).write_text(json.dumps({"cluster": a.cluster, "not_after": not_after, "tables_sha256": sha,
                                          "muscles": sorted(muscles), "mac": guard.mac(key, text)}, indent=1) + "\n")
    print(f"sign: {len(muscles)} sensed muscles signed for {a.cluster} until {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(not_after))}")
    return 0


def signed_muscles(out, key, cluster, now=None):
    """The sensed muscles the operator signed for this cluster, if SENSED_SIGNED.json verifies with the arming key, matches
    the sensed tables byte for byte and is in date; else an empty set and the reason."""
    from omni_v28 import guard
    out = Path(out)
    p = out / SIGNED
    if not p.exists():
        return set(), "no signature: the sensed wires are watched, never written"
    s = json.loads(p.read_text())
    if s.get("cluster") != cluster:
        return set(), f"signed for another cluster ({s.get('cluster')})"
    if (now or time.time()) > s.get("not_after", 0):
        return set(), "the signature has expired"
    if s.get("tables_sha256") != tables_sha(out):
        return set(), "the sensed tables differ from what was signed"
    text = sign_text(cluster, s["not_after"], s["tables_sha256"], s["muscles"])
    if not hmac.compare_digest(guard.mac(key, text), s.get("mac", "")):
        return set(), "the signature does not verify with the arming key"
    return set(s["muscles"]), ""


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
    p = sub.add_parser("sign")
    p.add_argument("--out", required=True)
    p.add_argument("--key", required=True, help="the operator's arming key file (the AI never holds it)")
    p.add_argument("--cluster", required=True)
    p.add_argument("--hours", type=float, default=24.0)
    a = ap.parse_args()
    return {"sense": sense, "try": try_, "sign": sign}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
