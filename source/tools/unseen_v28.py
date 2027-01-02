#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Self-wiring step 3: on a stack it has never seen, find what can be turned, with its evidence, and propose it.

  python3 tools/unseen_v28.py                         read the live cluster (kubectl's current context), print the report
  python3 tools/unseen_v28.py --record facts.json     also keep everything it read
  python3 tools/unseen_v28.py --facts facts.json      report from what was read earlier (no cluster needed)
  python3 tools/unseen_v28.py --json unseen.json      write the report as JSON

Discovery (tools/discover_v28.py) knows the managers in the organism's tables and wires them; anything else it leaves
native and names. This reads that anything else the way a new engineer would on the first day, from what the cluster
itself publishes and never from a list made for it:

  - every object type the cluster serves that no table covers, with its schema (field names, types, the maker's own
    limits, defaults and descriptions) and the values every live object of that type holds now;
  - every controller's flags and environment (its Deployment, DaemonSet or StatefulSet), with the values it runs with;
  - every flat setting in the ConfigMaps beside those controllers.

From those it lists the candidate knobs: a number, a size, a span of time or a named choice that, by its name and its
maker's description, moves capacity, pace, placement or admission. Each comes with its evidence (where it was read, the
maker's words), the maker's limits when the schema gives them, its native value (what the cluster holds now, else the
maker's default), a proposed safe range inside the maker's limits, and, for a field set aside, the reason: failure
handling, an on/off switch, an identity (a name, a port, an image), start-up only.

Read only, advice only: it lists and gets, and never writes. Nothing it finds is moved until the operator signs it in (the
guard's arming token, omni_v28/guard.py) and its commissioning trial passes: the smallest step inside the proposed range,
measured to the end, handed back (the engine's own trial and verdict). Its guess at a knob's direction is a guess; the
trial decides it, and every proposal says so. An AI reader may add its own reading of the maker's words beside each
proposal; it never writes and never decides: the rules here, the trial and the operator's signature do.
"""
from __future__ import annotations

import argparse
import csv
import glob
import os
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# What a field's name says it moves (its words joined, lower case), tried in this order; then the maker's description.
# The words widened on 26 December on the tuning set alone (the data stores, the front door and mesh, storage, OpenKruise
# and Cilium, results/organism_v28/unseen_blind): what a setting is a count or a size of (connections, requests,
# instances, threads, buffers, table entries), what paces a control loop (debounce, throttle, a nap), how load is spread
# (a balancing algorithm or policy); then frozen, and run once on managers it was never tuned on (the held-out set).
KINDS = [
    ("admission", r"queue|admission|admit|fairshar|preempt|borrow|lend|reclaim|gang|minmember|minavailable"),
    ("placement", r"weight|priority|spread|skew|topolog|preference|affinity|score|binpack|balanc|algorithm"),
    ("pace", r"interval|period|window|stabili[sz]ation|cooldown|delay|rate|qps|burst|frequency|batch|resync|"
             r"duration|seconds|minutes|ttl|concurren|worker|debounce|throttl|naptime|persecond"),
    ("capacity", r"replica|capacity|quota|maxsurge|maxunavailable|partition|parallelism|completions|size|scale|"
                 r"limit|budget|threshold|utili[sz]ation|target|percent|cpu|memory|maxpods|pods$|^max|^min|"
                 r"connection|request|instance|count$|thread|pool|buffer|mem$|cache|entries|shard|stream|backlog|"
                 r"fetcher|process"),
]
# Set aside, with the rule's letter where it has one (docs/ORGANISM_V28.md, section 2).
FAILURE = re.compile(r"retry|retries|backofflimit|timeout|failure|fail|deadline|restart|liveness|readiness|probe|"
                     r"grace|health|recover", re.I)
IDENTITY_WORDS = {"port", "uid", "image", "name", "namespace", "selector", "label", "labels", "annotation", "secret",
                  "token", "cert", "key", "password", "path", "url", "host", "address", "version", "generation", "hash",
                  "revision", "id", "ip", "cidr", "dns", "domain", "email", "log", "v", "verbosity", "level", "metrics",
                  "bind", "profiling", "pprof", "leader", "election", "lease", "webhook", "feature", "gates"}
# a number is an identity only when it names one (a port, a version, a log level); a word like "image" in a numeric
# setting's name ("max workers for pull image") is what the setting serves, not what it is
NUMERIC_IDENTITY = {"port", "uid", "id", "version", "generation", "revision", "v", "verbosity", "level", "log", "metrics",
                    "bind", "pprof", "profiling", "leader", "election", "lease", "webhook", "cidr", "ip"}
START = re.compile(r"initial|startup|bootstrap|warmup", re.I)
MORE_UP = re.compile(r"replica|max|capacity|quota|limit|budget|parallelism|completions|worker|concurren|qps|burst|"
                     r"surge|size|pods|share|weight", re.I)
MORE_DOWN = re.compile(r"interval|period|delay|cooldown|window|stabili[sz]ation|threshold|target|utili[sz]ation", re.I)
DURATION = re.compile(r"^\d+(\.\d+)?(ns|us|ms|s|m|h)$")
QUANTITY = re.compile(r"^\d+(\.\d+)?(m|k|M|G|T|Ki|Mi|Gi|Ti|kB|MB|GB|TB|min|d)$")   # PostgreSQL writes kB, MB, min, d
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")
SYSTEM_NS = re.compile(r"^(kube-system|kube-public|kube-node-lease)$")
CONTROLLER = re.compile(r"manager|controller|operator|scheduler|autoscaler", re.I)
ADVICE = "advice: nothing is written until the operator signs it in and its commissioning trial passes"
MAX_OBJECTS = 200          # live objects read per type for their present values


def read_csv(name):
    with (ROOT / "v28" / name).open() as f:
        return list(csv.DictReader(f))


OPEN_MAPS = True           # keys read inside a map the maker leaves open (--no-open-maps: the reader as first built)
BLIND = False              # --blind: the organism's tables hidden, so everything is read as unseen (the proof test)


def known():
    """The object types and controllers the organism's tables already cover (discovery's signals): discovery wires those;
    this reports only the rest. Blind, none: the reader must find on its own what the tables hold."""
    crds, names = set(), set()
    if BLIND:
        return crds, names
    for r in read_csv("discovery_v28.csv"):
        if r["signal"] == "crd":
            crds.add(r["pattern"].lower())
        elif r["signal"] in ("deploy", "ds", "pod", "lease", "configmap"):
            names.add(r["pattern"].split("/")[-1].lower().strip("*"))
    return crds, {n for n in names if n}


def kubectl_json(kubectl, *args):
    r = subprocess.run([kubectl, *args, "-o", "json"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.strip():
        return {"items": []}
    return json.loads(r.stdout)


# Kubernetes' own types that carry settings an operator tunes (the nineteenth stamp's live test: with the organism's
# tables hidden, the autoscaler itself must be read like any other type). Their schema is the one the API server
# publishes (OpenAPI v3), read as a custom type's is.
BUILTINS = (("horizontalpodautoscalers.autoscaling", "HorizontalPodAutoscaler", "apis/autoscaling/v2",
             "io.k8s.api.autoscaling.v2.HorizontalPodAutoscaler"),
            ("poddisruptionbudgets.policy", "PodDisruptionBudget", "apis/policy/v1",
             "io.k8s.api.policy.v1.PodDisruptionBudget"))


def resolve(node, schemas, depth=0, seen=()):
    """A schema with its references written in place (depth-limited, a reference already open is left as an object)."""
    if depth > 14:
        return {"type": "object"}
    if isinstance(node, list):
        return [resolve(x, schemas, depth + 1, seen) for x in node]
    if not isinstance(node, dict):
        return node
    if "$ref" in node or (len(node.get("allOf", [])) == 1 and "$ref" in node["allOf"][0]):
        ref = node.get("$ref") or node["allOf"][0]["$ref"]
        name = ref.rsplit("/", 1)[-1]
        if name in seen or name not in schemas:
            return {"type": "object", "description": node.get("description", "")}
        out = resolve(schemas[name], schemas, depth + 1, seen + (name,))
        extra = {k: v for k, v in node.items() if k not in ("$ref", "allOf")}
        return {**out, **extra}
    return {k: resolve(v, schemas, depth + 1, seen) for k, v in node.items()}


def collect(kubectl="kubectl"):
    """Everything this reads, with list and get only."""
    facts = {"crds": [], "objects": {}, "controllers": [], "configmaps": []}
    for name, kind, path, key in BUILTINS:
        try:
            doc = json.loads(subprocess.run([kubectl, "get", "--raw", "/openapi/v3/" + path], capture_output=True,
                                            text=True, timeout=60, check=True).stdout)
        except (subprocess.SubprocessError, json.JSONDecodeError, OSError):
            continue
        schemas = (doc.get("components") or {}).get("schemas") or {}
        if key not in schemas:
            continue
        facts["crds"].append({"name": name, "kind": kind, "builtin": True,
                              "versions": [{"name": path.rsplit("/", 1)[-1], "served": True, "storage": True,
                                            "schema": resolve(schemas[key], schemas)}]})
        items = kubectl_json(kubectl, "get", name, "-A").get("items", [])[:MAX_OBJECTS]
        facts["objects"][name] = [{"namespace": o["metadata"].get("namespace", ""), "name": o["metadata"]["name"],
                                   "spec": o.get("spec", {})} for o in items]
    for c in kubectl_json(kubectl, "get", "crd").get("items", []):
        name = c["metadata"]["name"]
        vers = [{"name": v["name"], "served": v.get("served", False), "storage": v.get("storage", False),
                 "schema": (v.get("schema") or {}).get("openAPIV3Schema", {})} for v in c["spec"].get("versions", [])]
        facts["crds"].append({"name": name, "kind": c["spec"]["names"]["kind"], "versions": vers})
        items = kubectl_json(kubectl, "get", name, "-A").get("items", [])[:MAX_OBJECTS]
        facts["objects"][name] = [{"namespace": o["metadata"].get("namespace", ""), "name": o["metadata"]["name"],
                                   "spec": o.get("spec", {})} for o in items]
    namespaces = set()
    for kind in ("deployments", "daemonsets", "statefulsets"):
        for o in kubectl_json(kubectl, "get", kind, "-A").get("items", []):
            ns, nm = o["metadata"]["namespace"], o["metadata"]["name"]
            conts = [{"name": c["name"], "image": c.get("image", ""), "command": c.get("command", []),
                      "args": c.get("args", []),
                      "env": [{"name": e["name"], "value": e["value"]} for e in c.get("env", []) if "value" in e]}
                     for c in o["spec"]["template"]["spec"].get("containers", [])]
            if SYSTEM_NS.match(ns) or ns.endswith("-system") or any(CONTROLLER.search(c["name"] + " " + c["image"])
                                                                     for c in conts):
                facts["controllers"].append({"kind": kind[:-1], "namespace": ns, "name": nm, "containers": conts})
                namespaces.add(ns)
    facts["help"] = {}
    for ctrl in facts["controllers"]:                     # each program's own manual: its --help, asked inside its pod
        for c in ctrl["containers"]:
            entry = (c.get("command") or [None])[0]
            if not entry:
                continue
            try:                                           # no running pod (or no answer in 20 s): no manual from it
                r = subprocess.run([kubectl, "exec", "--pod-running-timeout=10s", "-n", ctrl["namespace"],
                                    f"{ctrl['kind']}/{ctrl['name']}", "-c", c["name"], "--", entry, "--help"],
                                   capture_output=True, text=True, timeout=20)
            except subprocess.TimeoutExpired:
                continue
            text = (r.stdout or "") + (r.stderr or "")
            if parse_help(text):
                facts["help"][f"{ctrl['namespace']}/{ctrl['name']}/{c['name']}"] = text
    for o in kubectl_json(kubectl, "get", "configmaps", "-A").get("items", []):
        if o["metadata"]["namespace"] in namespaces:
            facts["configmaps"].append({"namespace": o["metadata"]["namespace"], "name": o["metadata"]["name"],
                                        "data": o.get("data") or {}})
    return facts


def split_words(name):
    """A field or flag name in words: camel case, dashes and underscores split, lower case."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name.split(".")[-1].replace("[]", ""))
    return [w for w in re.split(r"[\s_\-]+", s.lower()) if w]


SPAN_WORDS = {"duration", "interval", "period", "window"}   # a text field so named holds a span of time ("60s")


def kind_of(name, desc=""):
    if {"max", "min"} & set(split_words(name)):                # "bpf-ct-global-tcp-max": a count or a size
        return "capacity"
    flat = "".join(split_words(name))
    for kind, pat in KINDS:
        if re.search(pat, flat):
            return kind
    # the field's own name says nothing: its parent may ("loadBalancer.type", "circuitBreaker.maxConnections")
    parent = name.replace("[]", "").rsplit(".", 2)[-2] if name.count(".") >= 1 else ""
    pflat = "".join(split_words(parent)) if parent else ""
    for kind, pat in KINDS:
        if pflat and re.search(pat, pflat):
            return kind
    d = (desc or "").lower()
    for kind, pat in KINDS:
        if re.search(r"\b(" + pat + r")", d):
            return kind
    return ""


def path_words(name):
    """Every segment of a dotted path in words (a field inside a probe is a probe's field)."""
    return [w for seg in name.replace("[]", "").split(".") for w in split_words(seg)]


def set_aside(name, typ):
    ws, leaf = path_words(name), split_words(name)
    flat, path_flat = "".join(leaf), "".join(ws)
    if typ == "boolean":
        return "c: an on/off switch"
    ident = IDENTITY_WORDS if typ in ("string", "unknown") else NUMERIC_IDENTITY   # "max workers for pull image" counts
    if any(w in ident for w in leaf) or "ordinal" in path_flat:
        return "an identity or plumbing (a name, a port, an image, an address, logging), not a knob"
    parent = "".join(split_words(name.replace("[]", "").rsplit(".", 2)[-2])) if "." in name else ""
    if FAILURE.search(flat) or FAILURE.search(parent) or re.search(r"probe|toleration|liveness|readiness|backoff", path_flat):
        return "a: failure handling only"
    if re.search(r"history|afterfinished|ttlsecondsafter", path_flat):
        return "housekeeping: it cleans up finished objects and moves no capacity"
    if START.search(flat):
        return "e: start-up only"
    return ""


def direction(name):
    flat = "".join(split_words(name))
    if MORE_DOWN.search(flat):
        return "-"
    if MORE_UP.search(flat):
        return "+"
    return "choice"


def leaves(schema, path=""):
    """Every leaf of an OpenAPI schema: its path, type, the maker's description, limits, default and choices."""
    t = "int-or-string" if schema.get("x-kubernetes-int-or-string") else schema.get("type", "")
    props = schema.get("properties") or {}
    if t == "object" or props:
        out = []
        for k in sorted(props):
            out += leaves(props[k], f"{path}.{k}" if path else k)
        return out
    if t == "array":
        return leaves(schema.get("items") or {}, path + "[]")
    return [{"path": path, "type": t or "unknown", "description": (schema.get("description") or "").strip(),
             "minimum": schema.get("minimum"), "maximum": schema.get("maximum"), "default": schema.get("default"),
             "enum": schema.get("enum"), "format": schema.get("format", "")}]


def present_values(objects, path):
    """The values the live objects hold now at a dotted path under spec (lists walked)."""
    vals = []

    def walk(o, parts):
        if not parts:
            if o is not None and not isinstance(o, (dict, list)):
                vals.append(o)
            return
        p, rest = parts[0], parts[1:]
        if p.endswith("[]"):
            for it in (o.get(p[:-2]) if isinstance(o, dict) else None) or []:
                walk(it, rest)
        elif isinstance(o, dict) and p in o:
            walk(o[p], rest)
    for ob in objects:
        walk(ob.get("spec", {}), path.split("."))
    return vals


def as_number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and NUMBER.match(v.strip()):
        return float(v)
    return None


def holding(objects, path):
    """What each live object holds now at the path, as "value (object)", the distinct ones, at most five."""
    seen = []
    for ob in objects:
        for v in present_values([ob], path):
            s = f"{v} ({ob['namespace'] + '/' if ob['namespace'] else ''}{ob['name']})"
            if s not in seen:
                seen.append(s)
    return seen[:5]


def propose(leaf, live):
    """The native value and a proposed safe range inside the maker's limits. A named choice keeps the maker's choices; a
    number goes from half to twice the value it holds now (else its default), clipped to the schema's own minimum and
    maximum; with no value to start from, the schema's limits if it gives both, else no range (the operator names one)."""
    native = live[0] if live else leaf["default"]
    if leaf["enum"]:
        ch = [c for c in leaf["enum"] if c not in ("", None)]          # an empty choice is "not set", not a choice
        return native, ({"choices": ch} if len(ch) > 1 else None), "the maker's own choices"
    if leaf["type"] in ("int-or-string", "string") and any(isinstance(v, str) and v.strip().endswith("%") for v in live):
        pcts = sorted(float(v.strip()[:-1]) for v in live if isinstance(v, str) and v.strip().endswith("%"))
        b = pcts[len(pcts) // 2]
        return native, {"low": f"{max(int(b * 0.5), 1)}%", "high": f"{min(int(b * 2), 100)}%"}, \
            "half to twice the share it holds now, never past 100%"
    nums = sorted(n for n in (as_number(v) for v in live) if n is not None)
    base = nums[len(nums) // 2] if nums else as_number(leaf["default"])
    if base is None:
        if leaf["minimum"] is not None and leaf["maximum"] is not None:
            return native, {"low": leaf["minimum"], "high": leaf["maximum"]}, "the maker's own limits"
        return native, None, "no value to start from: the operator names the range"
    lo, hi = (base * 0.5, base * 2.0) if base > 0 else (0.0, 1.0)
    if leaf["minimum"] is not None:
        lo = max(lo, float(leaf["minimum"]))
    if leaf["maximum"] is not None:
        hi = min(hi, float(leaf["maximum"]))
    lo, hi = min([lo, base] + nums), max([hi, base] + nums)   # the range holds every value the body stands at now
    whole = leaf["type"] in ("integer", "int-or-string") or all(float(n).is_integer() for n in nums or [base])
    lo, hi = (int(lo), int(max(hi, lo))) if whole else (round(lo, 4), round(max(hi, lo), 4))
    how = "half to twice the value it holds now" if nums else "half to twice the maker's default"
    if leaf["minimum"] is not None or leaf["maximum"] is not None:
        how += ", inside the maker's limits"
    return native, {"low": lo, "high": hi}, how


def requirement_lists(schema, path=""):
    """The paths of lists whose items are Kubernetes' requirement shape ({key, operator, values}): which machines or pods
    a workload may take is the values of the entry its key names."""
    props = schema.get("properties") or {}
    out = []
    if schema.get("type") == "array" or schema.get("items"):
        it = schema.get("items") or {}
        ip = it.get("properties") or {}
        if {"key", "operator", "values"} <= set(ip):
            return [path]
        return requirement_lists(it, path + "[]")
    for k in sorted(props):
        out += requirement_lists(props[k], f"{path}.{k}" if path else k)
    return out


def requirement_candidates(crd, objects):
    """Each requirement a live object states (its key, its operator, its values): the values move which machines or pods
    it may take."""
    vers = [v for v in crd["versions"] if v["served"]]
    if not vers or not objects:
        return []
    v = next((x for x in vers if x["storage"]), vers[0])
    spec = (v["schema"].get("properties") or {}).get("spec") or {}
    found, seen = [], set()
    for path in requirement_lists(spec):
        parts = path.split(".")
        for ob in objects:
            nodes = [ob.get("spec", {})]
            for part in parts:
                nxt = []
                for n in nodes:
                    if isinstance(n, dict):
                        val = n.get(part.replace("[]", ""))
                        nxt += (val if part.endswith("[]") and isinstance(val, list) else [val] if val is not None else [])
                nodes = nxt
            for lst in nodes:
                for e in lst if isinstance(lst, list) else []:
                    if not isinstance(e, dict) or "key" not in e:
                        continue
                    op = e.get("operator", "")
                    sel = f"{e['key']} {op}" if op in ("Gt", "Lt") else e["key"]
                    field = f"spec.{path}[{sel}]"
                    if field in seen:
                        continue
                    seen.add(field)
                    found.append({"where": f"{crd['kind']} ({crd['name']}, {v['name']}) {field}", "object": crd["name"],
                                  "field": field, "type": "requirement", "moves": "placement", "more_capacity_guess": "choice",
                                  "native": f"{op} {e.get('values')}", "range": None,
                                  "range_from": "the values a cluster offers for this key: the operator names them",
                                  "acts_now": True, "status": ADVICE, "read_from": "a requirement the live object states"})
    return found


def type_candidates(crd, objects):
    vers = [v for v in crd["versions"] if v["served"]]
    if not vers:
        return [], []
    v = next((x for x in vers if x["storage"]), vers[0])
    spec = (v["schema"].get("properties") or {}).get("spec") or {}
    found, aside = [], []
    for lf in leaves(spec):
        typ = lf["type"]
        if typ not in ("integer", "number", "int-or-string", "string", "boolean"):
            continue
        if lf["path"].endswith("[]"):
            continue                                    # one entry of a list of values: the list is a set, not a knob
        if typ == "string" and not lf["enum"] and lf["format"] != "duration" \
                and not re.search(r"\bduration\b", lf["description"].lower()) \
                and not any(DURATION.match(str(v).strip()) for v in present_values(objects, lf["path"])) \
                and not (set(split_words(lf["path"])) & SPAN_WORDS) \
                and not any(str(v).strip().endswith("%") for v in present_values(objects, lf["path"])):
            continue                                    # free text: a name, a command, an address (a live "3600s" is a span)
        why = set_aside(lf["path"], typ)
        kind = kind_of(lf["path"], lf["description"])
        if not why and not kind:
            continue                                    # nothing says it moves capacity, pace, placement or admission
        where = f"{crd['kind']} ({crd['name']}, {v['name']}) spec.{lf['path']}"
        says = lf["description"].split("\n")[0][:240]
        if why:
            aside.append({"where": where, "why": why, "maker_says": says})
            continue
        live = present_values(objects, lf["path"])
        native, rng, how = propose(lf, live)
        if live:
            native = "; ".join(holding(objects, lf["path"]))
        elif objects:
            native = f"not set (the maker's default: {lf['default']})" if lf["default"] is not None else "not set"
        found.append({"where": where, "object": crd["name"], "field": f"spec.{lf['path']}", "type": typ, "moves": kind,
                      "native_value": live[0] if live else lf["default"],
                      "more_capacity_guess": "choice" if lf["enum"] else direction(lf["path"]), "maker_says": says,
                      "maker_limits": {k: lf[k] for k in ("minimum", "maximum", "default", "enum") if lf[k] is not None},
                      "live_objects": len(objects), "native": native, "range": rng, "range_from": how,
                      "acts_now": bool(objects), "status": ADVICE})
    return found, aside


def open_maps(schema, path=""):
    """The paths under spec where the maker leaves the keys open (a map of settings: additionalProperties, or
    x-kubernetes-preserve-unknown-fields with no properties): PostgreSQL's parameters, Kafka's config, Ceph's config."""
    props = schema.get("properties") or {}
    if not props and (schema.get("additionalProperties") or schema.get("x-kubernetes-preserve-unknown-fields")):
        return [path] if path else []
    out = []
    for k in sorted(props):
        out += open_maps(props[k], f"{path}.{k}" if path else k)
    return out


def map_candidates(crd, objects):
    """Each key a live object sets inside an open map, read like a flag: its value says what it is (a number, a size, a
    span of time), its name what it moves. Only what the live objects hold can be read here: a key the operator never set
    is named in the maker's own manual, not in the cluster."""
    vers = [v for v in crd["versions"] if v["served"]]
    if not vers or not objects or not OPEN_MAPS:
        return [], []
    v = next((x for x in vers if x["storage"]), vers[0])
    spec = (v["schema"].get("properties") or {}).get("spec") or {}
    found, aside, seen = [], [], set()

    def walk(o, keys, mp, ob):
        if isinstance(o, dict):
            for k in sorted(o):
                walk(o[k], keys + [str(k)], mp, ob)
            return
        if isinstance(o, (list, bool)) or o is None or not keys:
            return
        field = f"spec.{mp}." + ".".join("{" + k + "}" if "." in k else k for k in keys)
        if field in seen:
            return
        seen.add(field)
        where = f"{crd['kind']} ({crd['name']}, {v['name']}) spec.{mp} key {'.'.join(keys)}"
        c, a = setting(where, crd["name"], field, o, {"held_by": f"{ob['namespace'] + '/' if ob['namespace'] else ''}{ob['name']}",
                                                      "read_from": "an open map: the key as the live object sets it"})
        found.extend([c] if c else [])
        aside.extend([a] if a else [])

    for mp in open_maps(spec):
        for ob in objects:
            node = ob.get("spec", {})
            for part in mp.split("."):
                node = node.get(part) if isinstance(node, dict) else None
            walk(node, [], mp, ob)
    return found, aside


def value_kind(v):
    v = str(v).strip()
    return ("number" if NUMBER.match(v) else "duration" if DURATION.match(v) else "quantity" if QUANTITY.match(v) else
            "share" if re.match(r"^\d+(\.\d+)?%$", v) else "")


def scaled_range(val):
    m = re.match(r"^(-?\d+(?:\.\d+)?)(.*)$", str(val).strip())
    if not m or float(m.group(1)) <= 0:
        return None
    n, unit = float(m.group(1)), m.group(2)
    if n.is_integer():
        return {"low": f"{max(int(n * 0.5), 1)}{unit}", "high": f"{int(n * 2)}{unit}"}
    return {"low": f"{round(n * 0.5, 4)}{unit}", "high": f"{round(n * 2, 4)}{unit}"}


def setting(where, obj, field, val, extra=None):
    """One flag, variable or ConfigMap key: a candidate, a set-aside, or nothing."""
    vk = value_kind(val)
    if not vk:
        return None, None
    why = set_aside(field, "number")
    if why:
        return None, {"where": where, "why": why, "now": val}
    kind = kind_of(field)
    if not kind:
        return None, None
    c = {"where": where, "object": obj, "field": field, "type": vk, "moves": kind, "more_capacity_guess": direction(field),
         "native": val, "native_value": val, "range": scaled_range(val), "range_from": "half to twice the value it runs with",
         "acts_now": True, "status": ADVICE}
    c.update(extra or {})
    return c, None


def controller_candidates(ctrl, known_names):
    found, aside = [], []
    nm = ctrl["name"].lower()
    is_known = any(k in nm for k in known_names)
    obj = f"{ctrl['kind']} {ctrl['namespace']}/{ctrl['name']}"
    for c in ctrl["containers"]:
        argv = [str(a) for a in list(c.get("command") or []) + list(c.get("args") or [])]
        pairs, i = [], 0
        while i < len(argv):
            a = argv[i]
            if a.startswith("-") and "=" in a:
                pairs.append(tuple(a.lstrip("-").split("=", 1)))
            elif a.startswith("-") and i + 1 < len(argv) and not argv[i + 1].startswith("-"):
                pairs.append((a.lstrip("-"), argv[i + 1]))
                i += 1
            i += 1
        for k, val in pairs:
            f, a = setting(f"{obj} container {c['name']} flag --{k}", obj, f"--{k}", val,
                           {"known_manager": is_known, "container": c["name"], "embed": "args",
                            "resource": f"{ctrl['kind']}s.apps", "namespace": ctrl["namespace"], "name": ctrl["name"]})
            found += [f] if f else []
            aside += [a] if a else []
        for e in c.get("env") or []:
            f, a = setting(f"{obj} container {c['name']} env {e['name']}", obj, e["name"], e["value"],
                           {"known_manager": is_known, "container": c["name"], "embed": "env",
                            "resource": f"{ctrl['kind']}s.apps", "namespace": ctrl["namespace"], "name": ctrl["name"]})
            found += [f] if f else []
            aside += [a] if a else []
    return found, aside


GOFLAG = re.compile(r"^  -([A-Za-z0-9][\w.-]*)(?: (\w[\w.\[\]]*))?\s*$")                 # Go's flag package
PFLAG = re.compile(r"^\s+(?:-\w, )?--([A-Za-z0-9][\w.-]*)(?: (\w[\w.\[\]]*))?\s{2,}(.*)$")  # spf13/pflag
DEFAULT = re.compile(r"\(default (\"?)([^)\"]*)\1\)\s*$")


def parse_help(text):
    """A program's own manual (its --help) read as (flag, type, the maker's words, default): Go's flag layout (the flag on
    one line, its words on the next) and pflag's (one line each)."""
    out, lines = [], (text or "").splitlines()
    for i, ln in enumerate(lines):
        m = GOFLAG.match(ln)
        if m:
            words = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].startswith(("    ", "\t")) else ""
            d = DEFAULT.search(words)
            out.append((m.group(1), m.group(2) or "bool", words, d.group(2) if d else None))
            continue
        m = PFLAG.match(ln)
        if m:
            d = DEFAULT.search(m.group(3))
            out.append((m.group(1), m.group(2) or "bool", m.group(3).strip(), d.group(2) if d else None))
    return out


def env_name(flag):
    return flag.upper().replace("-", "_").replace(".", "_")


def help_candidates(ctrl, texts, known_names):
    """Every flag a program's own manual lists that it does not run with yet, read like a set flag from its default; where
    the program already takes some flags as environment variables (their names the flags' in capitals), the variable's name."""
    found, aside = [], []
    obj = f"{ctrl['kind']} {ctrl['namespace']}/{ctrl['name']}"
    is_known = any(k in ctrl["name"].lower() for k in known_names)
    for c in ctrl["containers"]:
        text = texts.get(f"{ctrl['namespace']}/{ctrl['name']}/{c['name']}")
        if not text:
            continue
        flags = parse_help(text)
        argv = " ".join(str(a) for a in list(c.get("command") or []) + list(c.get("args") or []))
        envs = {e["name"] for e in c.get("env") or []}
        by_env = any(env_name(f) in envs for f, *_ in flags)       # this program reads its flags from the environment
        for f, typ, words, default in flags:
            if re.search(rf"(^|\s)--?{re.escape(f)}(=|\s|$)", argv) or env_name(f) in envs:
                continue                                           # already set: read as a set flag above
            if typ == "bool" or default is None:
                continue
            field = env_name(f) if by_env else f"--{f}"
            where = f"{obj} container {c['name']} {'env' if by_env else 'flag'} {field} (its own manual)"
            vk = value_kind(default)
            if not vk:
                continue
            why = set_aside(f, "number")
            if why:
                aside.append({"where": where, "why": why, "now": default})
                continue
            kind = kind_of(f, words)
            if not kind:
                continue
            found.append({"where": where, "object": obj, "field": field, "type": vk, "moves": kind,
                          "more_capacity_guess": direction(f), "native": f"{default} (the maker's default)",
                          "maker_says": words[:240], "range": scaled_range(default),
                          "range_from": "half to twice the maker's default", "acts_now": True, "status": ADVICE,
                          "read_from": "the program's own manual (--help)", "known_manager": is_known,
                          "native_value": default, "container": c["name"], "embed": "env" if by_env else "args",
                          "resource": f"{ctrl['kind']}s.apps", "namespace": ctrl["namespace"], "name": ctrl["name"]})
    return found, aside


def doc_leaves(doc, prefix=""):
    """Every scalar inside a settings document (YAML or JSON in a ConfigMap key), as (dotted path, value)."""
    if isinstance(doc, dict):
        for k in sorted(doc, key=str):
            yield from doc_leaves(doc[k], f"{prefix}.{k}" if prefix else str(k))
    elif not isinstance(doc, list) and doc is not None and prefix:
        yield prefix, doc


def configmap_candidates(cm):
    found, aside = [], []
    obj = f"ConfigMap {cm['namespace']}/{cm['name']}"
    for k in sorted(cm["data"]):
        text = cm["data"][k]
        if "\n" in text or text.strip().startswith("{"):     # a settings document (YAML or JSON): every setting inside it
            try:
                doc = yaml.safe_load(text)
            except yaml.YAMLError:
                continue
            for path, val in doc_leaves(doc):
                if isinstance(val, bool):
                    continue
                f, a = setting(f"{obj} key {k} {path}", obj, f"{k}:{path}", val,
                               {"resource": "configmaps", "namespace": cm["namespace"], "name": cm["name"], "embed": "yaml",
                                "doc_key": k, "doc_field": path})
                found += [f] if f else []
                aside += [a] if a else []
            continue
        f, a = setting(f"{obj} key {k}", obj, k, cm["data"][k],
                       {"resource": "configmaps", "namespace": cm["namespace"], "name": cm["name"], "embed": ""})
        found += [f] if f else []
        aside += [a] if a else []
    return found, aside


def report(facts):
    known_crds, known_names = known()
    rep = {"what": "self-wiring step 3: what can be turned on this stack beyond the organism's tables",
           "read_only": True, "advice_only": True, "status": ADVICE,
           "object_types": {"served": len(facts["crds"]), "known_to_the_tables": 0, "unseen": 0},
           "unseen_types": [], "candidates": [], "set_aside": []}
    for crd in sorted(facts["crds"], key=lambda c: c["name"]):
        if crd["name"].lower() in known_crds:
            rep["object_types"]["known_to_the_tables"] += 1
            continue
        rep["object_types"]["unseen"] += 1
        objs = facts["objects"].get(crd["name"], [])
        f, a = type_candidates(crd, objs)
        mf, ma = map_candidates(crd, objs)
        f, a = f + mf + requirement_candidates(crd, objs), a + ma
        rep["unseen_types"].append({"type": crd["name"], "kind": crd["kind"], "live_objects": len(objs),
                                    "candidates": len(f), "set_aside": len(a)})
        rep["candidates"] += f
        rep["set_aside"] += a
    for ctrl in sorted(facts["controllers"], key=lambda c: (c["namespace"], c["name"])):
        f, a = controller_candidates(ctrl, known_names)
        rep["candidates"] += [x for x in f if not x["known_manager"]]
        rep["set_aside"] += a
        f, a = help_candidates(ctrl, facts.get("help") or {}, known_names)
        rep["candidates"] += [x for x in f if not x["known_manager"]]
        rep["set_aside"] += a
    for cm in sorted(facts["configmaps"], key=lambda c: (c["namespace"], c["name"])):
        f, a = configmap_candidates(cm)
        rep["candidates"] += f
        rep["set_aside"] += a
    rep["by_kind"] = dict(sorted(Counter(c["moves"] for c in rep["candidates"]).items()))
    rep["count"] = len(rep["candidates"])
    rep["acting_now"] = sum(1 for c in rep["candidates"] if c["acts_now"])
    rep["waiting_for_an_object"] = rep["count"] - rep["acting_now"]
    return rep


def text(rep):
    lines = [rep["what"], f"read only; {ADVICE}",
             f"object types served: {rep['object_types']['served']}; known to the tables: "
             f"{rep['object_types']['known_to_the_tables']}; unseen: {rep['object_types']['unseen']}",
             f"candidate knobs: {rep['count']} {rep['by_kind']}: {rep['acting_now']} on objects or controllers that run "
             f"now, {rep['waiting_for_an_object']} on types with no object yet (nothing to move until one exists); set "
             f"aside, each with its reason: {len(rep['set_aside'])}", "", "On what runs now:"]
    for c in sorted(rep["candidates"], key=lambda c: not c["acts_now"]):
        if not c["acts_now"] and lines[-1] != "On types with no object yet:":
            lines += ["", "On types with no object yet:"]
        rng = c["range"]
        r = ("one of " + "/".join(map(str, rng["choices"]))) if rng and "choices" in rng else \
            (f"{rng['low']} .. {rng['high']}" if rng else "none proposed")
        lines.append(f"  {c['moves']:9s} {c['where']}: native {c['native']!s}; range {r} ({c['range_from']}); "
                     f"more capacity {c['more_capacity_guess']} (a guess: the trial decides)")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--facts", help="report from facts recorded earlier (JSON); no cluster needed")
    ap.add_argument("--record", help="keep the facts read (JSON)")
    ap.add_argument("--json", help="write the report as JSON")
    ap.add_argument("--blind", action="store_true", help="hide the organism's tables: read everything as unseen")
    ap.add_argument("--no-open-maps", action="store_true", help="the reader as first built: no keys read inside open maps")
    ap.add_argument("--manuals", help="a folder of programs' own manuals, NAMESPACE_NAME_CONTAINER.txt (their --help), "
                    "read where a pod cannot be asked (machines that run no containers)")
    a = ap.parse_args()
    global BLIND, OPEN_MAPS
    BLIND, OPEN_MAPS = a.blind, not a.no_open_maps
    facts = json.loads(Path(a.facts).read_text()) if a.facts else collect(a.kubectl)
    if a.manuals:
        for f in glob.glob(os.path.join(a.manuals, "*.txt")):
            ns, name, cont = Path(f).stem.split("_", 2)
            facts.setdefault("help", {})[f"{ns}/{name}/{cont}"] = Path(f).read_text()
    if a.record:
        Path(a.record).write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    rep = report(facts)
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    print(text(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
