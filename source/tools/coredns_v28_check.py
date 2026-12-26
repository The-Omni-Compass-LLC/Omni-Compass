#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Every Corefile the CoreDNS wires write, run by CoreDNS itself: the proof that each one is a Corefile CoreDNS takes.

  python3 tools/coredns_v28_check.py watch --kubectl PATH --out DIR          (until stopped: every version of the
                                                                              ConfigMap's Corefile kept, in order)
  python3 tools/coredns_v28_check.py ladder --from FILE --out DIR                (every Corefile the brain's steps can
                                                                              write from FILE, one setting at a time and
                                                                              all at once, kept as above)
  python3 tools/coredns_v28_check.py check --coredns BIN --kubeconfig PATH --out DIR

watch  reads kube-system/coredns once a second and keeps each Corefile it has not seen before (DIR/corefile_NNN.txt).
ladder writes, from one Corefile, each CoreDNS setting at every value of its ladder both ways (tools/wire_v28.py ladder,
       the brain's own steps), alone, and all of them at their first, middle and last value together.
check  starts CoreDNS (the release binary named) on each kept Corefile in turn and asks it two questions: the cluster's
       own name (kubernetes.default.svc.cluster.local, answered by the kubernetes plugin from the API server) and a name
       outside the cluster's zone (answered by the forward and cache plugins). A Corefile passes when CoreDNS starts on
       it and answers the cluster's name with the API server's own address for the service. The copy CoreDNS runs
       differs from the kept Corefile in four words and one line only, none of them a setting: the server's port and
       the health, ready and metrics ports (so it runs beside anything else on the machine), and the kubernetes plugin's
       kubeconfig line (it runs outside the cluster). Writes DIR/COREDNS_CHECK.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import legal  # noqa: E402


def watch(kubectl, out):
    out.mkdir(parents=True, exist_ok=True)
    seen, n = set(), 0
    while True:
        r = subprocess.run([kubectl, "-n", "kube-system", "get", "configmap", "coredns", "-o", "json"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            text = (json.loads(r.stdout).get("data") or {}).get("Corefile")
            if text is not None:
                h = hashlib.sha256(text.encode()).hexdigest()
                if h not in seen:
                    seen.add(h)
                    (out / f"corefile_{n:03d}.txt").write_text(text, encoding="utf-8")
                    n += 1
        time.sleep(1.0)


def running_copy(text, port, kubeconfig):
    """The copy CoreDNS runs: the server's port and the health, ready and metrics ports moved, the kubeconfig line put in
    the kubernetes block; each change made exactly once, or None (then the Corefile is not kubeadm's layout)."""
    lines = text.split("\n")
    edits = [(".:53 {", f".:{port} {{"), ("health {", f"health :{port + 1} {{"), ("ready", f"ready :{port + 2}"),
             ("prometheus :9153", f"prometheus :{port + 3}")]
    for old, new in edits:
        hits = [i for i, ln in enumerate(lines) if ln.strip() == old]
        if len(hits) != 1:
            return None
        i = hits[0]
        lines[i] = lines[i][:len(lines[i]) - len(lines[i].lstrip())] + new
    k = [i for i, ln in enumerate(lines) if ln.strip().startswith("kubernetes ") and ln.strip().endswith("{")]
    if len(k) != 1:
        return None
    ind = lines[k[0] + 1][:len(lines[k[0] + 1]) - len(lines[k[0] + 1].lstrip())]
    lines.insert(k[0] + 1, f"{ind}kubeconfig {kubeconfig}")
    return "\n".join(lines)


def query(port, name, qtype=1, timeout=3.0):
    """One DNS question over UDP to 127.0.0.1:port: (rcode, [IPv4 answers]) or (None, []) when nothing came back."""
    qid = random.randrange(65536)
    q = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    q += b"".join(bytes([len(p)]) + p.encode() for p in name.rstrip(".").split(".")) + b"\0" + struct.pack(">HH", qtype, 1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(q, ("127.0.0.1", port))
        data, _ = s.recvfrom(4096)
    except OSError:
        return None, []
    finally:
        s.close()
    rid, flags, qd, an = struct.unpack(">HHHH", data[:8])
    if rid != qid:
        return None, []
    i = 12
    for _ in range(qd):                      # skip the question
        while data[i]:
            i += data[i] + 1
        i += 5
    ips = []
    for _ in range(an):
        if data[i] & 0xC0 == 0xC0:
            i += 2
        else:
            while data[i]:
                i += data[i] + 1
            i += 1
        t, _, _, ln = struct.unpack(">HHIH", data[i:i + 10])
        i += 10
        if t == 1 and ln == 4:
            ips.append(".".join(str(b) for b in data[i:i + 4]))
        i += ln
    return flags & 0xF, ips


def check(binary, kubeconfig, kubectl, out):
    svc = subprocess.run([kubectl, "-n", "default", "get", "service", "kubernetes", "-o", "jsonpath={.spec.clusterIP}"],
                         capture_output=True, text=True, timeout=30, env={**os.environ, "KUBECONFIG": kubeconfig}).stdout.strip()
    files = sorted(out.glob("corefile_*.txt"))
    rows, port = [], 10053
    for f in files:
        text = f.read_text(encoding="utf-8")
        run = running_copy(text, port, kubeconfig)
        row = {"corefile": f.name, "sha256": hashlib.sha256(text.encode()).hexdigest()}
        if run is None:
            rows.append({**row, "result": "not kubeadm's layout: not run"})
            continue
        conf = out / (f.stem + ".running")
        conf.write_text(run, encoding="utf-8")
        log = out / (f.stem + ".log")
        with log.open("w") as lf:
            p = subprocess.Popen([binary, "-conf", str(conf)], stdout=lf, stderr=subprocess.STDOUT)
        rc, ips, ext = None, [], None
        t0 = time.time()
        while time.time() - t0 < 30 and p.poll() is None:
            rc, ips = query(port, "kubernetes.default.svc.cluster.local")
            if rc is not None:
                break
            time.sleep(0.5)
        if rc is not None:
            ext = query(port, "omni-compass-check.invalid")[0]
        alive = p.poll() is None
        p.kill()                             # a test instance: no lameduck wait
        p.wait()
        ok = alive and rc == 0 and svc in ips
        rows.append({**row, "started": alive, "cluster_name_rcode": rc, "cluster_name_answers": ips,
                     "outside_name_rcode": ext, "result": "passed" if ok else "failed",
                     "log_tail": log.read_text(encoding="utf-8", errors="replace").splitlines()[-4:]})
        print(f"  {f.name}: {'passed' if ok else 'FAILED'} (answers {ips}, the service is {svc})")
        port += 10
    doc = {"notice": legal.NOTICE, "what": "every Corefile the CoreDNS wires wrote, run by CoreDNS itself (" + subprocess.run(
               [binary, "-version"], capture_output=True, text=True).stdout.split()[0] + ")",
           "the_service_address": svc, "corefiles": len(rows),
           "passed": sum(1 for r in rows if r["result"] == "passed"), "rows": rows}
    doc["all passed"] = bool(rows) and doc["passed"] == len(rows)
    doc["notice (end)"] = legal.NOTICE
    (out / "COREDNS_CHECK.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"coredns check: {doc['passed']} of {len(rows)} Corefiles taken and answered by CoreDNS")
    return 0 if doc["all passed"] else 1


def ladder(src, out):
    """Every Corefile the brain's steps can write from src: each setting at each rung of its ladder both ways, alone;
    and all at once at their first, middle and last rung. Kept as corefile_NNN.txt (the source first)."""
    import csv
    import wire_v28 as W
    from omni_v28.wires import corefile_get, corefile_set, corefile_why, list_text
    out.mkdir(parents=True, exist_ok=True)
    text = Path(src).read_text(encoding="utf-8")
    d = W.corefile_defaults()
    with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
        wires = [w for w in csv.DictReader(f) if w["body"] == "coredns"]
    kept, seen, plan = [text], {text}, {}
    for w in wires:
        if corefile_why(text, w["field"], d):
            continue
        orig = corefile_get(text, w["field"], d)
        for direction in ("more", "less"):
            rungs = W.ladder(w, orig, 1, direction)
            plan[(w["field"], direction)] = rungs
            for r in rungs:
                t = corefile_set(text, w["field"], list_text(r), d)
                if t is not None and t not in seen:
                    seen.add(t)
                    kept.append(t)
    for direction in ("more", "less"):
        for pick in (0, 0.5, 1):
            t = text
            for (field, dr), rungs in plan.items():
                if dr == direction and rungs:
                    t = corefile_set(t, field, list_text(rungs[min(len(rungs) - 1, int(pick * (len(rungs) - 1)))]), d) or t
            if t not in seen:
                seen.add(t)
                kept.append(t)
    for n, t in enumerate(kept):
        (out / f"corefile_{n:03d}.txt").write_text(t, encoding="utf-8")
    print(f"ladder: {len(kept)} Corefiles ({sum(len(r) for r in plan.values())} rungs over {len(plan)} settings and ways)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["watch", "ladder", "check"])
    ap.add_argument("--kubectl", default="")
    ap.add_argument("--from", dest="src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--coredns")
    ap.add_argument("--kubeconfig", default=os.environ.get("KUBECONFIG", ""))
    a = ap.parse_args()
    if a.what == "watch":
        watch(a.kubectl, Path(a.out))
        return 0
    if a.what == "ladder":
        ladder(a.src, Path(a.out))
        return 0
    return check(a.coredns, a.kubeconfig, a.kubectl, Path(a.out))


if __name__ == "__main__":
    sys.exit(main())
