#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Prove the C++ wire planner (cpp/v28/wire.cpp) plans exactly what omni_v28/wires.py plans.

  python3 tools/wire_v28_parity.py [--binary PATH]

For every one of the 251 added muscles' wires, with present values of every kind a wire meets (integers, numbers with up to
four decimals, plain and unit strings such as "16" and "64Gi", a named choice, "not set"), at 1, 10 and 100 copies, both
directions and four step sizes, it compares the move, the merge and JSON patches that would write it, and the two
hand-backs, byte for byte. Writes results/organism_v28/WIRE_PARITY.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28.wires import (NOT_SET, _dump, _merge_doc, _ytree_parse, jstr, yaml_locate, key_of, ptr_key, exec_container, exec_value, corefile_get, corefile_set, corefile_why, yaml_get, yaml_keys, yaml_set, list_handback, list_patch, list_set, list_text, list_value,  # noqa: E402
                             patch_for, plan_handback, plan_move)

VALUES = [50, 30, 0, 15, 300, 1000, 0.5, 0.15, 1.2, 0.9, "16", "500", "64Gi", "8Gi", "2.5", "10m", "LeastAllocated",
          "binpack", NOT_SET, -3, 7, 1.0, "10%", "0s", "720h", "2.5%"]


def python_line(w, value, copies, direction, step):
    move = plan_move(w, value, copies, direction, step)
    if "value" in move:
        pm = list(patch_for("/spec/a/b", False, value, move["value"]))
        pj = list(patch_for("/spec/l/0/v", True, value, move["value"], ("/spec/l/0/name", "cpu")))
    else:
        pm = pj = None
    hm = list(plan_handback({"original": value, "in_list": False, "pointer": "/spec/a/b",
                             "absent_from": "/spec/a" if value == NOT_SET else None}))
    hj = list(plan_handback({"original": value, "in_list": True, "pointer": "/spec/l/0/v",
                             "guard": ["/spec/l/0/name", "cpu"]}))
    return json.dumps([move, pm, pj, hm, hj], separators=(",", ":"), ensure_ascii=True)


def list_line(kind, items, name, value, unit):
    v = list_value(kind, items, name)
    nl = list_set(kind, items, name, list_text(value, unit))
    return "[" + ",".join([_dump(v), _dump(nl), list_patch(f"/spec/template/spec/containers/0/{kind}", items, nl)[1],
                           list_handback("/x", items)[1], list_handback("/x", None)[1]]) + "]"


def list_cases(rng):
    """Argument lists and environments of every shape a manager's Deployment holds: none, empty, the flag present,
    absent, at the start, the end, twice; variables plain and read from a secret; values of every kind and both units."""
    flags = ["--kube-api-qps", "--qps", "--burst", "--workflow-workers", "--recommender-interval", "--v"]
    names = ["KUBE_CLIENT_QPS", "BATCH_IDLE_DURATION", "KEDA_SCALEDOBJECT_CTRL_MAX_RECONCILES", "POD_NAMESPACE"]
    values = [20, 0, 300, 0.5, 0.15, 1.2, "30", "64Gi", "1m", "12h", "0.9", -1, "true"]
    out = []
    for _ in range(4000):
        unit = rng.choice(["", "", "s", "h", "qps"])
        val = rng.choice(values)
        if rng.random() < 0.5:
            name = rng.choice(flags)
            items = rng.choice([None, [], [f"--leader-elect", f"{name}=7"], [f"{name}=1", "--zap-log-level=info"],
                                ["--a=1", "--b"], [f"{name}=2", f"{name}=3"], ["server", f"--x={rng.randint(1, 9)}"],
                                # a flag written as two words (the twenty-third stamp): its value, a flag after it, at the
                                # end with nothing after it, a negative number, a value after the other form
                                [name, "7"], ["--leader-elect", name, "12", "--v=2"], [name], [name, "--other"],
                                [name, "-1"], [name, "-1.5"], [name, "-x"], [name, "-1."], [name, "8", f"{name}=9"],
                                [f"{name}=9", name, "8"], ["./manager", name, "30s", "--b", "2"]])
            out.append(("args", items, name, val, unit))
        else:
            name = rng.choice(names)
            items = rng.choice([None, [], [{"name": name, "value": "5"}], [{"name": "A", "value": "1"}, {"name": name, "value": "2s"}],
                                [{"name": name, "valueFrom": {"secretKeyRef": {"name": "s", "key": "k"}}}],
                                [{"name": "X", "value": "é\"q"}], [{"name": name}]])
            out.append(("env", items, name, val, unit))
    return out


