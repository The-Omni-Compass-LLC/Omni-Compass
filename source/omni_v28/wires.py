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
# a setting measured in time takes a Go duration ("2m", "1h30m", "500ms"): it is read in the wire's own unit (s, ms, us,
# ns, h), whatever unit the operator wrote it in, and written back in that unit ("2m" on a setting in seconds is 120 s;
# a step writes "294s"), never its number read against the wrong unit
TIME_UNITS = {"ns": 1e-9, "us": 1e-6, "ms": 1e-3, "s": 1.0, "h": 3600.0}
_GO_UNITS = {"ns": 1e-9, "us": 1e-6, "ms": 1e-3, "s": 1.0, "m": 60.0, "h": 3600.0}
_GO_PART = re.compile(r"([0-9]+(?:\.[0-9]+)?)(ns|us|ms|s|m|h)")
_GO_DUR = re.compile(r"(?:[0-9]+(?:\.[0-9]+)?(?:ns|us|ms|s|m|h))+")


def go_in_unit(text, unit):
    """A Go duration read in a time unit (a number); None when the text is not one (a plain number is not)."""
    t = text.strip() if isinstance(text, str) else ""
    if unit not in TIME_UNITS or not _GO_DUR.fullmatch(t):
        return None
    parts = _GO_PART.findall(t)
    if len(parts) == 1 and parts[0][1] == unit:          # written in the wire's own unit: its number as written
        return float(parts[0][0])
    secs = 0.0
    for n, u in parts:
        secs += float(n) * _GO_UNITS[u]
    return secs / TIME_UNITS[unit]


# ---------------------------------------------------------------------------------------------------------------
# step 2: read
def _segments(field):
    """wires_v28.csv's field notation, cut into (key, selector) pairs. selector: None for a plain key, "" for every item
    of a list, or a name: the list item whose name, type or resource name it is. A key in braces is one key whatever it
    holds ("spec.kafka.config.{num.io.threads}": Kafka's settings are named with dots)."""
    out, cur, k = [], "", 0
    while k < len(field):
        c = field[k]
        if c == "{" and not cur:
            end = field.index("}", k)
            out.append((field[k + 1:end], None))
            k = end + 1
            if k < len(field) and field[k] == ".":
                k += 1
            continue
        if c == "." and not cur.endswith("]") and "[" not in cur or (c == "." and cur.endswith("]")):
            if cur:
                out.append(_one(cur))
            cur = ""
            k += 1
            continue
        cur += c
        k += 1
    if cur:
        out.append(_one(cur))
    return out


def _one(part):
    if "[" in part:
        key, sel = part.split("[", 1)
        return key, sel.rstrip("]")
    return part, None


def _join(segs):
    """The notation back from (key, selector) pairs; a key holding a dot goes back into braces."""
    return ".".join(("{" + k + "}" if "." in k else k) if s is None else f"{k}[{s}]" for k, s in segs)


def _item_matches(item, sel):
    """"" every item; "key=value" the item whose key holds the value (or a list holding it: a Karpenter budget's
    reasons); else the item whose name, type or resource name it is."""
    if sel == "":
        return True
    if not isinstance(item, dict):
        return False
    if "=" in sel:
        k, v = sel.split("=", 1)
        x = item.get(k)
        return x == v or (isinstance(x, list) and v in x)
    return sel in (item.get("name"), item.get("type"), (item.get("resource") or {}).get("name"))


def ptr_key(k):
    """A key as a JSON pointer writes it (RFC 6901): "~" as "~0", "/" as "~1" (an annotation such as
    "cluster-autoscaler.kwok.nodegroup/max-count" is one key, never two)."""
    return k.replace("~", "~0").replace("/", "~1")


def key_of(p):
    """A JSON pointer's part back to its key."""
    return p.replace("~1", "/").replace("~0", "~")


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
                    nxt.append((ptr + "/" + ptr_key(key), NOT_SET, inl))
                continue
            v = cur.get(key) if isinstance(cur, dict) else None
            if v is None:
                if sel is None and isinstance(cur, dict):
                    nxt.append((ptr + "/" + ptr_key(key), NOT_SET, inl))
                continue
            if sel is None:
                nxt.append((ptr + "/" + ptr_key(key), v, inl))
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    if _item_matches(item, sel):
                        nxt.append((f"{ptr}/{ptr_key(key)}/{i}", item, True))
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


def _decimal_text(t):
    """A plain number written with a decimal point ("1.0", "0.5"), not a multiple of the snapshot's value ("0.5x")."""
    t = (t or "").strip()
    return bool(re.match(r"-?\d+\.\d+", t)) and "x" not in t


def choices(wire):
    """A named choice's documented alternatives, in order: its low, its native default where that is neither, its high;
    a number among them carries the setting's own duration unit ("720" of a setting in hours reads "720h", as the object
    holds it)."""
    unit = duration_unit(wire.get("field", ""), wire.get("unit", ""))
    out = []
    nd = wire["native_default"].split(" (")[0].strip()
    for v in (wire["low"], "" if " " in nd or "'" in nd else nd, wire["high"]):   # a native that describes ("the
        v = v.strip()                                                          # host's") is no choice of its own
        if v and unit and quantity(v) is not None and not quantity(v)[1]:
            v += unit
        if v and v not in out:
            out.append(v)
    return out


