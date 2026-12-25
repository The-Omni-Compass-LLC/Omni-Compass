# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The v28 wire: the five steps every manager setting takes (docs/ORGANISM_V28.md section 4).

  1 find       tools/discover_v28.py (the manager is on the cluster)
  2 read       locate(): where the setting lives in its object, and its value (or "not set")
  3 snapshot   the read values, kept on disk and in the kill switch's registry as the commands that put them back,
               before the first write
  4 move       plan_move(): one step toward more or less capacity, inside the wire's safe range, in the setting's own
               type and unit; refused, never guessed, when the range cannot be sized or the field is not there to move
  5 hand back  plan_handback(): every setting written back to its snapshot value; a setting the operator never set is
               removed again, so nothing Omni-Compass wrote is left behind

The functions here are pure (no cluster): the C++ twin (cpp/v28/wire.cpp) computes the same moves and the same patches,
and tools/wire_v28_parity.py proves it. tools/wire_v28.py drives them against a cluster through kubectl, in watch,
recommend or auto, under the master switch (omnicompass/master.py).
"""
from __future__ import annotations

import json
import re

NOT_SET = "not set"
QTY = re.compile(r"^(-?\d+(?:\.\d+)?)([A-Za-z%]*)$")
SIDE = {"+": 1, "-": -1}


# ---------------------------------------------------------------------------------------------------------------
# step 2: read
def _segments(field):
    """wires_v28.csv's field notation, cut into (key, selector) pairs. selector: None for a plain key, "" for every item
    of a list, or a name: the list item whose name, type or resource name it is."""
    out = []
    for part in field.replace("].", "]/").replace(".", "/").split("/"):
        if not part:
            continue
        if "[" in part:
            key, sel = part.split("[", 1)
            out.append((key, sel.rstrip("]")))
        else:
            out.append((part, None))
    return out


def _item_matches(item, sel):
    return sel == "" or (isinstance(item, dict) and sel in (item.get("name"), item.get("type"),
                                                           (item.get("resource") or {}).get("name")))


def locate(obj, field):
    """Where the field lives in obj: a list of (JSON pointer, value, in_list). A field missing on a path of plain keys
    comes back once with value NOT_SET and its would-be pointer (it can be set with a merge); missing under a list
    selector it comes back as nothing (there is no item to set it in)."""
    found = [("", obj, False)]
    for key, sel in _segments(field):
        nxt = []
        for ptr, cur, inl in found:
            if cur == NOT_SET:
                if sel is None:
                    nxt.append((ptr + "/" + key, NOT_SET, inl))
                continue
            v = cur.get(key) if isinstance(cur, dict) else None
            if v is None:
                if sel is None and isinstance(cur, dict):
                    nxt.append((ptr + "/" + key, NOT_SET, inl))
                continue
            if sel is None:
                nxt.append((ptr + "/" + key, v, inl))
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    if _item_matches(item, sel):
                        nxt.append((f"{ptr}/{key}/{i}", item, True))
        found = nxt
    return found


def field_path(obj_kind, field):
    """A wire's field made exact for its object (the HPA's CPU metric names its resource one level down)."""
    if obj_kind == "HorizontalPodAutoscaler" and field == "spec.metrics[cpu].target.averageUtilization":
        return "spec.metrics[cpu].resource.target.averageUtilization"
    return field


# ---------------------------------------------------------------------------------------------------------------
# step 4: move
def quantity(v):
    """(number, suffix, kind) for a value a wire can move: an int, a float, or a string such as "16", "500", "64Gi";
    None for anything else (a named choice, a duration string, NOT_SET)."""
    if isinstance(v, bool) or v is None or v == NOT_SET:
        return None
    if isinstance(v, int):
        return float(v), "", "int"
    if isinstance(v, float):
        return v, "", "float"
    if isinstance(v, str):
        m = QTY.match(v.strip())
        if m:
            return float(m.group(1)), m.group(2), ("str-int" if "." not in m.group(1) else "str-float")
    return None


def fmt_number(x):
    """A float as both twins write it: four decimals, trailing zeros cut."""
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def like(original_kind, suffix, x):
    """x in the original's own type: an int stays an int (rounded), a string keeps its unit."""
    if original_kind in ("int", "str-int"):
        n = int(round(x))
        return n if original_kind == "int" else f"{n}{suffix}"
    if original_kind == "float":
        return float(fmt_number(x))
    return f"{fmt_number(x)}{suffix}"