def yaml_line(text, field, new):
    k = yaml_keys(field)
    g = yaml_get(text, k)
    return "[" + ("null" if g == NOT_SET else jstr(g)) + "," + jstr(yaml_set(text, k, new)) + "]"


REAL_CONFIGS = ["tests/third_party/kubernetes-sigs/kueue-controller_manager_config.yaml",
                "tests/third_party/kubernetes-sigs/jobset-controller_manager_config.yaml",
                "tests/third_party/kubernetes-sigs/lws-controller_manager_config.yaml"]


def yaml_cases(rng):
    """Documents of every shape the managers' files take (2- and 4-space blocks, comments whole and trailing, quoted
    keys, lists of strings and of maps, values holding colons and #, keys holding dots) and each release's own file,
    with settings present, absent, and under parents present or absent."""
    keys = ["qps", "burst", "Job.batch", "Workload.kueue.x-k8s.io", "leaderElect", "port", "timeout", "a b", "x"]
    vals = ["300", "500", ":8081", "true", '"quoted # not a comment"', "c1f6bfd2.kueue.x-k8s.io", "5m", "null", "a:b"]

    def block(depth, ind, step):
        out = []
        for _ in range(rng.randint(1, 4)):
            k = rng.choice(keys)
            kk = f'"{k}"' if rng.random() < 0.1 else k
            r = rng.random()
            if depth < 3 and r < 0.35:
                out.append(" " * ind + kk + ":" + rng.choice(["", " # parent"]))
                out.extend(block(depth + 1, ind + step, step))
            elif r < 0.45:
                out.append(" " * ind + kk + ":")
                out.extend(" " * ind + rng.choice(["- ", "  - "]) + rng.choice(['"batch/job"', "item", "key: v"]) for _ in range(2))
            else:
                out.append(" " * ind + kk + ": " + rng.choice(vals) + rng.choice(["", "", " # note"]))
            if rng.random() < 0.15:
                out.append(" " * ind + "#" + rng.choice(["commented: 1", " waitForPodsReady:"]))
        return out
    cases = []
    for p in REAL_CONFIGS:
        f = ROOT / p
        if f.exists():
            t = f.read_text(encoding="utf-8")
            for fld in ["clientConnection.qps", "clientConnection.burst", "controller.groupKindConcurrency[Job.batch]",
                        "controller.groupKindConcurrency[Workload.kueue.x-k8s.io]", "leaderElection.leaderElect",
                        "health.healthProbeBindAddress", "newsection.qps"]:
                cases.append([t, fld, "777"])
    for _ in range(4000):
        step = rng.choice([2, 4])
        text = "\n".join(block(0, 0, step)) + rng.choice(["", "\n"])
        path = [rng.choice(keys) for _ in range(rng.randint(1, 3))]
        fld = ".".join(f"[{k}]" if "." in k else k for k in path).replace(".[", "[")
        cases.append([text, fld, rng.choice(["310", "12", "0.5", "x"])])
    return cases



def corefile_line(text, field, new, defaults):
    g = corefile_get(text, field, defaults)
    t = corefile_set(text, field, new, defaults)
    return "[" + ("null" if g == NOT_SET else jstr(g)) + "," + ("null" if t is None else jstr(t)) + "," + \
        jstr(corefile_why(text, field, defaults)) + "]"


KUBEADM_COREFILE = """.:53 {
    errors
    health {
       lameduck 5s
    }
    ready
    kubernetes cluster.local in-addr.arpa ip6.arpa {
       pods insecure
       fallthrough in-addr.arpa ip6.arpa
       ttl 30
    }
    prometheus :9153
    forward . /etc/resolv.conf {
       max_concurrent 1000
    }
    cache 30 {
       disable success cluster.local
       disable denial cluster.local
    }
    loop
    reload
    loadbalance
}
"""