def plan_move(wire, value, copies, direction, step):
    """One step for one setting. Returns {"value": new} or {"refused": why}. value is the setting's present value (the
    snapshot's, or the last one written); when it == NOT_SET the wire's documented native default is the base.

    Every setting that can be turned has a ladder (the founder's order of 25 December: anything with a knob is wired). A
    setting with a capacity side ("+" or "-") steps toward more or less capacity. A choice has no capacity side: a named
    choice steps through its documented alternatives in order (low, native, high; "more" the later one), a tenth of the
    range a rung being one alternative; a numeric choice steps through its range ("more" the higher number). The trial's
    verdict alone decides whether a step is kept."""
    more = wire["more_capacity"]
    if direction not in ("more", "less"):
        return {"refused": f"unknown direction {direction!r}"}
    if more == "choice":
        if quantity(wire["low"]) is None or quantity(wire["high"]) is None:      # a named choice
            opts = choices(wire)
            cur = wire["native_default"].split(" (")[0].strip() if value == NOT_SET else (value if isinstance(value, str) else None)
            if cur not in opts:
                return {"refused": "the present value is none of its documented choices"}
            n = int(step * 10 + 1e-9)
            j = min(len(opts) - 1, max(0, opts.index(cur) + (n if direction == "more" else -n)))
            return {"value": opts[j], "low": opts[0], "high": opts[-1]}
        side = 1                                                                 # a numeric choice: "more" the higher
    elif more in SIDE:
        side = SIDE[more]
    else:
        return {"refused": f"no ladder for a setting marked {more!r}"}
    base_q = quantity(value) if value != NOT_SET else quantity(wire["native_default"].split(" ")[0])
    if base_q is None:
        return {"refused": "the present value is not a number this wire can move"}
    base, suffix, kind = base_q
    if value != NOT_SET and go_in_unit(value, wire.get("unit", "")) is not None:   # a duration, in the wire's unit
        base = go_in_unit(value, wire["unit"])
        suffix, kind = wire["unit"], ("str-int" if float(base).is_integer() else "str-float")
    nd = wire["native_default"]
    if nd.endswith(" (none)"):                # a documented "no limit" value: a step from it would set a limit
        sq = quantity(nd.split(" ")[0])
        if sq is not None and base == sq[0]:
            return {"refused": "the present value means no limit; a step would set one"}
    # a decimal native default or bound ("1.0", "0.5") makes the setting decimal, whatever the operator wrote
    decimal = any(_decimal_text(t) for t in (nd.split(" ")[0], wire["low"], wire["high"]))
    if value == NOT_SET:                    # a field the operator never set: a plain number, or a string where the
        integral = float(base).is_integer() and not decimal   # object holds only strings (the wire's write_as)
        if wire.get("write_as") == "string":
            kind, suffix = ("str-int" if integral else "str-float"), ""
        else:
            kind, suffix = ("int" if integral else "float"), ""
    elif decimal and not suffix and kind in ("int", "str-int"):   # the operator's whole number ("4") on a decimal setting
        kind = "float" if kind == "int" else "str-float"
    lo, hi = bound(wire["low"], base, copies), bound(wire["high"], base, copies)
    if lo is None or hi is None:
        return {"refused": "the safe range cannot be sized here"}
    if lo > hi:
        lo, hi = hi, lo
    # the value the operator runs is inside the safe range by definition: a range that leaves it out reaches to it, so a
    # step never pulls a setting the wrong way into a range it was outside (an HPA at 5 under a range of 10 to 50 steps up
    # toward more, and stays where it is toward less, never up to 10)
    lo, hi = min(lo, base), max(hi, base)
    sign = side * (1 if direction == "more" else -1)
    x = min(hi, max(lo, base + sign * step * (hi - lo)))
    return {"value": like(kind, suffix, x), "low": like(kind, suffix, lo), "high": like(kind, suffix, hi)}


# ---------------------------------------------------------------------------------------------------------------
# the patches (steps 4 and 5)
def _merge_doc(pointer, value):
    keys = [key_of(k) for k in pointer.split("/") if k]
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
                cur = cur[int(k)] if isinstance(cur, list) else cur.get(key_of(k))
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
        elif isinstance(cur, dict) and key_of(k) in cur:
            cur = cur[key_of(k)]
        else:
            return path
    return pointer


def plan_handback(entry):
    """The patch that puts one snapshot entry back: its original value, or, if it was not set, everything the move
    created removed again (from the shallowest part that was missing); a setting inside a document: the document whole,
    as snapshotted."""
    if entry.get("embed_key"):
        return "merge", embed_handback(entry["embed_key"], entry["embed_text"])
    if entry.get("list_kind") in (YAML, COREFILE):   # the configuration file or Corefile put back whole, as snapshotted
        return "merge", embed_handback(entry["yaml_key"], entry["yaml_text"])
    if entry.get("list_kind") == "item" and entry.get("list_original") is None:   # the list the write made: removed
        return patch_for(entry.get("absent_from") or entry["list_pointer"], False, "present", NOT_SET)
    if entry.get("list_kind"):                 # the list as snapshotted (or removed if the container had none)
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
    keys = [key_of(k) for k in pointer.split("/") if k]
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


NEGATIVE = re.compile(r"-[0-9]+(\.[0-9]+)?")


def word_value(items, i):
    """The twenty-third stamp: a flag written as two words ("--name", "value"): the item after it is its value when it is
    text and not itself a flag (a negative number is a value)."""
    if i + 1 >= len(items) or not isinstance(items[i + 1], str):
        return False
    x = items[i + 1]
    return not x.startswith("-") or bool(NEGATIVE.fullmatch(x))


