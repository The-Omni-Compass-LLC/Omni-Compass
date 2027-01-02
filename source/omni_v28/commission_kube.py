# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Kubernetes plug for the commissioning mechanism (omni_v28/commission.py, nineteenth stamp).

A lever is one field of one Kubernetes object: {"lever": a name, "kind": capacity | pacing | size | ..., "resource":
the object's type, "namespace", "name", "pointer": the field as a JSON pointer under /spec or /data}. The plug's hands:

  read     kubectl get the object, the field's value as text
  write    kubectl patch with a JSON patch that first tests the value it expects, then replaces it: the API server itself
           refuses the write if anyone changed the field since it was read (compare-and-set at the source, tested on
           the value, not on the object's version, which an autoscaler's status updates change every few seconds)
  measure  the body's work and cost over a window, from the same feed the governor reads (feed_window): the rows the
           feed adds during the window, the work their mean and the cost the window's machines over its work

Only fields under /spec or /data are levers; a pointer anywhere else is refused when the plug is built.
"""
from __future__ import annotations

import csv
import json
import subprocess
import time
from pathlib import Path

KUBE_KINDS = ("capacity", "pacing", "size", "threads", "batching")


def at(obj, pointer):
    """The value at a JSON pointer (RFC 6901: ~1 is /, ~0 is ~)."""
    for part in pointer.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def typed(text, like):
    """The text of a new value in the type the field holds now: a number stays a number, text stays text."""
    if isinstance(like, bool):
        return str(text).lower() in ("true", "yes", "1")
    if isinstance(like, int):
        return int(float(text))
    if isinstance(like, float):
        return float(text)
    return str(text)


def text_of(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


class KubePlug:
    def __init__(self, knobs, kubectl="kubectl", run=subprocess.run):
        self.knobs = {}
        for x in knobs:
            if not str(x.get("pointer", "")).startswith(("/spec/", "/data/")):
                raise ValueError(f"{x.get('lever')}: only a field under /spec or /data is a lever")
            if x["lever"] in self.knobs:
                raise ValueError(f"{x['lever']}: named twice")
            self.knobs[x["lever"]] = x
        self.kubectl, self.run = kubectl, run

    def _obj(self, x):
        r = self.run([self.kubectl, "-n", x["namespace"], "get", x["resource"], x["name"], "-o", "json"],
                     capture_output=True, text=True, timeout=30, check=True)
        return json.loads(r.stdout)

    def read(self, lever):
        return text_of(at(self._obj(self.knobs[lever]), self.knobs[lever]["pointer"]))

    def write(self, lever, value):
        x = self.knobs[lever]
        old = at(self._obj(x), x["pointer"])
        patch = [{"op": "test", "path": x["pointer"], "value": old},
                 {"op": "replace", "path": x["pointer"], "value": typed(value, old)}]
        r = self.run([self.kubectl, "-n", x["namespace"], "patch", x["resource"], x["name"], "--type=json", "-p",
                      json.dumps(patch, separators=(",", ":"))], capture_output=True, text=True, timeout=30, check=False)
        return r.returncode == 0

    def levers(self):
        return [{"lever": k, "kind": x["kind"], "value": self.read(k), "live": True} for k, x in sorted(self.knobs.items())]


def feed_window(path, seconds, cost="nodes", sleep=time.sleep):
    """The body over one window, from the governor's feed (a CSV the feed appends a row to every tick): the rows added
    while the window ran; the work their mean, the cost the sum of the cost column over the sum of the work (machines
    per unit of work by default; a measured resource column, e.g. resource_cpu_seconds, where the feed has one)."""
    path = Path(path)
    n0 = sum(1 for _ in path.open()) if path.exists() else 0
    sleep(seconds)
    with path.open() as f:
        rows = list(csv.DictReader(f))[max(0, n0 - 1):]
    w = c = 0.0
    n = 0
    for r in rows:
        try:
            wk, ck = float(r["work"]), float(r[cost])
        except (KeyError, TypeError, ValueError):
            continue
        if wk > 0.0 and ck >= 0.0:
            w += wk
            c += ck
            n += 1
    if n == 0 or c <= 0.0:
        return None
    return {"work": w / n, "cost": c / w}