def corefile_cases(rng):
    """kubeadm's own Corefile (Kubernetes 1.37.4, cmd/kubeadm/app/phases/addons/dns/manifests.go) with every CoreDNS
    setting, and Corefiles of every shape: server blocks of the root zone written every way and of other zones, plugins
    with and without braces, arguments that are numbers and names, lines written and not, repeated, commented, quoted
    (closed and left open), braces inside a line, tabs, CRs, blank lines; with CoreDNS's own defaults, none, and others."""
    with (ROOT / "v28" / "corefile_defaults_v28.csv").open(newline="") as f:
        real = {r["field"]: r["default"] for r in csv.DictReader(f)}
    fields = list(real) + ["cache.success#5", "forward#1", "cache#1", "kubernetes#0", "log.class#0", "Cache#0", "cache.#0",
                           "cache.success#", "cache.success#9999999999", "errors#0", "health.lameduck#0"]
    news = ["33", "16s", "18%", "round_robin", "0", "x"]
    tables = [real, real, {}, {"cache#0": "300", "cache.success#0": "cache#0|7", "cache.success#1": "cache.denial#0|8",
                                "health.lameduck#0": "5s", "forward#1": "1.1.1.1"}]
    cases = [[KUBEADM_COREFILE, f, n, real] for f in fields for n in news]
    keys = [".:53", ".", "dns://.:53", ":53", "example.org:53", "cluster.local", ".:5353,", "tls://.:853", "a.b:x", "(snip)"]
    plugins = ["cache", "forward", "kubernetes", "errors", "health", "log", "prefetch", "reload"]
    words = ["30", "+5", "-3", "example.org", ".", "/etc/resolv.conf", "1m", "10%", "1000", '"quoted word"', '"open',
             "`tick`", "{$UPSTREAM}", "a#b", "{", "}"]
    dirs = ["success", "denial", "prefetch", "max_concurrent", "policy", "expire", "ttl", "disable", "lameduck", "pods"]

    def line(ind, head, opens=False):
        out = ind + head
        for _ in range(rng.randint(0, 3)):
            out += rng.choice([" ", "  ", "\t"]) + rng.choice(words if rng.random() < 0.04 else words[:10])
        return out + (" {" if opens else "") + rng.choice(["", "", " # note", "\r", "  "])

    for _ in range(4000):
        out = []
        for _ in range(rng.randint(1, 3)):
            ks = " ".join(rng.choice(keys[:4] if rng.random() < 0.6 else keys) for _ in range(rng.randint(1, 2)))
            out.append(ks + " {")
            for _ in range(rng.randint(0, 6)):
                ind = rng.choice(["    ", "  ", "\t"])
                r = rng.random()
                pl = line(ind, rng.choice(plugins[:3] if rng.random() < 0.7 else plugins), r < 0.45)
                if r < 0.45:
                    out.append(pl)
                    for _ in range(rng.randint(0, 4)):
                        out.append(line(ind + rng.choice(["   ", "    "]), rng.choice(dirs[:7] if rng.random() < 0.7 else dirs)))
                    out.append(ind + "}")
                else:
                    out.append(pl)
                if rng.random() < 0.1:
                    out.append(rng.choice(["", "    # a comment", "\t"]))
            out.append("}" if rng.random() > 0.02 else "")
        fld = rng.choice(fields[:14] if rng.random() < 0.8 else fields)
        cases.append(["\n".join(out) + rng.choice(["", "\n"]), fld, rng.choice(news), rng.choice(tables)])
    return cases

def exec_line(out, field, pod, body):
    v = exec_value(out, field)
    return "[" + ("null" if v == NOT_SET else jstr(v)) + "," + jstr(exec_container(pod, body)) + "]"


def exec_cases(rng):
    """A server's answers of every shape (a value, an empty answer, an error, CR line ends, a value with spaces, another
    setting's name) and pods of every shape (the body's name in a container's name, in its image, in neither, none)."""
    fields = ["hz", "maxclients", "io-threads", "timeout"]
    outs = ["{f}\n10\n", "{f}\r\n10\r\n", "", "\n", "ERR unknown\n", "{f}\n\n", "other\n5\n", "{f}\nyes no\n", "{f}", "{f}\n0"]
    pods = [{"spec": {"containers": [{"name": "valkey", "image": "valkey/valkey:9.2.2"}]}},
            {"spec": {"containers": [{"name": "sidecar", "image": "x"}, {"name": "main", "image": "valkey/valkey:9"}]}},
            {"spec": {"containers": [{"name": "a", "image": "b"}, {"name": "c", "image": "d"}]}},
            {"spec": {"containers": []}}, {"spec": {}}, {}]
    out = []
    for _ in range(600):
        f = rng.choice(fields)
        out.append([rng.choice(outs).format(f=f), f, rng.choice(pods), rng.choice(["valkey", "", "redis"])])
    return out