def bound(text, base, copies):
    """A wire's low or high as a number: a plain number; "N a copy" (N times the copies); "the stack's" or "stack" (the
    snapshot's own value), with "x K" times it. None when it cannot be sized (the card's, the operator's, a choice)."""
    t = str(text).strip()
    q = quantity(t)
    if q and not q[1]:
        return q[0]
    m = re.match(r"^(-?\d+(?:\.\d+)?) a copy$", t)
    if m:
        return float(m.group(1)) * copies
    m = re.match(r"^(?:the stack's|stack)(?: x (\d+(?:\.\d+)?))?$", t)
    if m and base is not None:
        return base * (float(m.group(1)) if m.group(1) else 1.0)
    return None


def plan_move(wire, value, copies, direction, step):
    """One step for one setting. Returns {"value": new} or {"refused": why}. value is the setting's present value (the
    snapshot's, or the last one written); when it == NOT_SET the wire's documented native default is the base."""
    more = wire["more_capacity"]
    if more not in SIDE:
        return {"refused": "a named choice: moved only by the brain's trial, not by a direction"}
    if direction not in ("more", "less"):
        return {"refused": f"unknown direction {direction!r}"}
    base_q = quantity(value) if value != NOT_SET else quantity(wire["native_default"].split(" ")[0])
    if base_q is None:
        return {"refused": "the present value is not a number this wire can move"}
    base, suffix, kind = base_q
    nd = wire["native_default"]
    if nd.endswith(" (none)"):                # a documented "no limit" value: a step from it would set a limit
        sq = quantity(nd.split(" ")[0])
        if sq is not None and base == sq[0]:
            return {"refused": "the present value means no limit; a step would set one"}
    if value == NOT_SET:                    # a field the operator never set: a plain number, or a string where the
        integral = float(base).is_integer()  # object holds only strings (the wire's write_as)
        if wire.get("write_as") == "string":
            kind, suffix = ("str-int" if integral else "str-float"), ""
        else:
            kind, suffix = ("int" if integral else "float"), ""
    lo, hi = bound(wire["low"], base, copies), bound(wire["high"], base, copies)
    if lo is None or hi is None:
        return {"refused": "the safe range cannot be sized here"}
    if lo > hi:
        lo, hi = hi, lo
    sign = SIDE[more] * (1 if direction == "more" else -1)
    x = min(hi, max(lo, base + sign * step * (hi - lo)))
    return {"value": like(kind, suffix, x), "low": like(kind, suffix, lo), "high": like(kind, suffix, hi)}


# ---------------------------------------------------------------------------------------------------------------
# the patches (steps 4 and 5)
def _merge_doc(pointer, value):
    keys = [k for k in pointer.split("/") if k]
    doc = value
    for k in reversed(keys):
        doc = {k: doc}
    return doc


def patch_for(pointer, in_list, old, new, guard=None):
    """(type, body) for kubectl patch: a merge patch on a path of plain keys (it creates or, with None, removes the
    field), a JSON patch on a list item (with a test on the item's identity first, so a reordered list is never written
    to the wrong item)."""
    if not in_list:
        return "merge", json.dumps(_merge_doc(pointer, None if new == NOT_SET else new), separators=(",", ":"),
                                   ensure_ascii=False)
    ops = []
    if guard:
        ops.append({"op": "test", "path": guard[0], "value": guard[1]})
    if new == NOT_SET:
        ops.append({"op": "remove", "path": pointer})
    else:
        ops.append({"op": "replace" if old != NOT_SET else "add", "path": pointer, "value": new})
    return "json", json.dumps(ops, separators=(",", ":"), ensure_ascii=False)