def list_value(kind, items, name):
    """The setting's value in the list: the text after "name=" in the arguments (or the word after "name", a flag written
    as two words: the twenty-third stamp), the variable's value in the environment; NOT_SET when absent; None when it is
    there but not a value this wire moves (a variable read from a secret or a field)."""
    items = items or []
    for i, it in enumerate(items):
        if kind == ARGS and isinstance(it, str) and it.startswith(name + "="):
            return it[len(name) + 1:]
        if kind == ARGS and it == name and word_value(items, i):
            return items[i + 1]
        if kind == ENV and isinstance(it, dict) and it.get("name") == name:
            return it["value"] if isinstance(it.get("value"), str) and "valueFrom" not in it else None
    return NOT_SET


def list_set(kind, items, name, new):
    """The list with the one setting at new (a string): the matching item rewritten in place (a flag written as two words
    keeps its two words, the second rewritten), else appended; every other item as it was."""
    out = [dict(it) if isinstance(it, dict) else it for it in (items or [])]
    for i, it in enumerate(out):
        if kind == ARGS and isinstance(it, str) and it.startswith(name + "="):
            out[i] = f"{name}={new}"
            return out
        if kind == ARGS and it == name and word_value(out, i):
            out[i + 1] = new
            return out
        if kind == ENV and isinstance(it, dict) and it.get("name") == name:
            it["value"] = new
            return out
    out.append(f"{name}={new}" if kind == ARGS else {"name": name, "value": new})
    return out


def duration_unit(field, unit):
    """The unit a written start-up value carries: "s", "h" or "ms" for a Go duration (--recommender-interval takes
    "60s", the kubelet's cpuCFSQuotaPeriod "100ms"); none for a whole count, a flag or key named so
    (--poll-period-seconds, --max-graceful-termination-sec, replica.fetch.wait.max.ms, maxTTFTPenaltyMs), which its
    parser reads as a number and refuses with a unit."""
    if unit not in ("s", "h", "ms"):
        return ""
    f = field.lower().rstrip("}")
    if unit == "ms":
        return "" if f.endswith(("ms", "millis", "milliseconds")) else unit
    return "" if f.endswith(("-sec", "-seconds", "_sec", "_seconds", "seconds")) else unit


def list_text(new, unit=""):
    """A new value as a start-up list holds it: text; a bare number of a duration setting (unit "s" or "h") gets its
    unit, as Go's flag parser asks ("70s", never "70", which the manager would refuse at its start)."""
    text = new if isinstance(new, str) else (str(new) if isinstance(new, int) else fmt_number(new))
    if unit in ("s", "h", "ms") and re.fullmatch(r"-?\d+(?:\.\d+)?", text):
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


# ---------------------------------------------------------------------------------------------------------------
# a setting in a list item that may not be there yet (an HPA's scaling policies when the operator never wrote them, a
# Karpenter budget for one reason): the object behaves by its documented defaults (v28/list_defaults_v28.csv), so the
# wire reads the list as those defaults, writes the list with the one setting changed (the parents made when missing),
# and the hand-back puts the list back as it was, or removes what the write made. The C++ twin does the same
# (cpp/v28/omni_wire.cpp, item lists).
ITEM = "item"


def split_item_field(field):
    """(the list's path, the item's selector, the field inside the item) for a field with one list selector; None when
    the field names no list item."""
    segs = _segments(field)
    for i, (key, sel) in enumerate(segs):
        if sel is not None:
            lst = _join(segs[:i]) + ("." if i else "") + key
            rest = _join(segs[i + 1:])
            return lst, sel, rest
    return None


def item_list(items, sel, template):
    """The list with the selector's item there: as it is, or with the template appended when no item matches."""
    out = [dict(it) if isinstance(it, dict) else it for it in (items or [])]
    if sel and not any(_item_matches(it, sel) for it in out) and template is not None:
        out.append(dict(template))
    return out


def item_value(items, sel, field):
    """The setting's value: the field of the first item the selector matches (every item for ""); NOT_SET if none."""
    for it in items or []:
        if _item_matches(it, sel) and isinstance(it, dict):
            return it.get(field, NOT_SET)
    return NOT_SET


def item_set(items, sel, field, new):
    """The list with the field at new in every item the selector matches (the item made from nothing else)."""
    out = [dict(it) if isinstance(it, dict) else it for it in (items or [])]
    for it in out:
        if isinstance(it, dict) and _item_matches(it, sel):
            it[field] = new
    return out


# ---------------------------------------------------------------------------------------------------------------
# a setting in a manager's configuration file held in a ConfigMap key (Kueue's, JobSet's, LeaderWorkerSet's
# controller_manager_config.yaml): the one line that holds the setting is found by its indented key path and its value
# rewritten (or the key inserted under its parent); every other byte of the document, comments included, as it was. The
# manager reads the file at its start, so the wire restarts it (an annotation on its Deployment's pod template, named
# after the document it now reads); the hand-back writes the document back whole and removes the annotation, and the
# manager restarts with its own file. The C++ twin (cpp/v28/jsonv28.hpp yaml_*) edits the same lines the same way.
YAML = "yaml"
_YKEY = re.compile(r'^("([^"]*)"|\'([^\']*)\'|([^\s:#"\'][^:#]*?))\s*:(?:\s+(.*))?$')


def _is_sel(inner):
    """A bracket that selects list items ("[]" every item, "[k=v]" the items whose k is v, "[#3;k=v]" item 3 if it is
    still such an item), not a key holding dots ("[Job.batch]")."""
    return inner == "" or "=" in inner or inner.startswith("#")


