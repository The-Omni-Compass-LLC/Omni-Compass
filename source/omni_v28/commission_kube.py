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

The twenty-second stamp adds two more forms of lever, each still written compare-and-set at the source:

  args, env  a start-up setting of one container in a workload's pod template (a flag "--name=value" in its arguments,
             a variable in its environment): the patch tests the container's whole list is the one read, then writes it
             with the one item changed; the template change makes the workload roll its pods out, and the write returns
             only when every pod runs the new value (kubectl rollout status) and the body has settled. Screening these
             restarts pods, so self-wiring offers them only where the operator grants restarts.
  doc        a setting inside a settings document (YAML or JSON) in a ConfigMap key: the patch tests the whole document
             is the one read, then writes it with the one line changed (the wire layer's own editor, every other line
             kept); the write returns after the time a mounted file takes to reach the pods and the program to read it
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omni_v28.commission import feed_window  # noqa: E402,F401  (the feed reader every plug shares)
from omni_v28.wires import NOT_SET, list_set, list_value, yaml_get, yaml_keys, yaml_set  # noqa: E402

KUBE_KINDS = ("capacity", "pacing", "size", "threads", "batching")
FORMS = ("field", "args", "env", "doc")
WORKLOADS = ("deployments.apps", "daemonsets.apps", "statefulsets.apps")