def guard_for(obj, pointer):
    """The identity test for a list item: the item's name (or type, or resource name) at the pointer's list level."""
    parts = pointer.split("/")
    for i in range(len(parts) - 1, 0, -1):
        if parts[i].isdigit():
            item_ptr = "/".join(parts[: i + 1])
            cur = obj
            for k in [p for p in item_ptr.split("/") if p]:
                cur = cur[int(k)] if isinstance(cur, list) else cur.get(k)
            if isinstance(cur, dict) and "name" in cur:
                return (item_ptr + "/name", cur["name"])
            if isinstance(cur, dict) and isinstance(cur.get("resource"), dict) and "name" in cur["resource"]:
                return (item_ptr + "/resource/name", cur["resource"]["name"])
            if isinstance(cur, dict) and "type" in cur:
                return (item_ptr + "/type", cur["type"])
            return None
    return None


def absent_from(obj, pointer):
    """For a field that is not set: the shallowest part of its path that is missing (the part a merge creates, and the
    part the hand-back removes, so no empty parent is left behind)."""
    cur, path = obj, ""
    for k in [x for x in pointer.split("/") if x]:
        path += "/" + k
        if isinstance(cur, list) and k.isdigit() and int(k) < len(cur):
            cur = cur[int(k)]
        elif isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return path
    return pointer


def plan_handback(entry):
    """The patch that puts one snapshot entry back: its original value, or, if it was not set, everything the move
    created removed again (from the shallowest part that was missing); a setting inside a document: the document whole,
    as snapshotted."""
    if entry.get("embed_key"):
        return "merge", embed_handback(entry["embed_key"], entry["embed_text"])
    if entry.get("list_kind"):                 # a manager's start-up list, as snapshotted (or removed if it had none)
        return list_handback(entry["list_pointer"], entry.get("list_original"))
    if entry["original"] == NOT_SET and not entry["in_list"]:
        return patch_for(entry.get("absent_from") or entry["pointer"], False, "present", NOT_SET)
    return patch_for(entry["pointer"], entry["in_list"], NOT_SET if entry["original"] == NOT_SET else "present",
                     entry["original"], entry.get("guard"))


# ---------------------------------------------------------------------------------------------------------------
# a setting inside a JSON document held in a ConfigMap key (the cluster-proportional-autoscaler's "linear", Koordinator's
# slo-controller-config): read fresh, the one field set, written back whole on condition the ConfigMap has not changed
# since it was read (its resourceVersion); every other byte of the document as it was. Handed back whole, as snapshotted.
class _Num(float):
    """A number read from a document, kept with its own text, so the document is written back byte for byte."""
    def __new__(cls, text):
        o = super().__new__(cls, float(text))
        o.text = text
        return o


class _Raw(str):
    """A value already written as JSON text (a new value, written as the patches write it)."""


def jstr(s):
    """A string as the C++ twin writes it (cpp/v28/plan.hpp jstr): the same escapes, a control character as \\u00XX,
    every other character as it is (UTF-8)."""
    out = ['"']
    for ch in s:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _dump(v):
    if isinstance(v, _Raw):
        return str(v)
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, _Num):
        return v.text
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return json.dumps(v)
    if isinstance(v, str):
        return jstr(v)
    if isinstance(v, list):
        return "[" + ",".join(_dump(x) for x in v) + "]"
    return "{" + ",".join(jstr(k) + ":" + _dump(x) for k, x in v.items()) + "}"


def embed_doc(text):
    """The document in a ConfigMap key ({} when the key is empty or absent)."""
    return json.loads(text, parse_float=_Num) if text and text.strip() else {}


def _value_text(v):
    """A new value's JSON text, exactly as the C++ twin writes a value (cpp/v28/plan.hpp json)."""
    return jstr(v) if isinstance(v, str) else json.dumps(v)


