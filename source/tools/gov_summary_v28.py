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
import math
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
    t0 = None
    run = st.parent / "RUN.json"
    if run.exists():
        try:
            t0 = float(json.loads(run.read_text()).get("t0"))
        except (ValueError, TypeError):
            t0 = None
    if writes and t0 is not None:
        ts = [float(w["t"]) for w in writes if isinstance(w.get("t"), (int, float))]
        if ts:
            print(f"[governor] the brain's writes from {mmss(min(ts) - t0)} to {mmss(max(ts) - t0)} of the day")
    software_digest(st, com, writes)
    for organ in sorted(st.glob("organ_*")):
        organ_digest(organ, t0)
    log = st.parent / "omni.log"
    if log.exists():
        tail = [x for x in log.read_text(encoding="utf-8", errors="replace").splitlines()
                if any(k in x for k in ("handback", "organs", "guard", "error", "stopped", "killed"))]
        for x in tail[-6:]:
            print(f"[governor] log: {x[:200]}")
    return 0


def software_digest(st, com, writes):
    """Per software the governor found by itself: the settings it read, its muscles' commissioning, the settings left
    native and why, and the writes it made (v28/wires_v28.csv names each muscle's software)."""
    import csv  # noqa: PLC0415
    root = Path(__file__).resolve().parents[1]
    soft = {}
    with (root / "v28" / "wires_v28.csv").open(newline="") as f:
        for w in csv.DictReader(f):
            soft[w["muscle_id"]] = w["body"] if w["group"] == "manager setting" else (
                "hpa" if w["object"].startswith("HorizontalPodAutoscaler") else "keda")
    snap = json.loads((st / "snapshot.json").read_text()) if (st / "snapshot.json").exists() else {}
    rows = collections.defaultdict(lambda: {"settings": 0, "muscles": set(), "passed": 0, "refused": 0, "read only": 0,
                                            "native": 0, "writes": 0})
    for e in snap.get("entries", []):
        r = rows[soft.get(e["muscle_id"], "?")]
        r["settings"] += 1
        r["muscles"].add(e["muscle_id"])
    for m, _why in snap.get("refused", []) if isinstance(snap.get("refused"), list) and snap.get("refused") and \
            isinstance(snap["refused"][0], list) else [(x.get("muscle_id"), x.get("why")) for x in snap.get("refused", [])]:
        rows[soft.get(m, "?")]["native"] += 1
    for c in com:
        rows[soft.get(c.get("muscle_id"), "?")][c.get("result", "?") if c.get("result") in ("passed", "refused", "read only")
                                                 else "refused"] += 1
    for w in writes:
        if w.get("ok"):
            rows[soft.get(w.get("muscle_id"), "?")]["writes"] += 1
    if not rows:
        return
    print(f"[governor] found by itself and wired, {len(rows)} software (settings read, muscles; commissioning passed / "
          f"refused / read only; left native; writes):")
    for k in sorted(rows, key=lambda x: (-rows[x]["settings"], x)):
        r = rows[k]
        print(f"[governor]   {k}: {r['settings']} settings, {len(r['muscles'])} muscles; {r['passed']} / {r['refused']} / "
              f"{r['read only']}; {r['native']} native; {r['writes']} writes")


def mmss(s):
    s = int(round(s))
    return f"{'-' if s < 0 else ''}{abs(s) // 60}:{abs(s) % 60:02d}"