def esc(key):
    """A key as one JSON pointer step (RFC 6901)."""
    return str(key).replace("~", "~0").replace("/", "~1")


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

    def __init__(self, knobs, kubectl="kubectl", run=subprocess.run, rollout_s=300, settle_s=15.0, doc_settle_s=90.0,
                 sleep=time.sleep):
        self.knobs, targets = {}, set()
        for x in knobs:
            form = x.get("form", "field")
            if form not in FORMS:
                raise ValueError(f"{x.get('lever')}: no such form of lever ({form})")
            if form == "field":
                if not str(x.get("pointer", "")).startswith(("/spec/", "/data/")):
                    raise ValueError(f"{x.get('lever')}: only a field under /spec or /data is a lever")
                target = (x["resource"].lower(), x["namespace"], x["name"], x["pointer"])
            elif form in ("args", "env"):
                if str(x.get("resource", "")).lower() not in WORKLOADS or not x.get("container") or not x.get("item"):
                    raise ValueError(f"{x.get('lever')}: a start-up setting names a workload, its container and its item")
                target = (x["resource"].lower(), x["namespace"], x["name"], form, x["container"], x["item"])
            else:
                if x.get("resource") != "configmaps" or not x.get("key") or not x.get("field"):
                    raise ValueError(f"{x.get('lever')}: a setting in a document names its ConfigMap, key and field")
                target = (x["resource"], x["namespace"], x["name"], "doc", x["key"], x["field"])
            if x["lever"] in self.knobs:
                raise ValueError(f"{x['lever']}: named twice")
            if target in targets:
                raise ValueError(f"{x['lever']}: the same field is already another lever")
            targets.add(target)
            self.knobs[x["lever"]] = x
        self.kubectl, self.run, self.sleep = kubectl, run, sleep
        self.rollout_s, self.settle_s, self.doc_settle_s = rollout_s, settle_s, doc_settle_s
        self.doc_native = {}                 # each settings document as first read: handed back byte for byte

    def _obj(self, x):
        r = self.run([self.kubectl, "-n", x["namespace"], "get", x["resource"].lower(), x["name"], "-o", "json"],
                     capture_output=True, text=True, timeout=30, check=True)
        return json.loads(r.stdout)

    @staticmethod
    def _list(x, obj):
        """(the container's position, the pointer to its list, the list or None). Flags are read where the wire layer
        writes them (tools/wire_v28.py): in the arguments, or in the command when the container has no arguments and
        its command carries flags (the cluster autoscaler, kube-proxy)."""
        cs = obj["spec"]["template"]["spec"]["containers"]
        i = next((k for k, c in enumerate(cs) if c.get("name") == x["container"]), None)
        if i is None:
            raise KeyError(f"{x['lever']}: no container {x['container']} in {x['name']}")
        c, part = cs[i], x["form"]
        if part == "args" and "args" not in c and any(isinstance(v, str) and v.startswith("--")
                                                      for v in c.get("command") or []):
            part = "command"
        return i, f"/spec/template/spec/containers/{i}/{part}", c.get(part)

    def _value(self, x, obj):
        form = x.get("form", "field")
        if form == "field":
            return at(obj, x["pointer"])
        if form in ("args", "env"):
            v = list_value(form, self._list(x, obj)[2], x["item"])
            return NOT_SET if v is None else v           # a variable read from a secret or a field: not a value moved
        text = (obj.get("data") or {}).get(x["key"])
        if text is not None:
            self.doc_native.setdefault((x["namespace"], x["name"], x["key"]), text)
        return NOT_SET if text is None else yaml_get(text, yaml_keys(x["field"]))

    @staticmethod
    def _rebuild(native, mine, values):
        """The document as first read with each of Omni's settings in it at the value given (a setting at its first-read
        value leaves its line untouched)."""
        text = native
        for k in sorted(mine):
            keys = yaml_keys(mine[k]["field"])
            if text is not None and values[k] != text_of(yaml_get(native, keys)):
                text = yaml_set(text, keys, values[k])
        return text

    def read(self, lever):
        """The lever's value as text; "not set" where the field, the container or the document is not there (nothing to
        step, so the lever is never tried, rather than the whole run stopping on it)."""
        x = self.knobs[lever]
        try:
            return text_of(self._value(x, self._obj(x)))
        except (KeyError, IndexError, TypeError, ValueError):
            return NOT_SET

    def write(self, lever, value, expect=None):
        """The patch tests the value Omni expects (the outside audit's finding 1: a value read again here would let a
        change made since the mechanism's check pass as Omni's own); the field's present value only gives the type. A
        list or a document is tested whole, at the source, after the one setting in it is found at the value Omni
        expects; a setting not there (or read from elsewhere) is never added."""
        if expect is None:
            raise ValueError("a write names the value it expects: never one read again here")
        x = self.knobs[lever]
        form = x.get("form", "field")
        obj = self._obj(x)
        try:
            patch = self._patch(x, form, obj, lever, value, expect)
        except (KeyError, IndexError, TypeError, ValueError):
            return False                     # the field, container or document is not there: nothing written
        if patch is None:
            return False
        r = self.run([self.kubectl, "-n", x["namespace"], "patch", x["resource"].lower(), x["name"], "--type=json", "-p",
                      json.dumps(patch, separators=(",", ":"))], capture_output=True, text=True, timeout=30, check=False)
        if r.returncode != 0:
            return False
        if form in ("args", "env"):
            # the template changed: the workload rolls its pods out; the write is done when every pod runs the new value
            # (a rollout that does not finish is reported refused, and the screen hands the setting back)
            rr = self.run([self.kubectl, "-n", x["namespace"], "rollout", "status", f"{x['resource'].lower()}/{x['name']}",
                           f"--timeout={int(self.rollout_s)}s"], capture_output=True, text=True,
                          timeout=int(self.rollout_s) + 60, check=False)
            if rr.returncode != 0:
                return False
            self.sleep(self.settle_s)
        elif form == "doc":
            self.sleep(self.doc_settle_s)               # a mounted file reaches the pods within a minute or so
        return True

    def _patch(self, x, form, obj, lever, value, expect):
        """The JSON patch for one write, or None where the setting is not at the value Omni expects."""
        ident = ([{"op": "test", "path": "/metadata/uid", "value": x["uid"]}] if x.get("uid") else [])
        if form == "field":
            old = at(obj, x["pointer"])
            patch = ident + [{"op": "test", "path": x["pointer"], "value": typed(expect, old)},
                             {"op": "replace", "path": x["pointer"], "value": typed(value, old)}]
        elif form in ("args", "env"):
            i, ptr, items = self._list(x, obj)
            cur = list_value(form, items, x["item"])
            if items is None or cur is None or cur == NOT_SET or text_of(cur) != str(expect):
                return None
            patch = ident + [{"op": "test", "path": f"/spec/template/spec/containers/{i}/name", "value": x["container"]},
                             {"op": "test", "path": ptr, "value": items},
                             {"op": "replace", "path": ptr, "value": list_set(form, items, x["item"], str(value))}]
        else:
            text = (obj.get("data") or {}).get(x["key"])
            keys = yaml_keys(x["field"])
            cur = yaml_get(text, keys) if text is not None else NOT_SET
            new_text = yaml_set(text, keys, str(value)) if cur != NOT_SET and text_of(cur) == str(expect) else None
            native = self.doc_native.get((x["namespace"], x["name"], x["key"]))
            if new_text is not None and native is not None:
                # while the document holds nothing but the first read with Omni's own settings in it, it is written as
                # that first read with Omni's settings as they will stand: every setting handed back leaves its line as
                # it was, spacing and comments too, and the whole document back byte for byte when all are; a change by
                # anyone else in the file keeps the plain one-line edit, which never writes over it
                mine = {k: y for k, y in self.knobs.items() if y.get("form") == "doc" and
                        (y["namespace"], y["name"], y["key"]) == (x["namespace"], x["name"], x["key"])}
                now = {k: (str(expect) if k == lever else text_of(yaml_get(text, yaml_keys(y["field"]))))
                       for k, y in mine.items()}
                want = dict(now, **{lever: str(value)})
                if text == self._rebuild(native, mine, now):
                    new_text = self._rebuild(native, mine, want)
            if new_text is None:
                return None
            ptr = "/data/" + esc(x["key"])
            patch = ident + [{"op": "test", "path": ptr, "value": text}, {"op": "replace", "path": ptr, "value": new_text}]
        return patch

    def levers(self):
        return [{"lever": k, "kind": x["kind"], "value": self.read(k), "live": True,
                 **{f: x[f] for f in ("envelope", "floor") if f in x}} for k, x in sorted(self.knobs.items())]
