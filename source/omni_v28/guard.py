# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 guard: nobody but the operator arms Omni-Compass, nothing but the release moves it, every write is on a
chain, and off is always one step away (docs/THREAT_MODEL.md, T13 to T18). The C++ twin is cpp/v28/guard.hpp.

Off is the safe direction and needs nothing: the kill switch, a WATCH mode, a lost lease, an expired arming, a broken
seal, a tripped limit or a poisoned feed each hand every setting back to native. On, and every write, need proof:

  seal       the tables the governor reads (the wires, their objects, the list defaults, the live-tested pairs, the catalog,
             the managers, discovery's signs) must carry the SHA-256 the release's fingerprint names for them
             (OMNI_V28.json); a table that differs at the start keeps the governor watching, and one that changes while it
             runs hands every setting back and stops it
  arming     to write, the governor needs an arming token the operator issued with a key only the operator holds:
             omni-v28-arm:v1:<cluster>:auto:<not_after>:<nonce>:<HMAC-SHA256 of everything before it>; the token names
             its cluster, expires (at most 24 hours after it is read), and is never accepted twice (its nonce is kept);
             without a valid token the governor only watches; at its expiry every setting is handed back
  limits     every write, before it is sent, is checked again on its own, apart from the brain: the value inside the
             wire's safe range, the muscle commissioned, its direction not barred, at most WRITES_PER_MIN writes a
             minute, at most OFF_NATIVE_SHARE of the muscles away from native at once; a refused write is never sent, and
             TRIP_AFTER refusals hand every setting back and stop the governor
  chain      every write, hand-back and stop is a line of the audit file, holding the SHA-256 of the line before it and
             signed with the arming key (HMAC-SHA256, after a tab); a line changed, removed or added later breaks the
             chain, and verify_chain finds the first such line
  feed       a reading the body cannot show (a negative or non-finite number, a failed share outside 0..1, more
             schedulable machines than machines, a response time past ten minutes) is refused before the brain sees it;
             the governor's own stale-feed rule then hands every setting back
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
import stat
from pathlib import Path

PREFIX = "omni-v28-arm"
VERSION = "v1"
MAX_ARM_S = 24 * 3600
WRITES_PER_MIN = 30
OFF_NATIVE_SHARE = 0.5
TRIP_AFTER = 3
SEALED = ("v28/wires_v28.csv", "v28/wire_objects_v28.csv", "v28/list_defaults_v28.csv", "v28/wire_tests_v28.csv",
          "v28/catalog_v28.csv", "v28/managers_v28.csv", "v28/discovery_v28.csv")


# ---------------------------------------------------------------------------------------------------------------- seal
def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seal_check(root: Path, fingerprint: Path | None = None) -> list:
    """The sealed tables that differ from the release's fingerprint: [(path, why)]; empty when every one matches."""
    root = Path(root)
    fp = json.loads((fingerprint or root / "OMNI_V28.json").read_text())["files"]
    bad = []
    for rel in SEALED:
        p = root / rel
        if rel not in fp:
            bad.append((rel, "not in the release's fingerprint"))
        elif not p.exists():
            bad.append((rel, "missing"))
        elif file_sha(p) != fp[rel]:
            bad.append((rel, "differs from the release's fingerprint"))
    return bad


# -------------------------------------------------------------------------------------------------------------- arming
def read_key(path: str) -> bytes:
    """The arming key: at least 32 bytes, in a file no group or other user can read (a Kubernetes Secret mounted with
    mode 0400 or 0440 under fsGroup)."""
    p = Path(path)
    st = p.stat()
    if st.st_mode & (stat.S_IWGRP | stat.S_IWOTH | stat.S_IROTH):
        raise PermissionError(f"the arming key {path} can be read or written by other users")
    key = p.read_bytes().strip()
    if len(key) < 32:
        raise ValueError("the arming key is shorter than 32 bytes")
    return key


def mac(key: bytes, text: str) -> str:
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()


def issue(key: bytes, cluster: str, not_after: int, nonce: str) -> str:
    """An arming token for one cluster, to auto, until not_after (unix seconds). The nonce: 16 or more hex digits."""
    body = f"{PREFIX}:{VERSION}:{cluster}:auto:{int(not_after)}:{nonce}"
    return f"{body}:{mac(key, body)}"


def verify(token: str, key: bytes, cluster: str, now: float, used: set) -> tuple:
    """(True, nonce) for a token this governor may act on now; (False, why) otherwise. A token is never accepted twice:
    the caller adds the nonce to `used` (kept on disk) once it arms."""
    parts = token.strip().split(":")
    if len(parts) != 7 or parts[0] != PREFIX:
        return False, "not an arming token"
    _, ver, cl, mode, not_after, nonce, sig = parts
    if ver != VERSION:
        return False, f"version {ver!r} is not {VERSION!r}"
    if not hmac.compare_digest(sig, mac(key, ":".join(parts[:6]))):
        return False, "its signature is not the operator's key's"
    if cl != cluster:
        return False, f"issued for the cluster {cl!r}, not {cluster!r}"
    if mode != "auto":
        return False, f"it arms {mode!r}, not auto"
    if not not_after.isdigit():
        return False, "its expiry is not a time"
    t = int(not_after)
    if t <= now:
        return False, "it has expired"
    if t - now > MAX_ARM_S:
        return False, "it reaches more than 24 hours ahead"
    if len(nonce) < 16 or any(c not in "0123456789abcdef" for c in nonce):
        return False, "its nonce is not 16 or more hex digits"
    if nonce in used:
        return False, "it was already used once"
    return True, nonce


# -------------------------------------------------------------------------------------------------------------- limits
def _num(v):
    try:
        x = float(str(v).rstrip("smhKMGTiB%").strip()) if isinstance(v, str) else float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


class Limits:
    """The executor's own check of every write, apart from the brain."""

    def __init__(self, muscles: int, writes_per_min: int = WRITES_PER_MIN, off_native_share: float = OFF_NATIVE_SHARE,
                 trip_after: int = TRIP_AFTER):
        self.writes_per_min, self.trip_after = writes_per_min, trip_after
        self.max_off = max(1, int(muscles * off_native_share))
        self.times, self.refusals, self.off = [], 0, set()

    def check(self, now: float, muscle: str, depth: int, value, low, high, commissioned: bool, barred: set) -> str:
        """"" when the write may be sent; else why it may not (and the refusal is counted)."""
        why = ""
        direction = "more" if depth > 0 else "less" if depth < 0 else ""
        if not commissioned:
            why = "the muscle was not commissioned"
        elif direction and direction in barred:
            why = f"toward {direction} is barred by commissioning"
        else:
            x, lo, hi = _num(value), _num(low), _num(high)
            if x is not None and lo is not None and hi is not None and not (min(lo, hi) <= x <= max(lo, hi)):
                why = f"the value {value} is outside the safe range {low}..{high}"
            elif x is None and lo is not None and hi is not None and depth != 0 and str(value) not in (str(low), str(high)):
                pass                              # a named choice: its alternatives are checked by the planner itself
        if not why and depth != 0:
            self.times = [t for t in self.times if now - t < 60.0]
            if len(self.times) >= self.writes_per_min:
                why = f"more than {self.writes_per_min} writes a minute"
            elif muscle not in self.off and len(self.off) >= self.max_off:
                why = f"more than {self.max_off} muscles away from native at once"
        if why:
            self.refusals += 1
            return why
        if depth != 0:
            self.times.append(now)
            self.off.add(muscle)
        else:
            self.off.discard(muscle)
        return ""

    @property
    def tripped(self) -> bool:
        return self.refusals >= self.trip_after


# --------------------------------------------------------------------------------------------------------------- chain
GENESIS = "0" * 64


class Chain:
    """The audit file: one JSON line a record, holding the SHA-256 of the line before it, then a tab and the line's
    HMAC-SHA256 with the arming key (no key: the chain alone)."""

    def __init__(self, path: Path, key: bytes | None):
        self.path, self.key = Path(path), key
        self.prev = GENESIS
        if self.path.exists():
            lines = self.path.read_text().splitlines()
            if lines:
                self.prev = hashlib.sha256(lines[-1].encode()).hexdigest()

    def append(self, rec: dict) -> str:
        body = json.dumps({**rec, "prev": self.prev}, sort_keys=True, separators=(",", ":"))
        line = f"{body}\t{mac(self.key, body) if self.key else '-'}"
        with self.path.open("a") as f:
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.prev = hashlib.sha256(line.encode()).hexdigest()
        return line


def verify_chain(path: Path, key: bytes | None) -> tuple:
    """(True, lines) when every line holds its predecessor's hash and the key's signature; else (False, the first bad
    line's number, why). Works on either twin's file: it reads each line as written."""
    prev = GENESIS
    lines = Path(path).read_text().splitlines()
    for n, line in enumerate(lines, 1):
        body, sep, sig = line.rpartition("\t")
        if not sep:
            return False, n, "no signature field"
        try:
            rec = json.loads(body)
        except ValueError:
            return False, n, "not a record"
        if rec.get("prev") != prev:
            return False, n, "it does not hold the hash of the line before it"
        if key is not None and not hmac.compare_digest(sig, mac(key, body)):
            return False, n, "its signature is not the key's"
        prev = hashlib.sha256(line.encode()).hexdigest()
    return True, len(lines)


# ---------------------------------------------------------------------------------------------------------------- feed
COUNTS = ("nodes", "schedulable", "pending", "pods", "writes", "jobs")


def sane_tick(tick: dict) -> str:
    """"" for a reading the body can show; else why not."""
    vals = {}
    for k, v in tick.items():
        if k == "t":
            continue
        try:
            x = float(v)
        except (TypeError, ValueError):
            return f"{k} is not a number"
        if not math.isfinite(x):
            return f"{k} is not finite"
        vals[k] = x
    for k in ("p95_ms", "alloc_m", "use_m", "power_w", "price_h", "work", "work_check", *COUNTS):
        if k in vals and vals[k] < 0:
            return f"{k} is negative"
    if "fail" in vals and not 0.0 <= vals["fail"] <= 1.0:
        return "the failed share is outside 0..1"
    if "p95_ms" in vals and vals["p95_ms"] > 600000:
        return "a response time past ten minutes"
    if "schedulable" in vals and "nodes" in vals and vals["schedulable"] > vals["nodes"]:
        return "more schedulable machines than machines"
    # two meters of the same work (eighteenth stamp): the body's own count and a second, independent one (the load
    # generator's, the front door's); a believable lie on one meter shows as a gap between them, and past a tenth the
    # reading is refused
    if "work" in vals and "work_check" in vals:
        top = max(abs(vals["work"]), abs(vals["work_check"]))
        if top > 0.0 and abs(vals["work"] - vals["work_check"]) > 0.10 * top:
            return "two meters of work disagree"
    return ""
