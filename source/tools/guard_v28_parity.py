#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The guard's twins judge the same attacks the same way: omni_v28/guard.py against cpp/v28/guard.hpp (omni_guard).

  python3 tools/guard_v28_parity.py --binary BUILD/omni_guard [--cases 3000] [--out FILE]

Arming tokens issued and then forged, re-keyed, moved to another cluster, stretched, shortened, replayed or garbled, each
verified by both at a drawn time; HMACs over drawn keys (longer than a block among them) and messages; readings with
drawn values (negative, non-finite, words, out of range); an audit chain written by the Python twin and then edited,
cut or extended, verified by both; the seal of this checkout's tables and of a tampered copy. Every answer must match.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28 import guard as G  # noqa: E402

NOW = 1_800_000_000


def cases(n: int, rng: random.Random, tmp: Path) -> list:
    out = []
    hexd = "0123456789abcdef"
    for k in range(n):
        key = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(rng.choice([32, 40, 64, 65, 100])))
        cl = rng.choice(["prod-1", "prod-2", "lab"])
        nonce = "".join(rng.choice(hexd) for _ in range(rng.choice([8, 16, 24])))
        t = NOW + rng.choice([-10, 60, 3600, 23 * 3600, 25 * 3600])
        tok = G.issue(key.encode(), cl, t, nonce)
        m = rng.randrange(8)
        if m == 1:
            tok = tok[:-1] + ("0" if tok[-1] != "0" else "1")
        elif m == 2:
            key2 = key[::-1]
            tok = G.issue(key2.encode(), cl, t, nonce)
        elif m == 3:
            parts = tok.split(":"); parts[4] = str(t + 7200); tok = ":".join(parts)
        elif m == 4:
            tok = tok.replace("auto", "watch")
        elif m == 5:
            tok = "omni-v28-arm:v2" + tok[len("omni-v28-arm:v1"):]
        elif m == 6:
            tok = "garbage:" + tok
        used = [nonce] if rng.random() < 0.15 else []
        out.append({"op": "verify", "token": tok, "key": key, "cluster": rng.choice(["prod-1", cl]),
                    "now": NOW + rng.choice([0, 30]), "used": used})
    for k in range(n // 4):
        key = "".join(rng.choice("xyz0123") for _ in range(rng.choice([1, 32, 64, 65, 200])))
        msg = "".join(rng.choice("abc:{}\"\t ") for _ in range(rng.randrange(0, 300)))
        out.append({"op": "hmac", "key": key, "msg": msg})
    fields = ["step", "p95_ms", "fail", "nodes", "schedulable", "alloc_m", "use_m", "power_w", "pending", "pods", "writes",
              "jobs", "price_h"]
    for k in range(n):
        tick = [["t", str(rng.randrange(1000))]]
        clean = rng.random() < 0.3                   # readings that pass the other checks, so the two work meters decide
        for f in fields:
            v = rng.choice([str(rng.randrange(0, 100)), str(rng.uniform(0, 1)), "-1", "nan", "inf", "x", "1e9",
                            str(rng.randrange(0, 20))])
            if clean:
                v = {"fail": "0.01", "schedulable": "0", "p95_ms": "120"}.get(f, str(rng.randrange(0, 100)))
            tick.append([f, v])
        if rng.random() < 0.6:                       # the eighteenth stamp's two meters of work, near, at and past a tenth
            w = rng.choice([0.0, 1.0, 100.0, 12345.678, -3.0])
            tick.append(["work", repr(w)])
            if rng.random() < 0.9:
                tick.append(["work_check", repr(w * rng.choice([1.0, 0.95, 0.9, 0.899, 1.1, 1.12, 0.5, 0.0]))])
        out.append({"op": "sane", "tick": tick})
    # an audit chain, then edited, cut and extended
    key = "k" * 40
    p = tmp / "chain.jsonl"
    c = G.Chain(p, key.encode())
    for k in range(20):
        c.append({"t": k, "write": f"V28-{k:04d}", "to": k})
    good = p.read_text().splitlines()
    variants = {"good": good, "edited": good[:7] + [good[7].replace('"to":7', '"to":70')] + good[8:],
                "cut": good[:5] + good[6:], "extended": good + ['{"prev":"' + "0" * 64 + '","t":99}\t-'],
                "unsigned": [ln.rsplit("\t", 1)[0] for ln in good]}
    for name, lines in variants.items():
        q = tmp / f"chain-{name}.jsonl"
        q.write_text("\n".join(lines) + "\n")
        out.append({"op": "chain_verify", "path": str(q), "key": key})
        out.append({"op": "chain_verify", "path": str(q), "key": None})
    # the seal, of this checkout and of a tampered copy
    out.append({"op": "seal", "root": str(ROOT), "fingerprint": str(ROOT / "OMNI_V28.json")})
    d = tmp / "copy"
    for rel in G.SEALED:
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, d / rel)
    (d / "v28" / "wire_objects_v28.csv").write_text((ROOT / "v28" / "wire_objects_v28.csv").read_text() + "x,,,,,,,\n")
    (d / "v28" / "discovery_v28.csv").unlink()
    out.append({"op": "seal", "root": str(d), "fingerprint": str(ROOT / "OMNI_V28.json")})
    return out


def python(q: dict) -> dict:
    op = q["op"]
    if op == "verify":
        ok, why = G.verify(q["token"], q["key"].encode(), q["cluster"], q["now"], set(q["used"]))
        return {"ok": ok, "why": why}
    if op == "hmac":
        return {"mac": G.mac(q["key"].encode(), q["msg"])}
    if op == "sane":
        return {"why": G.sane_tick(dict(q["tick"]))}
    if op == "chain_verify":
        r = G.verify_chain(Path(q["path"]), q["key"].encode() if q["key"] is not None else None)
        return {"ok": r[0], "line": r[1], "why": r[2] if len(r) > 2 else ""}
    if op == "seal":
        return {"bad": [list(x) for x in G.seal_check(Path(q["root"]), Path(q["fingerprint"]))]}
    raise ValueError(op)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--binary", required=True)
    ap.add_argument("--cases", type=int, default=3000)
    ap.add_argument("--out")
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp())
    qs = cases(a.cases, random.Random(20261225), tmp)
    r = subprocess.run([a.binary], input="".join(json.dumps(q) + "\n" for q in qs), capture_output=True, text=True, check=True)
    cpp = [json.loads(x) for x in r.stdout.splitlines()]
    diff = [(q, python(q), c) for q, c in zip(qs, cpp) if python(q) != c]
    by = {}
    for q in qs:
        by[q["op"]] = by.get(q["op"], 0) + 1
    refused = sum(1 for q in qs if q["op"] == "verify" and not python(q)["ok"])
    doc = {"cases": len(qs), "by kind": by, "identical": len(qs) - len(diff) if len(cpp) == len(qs) else 0,
           "tokens refused": refused, "first differences": [[q, p, c] for q, p, c in diff[:3]]}
    if a.out:
        Path(a.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(f"guard parity: {doc['identical']} of {len(qs)} identical ({by}); {refused} of {by.get('verify', 0)} arming "
          "tokens refused by both")
    for q, p, c in diff[:3]:
        print("  differs:", json.dumps(q)[:200], p, c)
    return 0 if not diff and len(cpp) == len(qs) else 1


if __name__ == "__main__":
    sys.exit(main())