def yaml_keys(field):
    """A field's key path: dots between keys, a key with dots in it written in brackets ("a.b[Job.batch]"); a list
    selector kept in its brackets ("plugins[type=queue-scorer].weight": "plugins", "[type=queue-scorer]", "weight")."""
    out, cur, i = [], "", 0
    while i < len(field):
        ch = field[i]
        if ch == "[":
            j = field.index("]", i)
            if cur:
                out.append(cur)
                cur = ""
            inner = field[i + 1:j]
            out.append("[" + inner + "]" if _is_sel(inner) else inner)
            i = j + 1
            continue
        if ch == ".":
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    if cur:
        out.append(cur)
    return out


def _yaml_scan(lines):
    """Every block-mapping key line: (line index, indent, key path, value text or None for a parent)."""
    stack, out = [], []
    for i, ln in enumerate(lines):
        body = ln.lstrip(" ")
        if not body or body.startswith("#") or body.startswith("- ") or body == "-":
            continue
        ind = len(ln) - len(body)
        m = _YKEY.match(body.rstrip())
        if not m:
            continue
        key = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4).strip())
        rest = m.group(5)
        while stack and stack[-1][0] >= ind:
            stack.pop()
        path = [k for _, k in stack] + [key]
        val = None
        if rest is not None:
            v = rest
            if not (v.startswith('"') or v.startswith("'")):
                h = v.find(" #")
                v = v[:h] if h >= 0 else v
            val = v.strip()
            if val == "":
                val = None
        out.append((i, ind, path, val))
        if val is None:
            stack.append((ind, key))
    return out


def yaml_get(text, keys):
    """The setting's value as written (text); NOT_SET when the key is not in the document."""
    if any(k.startswith("[") for k in keys):
        hits = _ytree_find(text, keys)
        return hits[0][1] if hits and len(hits) == 1 else NOT_SET
    for _, _, path, val in _yaml_scan((text or "").split("\n")):
        if path == keys and val is not None:
            return val
    return NOT_SET


def yaml_set(text, keys, new):
    """The document with the setting's line at new: rewritten in place (its trailing comment kept), or the key, and any
    missing parents, inserted at the end of its deepest present parent's block, two spaces deeper. A path through a list
    (a selector in it) is written by _ytree_set: None where it cannot be placed."""
    if any(k.startswith("[") for k in keys):
        return _ytree_set(text, keys, new)
    lines = (text or "").split("\n")
    scan = _yaml_scan(lines)
    for i, ind, path, val in scan:
        if path == keys and val is not None:
            body = lines[i][ind:]
            colon = body.index(":", len(body) - len(body.lstrip()))
            q = body[:colon] if not body.startswith(('"', "'")) else body[:body.index(body[0], 1) + 1]
            rest = body[len(q):].lstrip()[1:]
            h = rest.find(" #") if not rest.lstrip().startswith(('"', "'")) else -1
            tail = rest[h:] if h >= 0 else ""
            lines[i] = " " * ind + q + ": " + new + tail
            return "\n".join(lines)
    # the deepest parent present, and where its block ends
    depth, at, pind, step = 0, len(lines), 0, 2
    for n in range(len(keys) - 1, 0, -1):
        hit = [(i, ind) for i, ind, path, val in scan if path == keys[:n] and val is None]
        if hit:
            depth, (pi, pind) = n, hit[0]
            at = pi + 1
            kids = [ind for i, ind, path, val in scan if i > pi and len(path) == n + 1 and path[:n] == keys[:n]]
            if kids:
                step = kids[0] - pind          # the indentation its own children use
            for i, ind, path, val in scan:
                if i > pi and len(path) > n and path[:n] == keys[:n]:
                    at = i + 1
            break
    if depth == 0:                         # no parent in the document: appended at its end (before a final newline)
        while at > 0 and lines[at - 1] == "":
            at -= 1
    add = []
    for k, key in enumerate(keys[depth:]):
        ind = max(0, (pind + step * (k + 1)) if depth else 2 * k)   # never left of the margin
        last = k == len(keys) - depth - 1
        add.append(" " * ind + key + ":" + (" " + new if last else ""))
    lines[at:at] = add
    return "\n".join(lines)



# ---------------------------------------------------------------------------------------------------------------
# a setting inside CoreDNS's Corefile (the founder's order of 25 December: every manager applies, every setting wired).
# The Corefile is not YAML: server blocks ("zone:port {"), a plugin a line ("cache 30 {"), its own lines inside its braces
# ("success 10000 3600 5"). A setting is named in machine form, plugin[.directive]#position: "cache#0" is the cache line's
# first argument, "cache.success#2" the third argument of the success line inside the cache block. Only the server block
# of the root zone (".") is read and written; only the one word of the one line changes, every other byte as it was.
# A line or argument the Corefile does not write is CoreDNS's own default (v28/corefile_defaults_v28.csv, from each
# plugin's setup.go and README): where that default is one plain value, it is the value stepped from and the line or
# argument is written in at it; where there is none (a plugin or a line whose absence means off or no limit, a cache
# with no TTL of its own), the setting is left native and nothing is added. CoreDNS's reload plugin loads the new
# Corefile; one it refuses, it never loads, and the one it runs stays. The hand-back writes the Corefile back whole, as
# snapshotted. The C++ twin (cpp/v28/jsonv28.hpp, corefile_*) reads and writes the same lines the same way.
COREFILE = "corefile"
_CF_FIELD = re.compile(r"([a-z0-9_]+)(?:\.([a-z0-9_]+))?#([0-9]+)")
_CF_BLANK = " \t\r"
_CF_WHOLE = re.compile(r"[+-]?[0-9]+")


