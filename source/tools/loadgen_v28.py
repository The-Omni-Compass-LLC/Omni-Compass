#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""A stepped HTTP load and its own meter: every second, the requests answered, the requests failed and the 95th
percentile of the answered ones' response times, written as one JSON line. A harness for the live self-wiring test
(tools/e2e_selfwire_v28.py); it decides nothing.

  python3 tools/loadgen_v28.py --url http://127.0.0.1:30080/ --steps 10,20,30,20,30,40 --step-s 120 --out stats.jsonl
"""
from __future__ import annotations

import argparse
import json
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--url", required=True)
    ap.add_argument("--steps", default="10,20,30,20,30,40", help="requests a second, one step after another, repeated")
    ap.add_argument("--step-s", type=float, default=120.0)
    ap.add_argument("--threads", type=int, default=128)
    ap.add_argument("--timeout", type=float, default=5.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    steps = [float(x) for x in a.steps.split(",")]
    lock = threading.Lock()
    buckets = {}                                          # second -> [ok, fail, latencies]

    def one():
        t0 = time.time()
        ok = False
        try:
            with urllib.request.urlopen(a.url, timeout=a.timeout) as r:
                r.read()
                ok = 200 <= r.status < 300
        except Exception:                                  # noqa: BLE001  (a failed request is counted, never dropped)
            ok = False
        t1 = time.time()
        with lock:
            b = buckets.setdefault(int(t1), [0, 0, []])
            if ok:
                b[0] += 1
                b[2].append(1000.0 * (t1 - t0))
            else:
                b[1] += 1

    def writer():
        done = int(time.time())
        with open(a.out, "a") as f:
            while True:
                time.sleep(1.0)
                edge = int(time.time()) - a.timeout - 2           # a second is closed once no request can still land in it
                while done < edge:
                    with lock:
                        ok, fail, lat = buckets.pop(done, [0, 0, []])
                    lat.sort()
                    p95 = lat[min(len(lat) - 1, int(0.95 * len(lat)))] if lat else 0.0
                    f.write(json.dumps({"t": done, "ok": ok, "fail": fail, "p95_ms": round(p95, 2)}) + "\n")
                    f.flush()
                    done += 1

    threading.Thread(target=writer, daemon=True).start()
    pool = ThreadPoolExecutor(max_workers=a.threads)
    t0 = time.time()
    while True:
        rate = steps[int((time.time() - t0) // a.step_s) % len(steps)]
        start = time.time()
        n = max(0, int(round(rate)))
        for i in range(n):
            pool.submit(one)
            time.sleep(max(0.0, (start + (i + 1) / max(1, n)) - time.time()))
        time.sleep(max(0.0, start + 1.0 - time.time()))


if __name__ == "__main__":
    main()