def embed_set(text, pointer, new):
    """The document's text with one field set (new) or removed (NOT_SET); missing parents made, as a merge makes them."""
    doc = embed_doc(text)
    keys = [k for k in pointer.split("/") if k]
    cur = doc
    for k in keys[:-1]:
        if isinstance(cur, list):
            cur = cur[int(k)]
            continue
        if not isinstance(cur.get(k), (dict, list)):
            cur[k] = {}
        cur = cur[k]
    last = keys[-1]
    if new == NOT_SET:
        if isinstance(cur, dict):
            cur.pop(last, None)
    elif isinstance(cur, list):
        cur[int(last)] = _Raw(_value_text(new))
    else:
        cur[last] = _Raw(_value_text(new))
    return _dump(doc)


def embed_patch(key, text, pointer, new, resource_version=""):
    """The merge patch for one setting in a document: the whole document written back with the field changed, on
    condition (the resourceVersion read with it) that nothing changed the ConfigMap in between."""
    meta = '"metadata":{"resourceVersion":' + jstr(resource_version) + "}," if resource_version else ""
    return "{" + meta + '"data":{' + jstr(key) + ":" + jstr(embed_set(text, pointer, new)) + "}}"


def embed_handback(key, original_text):
    """The document put back whole, as snapshotted (the key removed if it was not there)."""
    return '{"data":{' + jstr(key) + ":" + ("null" if original_text == NOT_SET else jstr(original_text)) + "}}"


# ---------------------------------------------------------------------------------------------------------------
# a setting in a manager's own start-up (the founder's order of 25 December: every manager applies, every setting wired):
# a flag in its container's arguments ("--name=value") or a variable in its environment ({"name": ..., "value": ...}).
# The manager reads it at its start, so the wire writes the container's whole list back with the one item set, on
# condition the list is still the one read (a JSON test, then the list); the Deployment then restarts the manager with it.
# The hand-back writes the list as snapshotted (or removes it if the container had none) and the manager restarts with its
# own settings again. The C++ twin (cpp/v28/plan.hpp, list_*) writes the same lists and the same patches.
ARGS, ENV = "args", "env"


def list_value(kind, items, name):
    """The setting's value in the list: the text after "name=" in the arguments, the variable's value in the environment;
    NOT_SET when absent; None when it is there but not a value this wire moves (a variable read from a secret or a field)."""
    for it in items or []:
        if kind == ARGS and isinstance(it, str) and it.startswith(name + "="):
            return it[len(name) + 1:]
        if kind == ENV and isinstance(it, dict) and it.get("name") == name:
            return it["value"] if isinstance(it.get("value"), str) and "valueFrom" not in it else None
    return NOT_SET


def list_set(kind, items, name, new):
    """The list with the one setting at new (a string): the matching item rewritten in place, else appended; every other
    item as it was."""
    out = [dict(it) if isinstance(it, dict) else it for it in (items or [])]
    for i, it in enumerate(out):
        if kind == ARGS and isinstance(it, str) and it.startswith(name + "="):
            out[i] = f"{name}={new}"
            return out
        if kind == ENV and isinstance(it, dict) and it.get("name") == name:
            it["value"] = new
            return out
    out.append(f"{name}={new}" if kind == ARGS else {"name": name, "value": new})
    return out


def list_text(new, unit=""):
    """A new value as a start-up list holds it: text; a bare number of a duration setting (unit "s" or "h") gets its
    unit, as Go's flag parser asks ("70s", never "70", which the manager would refuse at its start)."""
    text = new if isinstance(new, str) else (str(new) if isinstance(new, int) else fmt_number(new))
    if unit in ("s", "h") and re.fullmatch(r"-?\d+(?:\.\d+)?", text):
        text += unit
    return text


def list_patch(pointer, old_items, new_items):
    """(type, body): a JSON patch that tests the list is still the one read (when the container had one), then writes
    the new list."""
    ops = []
    if old_items is not None:
        ops.append({"op": "test", "path": pointer, "value": old_items})
    ops.append({"op": "add", "path": pointer, "value": new_items})
    return "json", _dump(ops)


def list_handback(pointer, original_items):
    """(type, body): the list as snapshotted, or removed when the container had none."""
    if original_items is None:
        return "json", _dump([{"op": "remove", "path": pointer}])
    return "json", _dump([{"op": "add", "path": pointer, "value": original_items}])