def corefile_field(field):
    """(plugin, directive or "", position) of a Corefile setting's machine name; None for any other name."""
    m = _CF_FIELD.fullmatch(field or "")
    return (m.group(1), m.group(2) or "", int(m.group(3))) if m and len(m.group(3)) <= 9 else None


def _cf_split(line):
    """One Corefile line taken apart as CoreDNS's reader (its Caddy lexer) does: (indent, words, comment). Words are split
    on blanks; a word that starts with a quote runs to the closing quote (\\" inside a "..." word); a "#" outside a quote
    starts the comment, the rest of the line. None when a quote does not close on its line."""
    i, n = 0, len(line)
    while i < n and line[i] in _CF_BLANK:
        i += 1
    indent, words, comment = line[:i], [], ""
    while i < n:
        c = line[i]
        if c in _CF_BLANK:
            i += 1
            continue
        if c == "#":
            comment = line[i:].rstrip(_CF_BLANK)
            break
        j = i + 1
        if c in ('"', "`"):
            while j < n and line[j] != c:
                j += 2 if (c == '"' and line[j] == "\\") else 1
            if j >= n:
                return None
            j += 1
        else:
            while j < n and line[j] not in _CF_BLANK and line[j] != "#":
                j += 1
        words.append(line[i:j])
        i = j
    return indent, words, comment


def _cf_zone(key):
    """The zone of a server block's key: its scheme ("dns://") and port (":53") taken off; "" (a port alone) is the root."""
    k = key.split("://", 1)[1] if "://" in key else key
    c = k.rfind(":")
    if c >= 0 and c + 1 < len(k) and k[c + 1:].isdigit() and k[c + 1:].isascii():
        k = k[:c]
    return k if k else "."


def _cf_locate(text, field):
    """Where a Corefile setting sits: (lines, rows, close, depth, plugin line, directive line or -1); or the reason it
    cannot be read, as a sentence."""
    f = corefile_field(field)
    if f is None:
        return "not the name of a Corefile setting (plugin[.directive]#position); left native"
    plugin, directive, _ = f
    lines = (text or "").split("\n")
    rows, close, depth, stack = [], {}, [], []
    for i, ln in enumerate(lines):
        r = _cf_split(ln)
        if r is None:
            return "the Corefile cannot be read here (a quote left open on its line); left native"
        words = r[1]
        rows.append(r)
        depth.append(len(stack))
        if words == ["}"]:
            if not stack:
                return "the braces of the Corefile do not match; left native"
            close[stack.pop()] = i
            continue
        for k, w in enumerate(words):
            if w == "}" or (w == "{" and k != len(words) - 1):
                return "the Corefile writes a brace inside a line; left native"
        if words and words[-1] == "{":
            stack.append(i)
    if stack:
        return "the braces of the Corefile do not match; left native"
    server = -1
    for i, (_, words, _) in enumerate(rows):
        if depth[i] == 0 and words and words[-1] == "{":
            keys = [k for w in words[:-1] for k in w.split(",") if k]
            if any(_cf_zone(k) == "." for k in keys):
                server = i
                break
    if server < 0:
        return "no server block for the root zone (.) in the Corefile; left native"
    found = [i for i in range(server + 1, close[server]) if depth[i] == 1 and rows[i][1] and rows[i][1][0] == plugin]
    if not found:
        return f"no {plugin} plugin in the root server block; a plugin is never added; left native"
    if len(found) > 1:
        return f"the {plugin} plugin is written more than once in the root server block; left native"
    j, k = found[0], -1
    if directive and rows[j][1][-1] == "{":
        hits = [i for i in range(j + 1, close[j]) if depth[i] == 2 and rows[i][1] and rows[i][1][0] == directive]
        if len(hits) > 1:
            return f"the {directive} line is written more than once in the {plugin} block; left native"
        k = hits[0] if hits else -1
    return lines, rows, close, depth, j, k


def _cf_args(words):
    """A line's arguments: its words after the first, an opening brace left out."""
    return list(words[1:-1] if words and words[-1] == "{" else words[1:])


def _cf_lead(args):
    """How many of a plugin line's arguments are numbered: its leading whole numbers ("cache [TTL] [ZONES...]": the first
    argument is the TTL only when it is a whole number, setup.go); the rest are names."""
    n = 0
    while n < len(args) and _CF_WHOLE.fullmatch(args[n]):
        n += 1
    return n


def _cf_default(text, field, defaults):
    """CoreDNS's own value for a setting the Corefile does not write: the table's plain value; "other#n|value" is that
    other setting as written, else the value (a success TTL is the cache line's TTL, else 3600); NOT_SET where the table
    has none."""
    d = (defaults or {}).get(field, "")
    if not d:
        return NOT_SET
    ref, bar, fallback = d.partition("|")
    if bar:
        v = corefile_get(text, ref, {})
        return v if v != NOT_SET else fallback
    return d


