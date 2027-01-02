# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The twenty-second stamp: commissioning reaches start-up settings and settings in documents, and steps time values.
Against a modelled API server and body (class S): a container's flag and environment variable are tried through the
workload's own rollout, each write testing the container's whole list at the source, only where the operator grants
restarts; a setting inside a ConfigMap's settings document is written with the document tested whole and every other
line kept; a time value ("30s") is doubled and halved in its own unit, and a bound is held only in the same unit."""
from __future__ import annotations

import copy
import csv
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import selfwire_v28 as S  # noqa: E402
from omni_v28 import commission as C  # noqa: E402
from omni_v28.commission_kube import KubePlug, at  # noqa: E402

DOC = "# the server's own settings\nserver:\n  workers: 4   # one a core\n  flushInterval: 30s\nlog:\n  level: info\n"


class Api:
    """kubectl get, patch (a JSON patch's test op honoured as the API server does) and rollout status, in memory."""

    def __init__(self):
        self.objs = {
            ("shop", "deployments.apps", "web"): {"metadata": {"uid": "u1"}, "spec": {"template": {"spec": {"containers": [
                {"name": "side", "args": ["--x=1"]},
                {"name": "app", "args": ["--workers=4", "--port=8080"],
                 "env": [{"name": "POOL", "value": "16"}, {"name": "TOKEN", "valueFrom": {"secretKeyRef": {"name": "s"}}}]}]}}}},
            ("shop", "configmaps", "web-cfg"): {"metadata": {"uid": "u2"}, "data": {"server.yaml": DOC, "other": "x"}}}
        self.before_patch, self.rollout_rc, self.calls = None, 0, []

    def __call__(self, args, **kw):
        self.calls.append(args)
        if args[3] == "rollout":
            return SimpleNamespace(returncode=self.rollout_rc, stdout="", stderr="" if not self.rollout_rc else "timed out")
        ns, verb, res, name = args[2], args[3], args[4], args[5]
        o = self.objs[(ns, res, name)]
        if verb == "get":
            return SimpleNamespace(returncode=0, stdout=json.dumps(o), stderr="")
        if self.before_patch:
            self.before_patch(o)
        new = copy.deepcopy(o)
        for op in json.loads(args[args.index("-p") + 1]):
            parts = [p.replace("~1", "/").replace("~0", "~") for p in op["path"].split("/")[1:]]
            parent = new
            for p in parts[:-1]:
                parent = parent[int(p)] if isinstance(parent, list) else parent[p]
            last = int(parts[-1]) if isinstance(parent, list) else parts[-1]
            if op["op"] == "test" and parent[last] != op["value"]:
                return SimpleNamespace(returncode=1, stdout="", stderr="test failed")
            if op["op"] == "replace":
                parent[last] = op["value"]
        self.objs[(ns, res, name)] = new
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    def app(self):
        return self.objs[("shop", "deployments.apps", "web")]["spec"]["template"]["spec"]["containers"][1]


ARG = {"lever": "L-workers", "kind": "threads", "form": "args", "resource": "Deployments.apps", "namespace": "shop",
       "name": "web", "container": "app", "item": "--workers"}
ENV = {"lever": "L-pool", "kind": "capacity", "form": "env", "resource": "deployments.apps", "namespace": "shop",
       "name": "web", "container": "app", "item": "POOL"}
SECRET = dict(ENV, lever="L-token", item="TOKEN")
DOCK = {"lever": "L-flush", "kind": "pacing", "form": "doc", "resource": "configmaps", "namespace": "shop",
        "name": "web-cfg", "key": "server.yaml", "field": "server.flushInterval"}
DOCW = dict(DOCK, lever="L-dworkers", field="server.workers")


def plug(api, knobs):
    slept = []
    return KubePlug(knobs, run=api, rollout_s=60, settle_s=5.0, doc_settle_s=7.0, sleep=slept.append), slept


class TimeValues(unittest.TestCase):
    def test_a_time_value_steps_in_its_own_unit(self):
        self.assertEqual(C.notches("30s", "pacing"), ["60s", "15s"])
        self.assertEqual(C.notches("1s", "pacing"), ["2s"])                  # never below one of its unit
        self.assertEqual(C.notches("1.5h", "pacing"), ["3h"])
        self.assertEqual(C.notches("0s", "pacing"), [])
        self.assertEqual(C.notches("1M", "capacity"), [])                    # a size, never a minute
        self.assertEqual(C.notches("2Gi", "memory", envelope="8Gi"), [])     # memory stays plain numbers, as before
        self.assertEqual(C.notches("4", "threads"), ["5", "3"])              # a count as before

    def test_a_bound_is_held_only_in_the_same_unit(self):
        self.assertTrue(C.within({"value": "30s", "envelope": "120s"}, "60s"))
        self.assertFalse(C.within({"value": "30s", "envelope": "40s"}, "60s"))
        self.assertFalse(C.within({"value": "30s", "envelope": "1m"}, "60s"))   # another unit: no bound read, refused
        self.assertFalse(C.within({"value": "30s", "floor": "20s"}, "15s"))
        self.assertTrue(C.within({"value": "30s"}, "60s"))
        self.assertFalse(C.within({"value": "4", "envelope": "8"}, "16"))   # plain numbers as before


class StartUpSettings(unittest.TestCase):
    def test_a_flag_is_written_in_its_list_and_the_rollout_awaited(self):
        api = Api()
        p, slept = plug(api, [ARG])
        self.assertEqual(p.read("L-workers"), "4")
        self.assertTrue(p.write("L-workers", "8", "4"))
        self.assertEqual(api.app()["args"], ["--workers=8", "--port=8080"])  # the one item, every other kept
        self.assertEqual(api.calls[-1][3:5], ["rollout", "status"])
        self.assertEqual(slept, [5.0])
        self.assertTrue(p.write("L-workers", "4", "8"))                      # handed back: the list as it was
        self.assertEqual(api.app()["args"], ["--workers=4", "--port=8080"])

    def test_another_writer_in_the_same_list_is_never_overwritten(self):
        api = Api()
        p, _ = plug(api, [ARG])
        api.before_patch = lambda o: o["spec"]["template"]["spec"]["containers"][1]["args"].append("--debug=1")
        self.assertFalse(p.write("L-workers", "8", "4"))                     # the list changed after the read: refused
        self.assertIn("--debug=1", api.app()["args"])
        self.assertIn("--workers=4", api.app()["args"])

    def test_a_setting_someone_else_moved_is_not_written(self):
        api = Api()
        p, _ = plug(api, [ARG])
        api.app()["args"][0] = "--workers=6"
        self.assertFalse(p.write("L-workers", "8", "4"))
        self.assertEqual(api.app()["args"][0], "--workers=6")
        self.assertFalse(any(c[3] == "patch" for c in api.calls))          # not even sent

    def test_a_variable_from_a_secret_or_absent_is_never_moved(self):
        api = Api()
        p, _ = plug(api, [ENV, SECRET, dict(ARG, lever="L-none", item="--threads")])
        self.assertEqual(p.read("L-pool"), "16")
        self.assertEqual((p.read("L-token"), p.read("L-none")), ("not set", "not set"))
        self.assertEqual(C.notches(p.read("L-token"), "capacity"), [])       # nothing to step
        self.assertFalse(p.write("L-token", "5", "not set"))
        self.assertFalse(p.write("L-none", "5", "not set"))                  # never added
        self.assertNotIn("--threads=5", api.app()["args"])
        self.assertTrue(p.write("L-pool", "32", "16"))
        self.assertEqual(api.app()["env"][0], {"name": "POOL", "value": "32"})
        self.assertIn("valueFrom", api.app()["env"][1])

    def test_a_rollout_that_does_not_finish_is_handed_back(self):
        api = Api()
        p, _ = plug(api, [ARG])
        api.rollout_rc = 1
        out = C.screen_lever(p.read, p.write, lambda: {"work": 100.0, "cost": 1.0}, "L-workers", "4", "8", 2)
        self.assertTrue(out["refused"])
        self.assertEqual(api.app()["args"], ["--workers=4", "--port=8080"])  # back where it was

    def test_a_flag_in_the_command_is_reached_where_the_wire_layer_writes_it(self):
        api = Api()
        api.objs[("kube-system", "deployments.apps", "cluster-autoscaler")] = {"spec": {"template": {"spec": {
            "containers": [{"name": "ca", "command": ["./cluster-autoscaler", "--scale-down-delay-after-add=10m",
                                                      "--max-node-provision-time=15m"]}]}}}}
        k = dict(ARG, lever="L-delay", namespace="kube-system", name="cluster-autoscaler", container="ca",
                 item="--scale-down-delay-after-add")
        p, _ = plug(api, [k])
        self.assertEqual(p.read("L-delay"), "10m")
        self.assertEqual(C.notches("10m", "pacing"), ["20m", "5m"])
        self.assertTrue(p.write("L-delay", "20m", "10m"))
        cmd = api.objs[("kube-system", "deployments.apps", "cluster-autoscaler")]["spec"]["template"]["spec"]["containers"][0]["command"]
        self.assertEqual(cmd, ["./cluster-autoscaler", "--scale-down-delay-after-add=20m", "--max-node-provision-time=15m"])

    def test_a_setting_not_there_reads_not_set_and_is_never_written(self):
        api = Api()
        p, _ = plug(api, [dict(ARG, lever="L-gone", container="nobody"),
                          {"lever": "L-field", "kind": "pacing", "resource": "deployments.apps", "namespace": "shop",
                           "name": "web", "pointer": "/spec/minReadySeconds"},
                          dict(DOCK, lever="L-nokey", key="absent.yaml")])
        self.assertEqual([p.read(k) for k in ("L-gone", "L-field", "L-nokey")], ["not set"] * 3)
        self.assertEqual([lv["value"] for lv in p.levers()], ["not set"] * 3)       # the run goes on: nothing to step
        self.assertFalse(p.write("L-gone", "8", "4"))
        self.assertFalse(p.write("L-field", "10", "5"))
        self.assertFalse(any(c[3] == "patch" for c in api.calls))

    def test_only_a_workload_holds_a_start_up_setting(self):
        with self.assertRaises(ValueError):
            KubePlug([dict(ARG, resource="configmaps")], run=Api())
        with self.assertRaises(ValueError):
            KubePlug([ARG, dict(ARG, lever="again")], run=Api())            # one setting, one lever


class DocumentSettings(unittest.TestCase):
    def test_one_line_of_the_document_changes_and_every_other_is_kept(self):
        api = Api()
        p, slept = plug(api, [DOCK, DOCW])
        self.assertEqual((p.read("L-flush"), p.read("L-dworkers")), ("30s", "4"))
        self.assertTrue(p.write("L-flush", "60s", "30s"))
        text = api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"]
        self.assertEqual(text, DOC.replace("flushInterval: 30s", "flushInterval: 60s"))
        self.assertEqual(slept, [7.0])
        self.assertTrue(p.write("L-flush", "30s", "60s"))
        self.assertEqual(api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"], DOC)
        self.assertTrue(p.write("L-dworkers", "8", "4"))
        self.assertIn("workers: 8", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])
        self.assertIn("# one a core", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])
        self.assertTrue(p.write("L-dworkers", "4", "8"))                     # handed back byte for byte, spacing too
        self.assertEqual(api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"], DOC)

    def test_two_settings_of_one_file_tried_together_leave_it_byte_for_byte(self):
        api = Api()
        p, _ = plug(api, [DOCK, DOCW])
        p.levers()
        res = C.pair_test(p.read, p.write, lambda: {"work": 100.0, "cost": 1.0}, ("L-dworkers", "4", "8"),
                          ("L-flush", "30s", "60s"), 2)
        self.assertFalse(res["refused"])
        self.assertEqual(api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"], DOC)

    def test_another_writers_line_in_the_file_is_kept(self):
        api = Api()
        p, _ = plug(api, [DOCK, DOCW])
        p.levers()
        self.assertTrue(p.write("L-dworkers", "8", "4"))
        cm = api.objs[("shop", "configmaps", "web-cfg")]["data"]
        cm["server.yaml"] = cm["server.yaml"].replace("level: info", "level: debug")     # someone else, in between
        self.assertTrue(p.write("L-dworkers", "4", "8"))
        self.assertIn("level: debug", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])
        self.assertIn("workers: 4", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])

    def test_a_document_changed_underneath_is_never_overwritten(self):
        api = Api()
        p, _ = plug(api, [DOCK])
        api.before_patch = lambda o: o["data"].__setitem__("server.yaml", o["data"]["server.yaml"] + "extra: 1\n")
        self.assertFalse(p.write("L-flush", "60s", "30s"))
        self.assertIn("extra: 1", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])
        self.assertIn("flushInterval: 30s", api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"])

    def test_the_screen_through_a_document_hands_it_back(self):
        api = Api()
        p, _ = plug(api, [DOCK])
        n = {"k": 0}

        def measure():
            n["k"] += 1
            text = api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"]
            slow = "flushInterval: 60s" in text
            return {"work": 1000.0 * (1.1 if slow else 1.0) * (1 + 0.001 * (n["k"] % 2)), "cost": 1.0}
        res = C.screen(p.levers(), p.read, p.write, measure, 3, 0, kinds=("pacing",))
        row = [r for r in res["screened"] if r["notch"] == "60s"][0]
        self.assertTrue(row["moved"])
        self.assertEqual(api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"], DOC)


def sensed(out, rows):
    wires = [{**{c: "" for c in S.WIRE_COLS}, "muscle_id": m, "object": o["object"], "field": f} for m, o, f in rows]
    objs = {o["object"]: o for _, o, _ in rows}
    with (out / S.WIRES).open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=S.WIRE_COLS)
        w.writeheader()
        w.writerows(wires)
    with (out / S.OBJECTS).open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=S.OBJECT_COLS)
        w.writeheader()
        w.writerows(objs.values())
    (out / S.TRIED).write_text(json.dumps({"tables_sha256": S.tables_sha(out),
                                           "muscles": [{"muscle_id": m, "result": "passed"} for m, _, _ in rows]}))


