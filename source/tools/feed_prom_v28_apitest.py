# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Prometheus reader against set answers: every reading it writes, exactly; every reading it must refuse, refused.

  python3 tools/feed_prom_v28_apitest.py [--out results/organism_v28/live_prom/READER_API_TEST.json]

A local HTTP server answers the Prometheus HTTP API (/api/v1/query) with values this test sets, case by case, and
tools/feed_prom_v28.py reads it for a few ticks. The live stacks never left a failed share of 0 nor moved the 95th
percentile much, so the values a live day did not reach are checked here:

  a  every reading present, a failed share of 0.0375, three applications   each written to its precision
  b  the body's readings split over several series                         summed
  c  a required reading empty (no series)                                  no tick
  d  a required reading NaN or infinite                                    no tick
  e  the server answers status "error", or HTTP 500                        no tick
  f  the server does not answer within the reader's 5 s                    no tick
  g  no power reading (no Kepler)                                          the tick written, power 0
  h  an application series without the application label                  left out; the others written
  i  no work reading (no app_served)                                       the tick written; counted as without work

Writes the report as JSON.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
BASE = {"omni_plant_p95_ms": [({}, 412.34)], "omni_plant_fail_share": [({}, 0.0375)], "omni_plant_nodes": [({}, 7)],
        "omni_plant_pending_pods": [({}, 3)], "omni_plant_power_watts": [({}, 1234.4)],
        "omni_plant_app_served_millicores": [({"app": "alpha"}, 1500.2), ({"app": "beta"}, 820.0), ({"app": "gamma"}, 3.0)],
        "omni_plant_app_p95_ms": [({"app": "alpha"}, 300.04), ({"app": "beta"}, 950.0), ({"app": "gamma"}, 1.5)],
        "omni_plant_app_fail_share": [({"app": "alpha"}, 0.0), ({"app": "beta"}, 0.123456), ({"app": "gamma"}, 1.0)]}


class Server:
    def __init__(self):
        self.answers, self.mode = dict(BASE), "ok"
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("query", [""])[0]
                if outer.mode == "slow":
                    time.sleep(7)
                if outer.mode == "http500":
                    self.send_response(500)
                    self.end_headers()
                    return
                if outer.mode == "error":
                    body = {"status": "error", "errorType": "bad_data", "error": "set by the test"}
                else:
                    res = [{"metric": {"__name__": q, **lab}, "value": [time.time(), repr(float(v)) if not
                                                                       isinstance(v, str) else v]}
                           for lab, v in outer.answers.get(q, [])]
                    body = {"status": "success", "data": {"resultType": "vector", "result": res}}
                data = json.dumps(body).encode()
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):
                    pass                                   # the reader gave up waiting (case f): as intended

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def read(out):
    t = list(csv.DictReader(open(out / "ticks.csv")))
    a = list(csv.DictReader(open(out / "apps.csv")))
    return t, a


def run(srv, base, name, answers=None, mode="ok", ticks=2):
    srv.answers = dict(BASE) if answers is None else answers
    srv.mode = mode
    out = base / name
    r = subprocess.run([PY, str(ROOT / "tools/feed_prom_v28.py"), "--prometheus", srv.url, "--out", str(out),
                        "--tick-s", "1", "--until-s", str(ticks - 0.5)], capture_output=True, text=True, timeout=120)
    said = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
    t, a = read(out)
    return said, t, a


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(ROOT / "results/organism_v28/live_prom/READER_API_TEST.json"))
    a = ap.parse_args()
    srv = Server()
    base = Path(tempfile.mkdtemp(prefix="omni-readertest-"))
    rep = {}

    said, t, apps = run(srv, base, "a")
    row = t[0] if t else {}
    want = {"p95_ms": "412.3", "fail": "0.03750", "nodes": "7", "pending": "3", "power_w": "1234"}
    got_apps = {x["app"]: (x["served_m"], x["p95_ms"], x["fail"]) for x in apps if x["t"] == row.get("t")}
    want_apps = {"alpha": ("1500", "300.0", "0.00000"), "beta": ("820", "950.0", "0.12346"), "gamma": ("3", "1.5", "1.00000")}
    rep["a every reading present"] = {"said": said, "tick": {k: row.get(k) for k in want}, "apps": got_apps,
                                      "held": bool(t) and all(row.get(k) == v for k, v in want.items())
                                      and got_apps == want_apps}

    ans = dict(BASE, omni_plant_p95_ms=[({"i": "1"}, 100.0), ({"i": "2"}, 50.5)],
               omni_plant_nodes=[({"pool": "a"}, 3), ({"pool": "b"}, 4)])
    said, t, _ = run(srv, base, "b", ans)
    rep["b body readings over several series"] = {"said": said, "tick": t[0] if t else None,
                                                  "held": bool(t) and t[0]["p95_ms"] == "150.5" and t[0]["nodes"] == "7"}

    for key, case in (("omni_plant_fail_share", "c failed share empty"), ("omni_plant_nodes", "c machines empty"),
                      ("omni_plant_pending_pods", "c pending empty"), ("omni_plant_p95_ms", "c p95 empty")):
        said, t, _ = run(srv, base, case.replace(" ", "_"), dict(BASE, **{key: []}))
        rep[case] = {"said": said, "ticks": len(t), "held": len(t) == 0 and said.get("ticks_skipped_blind", 0) >= 1}

    for v, case in (("NaN", "d p95 NaN"), ("+Inf", "d p95 infinite")):
        said, t, _ = run(srv, base, case.replace(" ", "_"), dict(BASE, omni_plant_p95_ms=[({}, v)]))
        rep[case] = {"said": said, "ticks": len(t), "held": len(t) == 0}

    for mode, case in (("error", "e status error"), ("http500", "e HTTP 500")):
        said, t, _ = run(srv, base, case.replace(" ", "_"), mode=mode)
        rep[case] = {"said": said, "ticks": len(t), "held": len(t) == 0}

    said, t, _ = run(srv, base, "f_slow", mode="slow", ticks=1)
    rep["f no answer within 5 s"] = {"said": said, "ticks": len(t), "held": len(t) == 0}

    said, t, _ = run(srv, base, "g_nopower", {k: v for k, v in BASE.items() if k != "omni_plant_power_watts"})
    rep["g no power reading"] = {"said": said, "tick": t[0] if t else None,
                                 "held": bool(t) and t[0]["power_w"] == "0" and t[0]["fail"] == "0.03750"}

    ans = dict(BASE, omni_plant_app_served_millicores=[({"app": "alpha"}, 10.0), ({"job": "x"}, 99.0)])
    said, t, apps = run(srv, base, "h_nolabel", ans)
    names = sorted({x["app"] for x in apps})
    rep["h a series without the application label"] = {"said": said, "apps": names,
                                                       "held": bool(t) and names == ["alpha", "beta", "gamma"]}

    said, t, apps = run(srv, base, "i_nowork", {k: v for k, v in BASE.items() if k != "omni_plant_app_served_millicores"})
    rep["i no work reading"] = {"said": said, "ticks": len(t),
                                "held": bool(t) and said.get("ticks_without_work") == len(t)}

    srv.httpd.shutdown()
    rep["all held"] = all(v["held"] for v in rep.values() if isinstance(v, dict))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: (v["held"] if isinstance(v, dict) else v) for k, v in rep.items()}, indent=1))
    if rep["all held"]:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    return 0 if rep["all held"] else 1


if __name__ == "__main__":
    sys.exit(main())