def corefile_get(text, field, defaults):
    """The setting's value: as the Corefile writes it, else CoreDNS's own plain default; NOT_SET where the Corefile does
    not write it and there is no one value CoreDNS runs with (or it cannot be read: corefile_why says why)."""
    loc = _cf_locate(text, field)
    if isinstance(loc, str):
        return NOT_SET
    _, rows, _, _, j, k = loc
    plugin, directive, pos = corefile_field(field)
    if not directive:
        args = _cf_args(rows[j][1])
        return args[pos] if pos < _cf_lead(args) else _cf_default(text, field, defaults)
    if k < 0:                               # the line not written: its default, where the line's absence is not "off"
        if _cf_default(text, f"{plugin}.{directive}#0", defaults) == NOT_SET:
            return NOT_SET
        return _cf_default(text, field, defaults)
    args = _cf_args(rows[k][1])
    return args[pos] if pos < len(args) else _cf_default(text, field, defaults)


def corefile_why(text, field, defaults):
    """Why a setting is left native ("" when it can be moved: its value known and a new one placeable)."""
    loc = _cf_locate(text, field)
    if isinstance(loc, str):
        return loc
    v = corefile_get(text, field, defaults)
    if v != NOT_SET:
        if corefile_set(text, field, v, defaults) is None:
            return ("an argument before it is not written and has no fixed value in CoreDNS (it follows "
                    "another setting, or has none); nothing is added; left native")
        return ""
    plugin, directive, _ = corefile_field(field)
    if directive and loc[5] < 0:
        return f"no {directive} line in the {plugin} block, and its absence means off or no limit; nothing is added; left native"
    return "not written in the Corefile, and CoreDNS runs no one value for it; nothing is added; left native"


def _cf_line(row, words):
    indent, _, comment = row
    return indent + " ".join(words) + (" " + comment if comment else "")


def corefile_set(text, field, new, defaults):
    """The Corefile with the setting at new (text): the one word rewritten in place; an argument or a line the Corefile
    does not write put in at CoreDNS's own defaults (a plugin line without braces given them); None where it cannot be
    placed without changing anything else (corefile_why)."""
    loc = _cf_locate(text, field)
    if isinstance(loc, str):
        return None
    lines, rows, close, depth, j, k = loc
    plugin, directive, pos = corefile_field(field)

    def fill(name, have, upto):             # the arguments before it, at CoreDNS's own fixed values; one that follows
        out = []                            # another setting is never written in (written, it would stop following)
        for p in range(have, upto):
            if "|" in (defaults or {}).get(f"{name}#{p}", ""):
                return None
            v = _cf_default(text, f"{name}#{p}", defaults)
            if v == NOT_SET:
                return None
            out.append(v)
        return out

    words = rows[j][1]
    opens = words[-1] == "{"
    if not directive:
        args = _cf_args(words)
        lead = _cf_lead(args)
        if pos < lead:
            args[pos] = new
        else:
            more = fill(plugin, lead, pos)
            if more is None:
                return None
            args = args[:lead] + more + [new] + args[lead:]
        lines[j] = _cf_line(rows[j], [words[0]] + args + (["{"] if opens else []))
        return "\n".join(lines)
    name = f"{plugin}.{directive}"
    if k >= 0:
        dw = rows[k][1]
        args = _cf_args(dw)
        if pos < len(args):
            args[pos] = new
        else:
            more = fill(name, len(args), pos)
            if more is None:
                return None
            args = args + more + [new]
        lines[k] = _cf_line(rows[k], [dw[0]] + args + (["{"] if dw[-1] == "{" else []))
        return "\n".join(lines)
    if _cf_default(text, f"{name}#0", defaults) == NOT_SET:
        return None
    more = fill(name, 0, pos)
    if more is None:
        return None
    line = " ".join([directive] + more + [new])
    if opens:
        kids = [i for i in range(j + 1, close[j]) if depth[i] == 2 and rows[i][1]]
        indent = rows[kids[0]][0] if kids else rows[j][0] + "    "
        lines.insert(close[j], indent + line)
    else:
        lines[j] = _cf_line(rows[j], words + ["{"])
        lines[j + 1:j + 1] = [rows[j][0] + "    " + line, rows[j][0] + "}"]
    return "\n".join(lines)



# ---------------------------------------------------------------------------------------------------------------
# a setting a server takes live by its own command, run inside its pod (Valkey's CONFIG SET, through valkey-cli): read
# with the command's GET, written with its SET, handed back with SET at the snapshot's value. The server keeps it in
# memory only (CONFIG REWRITE is never sent), so a restarted pod comes back with its own configuration file's values.
# The C++ twin (cpp/v28/jsonv28.hpp exec_value) reads the answer the same way.
EXEC = "exec"
# each tool's own words for reading, writing and (where it has one) taking a setting out again; -e: a refusal exits
# non-zero. omni-node is the node agent (cpp/v28/node.cpp), its kind (kubelet, sysctl, file) after the verb.
EXEC_DIALECTS = {"valkey-cli": {"get": ("-e", "CONFIG", "GET"), "set": ("-e", "CONFIG", "SET")},
                 "omni-node": {"get": ("get",), "set": ("set",), "unset": ("unset",)}}


def exec_argv(e, verb, *rest):
    """The tool's own command for a verb: the tool, the verb's words, its kind (the node agent's), the setting, then
    the value."""
    return [e["exec_cli"], *EXEC_DIALECTS[e["exec_cli"]][verb], *([e["exec_kind"]] if e.get("exec_kind") else []),
            e["field"], *rest]


def exec_value(stdout, field):
    """The value in a CONFIG GET answer (the setting's name on one line, its value on the next); NOT_SET when the server
    answered with anything else (a setting it does not know answers nothing)."""
    lines = [ln.rstrip("\r") for ln in (stdout or "").split("\n")]
    if len(lines) >= 2 and lines[0] == field:
        return lines[1]
    return NOT_SET


