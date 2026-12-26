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

    def test_no_setting_is_reached_by_two_muscles(self):
        """26 December 2026: Kueue's Ray queue had its own quota wires and the general ClusterQueue wires on the same two
        fields. A wire that names its object owns that field of it; a general wire of the same kind leaves it."""
        import wire_v28 as W  # noqa: PLC0415
        with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
            wires = list(csv.DictReader(f))
        named, general = {}, {}
        for w in wires:
            wh = W.where(w)
            if not wh or wh["namespace"] == "*" or wh["name"].startswith("~"):
                continue
            (named if wh["name"] else general).setdefault((wh["resource"], w["field"]), []).append((wh, w))
        clash = 0
        for key, rows_named in named.items():
            if key in general:
                for wh, w in rows_named:
                    clash += 1
                    self.assertIn((wh["resource"], wh["namespace"], wh["name"], w["field"]), W.claimed(), w["muscle_id"])
        self.assertGreaterEqual(clash, 2)                 # the Ray queue's two quotas, at least

    def test_a_json_document_is_read_inside_data_under_a_key_without_a_dot(self):
        for r in rows():
            if r["embed"] != "json":
                continue
            self.assertEqual(r["prefix"], "data.", r)
            key = r["key"].split("@", 1)[0].split("#", 1)[0]
            self.assertNotIn(".", key, f"{r['object']}: a dot in the key cuts the wire's path ({r['key']})")

    def test_every_kind_the_table_names_is_built(self):
        """Every row's kind of wiring is built and live-tested: none is refused as not built, in either twin; a row on a
        machine's own files reaches them through the node agent (omni-node), never as a bare host path."""
        sys.path.insert(0, str(ROOT / "tools"))
        import wire_v28 as W
        self.assertEqual(W.NOT_BUILT_EMBEDS, ())
        self.assertEqual([r for r in rows() if W.not_built(r)], [])
        self.assertFalse([r for r in rows() if r["resource"] == "host"])
        for r in rows():
            if r["embed"] == "exec":
                self.assertEqual(r["resource"], "pods", r)
                self.assertIn(r["key"].partition(":")[0], W.EXEC_DIALECTS, r)

    def test_the_node_agent_touches_only_its_table(self):
        """v28/node_fields_v28.csv names exactly the node agent's wires (kind, field), and the agent refuses anything
        else (cpp/v28/node.cpp allowed())."""
        with (ROOT / "v28" / "node_fields_v28.csv").open(newline="") as f:
            table = {(r["kind"], r["field"]) for r in csv.DictReader(f)}
        with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
            wires = [w for w in csv.DictReader(f) if w["body"] in ("kubelet", "linux-host")]
        objs = {r["object"]: r for r in rows()}
        want = {(objs[w["object"]]["key"].partition(":")[2], w["field"]) for w in wires}
        self.assertEqual(table, want)
        src = (ROOT / "cpp" / "v28" / "node.cpp").read_text()
        self.assertIn("not a setting this agent's table names", src)

    def test_a_setting_its_maker_requires_a_companion_for_stays_native_without_it(self):
        """v28/wire_needs_v28.csv: every row names a wired muscle; the setting is refused on an object where the companion
        is not set (the wire never creates it) and read where it is; the C++ twin reads the same table."""
        import wire_v28 as W
        with (ROOT / "v28" / "wire_needs_v28.csv").open(newline="") as f:
            needs = list(csv.DictReader(f))
        with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
            ids = {r["muscle_id"] for r in csv.DictReader(f)}
        self.assertTrue(needs)
        for r in needs:
            self.assertIn(r["muscle_id"], ids, r)
            self.assertTrue(r["source"], r)
        w = {"muscle_id": "V28-0452"}
        off = {"spec": {"trafficPolicy": {"loadBalancer": {"simple": "LEAST_REQUEST"}}}}
        on = {"spec": {"trafficPolicy": {"loadBalancer": {"warmup": {"duration": "60s"}}}}}
        self.assertIn("which the operator has not set", W.needs_unmet(w, off))
        self.assertEqual(W.needs_unmet(w, on), "")
        self.assertEqual(W.needs_unmet({"muscle_id": "V28-0451"}, off), "")
        self.assertIn("wire_needs_v28.csv", (ROOT / "cpp" / "v28" / "omni_wire.cpp").read_text())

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
                # a configuration file in a ConfigMap key, or a ConfigMap whose keys are the options (Cilium's)
                self.assertTrue(r["embed"] in ("json", "yaml") or (r["embed"] == "" and r["prefix"] == "data."), r)
                self.assertEqual(r["resource"], "configmaps", r)
                want = "daemonsets.apps" if "@ds/" in r["key"] else "deployments.apps"
                self.assertEqual(W.restart_of(r["key"], "ns")["resource"], want, r)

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

    def test_a_duration_is_read_in_its_wires_unit(self):
        from omni_v28.wires import go_in_unit, plan_move, key_of, ptr_key
        self.assertEqual(go_in_unit("2m", "s"), 120.0)
        self.assertEqual(go_in_unit("1h30m", "s"), 5400.0)
        self.assertEqual(go_in_unit("500ms", "s"), 0.5)
        self.assertEqual(go_in_unit("100ms", "ms"), 100.0)
        self.assertIsNone(go_in_unit("30", "s"))              # a plain number is the wire's unit already
        self.assertIsNone(go_in_unit("500m", "cores"))         # a quantity, not a duration
        w = {"more_capacity": "+", "native_default": "600", "low": "60", "high": "1800", "unit": "s",
             "field": "--scale-down-unneeded-time"}
        self.assertEqual(plan_move(w, "2m", 1, "more", 0.1)["value"], "294s")   # 120 s up a tenth of the range
        self.assertEqual(plan_move(w, "2m", 1, "less", 0.1)["value"], "60s")    # never "60m"
        self.assertEqual(key_of(ptr_key("cluster-autoscaler.kwok.nodegroup/max-count")),
                         "cluster-autoscaler.kwok.nodegroup/max-count")
        self.assertEqual(ptr_key("a/b~c"), "a~1b~0c")

    def test_the_value_the_operator_runs_is_inside_the_range(self):
        from omni_v28.wires import plan_move
        w = {"more_capacity": "+", "native_default": "10", "low": "10", "high": "50", "unit": "replicas", "field": "x"}
        self.assertEqual(plan_move(w, 5, 1, "less", 0.1)["value"], 5)       # never up to 10 on a step toward less
        self.assertEqual(plan_move(w, 5, 1, "more", 0.1)["value"], 10)      # 5 + a tenth of 5..50
        c = {"more_capacity": "choice", "native_default": "0.80", "low": "0.5", "high": "0.95", "unit": "score", "field": "x"}
        self.assertEqual(plan_move(c, "0.99", 1, "more", 0.1)["value"], "0.99")   # never down on a step toward more

    def test_other_units_carry_none(self):
        self.assertEqual(duration_unit("--kube-api-qps", "qps"), "")
        self.assertEqual(duration_unit("--concurrent-job-syncs", "workers"), "")


if __name__ == "__main__":
    unittest.main()
