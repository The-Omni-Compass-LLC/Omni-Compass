# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The Corefile wire (omni_v28/wires.py corefile_*): CoreDNS's settings read and written in kubeadm's own Corefile, one
word of one line at a time, what the file does not write taken at CoreDNS's own fixed values, nothing added that would
change anything else, and the whole file handed back."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from omni_v28.wires import NOT_SET, corefile_field, corefile_get, corefile_set, corefile_why, plan_handback  # noqa: E402
from wire_v28_parity import KUBEADM_COREFILE  # noqa: E402


def defaults():
    with (ROOT / "v28" / "corefile_defaults_v28.csv").open(newline="") as f:
        return {r["field"]: r["default"] for r in csv.DictReader(f)}


class CorefileWire(unittest.TestCase):
    def test_every_coredns_wire_is_named_in_the_machine_form_and_has_a_default_row(self):
        d = defaults()
        with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["body"] == "coredns"]
        self.assertEqual(len(rows), 11)
        for r in rows:
            self.assertIsNotNone(corefile_field(r["field"]), r["field"])
            self.assertIn(r["field"], d, r["field"])

    def test_kubeadm_corefile_values_as_coredns_runs_them(self):
        d = defaults()
        want = {"cache#0": "30", "cache.success#0": "10000", "cache.denial#0": "10000", "cache.denial#1": "30",
                "cache.success#2": "5", "forward.max_concurrent#0": "1000", "forward.policy#0": "random",
                "forward.expire#0": "10s", "kubernetes.ttl#0": "30"}
        for f, v in want.items():
            self.assertEqual(corefile_get(KUBEADM_COREFILE, f, d), v, f)

    def test_one_word_rewritten_in_place_every_other_byte_kept(self):
        d = defaults()
        t = corefile_set(KUBEADM_COREFILE, "kubernetes.ttl#0", "60", d)
        self.assertEqual(t, KUBEADM_COREFILE.replace("       ttl 30\n", "       ttl 60\n"))
        t = corefile_set(KUBEADM_COREFILE, "cache#0", "59", d)
        self.assertEqual(t, KUBEADM_COREFILE.replace("    cache 30 {", "    cache 59 {"))

    def test_a_line_not_written_is_put_in_at_coredns_fixed_values(self):
        d = defaults()
        t = corefile_set(KUBEADM_COREFILE, "cache.denial#1", "389", d)
        self.assertIn("       disable denial cluster.local\n       denial 10000 389\n    }", t)
        t = corefile_set(KUBEADM_COREFILE, "forward.expire#0", "16s", d)
        self.assertIn("       max_concurrent 1000\n       expire 16s\n    }", t)
        self.assertEqual(corefile_why(KUBEADM_COREFILE, "forward.expire#0", d), "")

    def test_nothing_added_that_would_change_anything_else(self):
        d = defaults()
        # prefetch is off in kubeadm's Corefile: turning it on is not one setting's step
        for f in ("cache.prefetch#0", "cache.prefetch#2"):
            self.assertEqual(corefile_get(KUBEADM_COREFILE, f, d), NOT_SET)
            self.assertIsNone(corefile_set(KUBEADM_COREFILE, f, "18%", d))
            self.assertIn("absence means off", corefile_why(KUBEADM_COREFILE, f, d))
        # the success line's minimum TTL needs its TTL written first, which follows the cache line's: never pinned
        self.assertEqual(corefile_get(KUBEADM_COREFILE, "cache.success#2", d), "5")
        self.assertIsNone(corefile_set(KUBEADM_COREFILE, "cache.success#2", "11", d))
        self.assertIn("follows another setting", corefile_why(KUBEADM_COREFILE, "cache.success#2", d))
        # no limit where the line is absent: a step would set one
        no_limit = KUBEADM_COREFILE.replace("       max_concurrent 1000\n", "")
        self.assertIn("absence means off or no limit", corefile_why(no_limit, "forward.max_concurrent#0", d))
        # a plugin is never added
        no_cache = KUBEADM_COREFILE.replace("    cache 30 {\n       disable success cluster.local\n"
                                            "       disable denial cluster.local\n    }\n", "")
        self.assertIsNone(corefile_set(no_cache, "cache#0", "60", d))
        self.assertIn("a plugin is never added", corefile_why(no_cache, "cache#0", d))

    def test_only_the_root_zone_server_block_and_only_one_line_each(self):
        d = defaults()
        other = KUBEADM_COREFILE.replace(".:53 {", "example.org:53 {")
        self.assertIn("root zone", corefile_why(other, "cache#0", d))
        both = KUBEADM_COREFILE.replace("    loop\n", "    forward example.org 1.1.1.1\n    loop\n")
        self.assertIn("more than once", corefile_why(both, "forward.expire#0", d))
        open_quote = KUBEADM_COREFILE.replace("    loop\n", '    log "unclosed\n')
        self.assertIn("quote left open", corefile_why(open_quote, "cache#0", d))

    def test_hand_back_writes_the_corefile_back_whole(self):
        e = {"list_kind": "corefile", "yaml_key": "Corefile", "yaml_text": KUBEADM_COREFILE}
        ptype, body = plan_handback(e)
        self.assertEqual(ptype, "merge")
        self.assertIn('"Corefile":', body)
        self.assertIn("max_concurrent 1000", body)


if __name__ == "__main__":
    unittest.main()