def exec_container(pod, body):
    """The container the server runs in: the first whose name holds the body's name, else whose image does, else the
    first."""
    cs = (pod.get("spec") or {}).get("containers") or []
    for c in cs:
        if body and body in c.get("name", ""):
            return c.get("name", "")
    for c in cs:
        if body and body in c.get("image", ""):
            return c.get("name", "")
    return cs[0].get("name", "") if cs else ""



# ---------------------------------------------------------------------------------------------------------------
# a setting inside a YAML configuration file reached through lists (llm-d's EndpointPickerConfig: plugins[type=...],
# schedulingProfiles[].plugins[pluginRef=...].weight). The file is read as block YAML: maps, lists (indented or level
# with their key), a list item's map begun on its dash line; a flow value ({...}, [...]), a block scalar (| or >) or a
# quoted value is a value, never entered; a tab in an indent, a document marker or a line that fits none of these makes
# the file unreadable here (nothing read, nothing written). A selector names the items: "[]" every one, "[k=v]" those
# whose k is v, "[#i;k=v]" item i while it is still such an item (what the snapshot keeps for each item it found). One
# value is rewritten on its line, or a missing key (and missing maps above it) put in at the end of the deepest map the
# path reaches; every other byte as it was. The C++ twin (cpp/v28/jsonv28.hpp ytree_*) reads and writes the same lines.
_YWS = " \t\r\n\f\v"


def _ytree_lines(text):
    """(indent, body) of each line; None for a blank or comment line; False when the file is unreadable here."""
    out = []
    for ln in (text or "").split("\n"):
        body = ln.lstrip(" ")
        if body.startswith("\t"):
            return False
        b = body.rstrip(_YWS)
        if b in ("---", "...") or body.startswith("--- ") or body.startswith("%"):
            return False
        if not b or b.startswith("#"):
            out.append(None)
            continue
        out.append((len(ln) - len(body), b))
    return out


def _ytree_scalar(rest):
    """A value as written (its trailing comment cut, unless quoted), and its text unquoted, for a selector."""
    v = rest
    if not (v.startswith('"') or v.startswith("'")):
        h = v.find(" #")
        v = v[:h] if h >= 0 else v
    v = v.strip(_YWS)
    bare = v[1:-1] if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'" else v
    return v, bare


def _ytree_key(m):
    return m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4).strip(_YWS))


def _ytree_dash(body):
    return body == "-" or body.startswith("- ")


def _ytree_parse(text):
    """The file as a tree: a map ["map", indent, [(key, line, node)], last line], a list ["seq", indent, [(line, node)],
    last line], a value ["val", line, as written, unquoted, its column], a block scalar ["block", line], or None (a key
    with nothing under it). False when unreadable here."""
    rows = _ytree_lines(text)
    if rows is False:
        return False
    n = len(rows)
    first_body = {}                      # the content of a dash line whose list item's map begins on it

    def nxt(i):
        while i < n and rows[i] is None:
            i += 1
        return i

    class Bad(Exception):
        pass

    def block(i, ind):
        return seq(i, ind) if _ytree_dash(rows[i][1]) else mapping(i, ind, -1, "")

    def value(i, rest, key_col):
        if rest is None or rest == "" or rest.startswith("#"):
            j = nxt(i + 1)
            if j < n and rows[j][0] > key_col:
                return block(j, rows[j][0])
            if j < n and rows[j][0] == key_col and _ytree_dash(rows[j][1]):
                return seq(j, key_col)
            return None, j
        if rest[0] in "|>":
            j = i + 1
            while j < n and (rows[j] is None or rows[j][0] > key_col):
                j += 1
            return ["block", i], j
        w, bare = _ytree_scalar(rest)
        body = first_body.get(i, rows[i][1])
        return ["val", i, w, bare, key_col + len(body) - len(rest)], nxt(i + 1)

    def mapping(i, ind, first, content):
        ents, last = [], i
        while i < n:
            if i == first:
                body, col = content, ind
                first_body[i] = body
            else:
                if rows[i] is None:
                    i += 1
                    continue
                col, body = rows[i]
                if col < ind or (col == ind and _ytree_dash(body)):
                    break
                if col > ind:
                    raise Bad()
            m = _YKEY.match(body)
            if not m:
                raise Bad()
            node, j = value(i, m.group(5), col)
            ents.append((_ytree_key(m), i, node))
            last = max(last, j - 1)
            i = j
        return ["map", ind, ents, last], i

    def seq(i, ind):
        items, last = [], i
        while i < n:
            if rows[i] is None:
                i += 1
                continue
            col, body = rows[i]
            if col != ind or not _ytree_dash(body):
                if col > ind:
                    raise Bad()
                break
            content = body[1:].lstrip(" ")
            ccol = ind + len(body) - len(content)
            if content == "" or content.startswith("#"):
                j = nxt(i + 1)
                node = None
                if j < n and rows[j][0] > ind:
                    node, j = block(j, rows[j][0])
            elif _YKEY.match(content) and not content.startswith(("{", "[")):
                node, j = mapping(i, ccol, i, content)
            else:
                w, bare = _ytree_scalar(content)
                node, j = ["val", i, w, bare, ccol], nxt(i + 1)
            items.append((i, node))
            last = max(last, j - 1)
            i = j
        return ["seq", ind, items, last], i

    try:
        i = nxt(0)
        if i >= n:
            return ["map", 0, [], -1]
        root, j = block(i, rows[i][0])
        if nxt(j) < n:
            raise Bad()
        return root
    except Bad:
        return False