def ytree_line(text, field, new):
    out = []
    for cf, v in yaml_locate(text, field):
        t = yaml_set(text, yaml_keys(cf), new)
        out.append("[" + jstr(cf) + "," + ("null" if v == NOT_SET else jstr(v)) + "," + ("null" if t is None else jstr(t)) + "]")
    return "[" + ",".join(out) + "]"


LLMD_CONFIG = """apiVersion: llm-d.ai/v1
kind: EndpointPickerConfig
plugins:
- type: queue-scorer
- type: kv-cache-utilization-scorer
- type: prefix-cache-scorer
- name: strict-affinity-filter
  type: prefix-cache-affinity-filter
  parameters:
    affinityThreshold: 0.99
    ttftSource: latencyPredictor
    maxTTFTPenaltyMs: 5000
- name: loose-affinity-filter
  type: prefix-cache-affinity-filter
  parameters:
    affinityThreshold: 0.80
    ttftSource: latencyPredictor
    maxTTFTPenaltyMs: 5000
schedulingProfiles:
- name: default
  plugins:
  - pluginRef: queue-scorer
    weight: 2
  - pluginRef: kv-cache-utilization-scorer
    weight: 2
  - pluginRef: prefix-cache-scorer
    weight: 3
"""


def ytree_cases(rng):
    """llm-d's own scheduler configuration (its chart's two default profiles, joined) with every field; and YAML of
    every shape lists take: items begun on their dash line or under it, lists indented under their key or level with
    it, nested lists, scalar items, missing keys and maps, quoted values and keys, comments whole and trailing, flow
    values, block scalars, tabs and document markers (unreadable), duplicate items; selectors by key, every item, an
    index with and without a key."""
    fields = ["plugins[type=prefix-cache-affinity-filter].parameters.affinityThreshold",
              "plugins[type=prefix-cache-affinity-filter].parameters.maxTTFTPenaltyMs",
              "schedulingProfiles[].plugins[pluginRef=prefix-cache-scorer].weight",
              "schedulingProfiles[].plugins[pluginRef=kv-cache-utilization-scorer].weight",
              "schedulingProfiles[].plugins[pluginRef=queue-scorer].weight",
              "schedulingProfiles[name=default].plugins[pluginRef=queue-scorer].weight", "plugins[].type",
              "plugins[#3;type=prefix-cache-affinity-filter].parameters.affinityThreshold", "plugins[#9].type",
              "a[k=v].b", "a[].b.c", "a[#0].b", "x.y[k=1].z"]
    cases = [[LLMD_CONFIG, f, n] for f in fields for n in ("7", "0.5")]
    keys = ["a", "b", "c", "k", "x", "y", "z", "type", "name", "weight", "parameters"]
    vals = ["v", "1", "'v'", '"1"', "2 # note", "{a: 1}", "[1, 2]", "|", "x:y", ""]

    def node(depth, ind, out):
        r = rng.random()
        if depth < 3 and r < 0.4:                       # a list
            lind = ind + rng.choice([0, 2]) if out and out[-1].rstrip().endswith(":") else ind
            for _ in range(rng.randint(1, 3)):
                if rng.random() < 0.7:                   # a map item, begun on its dash line
                    first = True
                    for _ in range(rng.randint(1, 3)):
                        pre = " " * lind + ("- " if first else "  ")
                        k = rng.choice(keys)
                        if depth < 2 and rng.random() < 0.3:
                            out.append(pre + k + ":")
                            node(depth + 1, lind + 4, out)
                        else:
                            v = rng.choice(vals)
                            out.append(pre + k + ":" + (" " + v if v else ""))
                            if v == "|":
                                out.append(" " * (lind + 4) + "block text: a")
                        first = False
                elif rng.random() < 0.5:
                    out.append(" " * lind + "- " + rng.choice(vals[:4]))
                else:
                    out.append(" " * lind + "-")
                    node(depth + 1, lind + 2, out)
        else:                                            # a map
            for _ in range(rng.randint(1, 3)):
                k = rng.choice(keys)
                if depth < 3 and rng.random() < 0.45:
                    out.append(" " * ind + k + ":" + rng.choice(["", "", " # c"]))
                    node(depth + 1, ind + rng.choice([2, 2, 4]), out)
                else:
                    v = rng.choice(vals)
                    out.append(" " * ind + k + ":" + (" " + v if v else ""))
        if rng.random() < 0.08:
            out.append(rng.choice(["", "# whole comment", "\tbad", "---"]))

    for _ in range(3000):
        out = []
        node(0, 0, out)
        text = "\n".join(out) + rng.choice(["", "\n"])
        path = []
        tree = _ytree_parse(text)
        if tree and rng.random() < 0.6:                  # a path the file holds (or nearly: its last key new at times)
            cur, parts = tree, []
            while cur and cur[0] in ("map", "seq") and cur[2] and len(parts) < 5:
                if cur[0] == "map":
                    key, _, nxt_ = rng.choice(cur[2])
                    parts.append(key if "." not in key and "[" not in key else "[" + key + "]")
                    cur = nxt_
                else:
                    i = rng.randrange(len(cur[2]))
                    item = cur[2][i][1]
                    sel = rng.choice(["[]", f"[#{i}]"])
                    if item and item[0] == "map" and item[2] and item[2][0][2] and item[2][0][2][0] == "val" and rng.random() < 0.6:
                        sel = f"[{item[2][0][0]}={item[2][0][2][3]}]" if rng.random() < 0.6 else f"[#{i};{item[2][0][0]}={item[2][0][2][3]}]"
                    parts[-1:] = [(parts[-1] if parts else "") + sel] if parts else []
                    if not parts:
                        break
                    cur = item
            if parts and rng.random() < 0.25:
                parts.append(rng.choice(keys))
            path = parts
        if not path or any("]" in x and "=" not in x and "#" not in x and x[-2:] != "[]" and x.count("[") > 1 for x in path):
            path = []
            for _ in range(rng.randint(1, 4)):
                kk = rng.choice(keys)
                path.append(kk + rng.choice(["", "", f"[{rng.choice(keys)}={rng.choice(['v', '1'])}]", "[]",
                                             f"[#{rng.randint(0, 2)}]", f"[#{rng.randint(0, 2)};k=v]"]))
        cases.append([text, ".".join(path), rng.choice(["7", "0.5", "x"])])
    return cases


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--binary")
    ap.add_argument("--out", default=str(ROOT / "results" / "organism_v28" / "WIRE_PARITY.json"))
    a = ap.parse_args()
    binary = a.binary
    if not binary:
        binary = str(Path(tempfile.mkdtemp()) / "omni_wire_plan")
        subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", str(ROOT / "cpp/v28/wire.cpp"),
                        "-o", binary], check=True)
    wires = list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))
    rng = random.Random(2812)
    cases = []
    for w in wires:
        for value in VALUES:
            for copies in (1, 10, 100):
                for direction in ("more", "less"):
                    for step in (0.05, 0.1, 0.25, 1.0):
                        cases.append((w, value, copies, direction, step))
    for w in wires:                                     # every step of the brain's own steps (tools/wire_v28.py STEP, RUNGS)
        for value in VALUES[:6]:
            for direction in ("more", "less"):
                stp = {"more": 0.10, "less": 0.02}[direction]
                for k in range(1, {"more": 10, "less": 50}[direction] + 1):
                    cases.append((w, value, 10, direction, k * stp))
    for _ in range(3000):                               # random present values inside and outside the ranges
        w = rng.choice(wires)
        v = rng.choice([rng.randint(-50, 2000), round(rng.uniform(0, 50), rng.randint(0, 4)),
                        f"{rng.randint(1, 500)}{rng.choice(['', 'Gi', 'Mi', 'm'])}", NOT_SET,
                        rng.choice(["2m", "1h30m", "500ms", "720h0m0s", "1.5m", "90s", "10s", "100ms", "36h", "3m20s", "0s"])])
        cases.append((w, v, rng.choice([1, 10, 100]), rng.choice(["more", "less"]), rng.choice([0.05, 0.1, 0.33, 1.0])))
    lines = "".join(f"{w['muscle_id']}\t{json.dumps(v)}\t{c}\t{d}\t{s!r}\n" for w, v, c, d, s in cases)
    r = subprocess.run([binary, "--wires", str(ROOT / "v28" / "wires_v28.csv")], input=lines, capture_output=True,
                       text=True, check=True)
    got = r.stdout.splitlines()
    want = [python_line(*c) for c in cases]
    diff = [i for i, (x, y) in enumerate(zip(want, got)) if x != y] + list(range(len(got), len(want)))
    moves = sum(1 for x in want if x.startswith('[{"value"'))
    doc = {"what": "the C++ wire planner against the Python, byte for byte", "cases": len(cases),
           "identical": len(cases) - len(diff), "moves_planned": moves, "refused": len(cases) - moves,
           "first_differences": [{"case": [cases[i][0]["muscle_id"], cases[i][1], cases[i][2], cases[i][3], cases[i][4]],
                                  "python": want[i], "cpp": got[i] if i < len(got) else None} for i in diff[:5]],
           "sha256_of_python_lines": hashlib.sha256("\n".join(want).encode()).hexdigest()}
    # the start-up list wire (a flag in a manager's arguments, a variable in its environment)
    lcases = list_cases(rng)
    llines = "".join(f"{k}\t{json.dumps(it, separators=(',', ':'), ensure_ascii=False)}\t{n}\t{json.dumps(v)}\t{u}\n"
                     for k, it, n, v, u in lcases)
    lr = subprocess.run([binary, "--lists"], input=llines, capture_output=True, text=True, check=True)
    lgot = lr.stdout.splitlines()
    lwant = [list_line(*c) for c in lcases]
    ldiff = [i for i, (x, y) in enumerate(zip(lwant, lgot)) if x != y] + list(range(len(lgot), len(lwant)))
    doc["lists"] = {"cases": len(lcases), "identical": len(lcases) - len(ldiff),
                    "first_differences": [{"case": list(lcases[i]), "python": lwant[i], "cpp": lgot[i] if i < len(lgot) else None}
                                          for i in ldiff[:5]],
                    "sha256_of_python_lines": hashlib.sha256("\n".join(lwant).encode()).hexdigest()}
    print(f"list parity: {doc['lists']['identical']} of {len(lcases)} start-up list cases identical")
    diff = diff + [f"list {i}" for i in ldiff]
    # the configuration-file wire (a setting in Kueue's, JobSet's or LeaderWorkerSet's controller_manager_config.yaml)
    ycases = yaml_cases(rng)
    yr = subprocess.run([binary, "--yaml"], input="".join(json.dumps(c, ensure_ascii=False) + "\n" for c in ycases),
                        capture_output=True, text=True, check=True)
    ygot = yr.stdout.splitlines()
    ywant = [yaml_line(*c) for c in ycases]
    ydiff = [i for i, (x, y) in enumerate(zip(ywant, ygot)) if x != y] + list(range(len(ygot), len(ywant)))
    doc["yaml"] = {"cases": len(ycases), "identical": len(ycases) - len(ydiff),
                   "first_differences": [{"case": ycases[i], "python": ywant[i], "cpp": ygot[i] if i < len(ygot) else None}
                                         for i in ydiff[:5]],
                   "sha256_of_python_lines": hashlib.sha256("\n".join(ywant).encode()).hexdigest()}
    print(f"yaml parity: {doc['yaml']['identical']} of {len(ycases)} configuration-file cases identical")
    diff = diff + [f"yaml {i}" for i in ydiff]
    # the Corefile wire (a setting inside CoreDNS's Corefile, in its ConfigMap)
    ccases = corefile_cases(rng)
    cr = subprocess.run([binary, "--corefile"], input="".join(json.dumps(c, ensure_ascii=False) + "\n" for c in ccases),
                        capture_output=True, text=True, check=True)
    cgot = cr.stdout.splitlines()
    cwant = [corefile_line(*c) for c in ccases]
    cdiff = [i for i, (x, y) in enumerate(zip(cwant, cgot)) if x != y] + list(range(len(cgot), len(cwant)))
    doc["corefile"] = {"cases": len(ccases), "identical": len(ccases) - len(cdiff),
                       "placed": sum(1 for x in cwant if not x.split(",", 2)[1].startswith("null")),
                       "first_differences": [{"case": ccases[i], "python": cwant[i], "cpp": cgot[i] if i < len(cgot) else None}
                                             for i in cdiff[:5]],
                       "sha256_of_python_lines": hashlib.sha256("\n".join(cwant).encode()).hexdigest()}
    print(f"corefile parity: {doc['corefile']['identical']} of {len(ccases)} Corefile cases identical")
    diff = diff + [f"corefile {i}" for i in cdiff]
    # a server's answer to its own command (Valkey's CONFIG GET) and the container it runs in
    xcases = exec_cases(rng)
    xr = subprocess.run([binary, "--exec"], input="".join(json.dumps(c, ensure_ascii=False) + "\n" for c in xcases),
                        capture_output=True, text=True, check=True)
    xgot = xr.stdout.splitlines()
    xwant = [exec_line(*c) for c in xcases]
    xdiff = [i for i, (x, y) in enumerate(zip(xwant, xgot)) if x != y] + list(range(len(xgot), len(xwant)))
    doc["exec"] = {"cases": len(xcases), "identical": len(xcases) - len(xdiff),
                   "first_differences": [{"case": xcases[i], "python": xwant[i], "cpp": xgot[i] if i < len(xgot) else None}
                                         for i in xdiff[:5]],
                   "sha256_of_python_lines": hashlib.sha256("\n".join(xwant).encode()).hexdigest()}
    print(f"exec parity: {doc['exec']['identical']} of {len(xcases)} server-answer cases identical")
    diff = diff + [f"exec {i}" for i in xdiff]
    # keys as a JSON pointer writes them (RFC 6901), and the merge document made from such a pointer
    keys = ["cluster-autoscaler.kwok.nodegroup/max-count", "a~b", "a/~1b", "~", "/", "~01", "plain", "x.y/z~w", "é/ü"]
    keys += ["".join(rng.choice("ab/~01.") for _ in range(rng.randint(1, 8))) for _ in range(400)]
    pr = subprocess.run([binary, "--ptr"], input="".join(json.dumps(k, ensure_ascii=False) + "\n" for k in keys),
                        capture_output=True, text=True, check=True)
    pwant = ["[" + jstr(ptr_key(k)) + "," + jstr(key_of(ptr_key(k))) + "," +
             jstr(json.dumps(_merge_doc("/metadata/annotations/" + ptr_key(k), "7"), separators=(",", ":"),
                             ensure_ascii=False)) + "]" for k in keys]
    pgot = pr.stdout.splitlines()
    pdiff = [i for i, (x, y) in enumerate(zip(pwant, pgot)) if x != y] + list(range(len(pgot), len(pwant)))
    doc["pointer_keys"] = {"cases": len(keys), "identical": len(keys) - len(pdiff), "round_trip": all(key_of(ptr_key(k)) == k for k in keys),
                           "first_differences": [{"key": keys[i], "python": pwant[i], "cpp": pgot[i] if i < len(pgot) else None}
                                                 for i in pdiff[:5]]}
    print(f"pointer parity: {doc['pointer_keys']['identical']} of {len(keys)} keys identical, round trip {doc['pointer_keys']['round_trip']}")
    # a setting through a YAML file's lists (llm-d's scheduler configuration)
    tcases = ytree_cases(rng)
    tr = subprocess.run([binary, "--ytree"], input="".join(json.dumps(c, ensure_ascii=False) + "\n" for c in tcases),
                        capture_output=True, text=True, check=True)
    tgot = tr.stdout.splitlines()
    twant = [ytree_line(*c) for c in tcases]
    tdiff = [i for i, (x, y) in enumerate(zip(twant, tgot)) if x != y] + list(range(len(tgot), len(twant)))
    doc["yaml_lists"] = {"cases": len(tcases), "identical": len(tcases) - len(tdiff),
                         "places_found": sum(x.count('",') and x.count("[[") + x.count("],[") for x in twant),
                         "first_differences": [{"case": tcases[i], "python": twant[i], "cpp": tgot[i] if i < len(tgot) else None}
                                               for i in tdiff[:5]],
                         "sha256_of_python_lines": hashlib.sha256("\n".join(twant).encode()).hexdigest()}
    print(f"yaml list parity: {doc['yaml_lists']['identical']} of {len(tcases)} cases identical")
    diff = diff + [f"ytree {i}" for i in tdiff]
    diff = diff + [f"ptr {i}" for i in pdiff] + ([] if doc["pointer_keys"]["round_trip"] else ["ptr round trip"])
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=2) + "\n")
    print(f"wire parity: {doc['identical']} of {doc['cases']} cases identical ({moves} moves, {doc['refused']} refused)")
    if diff:
        for d in doc["first_differences"][:3]:
            print(json.dumps(d)[:600])
    sys.exit(1 if diff else 0)


if __name__ == "__main__":
    main()
