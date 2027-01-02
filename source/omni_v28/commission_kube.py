# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Kubernetes plug for the commissioning mechanism (omni_v28/commission.py, nineteenth stamp).

A lever is one field of one Kubernetes object: {"lever": a name, "kind": capacity | pacing | size | ..., "resource":
the object's type, "namespace", "name", "pointer": the field as a JSON pointer under /spec or /data}. The plug's hands:

  read     kubectl get the object, the field's value as text
  write    kubectl patch with a JSON patch that first tests the value Omni expects (the one it last left there), then
           replaces it: the API server itself refuses the write if anyone changed the field since (compare-and-set at the source, tested on
           the value, not on the object's version, which an autoscaler's status updates change every few seconds)
  measure  the body's work and cost over a window, from the same feed the governor reads (feed_window): the rows the
           feed adds during the window, the work their mean and the cost the window's machines over its work

Only fields under /spec or /data are levers; a pointer anywhere else is refused when the plug is built.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.commission import feed_window  # noqa: E402,F401  (the feed reader every plug shares)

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
    atomic = True            # the JSON patch's test is made by the API server in the same write

    def __init__(self, knobs, kubectl="kubectl", run=subprocess.run):
        self.knobs = {}
        for x in knobs:
            if not str(x.get("pointer", "")).startswith(("/spec/", "/data/")):
                raise ValueError(f"{x.get('lever')}: only a field under /spec or /data is a lever")
            if x["lever"] in self.knobs:
                raise ValueError(f"{x['lever']}: named twice")
            target = (x["resource"], x["namespace"], x["name"], x["pointer"])
            if any((y["resource"], y["namespace"], y["name"], y["pointer"]) == target for y in self.knobs.values()):
                raise ValueError(f"{x['lever']}: the same field is already another lever")
            self.knobs[x["lever"]] = x
        self.kubectl, self.run = kubectl, run

    def _obj(self, x):
        r = self.run([self.kubectl, "-n", x["namespace"], "get", x["resource"], x["name"], "-o", "json"],
                     capture_output=True, text=True, timeout=30, check=True)
        return json.loads(r.stdout)

    def read(self, lever):
        return text_of(at(self._obj(self.knobs[lever]), self.knobs[lever]["pointer"]))

    def write(self, lever, value, expect=None):
        """The patch tests the value Omni expects (the outside audit's finding 1: a value read again here would let a
        change made since the mechanism's check pass as Omni's own); the field's present value only gives the type."""
        if expect is None:
            raise ValueError("a write names the value it expects: never one read again here")
        x = self.knobs[lever]
        obj = self._obj(x)
        old = at(obj, x["pointer"])
        want = typed(expect, old)
        ident = ([{"op": "test", "path": "/metadata/uid", "value": x["uid"]}] if x.get("uid") else [])
        patch = ident + [{"op": "test", "path": x["pointer"], "value": want},
                 {"op": "replace", "path": x["pointer"], "value": typed(value, old)}]
        r = self.run([self.kubectl, "-n", x["namespace"], "patch", x["resource"], x["name"], "--type=json", "-p",
                      json.dumps(patch, separators=(",", ":"))], capture_output=True, text=True, timeout=30, check=False)
        return r.returncode == 0

    def levers(self):
        return [{"lever": k, "kind": x["kind"], "value": self.read(k), "live": True,
                 **{f: x[f] for f in ("envelope", "floor") if f in x}} for k, x in sorted(self.knobs.items())]