def _ytree_sel(sel):
    """A selector's parts: (index, -1 when written badly, or None; key or None; value)."""
    inner = sel[1:-1]
    idx = None
    if inner.startswith("#"):
        head, _, inner = inner[1:].partition(";")
        idx = int(head) if head and len(head) <= 9 and all("0" <= c <= "9" for c in head) else -1
    k, _, v = inner.partition("=")
    return idx, (k if inner else None), v


def _ytree_item_ok(i, item, idx, sk, sv):
    """Whether list item i fits the selector: its index, and its map's first entry of the key holding the value."""
    if idx is not None and i != idx:
        return False
    if sk is None:
        return True
    if not item or item[0] != "map":
        return False
    hit = [v for kk, _, v in item[2] if kk == sk]
    return bool(hit) and bool(hit[0]) and hit[0][0] == "val" and hit[0][3] == sv


def _ytree_join(path):
    out = ""
    for e in path:
        if e.startswith("["):
            out += e
        elif "." in e or "[" in e:
            out += "[" + e + "]"
        else:
            out += ("." if out else "") + e
    return out


def _ytree_walk(node, keys, path):
    """Every place the path reaches: (concrete path, node, its map, its key); node None for a key its map lacks (the
    map and key None when maps above it are missing too)."""
    if not keys:
        return [(path, node, None, None)]
    k = keys[0]
    if k.startswith("["):
        if not node or node[0] != "seq":
            return []
        idx, sk, sv = _ytree_sel(k)
        out = []
        for i, (_, item) in enumerate(node[2]):
            if _ytree_item_ok(i, item, idx, sk, sv):
                out += _ytree_walk(item, keys[1:], path + [f"[#{i};{sk}={sv}]" if sk is not None else f"[#{i}]"])
        return out
    if not node or node[0] != "map":
        return []
    for kk, _, v in node[2]:
        if kk == k:
            return [(path + [k], v, node, k)] if len(keys) == 1 else _ytree_walk(v, keys[1:], path + [k])
    return [(path + [k], None, node, k)] if len(keys) == 1 else [(path + list(keys), None, None, None)]


def _ytree_find(text, keys):
    """[(concrete field, value as written, or NOT_SET)] for every plain value or missing key the path reaches; [] when
    the file is unreadable here or no list item fits."""
    root = _ytree_parse(text)
    if root is False:
        return []
    out = []
    for path, node, _, _ in _ytree_walk(root, keys, []):
        if node is None:
            out.append((_ytree_join(path), NOT_SET))
        elif node[0] == "val":
            out.append((_ytree_join(path), node[2]))
    return out


def yaml_locate(text, field):
    """Every value a field reaches through the file's lists: [(concrete field, value or NOT_SET)]; a field with no list
    in it: itself, once."""
    keys = yaml_keys(field)
    if not any(k.startswith("[") for k in keys):
        return [(field, yaml_get(text, keys))]
    return _ytree_find(text, keys)


def _ytree_back(lines, at):
    while at > 0 and lines[at - 1].strip(_YWS) == "":
        at -= 1
    return at


def _ytree_set(text, keys, new):
    """The file with the one value at new; None where the path reaches no place, more than one, or a place that is not
    a plain value."""
    root = _ytree_parse(text)
    if root is False:
        return None
    hits = _ytree_walk(root, keys, [])
    if len(hits) != 1:
        return None
    path, node, parent, key = hits[0]
    lines = (text or "").split("\n")
    if node is not None:
        if node[0] != "val":
            return None
        ln, w, at = lines[node[1]], node[2], node[4]
        if ln[at:at + len(w)] != w:
            return None
        lines[node[1]] = ln[:at] + new + ln[at + len(w):]
        return "\n".join(lines)
    if parent is not None:               # the key missing in its map: at the end of the map's block, at its indent
        at = _ytree_back(lines, parent[3] + 1)
        lines.insert(at, " " * parent[1] + key + ": " + new)
        return "\n".join(lines)
    # maps missing above the key: the deepest map the path reaches takes them, two spaces deeper each
    node, k = root, 0
    while k < len(keys):
        key = keys[k]
        if key.startswith("["):
            if not node or node[0] != "seq":
                return None
            idx, sk, sv = _ytree_sel(key)
            items = [it for i, (_, it) in enumerate(node[2]) if _ytree_item_ok(i, it, idx, sk, sv)]
            if len(items) != 1:
                return None
            node, k = items[0], k + 1
            continue
        if not node or node[0] != "map":
            return None
        hit = [v for kk, _, v in node[2] if kk == key]
        if not hit:
            break
        node, k = hit[0], k + 1
    rest = keys[k:]
    if not rest or any(x.startswith("[") for x in rest) or not node or node[0] != "map":
        return None
    at = _ytree_back(lines, node[3] + 1)
    lines[at:at] = [" " * (node[1] + 2 * j) + x + (": " + new if j == len(rest) - 1 else ":") for j, x in enumerate(rest)]
    return "\n".join(lines)

def restart_patch(muscle_id, value):
    """The merge patch that restarts a manager on its new configuration file: an annotation on its Deployment's pod
    template named after the setting (its value written; None removes it again, and the manager restarts on its own)."""
    v = "null" if value is None else jstr(value)
    return '{"spec":{"template":{"metadata":{"annotations":{' + jstr("omni-compass.io/" + muscle_id) + ":" + v + "}}}}}"
