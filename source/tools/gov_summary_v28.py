#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""What the governor did in one arm, from its own records, as lines for a run's log (the run's files may not be
reachable where the result is read; its log always is).

  python3 tools/gov_summary_v28.py STATE_DIR [--top N]

Reads STATE_DIR/summary.json, commission.json, writes.jsonl and handbacks.jsonl (both governors write them) and prints:
the settings governed, the commissioning's results, the writes made and refused, the hand-backs, and per muscle the
writes, the deepest step each way and where it ended (the muscles written most first). Changes nothing.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path


def load_jsonl(p):
    out = []
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("state")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    st = Path(a.state)
    if not st.exists():
        print(f"[governor] no state at {st}")
        return 0
    summ = json.loads((st / "summary.json").read_text()) if (st / "summary.json").exists() else {}
    com = json.loads((st / "commission.json").read_text()) if (st / "commission.json").exists() else []
    writes = load_jsonl(st / "writes.jsonl")
    hbs = load_jsonl(st / "handbacks.jsonl")
    res = collections.Counter(r.get("result", "?") for r in com)
    barred = sum(1 for r in com if r.get("barred"))
    ok = sum(1 for w in writes if w.get("ok"))
    print(f"[governor] mode {summ.get('mode', '?')}: {summ.get('muscles', '?')} muscles, {summ.get('settings', '?')} settings; "
          f"commissioning {dict(res)}, {barred} with a way barred; writes {ok} done, {len(writes) - ok} refused; "
          f"{len(hbs)} hand-backs; events {summ.get('events', {})}")
    per = collections.defaultdict(lambda: {"n": 0, "refused": 0, "more": 0, "less": 0, "last": 0, "first_t": None})
    for w in writes:
        m = per[w.get("muscle_id", "?")]
        m["n"] += 1
        m["refused"] += 0 if w.get("ok") else 1
        d = int(w.get("depth", 0) or 0)
        m["more"] = max(m["more"], d)
        m["less"] = max(m["less"], -d)
        m["last"] = d
    depths = summ.get("depths", {})
    rows = sorted(per.items(), key=lambda kv: -kv[1]["n"])
    print(f"[governor] {len(per)} muscles written; the {min(a.top, len(rows))} written most (writes, refused, deepest "
          f"toward more, toward less, last step, the brain's depth at the end):")
    for mid, m in rows[:a.top]:
        print(f"[governor]   {mid}: {m['n']} writes, {m['refused']} refused, more {m['more']}, less {m['less']}, "
              f"last {m['last']}, end {depths.get(mid, 0)}")
    refused = collections.Counter(w.get("error", "")[:120] for w in writes if not w.get("ok"))
    for why, n in refused.most_common(5):
        print(f"[governor] refused {n}x: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
