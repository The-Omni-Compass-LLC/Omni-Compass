# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Does the Prometheus reader give the governor the same readings the plant gave? Row for row, by the clock.

  python3 tools/feed_prom_v28_check.py --plant RUN/ticks.csv --plant-apps RUN/apps.csv --plant-t0 T0 --feed FEED_DIR
                                       --out REPORT.json

The plant (the test stack's modelled load, class S) writes its own ticks.csv and apps.csv and serves the same gauges at
/metrics; a real Prometheus scrapes them every 5 s; tools/feed_prom_v28.py reads them back from the Prometheus into
FEED_DIR. Each reader tick is placed on the clock (feed_start.json + t) and set against the plant's rows of the last
15 s (t0 + t): a scrape every 5 s and a tick every 5 s put the newest gauge one to two ticks behind. A reading agrees
when it equals one of those rows to its written precision (p95 0.1 ms, failed share 1e-5, machines and pending pods
exactly, power 1 W, each application's served work 1 millicore, its p95 0.1 ms, its failed share 1e-5). Every reader
tick is counted; none is dropped. Also counted: how far behind the plant the reader ran (in ticks).
"""
from __future__ import annotations

import argparse
import bisect
import csv
import json
import sys
from pathlib import Path

TOL = {"p95_ms": 0.051, "fail": 1.1e-5, "nodes": 0.0, "pending": 0.0, "power_w": 1.01}
TOL_APP = {"served_m": 1.01, "p95_ms": 0.051, "fail": 1.1e-5}
WINDOW_S = 15.0


def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plant", required=True)
    ap.add_argument("--plant-apps", required=True)
    ap.add_argument("--plant-t0", type=float, required=True)
    ap.add_argument("--feed", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    feed = Path(a.feed)
    f0 = json.loads((feed / "feed_start.json").read_text())["unix_time"]
    plant = [(a.plant_t0 + float(r["t"]), r) for r in rows(a.plant)]
    plant.sort(key=lambda x: x[0])
    clock = [u for u, _ in plant]
    papps = {}
    for r in rows(a.plant_apps):
        papps.setdefault(r["t"], {})[r["app"]] = r
    fapps = {}
    for r in rows(feed / "apps.csv"):
        fapps.setdefault(r["t"], {})[r["app"]] = r
    keys = list(TOL)
    agree = {k: 0 for k in keys}
    agree_app = {k: 0 for k in TOL_APP}
    app_n = 0
    lag = {}
    n = all_agree = unmatched = 0
    misses = []
    for r in rows(feed / "ticks.csv"):
        n += 1
        u = f0 + float(r["t"])
        hi = bisect.bisect_right(clock, u)
        lo = bisect.bisect_left(clock, u - WINDOW_S)
        cand = plant[lo:hi]
        if not cand:
            unmatched += 1
            misses.append({"feed_t": r["t"], "why": "no plant row in the 15 s before it"})
            continue
        ok_all = True
        best = None
        for k in keys:
            hit = any(abs(float(r[k]) - float(p[k])) <= TOL[k] for _, p in cand)
            agree[k] += hit
            ok_all &= hit
        for back, (_, p) in enumerate(reversed(cand)):
            if all(abs(float(r[k]) - float(p[k])) <= TOL[k] for k in keys):
                best = back
                break
        lag[str(best) if best is not None else "none"] = lag.get(str(best) if best is not None else "none", 0) + 1
        all_agree += ok_all
        if not ok_all and len(misses) < 20:
            misses.append({"feed": {k: r[k] for k in keys}, "plant_last": {k: cand[-1][1][k] for k in keys}})
        fa = fapps.get(r["t"], {})
        for app, fr in sorted(fa.items()):
            app_n += 1
            for k in TOL_APP:
                agree_app[k] += any(abs(float(fr[k]) - float(papps.get(p["t"], {}).get(app, {}).get(k, "nan")))
                                    <= TOL_APP[k] for _, p in cand if app in papps.get(p["t"], {}))
    report = {
        "reader ticks": n,
        "reader ticks with no plant row in the 15 s before": unmatched,
        "reader ticks where every body reading agrees": all_agree,
        "agree, each body reading": agree,
        "application rows": app_n,
        "agree, each application reading": agree_app,
        "ticks behind the plant (0 = its newest row)": lag,
        "first misses (at most 20)": misses,
        "tolerance": {"body": TOL, "application": TOL_APP, "window_s": WINDOW_S},
    }
    report["all agree"] = (n > 0 and unmatched == 0 and all_agree == n and all(v == app_n for v in agree_app.values()))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: report[k] for k in ("reader ticks", "reader ticks where every body reading agrees",
                                             "application rows", "agree, each application reading",
                                             "ticks behind the plant (0 = its newest row)", "all agree")}))
    return 0 if report["all agree"] else 1


if __name__ == "__main__":
    sys.exit(main())
