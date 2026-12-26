#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Prove the C++ gauge reader (cpp/v28/feed.cpp, omni_feed) writes exactly what tools/feed_prom_v28.py writes.

  python3 tools/feed_v28_parity.py --binary PATH [--out results/organism_v28/FEED_PARITY.json]

A Prometheus HTTP API is served on this machine with answers chosen to reach every branch the two readers take: plain
and summed series, numbers at a rounding tie, values Prometheus writes as NaN and +Inf (dropped), a reading missing or
failing (that tick not written), an application without its label, a chunked answer, a path prefix, a failed status, a
query file of the operator's own, and an empty file that must still get its header. Each reader runs the same ticks
against the same answers; their ticks.csv and apps.csv must be equal line for line once the time column (each reader's
own clock) is set aside, and their counts of ticks written, skipped and without work must agree. With --prometheus-bin,
a real Prometheus server scrapes a page of gauges every second and both readers read it at the same time.
"""
from __future__ import annotations

import argparse
import http.server
import json
import subprocess
import sys
import tempfile
import threading
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANT = {"p95_ms": "omni_plant_p95_ms", "fail": "omni_plant_fail_share", "nodes": "omni_plant_nodes",
         "pending": "omni_plant_pending_pods", "power_w": "omni_plant_power_watts",
         "app_served": "omni_plant_app_served_millicores", "app_p95_ms": "omni_plant_app_p95_ms",
         "app_fail": "omni_plant_app_fail_share"}


def series(*vals, label=None):
    out = []
    for k, v in enumerate(vals):
        m = {"__name__": "x"}
        if label is not None:
            if isinstance(label, list):
                if label[k] is not None:
                    m["app"] = label[k]
            else:
                m["app"] = f"{label}{k}"
        out.append({"metric": m, "value": [1766707200.0, v]})
    return out


def ok(result):
    return {"status": "success", "data": {"resultType": "vector", "result": result}}


# each scenario: the answer for every query (a dict to send as JSON, or "fail" for an HTTP 500), and how the server talks
SCENARIOS = {
    "plain": {PLANT["p95_ms"]: ok(series("212.25")), PLANT["fail"]: ok(series("0.000125")),
              PLANT["nodes"]: ok(series("4")), PLANT["pending"]: ok(series("2.5")), PLANT["power_w"]: ok(series("1830.5")),
              PLANT["app_served"]: ok(series("1500.5", "250", label=["web", "cart"])),
              PLANT["app_p95_ms"]: ok(series("180.05", "90.25", label=["web", "cart"])),
              PLANT["app_fail"]: ok(series("0.000015", "0", label=["web", "cart"]))},
    "summed_and_dropped": {PLANT["p95_ms"]: ok(series("100", "NaN", "50.5")), PLANT["fail"]: ok(series("0.01", "+Inf")),
                           PLANT["nodes"]: ok(series("3.5", "0")), PLANT["pending"]: ok(series("-Inf", "3.5")),
                           PLANT["power_w"]: ok(series("NaN")),
                           PLANT["app_served"]: ok(series("10", "20", "30", label=["a", None, ""])),
                           PLANT["app_p95_ms"]: ok(series("0.05", label=["a"])), PLANT["app_fail"]: ok([])},
    "numbers_not_strings": {PLANT["p95_ms"]: ok(series(212)), PLANT["fail"]: ok(series(0.5)), PLANT["nodes"]: ok(series(6)),
                            PLANT["pending"]: ok(series(0)), PLANT["power_w"]: ok([]),
                            PLANT["app_served"]: ok([]), PLANT["app_p95_ms"]: ok([]), PLANT["app_fail"]: ok([])},
    "blind_missing": {PLANT["p95_ms"]: ok(series("100")), PLANT["fail"]: ok([]), PLANT["nodes"]: ok(series("3")),
                      PLANT["pending"]: ok(series("0"))},
    "blind_failing": {PLANT["p95_ms"]: ok(series("100")), PLANT["fail"]: ok(series("0")), PLANT["nodes"]: "fail",
                      PLANT["pending"]: ok(series("0"))},
    "status_error": {PLANT["p95_ms"]: {"status": "error", "errorType": "bad_data", "error": "x"},
                     PLANT["fail"]: ok(series("0")), PLANT["nodes"]: ok(series("3")), PLANT["pending"]: ok(series("0"))},
    "chunked": {PLANT["p95_ms"]: ok(series("75.35")), PLANT["fail"]: ok(series("0.333335")), PLANT["nodes"]: ok(series("10.5")),
                PLANT["pending"]: ok(series("11.5")), PLANT["power_w"]: ok(series("999.5")),
                PLANT["app_served"]: ok(series("0.5", label="svc")), PLANT["app_p95_ms"]: ok([]), PLANT["app_fail"]: ok([])},
}
OWN_QUERIES = {"_note": "the operator's own names", "p95_ms": "histogram_quantile(0.95, sum(rate(h[1m])) by (le)) * 1000",
               "fail": "sum(rate(errors[1m])) / sum(rate(requests[1m]))", "nodes": "sum(kube_node_status_condition{condition=\"Ready\",status=\"true\"})",
               "pending": "sum(kube_pod_status_phase{phase=\"Pending\"})", "app_served": "sum by (service) (rate(requests[1m]))",
               "app_label": "service"}
SCENARIOS["own_queries"] = {OWN_QUERIES["p95_ms"]: ok(series("44.45")), OWN_QUERIES["fail"]: ok(series("0.0000049")),
                            OWN_QUERIES["nodes"]: ok(series("7")), OWN_QUERIES["pending"]: ok(series("1")),
                            OWN_QUERIES["app_served"]: ok([{"metric": {"service": "api"}, "value": [0, "12.5"]},
                                                           {"metric": {"app": "ignored"}, "value": [0, "99"]}])}


def serve(scenario, chunked, prefix):
    answers = SCENARIOS[scenario]

    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query).get("query", [""])[0]
            want = prefix + "/api/v1/query"
            a = answers.get(q, ok([])) if u.path == want else "fail"
            if a == "fail":
                body = b"no"
                self.send_response(500)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                return
            body = json.dumps(a).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Connection", "close")
            if chunked:
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                for k in range(0, len(body), 37):
                    part = body[k:k + 37]
                    self.wfile.write(f"{len(part):x}\r\n".encode() + part + b"\r\n")
                self.wfile.write(b"0\r\n\r\n")
            else:
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def strip_t(text):
    return [line.split(",", 1)[1] if k else line for k, line in enumerate(text.splitlines())]


def run_case(binary, scenario, chunked=False, prefix="", queries=None, empty_files=False, ticks=3):
    srv = serve(scenario, chunked, prefix)
    url = f"http://127.0.0.1:{srv.server_address[1]}{prefix}"
    res = {}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            qf = None
            if queries:
                qf = Path(tmp) / "q.json"
                qf.write_text(json.dumps(queries))
            for who, cmd in (("python", [sys.executable, str(ROOT / "tools/feed_prom_v28.py")]), ("cpp", [binary])):
                out = Path(tmp) / who
                if empty_files:
                    out.mkdir()
                    (out / "ticks.csv").write_text("")
                    (out / "apps.csv").write_text("")
                args = ["--prometheus", url, "--out", str(out), "--tick-s", "0.05", "--until-s", str(0.05 * (ticks - 1) + 0.02)]
                if qf:
                    args += ["--queries", str(qf)]
                r = subprocess.run(cmd + args, capture_output=True, text=True, timeout=120)
                last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "{}"
                res[who] = {"rc": r.returncode, "counts": json.loads(last),
                            "ticks": strip_t((out / "ticks.csv").read_text()), "apps": strip_t((out / "apps.csv").read_text())}
    finally:
        srv.shutdown()
    py, cc = res["python"], res["cpp"]
    # each reader's clock decides how many ticks fit before --until-s: the lines are compared tick for tick over the
    # ticks both wrote, and every tick must be the same (the answers do not change between ticks)
    n = min(py["counts"].get("ticks_written", 0), cc["counts"].get("ticks_written", 0))
    per_app = max(1, len(py["apps"]) - 1) // max(1, py["counts"].get("ticks_written", 1)) if len(py["apps"]) > 1 else 0
    same = (py["rc"] == cc["rc"] == 0 and py["ticks"][0] == cc["ticks"][0] and py["apps"][0] == cc["apps"][0]
            and py["ticks"][1:1 + n] == cc["ticks"][1:1 + n] and py["apps"][1:1 + n * per_app] == cc["apps"][1:1 + n * per_app]
            and len(set(py["ticks"][1:])) <= 1 and len(set(cc["ticks"][1:])) <= 1
            and (py["counts"].get("ticks_written", 0) == 0) == (cc["counts"].get("ticks_written", 0) == 0)
            and (py["counts"].get("ticks_skipped_blind", 0) == 0) == (cc["counts"].get("ticks_skipped_blind", 0) == 0)
            and (py["counts"].get("ticks_without_work", 0) == 0) == (cc["counts"].get("ticks_without_work", 0) == 0))
    return {"scenario": scenario, "chunked": chunked, "prefix": prefix, "own_queries": bool(queries),
            "empty_files": empty_files, "identical": same, "python": {"counts": py["counts"], "first_tick": py["ticks"][1:2],
            "apps": py["apps"][1:1 + per_app]}, "cpp": {"counts": cc["counts"], "first_tick": cc["ticks"][1:2],
            "apps": cc["apps"][1:1 + per_app]}}


METRICS = """# TYPE omni_plant_p95_ms gauge
omni_plant_p95_ms 212.25
# TYPE omni_plant_fail_share gauge
omni_plant_fail_share 0.000125
# TYPE omni_plant_nodes gauge
omni_plant_nodes 4
# TYPE omni_plant_pending_pods gauge
omni_plant_pending_pods 2.5
# TYPE omni_plant_power_watts gauge
omni_plant_power_watts 1830.5
# TYPE omni_plant_app_served_millicores gauge
omni_plant_app_served_millicores{app="web"} 1500.5
omni_plant_app_served_millicores{app="cart"} 250
# TYPE omni_plant_app_p95_ms gauge
omni_plant_app_p95_ms{app="web"} 180.05
omni_plant_app_p95_ms{app="cart"} 90.25
# TYPE omni_plant_app_fail_share gauge
omni_plant_app_fail_share{app="web"} 0.000015
omni_plant_app_fail_share{app="cart"} 0
"""


def live_case(binary, prom_bin, seconds=20):
    """A real Prometheus scraping a page of gauges every second; both readers read it at the same time, for SECONDS."""
    import socket
    import time

    class M(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            body = METRICS.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    msrv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), M)
    threading.Thread(target=msrv.serve_forever, daemon=True).start()
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        pport = so.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "prometheus.yml"
        cfg.write_text("global: {scrape_interval: 1s}\nscrape_configs:\n- job_name: plant\n  static_configs:\n"
                       f"  - targets: ['127.0.0.1:{msrv.server_address[1]}']\n")
        prom = subprocess.Popen([prom_bin, f"--config.file={cfg}", f"--storage.tsdb.path={tmp}/data",
                                 f"--web.listen-address=127.0.0.1:{pport}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        url = f"http://127.0.0.1:{pport}"
        try:
            version = ""
            for _ in range(60):                       # up, and the first scrape in
                time.sleep(1)
                try:
                    import urllib.request
                    with urllib.request.urlopen(url + "/api/v1/query?query=omni_plant_nodes", timeout=2) as r:
                        if json.loads(r.read())["data"]["result"]:
                            with urllib.request.urlopen(url + "/api/v1/status/buildinfo", timeout=2) as b:
                                version = json.loads(b.read())["data"]["version"]
                            break
                except OSError:
                    continue
            procs, outs = [], {}
            for who, cmd in (("python", [sys.executable, str(ROOT / "tools/feed_prom_v28.py")]), ("cpp", [binary])):
                outs[who] = Path(tmp) / who
                procs.append((who, subprocess.Popen(cmd + ["--prometheus", url, "--out", str(outs[who]), "--tick-s", "1",
                                                           "--until-s", str(seconds)], stdout=subprocess.PIPE, text=True)))
            res = {}
            for who, p in procs:
                o, _ = p.communicate(timeout=seconds + 60)
                res[who] = {"rc": p.returncode, "counts": json.loads(o.strip().splitlines()[-1]),
                            "ticks": strip_t((outs[who] / "ticks.csv").read_text()),
                            "apps": strip_t((outs[who] / "apps.csv").read_text())}
        finally:
            prom.terminate()
            prom.wait(timeout=30)
            msrv.shutdown()
    py, cc = res["python"], res["cpp"]
    same = (py["rc"] == cc["rc"] == 0 and py["ticks"][0] == cc["ticks"][0] and py["apps"][0] == cc["apps"][0]
            and len(set(py["ticks"][1:])) == 1 and set(py["ticks"][1:]) == set(cc["ticks"][1:])
            and set(py["apps"][1:]) == set(cc["apps"][1:]) and py["counts"]["ticks_written"] >= seconds - 2
            and cc["counts"]["ticks_written"] >= seconds - 2)
    return {"scenario": f"a real Prometheus ({version}) scraping a page of gauges every second, both readers at once",
            "chunked": False, "prefix": "", "own_queries": False, "empty_files": False, "identical": same,
            "python": {"counts": py["counts"], "first_tick": py["ticks"][1:2], "apps": sorted(set(py["apps"][1:]))},
            "cpp": {"counts": cc["counts"], "first_tick": cc["ticks"][1:2], "apps": sorted(set(cc["apps"][1:]))}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--binary", required=True)
    ap.add_argument("--prometheus-bin", help="a real Prometheus server binary: adds the live case")
    ap.add_argument("--out", default=str(ROOT / "results/organism_v28/FEED_PARITY.json"))
    a = ap.parse_args()
    cases = [run_case(a.binary, s) for s in ("plain", "summed_and_dropped", "numbers_not_strings", "blind_missing",
                                             "blind_failing", "status_error")]
    cases.append(run_case(a.binary, "chunked", chunked=True))
    cases.append(run_case(a.binary, "plain", prefix="/prometheus"))
    cases.append(run_case(a.binary, "plain", empty_files=True))
    cases.append(run_case(a.binary, "own_queries", queries=OWN_QUERIES))
    if a.prometheus_bin:
        cases.append(live_case(a.binary, a.prometheus_bin))
    n = sum(c["identical"] for c in cases)
    report = {"what": "the C++ gauge reader (omni_feed) against tools/feed_prom_v28.py, the same Prometheus answers",
              "cases": len(cases), "identical": n, "all_identical": n == len(cases), "detail": cases}
    Path(a.out).write_text(json.dumps(report, indent=1) + "\n")
    for c in cases:
        print(f"{'same' if c['identical'] else 'DIFFERENT'}  {c['scenario']}{' chunked' if c['chunked'] else ''}"
              f"{' prefix' if c['prefix'] else ''}{' empty-files' if c['empty_files'] else ''}  "
              f"py {c['python']['counts']}  cpp {c['cpp']['counts']}")
        if not c["identical"]:
            print("   py ", c["python"]["first_tick"], c["python"]["apps"])
            print("   cpp", c["cpp"]["first_tick"], c["cpp"]["apps"])
    print(f"feed parity: {n} of {len(cases)} cases identical")
    return 0 if n == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
