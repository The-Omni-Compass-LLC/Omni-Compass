# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 guard (omni_v28/guard.py), attacked: a forged, foreign, stale, replayed or over-long arming token; a
tampered table; an audit line changed, removed or added; a poisoned reading; a write outside its range, in a barred
direction, too fast or too wide. Each must be refused."""

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from omni_v28 import guard as G  # noqa: E402

KEY = b"k" * 40
NOW = 1_800_000_000


class Arming(unittest.TestCase):
    def tok(self, **kw):
        a = dict(key=KEY, cluster="prod-1", not_after=NOW + 3600, nonce="0123456789abcdef")
        a.update(kw)
        return G.issue(**a)

    def test_a_good_token_arms_once(self):
        used = set()
        ok, nonce = G.verify(self.tok(), KEY, "prod-1", NOW, used)
        self.assertTrue(ok)
        used.add(nonce)
        self.assertEqual(G.verify(self.tok(), KEY, "prod-1", NOW, used), (False, "it was already used once"))

    def test_forged_foreign_stale_long_and_altered_tokens_are_refused(self):
        cases = {
            "another key": (self.tok(key=b"x" * 40), "its signature is not the operator's key's"),
            "another cluster": (self.tok(cluster="prod-2"), "issued for the cluster 'prod-2', not 'prod-1'"),
            "expired": (self.tok(not_after=NOW - 1), "it has expired"),
            "too long": (self.tok(not_after=NOW + 25 * 3600), "it reaches more than 24 hours ahead"),
            "short nonce": (self.tok(nonce="abc"), "its nonce is not 16 or more hex digits"),
            "garbage": ("hello", "not an arming token"),
        }
        for name, (token, why) in cases.items():
            self.assertEqual(G.verify(token, KEY, "prod-1", NOW, set()), (False, why), name)
        t = self.tok().split(":")
        t[4] = str(NOW + 7200)                                     # the expiry stretched by hand: the signature breaks
        self.assertEqual(G.verify(":".join(t), KEY, "prod-1", NOW, set())[1], "its signature is not the operator's key's")

    def test_a_key_others_can_read_is_refused(self):
        d = Path(tempfile.mkdtemp())
        p = d / "key"
        p.write_bytes(KEY)
        os.chmod(p, 0o644)
        with self.assertRaises(PermissionError):
            G.read_key(str(p))
        os.chmod(p, 0o400)
        self.assertEqual(G.read_key(str(p)), KEY)
        p.write_bytes(b"short")
        with self.assertRaises(ValueError):
            G.read_key(str(p))


class Seal(unittest.TestCase):
    def test_the_release_tables_match_and_a_changed_one_is_found(self):
        self.assertEqual(G.seal_check(ROOT), [], "this checkout's tables are the release's")
        d = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / "OMNI_V28.json", d)
        for rel in G.SEALED:
            (d / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, d / rel)
        w = d / "v28" / "wires_v28.csv"
        w.write_text(w.read_text().replace(",1,8,", ",1,800,", 1))  # a range widened by hand
        (d / "v28" / "managers_v28.csv").unlink()
        bad = dict(G.seal_check(d))
        self.assertEqual(bad, {"v28/wires_v28.csv": "differs from the release's fingerprint",
                               "v28/managers_v28.csv": "missing"})


class Limits(unittest.TestCase):
    def test_range_commissioning_barred_rate_width_and_the_trip(self):
        L = G.Limits(muscles=4, writes_per_min=3, off_native_share=0.5, trip_after=3)
        self.assertEqual(L.check(0, "a", 1, 5, 1, 10, True, set()), "")
        self.assertIn("outside the safe range", L.check(1, "a", 1, 50, 1, 10, True, set()))
        self.assertEqual(L.check(2, "b", 1, 5, 1, 10, False, set()), "the muscle was not commissioned")
        self.assertFalse(L.tripped)
        self.assertEqual(L.check(3, "c", -1, 2, 1, 10, True, {"less"}), "toward less is barred by commissioning")
        self.assertTrue(L.tripped, "three refusals trip the governor")
        L2 = G.Limits(muscles=4, writes_per_min=2, off_native_share=0.5, trip_after=99)
        self.assertEqual(L2.check(0, "a", 1, 5, 1, 10, True, set()), "")
        self.assertEqual(L2.check(1, "b", 1, 5, 1, 10, True, set()), "")
        self.assertEqual(L2.check(2, "a", 1, 6, 1, 10, True, set()), "more than 2 writes a minute")
        self.assertEqual(L2.check(70, "c", 1, 5, 1, 10, True, set()), "more than 2 muscles away from native at once")
        self.assertEqual(L2.check(71, "a", 0, 5, 1, 10, True, set()), "", "a hand-back is always allowed")
        self.assertEqual(L2.check(72, "c", 1, 5, 1, 10, True, set()), "")


class Chain(unittest.TestCase):
    def test_a_chain_verifies_and_every_tampering_is_found(self):
        d = Path(tempfile.mkdtemp())
        p = d / "audit.jsonl"
        c = G.Chain(p, KEY)
        for k in range(5):
            c.append({"t": k, "write": f"muscle-{k}", "to": k * 2})
        self.assertEqual(G.verify_chain(p, KEY), (True, 5))
        self.assertEqual(G.verify_chain(p, b"y" * 40)[2], "its signature is not the key's")
        good = p.read_text().splitlines()
        edited = list(good)
        edited[2] = edited[2].replace('"to":4', '"to":40')
        p.write_text("\n".join(edited) + "\n")
        self.assertEqual(G.verify_chain(p, KEY)[:2], (False, 3))
        p.write_text("\n".join(good[:2] + good[3:]) + "\n")        # a line removed
        self.assertEqual(G.verify_chain(p, KEY)[:2], (False, 3))
        p.write_text("\n".join(good) + "\n")
        G.Chain(p, KEY).append({"t": 9, "write": "after a restart"})  # the chain carries on across a restart
        self.assertEqual(G.verify_chain(p, KEY), (True, 6))


class Feed(unittest.TestCase):
    def test_readings_the_body_cannot_show_are_refused(self):
        good = {"t": 1, "step": 0, "p95_ms": 120.0, "fail": 0.01, "nodes": 10, "schedulable": 9, "alloc_m": 80000,
                "use_m": 40000, "power_w": 2000, "pending": 0, "pods": 300, "writes": 0, "jobs": 2, "price_h": 3.2}
        self.assertEqual(G.sane_tick(good), "")
        for k, v, why in (("p95_ms", -5, "p95_ms is negative"), ("fail", 1.5, "the failed share is outside 0..1"),
                          ("use_m", float("nan"), "use_m is not finite"), ("schedulable", 11, "more schedulable machines than machines"),
                          ("p95_ms", 9e9, "a response time past ten minutes"), ("pods", "lots", "pods is not a number")):
            self.assertEqual(G.sane_tick({**good, k: v}), why, k)

    def test_two_meters_of_work_must_agree(self):
        """Eighteenth stamp: a believable lie on the body's own work meter shows as a gap to a second meter."""
        good = {"t": 1, "p95_ms": 120.0, "fail": 0.0, "nodes": 4, "work": 1000.0}
        self.assertEqual(G.sane_tick(good), "")                                   # one meter: nothing to compare
        self.assertEqual(G.sane_tick({**good, "work_check": 950.0}), "")          # 5% apart: the same work
        self.assertEqual(G.sane_tick({**good, "work_check": 1100.0}), "")         # 9.1% of the larger: still inside
        self.assertEqual(G.sane_tick({**good, "work_check": 1200.0}), "two meters of work disagree")
        self.assertEqual(G.sane_tick({**good, "work_check": 0.0}), "two meters of work disagree")
        self.assertEqual(G.sane_tick({**good, "work": 0.0, "work_check": 0.0}), "")
        self.assertEqual(G.sane_tick({**good, "work": -1.0}), "work is negative")


if __name__ == "__main__":
    unittest.main()