def organ_digest(d, t0):
    """The proven governors run inside (omni_v28/organs.py): the replica organ's own audit (omni_controller/controller.py),
    digested: its decisions, the response time it read, the machines it asked for, its HPA targets and how long they
    stood below the operator's own."""
    recs = load_jsonl(d / "audit.jsonl")
    name = d.name.replace("organ_", "")
    if not recs:
        print(f"[organ {name}] no audit")
        return
    times = [float(r["time"]) for r in recs if isinstance(r.get("time"), (int, float))]
    t_ref = t0 if t0 is not None else (min(times) if times else 0.0)
    t_end = max(times) if times else t_ref
    dec = [r for r in recs if isinstance(r.get("decision"), dict)]
    if dec:
        dd = [r["decision"] for r in dec]
        breach = sum(1 for x in dd if x.get("slo_clean") is False)
        obs = [int(x.get("nodes_observed", 0) or 0) for x in dd]
        rec = [int(x.get("nodes_recommended", 0) or 0) for x in dd]
        above = sum(1 for o, r in zip(obs, rec) if r > o)
        p95 = [float(x["latency_p95_ms"]) for x in dd if isinstance(x.get("latency_p95_ms"), (int, float))
               and math.isfinite(x["latency_p95_ms"])]
        latency = f"{min(p95):.0f}-{max(p95):.0f} ms" if p95 else "unavailable"
        first_breach = next((float(r.get("time", t_ref)) for r in dec if r["decision"].get("slo_clean") is False), None)
        print(f"[organ {name}] {len(dd)} decisions; response-time guard not clear in {breach} "
              f"(first at {mmss(first_breach - t_ref) if first_breach else '-'}); response time read "
              f"{latency} ({len(p95)}/{len(dd)} numeric readings); machines seen {min(obs)}-{max(obs)}, asked "
              f"{min(rec)}-{max(rec)}, more than seen in {above} decisions")
    # every HPA's target through the day: the operator's own (recorded before the first write) and each write after
    orig, cur, since, below_s, writes = {}, {}, {}, collections.Counter(), collections.Counter()
    first_last = {}
    machines = collections.defaultdict(list)
    for r in recs:
        w, t = r.get("write"), float(r.get("time", t_ref) or t_ref)
        if not isinstance(w, list):
            continue
        why = str(r.get("why", ""))
        if any("node_lever" in str(x) for x in w):
            try:
                machines[why[:60]].append(int(w[-1]))
            except ValueError:
                pass
            continue
        if len(w) > 6 and w[1] == "annotate" and w[2] == "hpa":
            key = f"{w[5]}/{w[3]}" if w[4] == "-n" else w[3]
            for x in w:
                if "=" in x and not x.startswith("-"):
                    try:
                        orig.setdefault(key, int(x.split("=", 1)[1]))
                    except ValueError:
                        pass
        if len(w) > 8 and w[1] == "patch" and w[2] == "hpa" and "averageUtilization" in w[-1]:
            key = f"{w[5]}/{w[3]}" if w[4] == "-n" else w[3]
            try:
                val = int(json.loads(w[-1])[0]["value"])
            except (ValueError, KeyError, IndexError, TypeError):
                continue
            o = orig.get(key)
            if key in cur and o is not None and cur[key] < o:
                below_s[key] += t - since[key]
            cur[key], since[key] = val, t
            label = f"{val}% ({why[:60]})"
            writes[label] += 1
            fl = first_last.setdefault(label, [t, t])
            fl[0], fl[1] = min(fl[0], t), max(fl[1], t)
    for key, val in cur.items():
        o = orig.get(key)
        if o is not None and val < o:
            below_s[key] += t_end - since[key]
    for label, n in writes.most_common(8):
        a, b = first_last[label]
        print(f"[organ {name}] HPA target {label}: {n} writes, {mmss(a - t_ref)} to {mmss(b - t_ref)}")
    if below_s:
        span = max(1.0, t_end - t_ref)
        tot = sum(below_s.values())
        print(f"[organ {name}] HPAs held below their own target: {len(below_s)}; on average {tot / len(below_s) / 60:.1f} "
              f"min each ({tot / (len(orig) or 1) / span:.0%} of the day across all {len(orig)} written)")
    for why, v in machines.items():
        print(f"[organ {name}] machines '{why}': {len(v)} writes, {min(v)}-{max(v)}")
    kinds = collections.Counter(k for r in recs for k in r if k not in ("time", "write", "why", "dry_run", "decision"))
    print(f"[organ {name}] other records {dict(kinds.most_common(10))}")


if __name__ == "__main__":
    sys.exit(main())
