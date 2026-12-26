# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The v28 wires' object table (v28/wire_objects_v28.csv) and the unit of a written start-up value, checked before any run.

25 December 2026: two mistakes reached a live test and were caught there, never in a benchmark. The scheduler's file was
given a ConfigMap key holding a dot and no "data." prefix, so the wire's path cut the key and wrote broken field names
the scheduler refused; and a flag counting whole seconds (--poll-period-seconds) was written with Go's duration unit
("5s"), which its parser refused. Both are rules here now."""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from omni_v28.wires import duration_unit, list_text  # noqa: E402


def rows():
    with (ROOT / "v28" / "wire_objects_v28.csv").open(newline="") as f:
        return list(csv.DictReader(f))


class ObjectTable(unittest.TestCase):
    def test_every_row_names_a_resource(self):
        for r in rows():
            self.assertTrue(r["resource"], r)

    def test_a_json_document_is_read_inside_data_under_a_key_without_a_dot(self):
        for r in rows():
            if r["embed"] != "json":
                continue
            self.assertEqual(r["prefix"], "data.", r)
            key = r["key"].split("@", 1)[0].split("#", 1)[0]
            self.assertNotIn(".", key, f"{r['object']}: a dot in the key cuts the wire's path ({r['key']})")

    def test_a_kind_built_next_is_refused_by_both_governors(self):
        """A row whose kind of wiring is not built yet (a machine's own file, the Corefile, a command in a pod, the API
        server's levels, a DaemonSet restart) is refused before any read, in both twins, and stays native."""
        sys.path.insert(0, str(ROOT / "tools"))
        import wire_v28 as W
        pending = [r for r in rows() if W.not_built(r)]
        self.assertTrue(pending)
        src = (ROOT / "cpp" / "v28" / "omni_wire.cpp").read_text()
        for kind in W.NOT_BUILT_EMBEDS:
            self.assertIn(f'e == "{kind}"', src, kind)
        for r in pending:
            self.assertTrue(r["resource"] == "host" or r["embed"] in W.NOT_BUILT_EMBEDS or "@ds/" in r["key"], r)

    def test_a_configuration_file_names_the_deployment_restarted_on_it(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import wire_v28 as W
        for r in rows():
            if W.not_built(r):
                continue
            if r["embed"] == "yaml":
                key, at, dep = r["key"].partition("@")
                self.assertTrue(key and at and dep, r)
                self.assertEqual(r["prefix"], "", r)
                self.assertEqual(r["resource"], "configmaps", r)

    def test_a_restart_only_on_a_configuration_file(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import wire_v28 as W
        for r in rows():
            if W.not_built(r):
                continue
            if "@" in r["key"]:
                self.assertIn(r["embed"], ("json", "yaml"), r)
                self.assertEqual(r["resource"], "configmaps", r)

    def test_start_up_lists_live_in_a_workload(self):
        for r in rows():
            if r["embed"] in ("args", "env"):
                self.assertIn(r["resource"], ("deployments.apps", "daemonsets.apps"), r)

    def test_every_object_a_wire_names_has_a_row(self):
        objs = {r["object"] for r in rows()}
        with (ROOT / "v28" / "wire_tests_v28.csv").open(newline="") as f:
            for t in csv.DictReader(f):
                self.assertIn(t["object"], objs, t)


class DurationUnit(unittest.TestCase):
    def test_go_durations_carry_their_unit(self):
        self.assertEqual(duration_unit("--recommender-interval", "s"), "s")
        self.assertEqual(duration_unit("--memory-aggregation-interval", "h"), "h")
        self.assertEqual(duration_unit("BATCH_MAX_DURATION", "s"), "s")
        self.assertEqual(list_text(70, duration_unit("--scan-interval", "s")), "70s")

    def test_whole_seconds_carry_none(self):
        self.assertEqual(duration_unit("--poll-period-seconds", "s"), "")
        self.assertEqual(duration_unit("--max-graceful-termination-sec", "s"), "")
        self.assertEqual(list_text(5, duration_unit("--poll-period-seconds", "s")), "5")

    def test_other_units_carry_none(self):
        self.assertEqual(duration_unit("--kube-api-qps", "qps"), "")
        self.assertEqual(duration_unit("--concurrent-job-syncs", "workers"), "")


if __name__ == "__main__":
    unittest.main()
