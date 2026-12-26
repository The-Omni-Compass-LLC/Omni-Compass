#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring: read what the cluster runs, match it to the omni-v28 organism (docs/ORGANISM_V28.md) and decide what the
governor wires by itself (the report's "selfwire": the governor's --managers auto reads it, and reads the cluster again
every 5 minutes).

  python3 tools/discover_v28.py                       read the live cluster (kubectl's current context), print the report
  python3 tools/discover_v28.py --record facts.txt    also keep the facts it read
  python3 tools/discover_v28.py --facts facts.txt     report from facts read earlier (no cluster needed)
  python3 tools/discover_v28.py --json report.json    write the report as JSON (the C++ twin, cpp/v28, writes the same bytes)

Read only: it lists and gets, and never writes, patches, deletes or creates anything. Every manager registers itself with
Kubernetes in some way: its own object types (CRDs), an aggregated API (APIService), a leader-election lease, a status
ConfigMap, or its own Deployment. One signal is enough; a manager that runs outside the cluster is still seen by its CRD,
its API or its lease. The signals are data (v28/discovery_v28.csv), the muscles are data (v28/wires_v28.csv,
v28/managers_v28.csv, v28/catalog_v28.csv), so the Python and the C++ read the same files and report the same thing.

The facts are one per line, "<kind> <value>", sorted:
  crd <plural.group>   apiservice <name> <Available status>   deploy|ds|lease|configmap|pod <namespace>/<name>
  hpa <namespace>/<target>   scaledobject <namespace>/<target>   nvml <cards>   host cpufreq

A manager is running when a running signal is seen, installed when only its CRD or ConfigMap is, absent otherwise. A
Deployment counts only with a ready replica, a lease only while its holder renews it (renewed within twice its duration,
at least 60 s): a crashed controller leaves both behind. Self-wiring wires a running manager with a v28 wire built and
live-tested, and the scaled services under a running scaler (the pod scaler's controller, KEDA); every other manager
found stays native, with its reason. Its
muscles are wired today when the omni-v27 engine already drives every one of them. A muscle whose object kind is in
v28/wire_tests_v28.csv has its v28 wire built and live-tested (it moved within its range and was handed back, under the
kill switch and the watchdog; the table names the evidence). Every muscle not wired today stays native until its v28
wire passes native against Omni on top, three runs.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REALMS = ROOT / "v28"
QUERIES = [
    ("crd", ["get", "crd", "-o", "jsonpath={range .items[*]}crd {.metadata.name}{\"\\n\"}{end}"]),
    ("apiservice", ["get", "apiservices", "-o",
                    "jsonpath={range .items[*]}apiservice {.metadata.name} "
                    "{.status.conditions[?(@.type==\"Available\")].status}{\"\\n\"}{end}"]),
    ("deploy", ["get", "deployments", "-A", "-o",
                "jsonpath={range .items[*]}deploy {.metadata.namespace}/{.metadata.name} {.status.readyReplicas}"
                "{\"\\n\"}{end}"]),
    ("sts", ["get", "statefulsets", "-A", "-o",
             "jsonpath={range .items[*]}sts {.metadata.namespace}/{.metadata.name} {.status.readyReplicas}"
             "{\"\\n\"}{end}"]),
    ("ds", ["get", "daemonsets", "-A", "-o",
            "jsonpath={range .items[*]}ds {.metadata.namespace}/{.metadata.name}{\"\\n\"}{end}"]),
    ("lease", ["get", "leases", "-A", "-o",
               "jsonpath={range .items[*]}lease {.metadata.namespace}/{.metadata.name} {.spec.renewTime} "
               "{.spec.leaseDurationSeconds}{\"\\n\"}{end}"]),
    ("pod", ["get", "pods", "-n", "kube-system", "-o",
             "jsonpath={range .items[*]}pod {.metadata.namespace}/{.metadata.name}{\"\\n\"}{end}"]),
    ("hpa", ["get", "hpa", "-A", "-o",
             "jsonpath={range .items[*]}hpa {.metadata.namespace}/{.spec.scaleTargetRef.name}{\"\\n\"}{end}"]),
    ("scaledobject", ["get", "scaledobjects.keda.sh", "-A", "-o",
                      "jsonpath={range .items[*]}scaledobject {.metadata.namespace}/{.spec.scaleTargetRef.name}"
                      "{\"\\n\"}{end}"]),
]
NS_COPY = re.compile(r"^(?P<app>.+)-(?P<copy>\d+)$")


def read_csv(name):
    with (REALMS / name).open(newline="") as f:
        return list(csv.DictReader(f))


def live_fact(line, now):
    """A Deployment or a StatefulSet is a running sign only with a ready replica; a lease only while its holder renews
    it (renewed within twice its duration, at least 60 s): a crashed controller leaves its lease and its Deployment
    behind. The fact keeps its usual form, <kind> <namespace>/<name>, or is dropped (None)."""
    parts = line.split(" ")
    kind = parts[0]
    if kind in ("deploy", "sts"):
        ready = parts[2] if len(parts) > 2 else ""
        return f"{kind} {parts[1]}" if ready.isdigit() and int(ready) >= 1 else None
    if kind == "lease":
        renew = parts[2] if len(parts) > 2 else ""
        dur = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 15
        try:
            t = calendar.timegm(time.strptime(renew.split(".")[0].rstrip("Z"), "%Y-%m-%dT%H:%M:%S"))
        except ValueError:
            return None
        return f"lease {parts[1]}" if now - t <= max(2 * dur, 60) else None
    return line


def collect(kubectl="kubectl"):
    """The facts, read from the cluster with list and get only."""
    facts = []
    have_crd = set()
    for kind, args in QUERIES:
        if kind == "scaledobject" and "scaledobjects.keda.sh" not in have_crd:
            continue
        r = subprocess.run([kubectl, *args], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            continue                                   # a kind this cluster does not serve is simply absent
        now = time.time()
        for line in r.stdout.splitlines():
            line = line.strip()
            if line and kind in ("deploy", "sts", "lease"):
                line = live_fact(line, now)
            if line:
                facts.append(line)
                if kind == "crd":
                    have_crd.add(line.split(" ", 1)[1])
    # a configmap is read by its name from the signal table, never listed: listing configmaps would read every one's
    # data, and the safe installer grants get on these names only (tools/install_v28.py)
    for row in read_csv("discovery_v28.csv"):
        if row["signal"] != "configmap" or "/" not in row["pattern"]:
            continue
        ns, _, name = row["pattern"].partition("/")
        r = subprocess.run([kubectl, "get", "configmap", name, "-n", ns, "-o",
                            "jsonpath=configmap {.metadata.namespace}/{.metadata.name}"], capture_output=True, text=True,
                           timeout=60)
        if r.returncode == 0 and r.stdout.strip():
            facts.append(r.stdout.strip())
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "--query-gpu=uuid", "--format=csv,noheader"], capture_output=True, text=True)
        cards = sum(1 for x in r.stdout.splitlines() if x.strip()) if r.returncode == 0 else 0
        if cards:
            facts.append(f"nvml {cards}")
    if Path("/sys/devices/system/cpu/cpu0/cpufreq").exists():
        facts.append("host cpufreq")
    return sorted(set(facts))


def matches(signal, pattern, facts_by_kind):
    vals = facts_by_kind.get(signal, [])
    if signal == "crd":
        return pattern in vals
    if signal == "apiservice":
        return any(v.split(" ")[0] == pattern and v.endswith(" True") for v in vals)
    if signal == "nvml":
        return any(v.isdigit() and int(v) > 0 for v in vals)
    if signal == "host":
        return pattern in vals
    for v in vals:                                # deploy, sts, ds, lease, configmap, pod: <namespace>/<name>
        ns, _, name = v.partition("/")
        if "/" in pattern:
            pns, _, frag = pattern.partition("/")
            if ns == pns and frag in name:
                return True
        elif pattern in name:
            return True
    return False


def report(facts):
    by_kind = {}
    for f in facts:
        k, _, v = f.partition(" ")
        by_kind.setdefault(k, []).append(v)
    managers = read_csv("managers_v28.csv")
    wires = read_csv("wires_v28.csv")
    more = read_csv("wires_more_v28.csv") if (REALMS / "wires_more_v28.csv").exists() else []   # beyond the count
    signals = read_csv("discovery_v28.csv")
    cat = read_csv("catalog_v28.csv")
    out_m = []
    # a wire is live-tested for the manager the test named (the object kind alone is not enough: Volcano's and KAI's queues
    # are both a Queue, and only Volcano's was tested)
    tested = ({(r["object"], r["manager"]) for r in read_csv("wire_tests_v28.csv")}
              if (REALMS / "wire_tests_v28.csv").exists() else set())
    found = running = installed = muscles_found = wired_found = live_found = 0
    stat = {}
    for m in managers:
        key = m["manager"]
        seen_run = [s["signal"] + " " + s["pattern"] for s in signals
                    if s["manager"] == key and s["means"] == "running" and matches(s["signal"], s["pattern"], by_kind)]
        seen_inst = [s["signal"] + " " + s["pattern"] for s in signals
                     if s["manager"] == key and s["means"] == "installed" and matches(s["signal"], s["pattern"], by_kind)]
        status = "running" if seen_run else "installed" if seen_inst else "absent"
        mine = [w for w in wires if w["body"] == key]
        today = sum(1 for w in mine if w["engine_wire_today"].startswith("yes"))
        live = sum(1 for w in mine if not w["engine_wire_today"].startswith("yes") and (w["object"], key) in tested)
        if status == "absent":
            verdict = "not on this cluster"
        elif not mine:
            beyond = sum(1 for w in more if w["body"] == key)
            verdict = (f"no muscle in the 1,358; {beyond} settings wired beyond the count (v28/wires_more_v28.csv)"
                       if beyond else "no muscle in the organism (out by the rule)")
        elif today == len(mine):
            verdict = "wired today"
        else:
            parts = [f"{today} of {len(mine)} wired today"] if today else []
            if live:
                parts.append(f"{live} of {len(mine)} with a v28 wire built and live-tested")
            verdict = "; ".join(parts + ["native until its v28 wire passes native against Omni on top, three runs"])
        if status != "absent":
            found += 1
            running += status == "running"
            installed += status == "installed"
            muscles_found += len(mine)
            wired_found += today
            live_found += live
        stat[key] = (status, len(mine), today, live)
        out_m.append({"manager": key, "software": m["software"], "status": status, "seen": seen_run + seen_inst,
                      "muscles": len(mine), "wired_today": today, "v28_wire_live_tested": live, "verdict": verdict})
    # the 103 scaled services: each must be found under its scaler in at least one copy
    have = {"hpa": {}, "keda": {}}
    for kind, scaler in (("hpa", "hpa"), ("scaledobject", "keda")):
        for v in by_kind.get(kind, []):
            ns, _, target = v.partition("/")
            mm = NS_COPY.match(ns)
            if mm:
                have[scaler].setdefault((mm.group("app"), target), set()).add(mm.group("copy"))
    svc_rows = [r for r in cat if r["family"].startswith("Standard stack")]
    missing, copies = [], set()
    for r in svc_rows:
        app, rest = r["muscle"].split("/", 1)
        svc, _, knob = rest.rpartition(".")
        scaler = "hpa" if knob == "hpa_cpu_target" else "keda"
        got = have[scaler].get((app, svc))
        if got:
            copies |= {(app, c) for c in got}
        else:
            missing.append(r["muscle"])
    n_copies = max([sum(1 for a, _ in copies if a == app) for app in {a for a, _ in copies}] or [0])
    # self-wiring, step 2: what the governor wires by itself (--managers auto), and why everything else stays native
    svc_hpa = any(have["hpa"].get(tuple(r["muscle"].split("/", 1)[0:1]) + (r["muscle"].split("/", 1)[1].rpartition(".")[0],))
                  for r in svc_rows if r["muscle"].endswith(".hpa_cpu_target"))
    svc_keda = any(have["keda"].get(tuple(r["muscle"].split("/", 1)[0:1]) + (r["muscle"].split("/", 1)[1].rpartition(".")[0],))
                   for r in svc_rows if r["muscle"].endswith(".keda_target"))
    wire, native = [], []
    if stat.get("hpa-controller", ("absent",))[0] == "running" and svc_hpa:
        wire.append("hpa")
    for m in managers:
        key = m["manager"]
        status, n_mine, today, live = stat[key]
        if status == "absent":
            continue
        if status == "running" and (live or (key == "keda" and svc_keda)):
            wire.append(key)
            continue
        why = ("installed; its controller is not seen running" if status != "running"
               else "no muscle in the organism" if not n_mine
               else "driven by the chip agent (cpp/agent), not by this governor" if today == n_mine
               else "no v28 wire built and live-tested yet; stays native")
        native.append({"manager": key, "why": why})
    svc_found = len(svc_rows) - len(missing)
    summary = (f"Found {found} of {len(managers)} managers ({running} running, {installed} installed only); "
               f"{muscles_found} of their muscles are in the organism, {wired_found} wired today, {live_found} with a v28 "
               f"wire built and live-tested, {muscles_found - wired_found} native until their v28 wire passes native "
               f"against Omni on top; scaled services found "
               f"{svc_found} of {len(svc_rows)} in {n_copies} copies; the tower's 1,107 modelled muscles are not on a cluster")
    return {"tool": "omni-v28 discovery (read only)", "facts": len(facts), "managers": out_m,
            "services": {"in_organism": len(svc_rows), "found": svc_found, "copies": n_copies, "missing": missing},
            "selfwire": {"wire": wire, "native": native,
                         "rule": "wired by itself: a manager running on this cluster with a v28 wire built and live-tested, "
                                 "and the scaled services under a running scaler; everything else stays native"},
            "summary": summary}


def dump(doc):
    """The report's bytes: compact JSON, keys in the order written, ASCII (the C++ twin writes the same)."""
    return json.dumps(doc, separators=(",", ":"), ensure_ascii=True) + "\n"


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from omni_v28 import notice as N  # noqa: PLC0415  (the owners' notice, built in)
    if N.notice_wanted():
        print(N.NOTICE)
        return 0
    N.announce("omni-v28 discovery")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--facts", help="read the facts from this file instead of the cluster")
    ap.add_argument("--record", help="write the facts read from the cluster to this file")
    ap.add_argument("--json", help="write the report as JSON")
    ap.add_argument("--kubectl", default="kubectl")
    a = ap.parse_args()
    if a.facts:
        facts = sorted({x.strip() for x in Path(a.facts).read_text().splitlines() if x.strip()})
    else:
        facts = collect(a.kubectl)
        if a.record:
            Path(a.record).write_text("".join(f + "\n" for f in facts))
    doc = report(facts)
    if a.json:
        Path(a.json).write_text(dump(doc))
    for m in doc["managers"]:
        if m["status"] != "absent":
            print(f"  {m['status']:9s} {m['manager']:18s} {m['muscles']:3d} muscles, {m['wired_today']:3d} wired today: "
                  f"{m['verdict']}")
    print(doc["summary"])


if __name__ == "__main__":
    main()