ARGS_OBJ = {"object": "sensed Deployments.apps shop/web args:app", "body": "sensed", "resource": "Deployments.apps",
            "namespace": "shop", "name": "web", "prefix": "", "embed": "args", "key": "app"}
DOC_OBJ = {"object": "sensed configmaps shop/web-cfg yaml:server.yaml", "body": "sensed", "resource": "configmaps",
           "namespace": "shop", "name": "web-cfg", "prefix": "data.", "embed": "yaml", "key": "server.yaml"}


class SelfWiring(unittest.TestCase):
    def run_commission(self, restarts):
        d = tempfile.mkdtemp()
        out = Path(d)
        sensed(out, [("B28-flag", ARGS_OBJ, "--workers"), ("B28-doc", DOC_OBJ, "server.flushInterval")])
        api = Api()
        n = {"k": 0}

        def measure():
            n["k"] += 1
            workers = int(api.app()["args"][0].split("=")[1])
            return {"work": 1000.0 * (1 + 0.02 * workers) * (1 + 0.001 * (n["k"] % 2)), "cost": 1.0}
        key = out / "key"
        key.write_bytes(b"k" * 40)
        os.chmod(key, 0o400)
        a = SimpleNamespace(out=str(out), kubectl="kubectl", feed="", window=0, reps=3, pairs=0, cost="nodes", run=api,
                            measure=measure, key=str(key), cluster="t", stop=lambda: False, restarts=restarts,
                            rollout=60, settle=0.0, doc_settle=0.0, sleep=lambda s: None)
        self.assertEqual(S.commission(a), 0)
        return json.loads((out / S.COMMISSIONED).read_text()), api, out

    def test_a_start_up_setting_is_tried_only_where_restarts_are_granted(self):
        com, api, _ = self.run_commission(False)
        why = {x["muscle_id"]: x["why"] for x in com["not_screened"]}
        self.assertIn("has not granted restarts", why["B28-flag"])
        self.assertFalse(com["restarts_granted"])
        self.assertIn("has not granted restarts", why["B28-doc"])           # a file change may restart its program
        self.assertFalse(any(c[3] in ("rollout", "patch") for c in api.calls))   # nothing written, no pod restarted
        com, api, out = self.run_commission(True)
        self.assertTrue(com["restarts_granted"])
        self.assertEqual(com["moved"], ["B28-flag"])
        self.assertIn("B28-doc", com["moved_nothing"])                       # the document's setting was tried
        self.assertEqual(api.objs[("shop", "configmaps", "web-cfg")]["data"]["server.yaml"], DOC)
        self.assertEqual(api.app()["args"], ["--workers=4", "--port=8080"])  # handed back
        start = json.loads((out / S.CHAIN).read_text().splitlines()[0].split("\t", 1)[0])
        self.assertTrue(start["restarts_granted"])


class TheBrainKnowsTheGuardsLimit(unittest.TestCase):
    """The third live run (GitHub run 53267803792, the twenty-first stamp): two signed wires, each its own silo; the brain moved both in one
    trial while one was kept, the guard (at most half the muscles away from native: one of two) refused three writes and
    tripped, and everything was handed back. The brain now never asks for a move the guard would refuse."""

    def test_the_shares_are_one_number(self):
        from omni_v28 import brain as B, guard as Gd
        self.assertEqual(B.OFF_SHARE, Gd.OFF_NATIVE_SHARE)
        self.assertIn("inline constexpr double OFF_SHARE = 0.5;", (ROOT / "cpp/v28/brain.hpp").read_text())
        self.assertIn("double share = 0.5", (ROOT / "cpp/v28/guard.hpp").read_text())

    def test_two_wires_in_two_silos_never_trip_the_guard(self):
        from omni_v28.brain import Brain
        from omni_v28 import guard as Gd
        for n in (1, 2, 3, 5):
            ms = [{"id": f"w{k}", "part": "body", "silo": f"s{k}", "max_more": 2, "max_less": 2} for k in range(n)]
            b = Brain(ms, {"settle_s": 0, "batch_ticks": 1, "batches": 3, "recheck_s": 1e9, "alarm_s": 1e9})
            lim = Gd.Limits(n, writes_per_min=10 ** 6)
            depth, t, most = {m["id"]: 0 for m in ms}, 0.0, 0
            for _ in range(3000):
                spent = sum(1 for d in depth.values() if d > 0)
                p95 = 470.0 * (1.0 - 0.08 * spent) * (1.0 + 0.002 * ((int(t) // 5) % 3 - 1))
                out = b.tick({"t": t, "p95": p95, "fail": 0.0, "pending": 0, "pods": 200, "work": 1000.0,
                              "nodes": 20.0 + spent, "power_w": 2000.0})
                for m, d in out["writes"]:
                    if abs(d) > abs(depth[m]) or d == 0:
                        self.assertEqual(lim.check(t, m, d, 1, None, None, True, set()), "", (n, m, d))
                    depth[m] = d
                most = max(most, sum(1 for d in depth.values() if d != 0))
                t += 5.0
            self.assertLessEqual(most, max(1, int(n * 0.5)))
            self.assertEqual(lim.refusals, 0)


if __name__ == "__main__":
    unittest.main()
