# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""A server's live settings through its own command in its pod (Valkey's CONFIG SET through valkey-cli): read with GET,
written with SET (a refusal exits non-zero), handed back with SET at the snapshot's value; the pod object never written;
exec permitted only in the namespaces the operator names."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from omni_v28.wires import NOT_SET, exec_container, exec_value, plan_move  # noqa: E402


class Exec(unittest.TestCase):
    def setUp(self):
        import wire_v28 as W
        self.W = W
        self.cl = W.Cluster("kubectl")
        self.e = {"muscle_id": "V28-0500", "resource": "pods", "namespace": "data", "name": "valkey-0", "field": "hz",
                  "list_kind": "exec", "exec_cli": "valkey-cli", "exec_container": "valkey", "original": "10"}

    def test_the_answer_read(self):
        self.assertEqual(exec_value("hz\n10\n", "hz"), "10")
        self.assertEqual(exec_value("hz\r\n10\r\n", "hz"), "10")
        self.assertEqual(exec_value("", "hz"), NOT_SET)             # a setting the server does not know
        self.assertEqual(exec_value("maxclients\n5\n", "hz"), NOT_SET)

    def test_the_container_chosen(self):
        pod = {"spec": {"containers": [{"name": "exporter", "image": "x"}, {"name": "main", "image": "valkey/valkey:9.2.2"}]}}
        self.assertEqual(exec_container(pod, "valkey"), "main")
        self.assertEqual(exec_container({"spec": {"containers": [{"name": "valkey"}]}}, "valkey"), "valkey")

    def test_write_and_hand_back_are_the_servers_own_set_with_e(self):
        w = self.W.write_cmds(self.cl, self.e, "10", "20")
        self.assertEqual(w, [["kubectl", "exec", "-n", "data", "valkey-0", "-c", "valkey", "--",
                              "valkey-cli", "-e", "CONFIG", "SET", "hz", "20"]])
        h = self.W.handback_cmds(self.cl, self.e)
        self.assertEqual(h[0][-4:], ["CONFIG", "SET", "hz", "10"])
        self.assertNotIn("patch", w[0] + h[0])                       # the pod object is never written

    def test_valkey_idle_timeout_stays_off_where_it_is_off(self):
        import csv
        with (ROOT / "v28" / "wires_v28.csv").open(newline="") as f:
            w = next(r for r in csv.DictReader(f) if r["body"] == "valkey" and r["field"] == "timeout")
        for d in ("more", "less"):
            self.assertIn("refused", plan_move(w, "0", 1, d, 0.1))
        self.assertEqual(plan_move(w, "300", 1, "more", 0.1)["value"], "654")

    def test_exec_only_where_the_operator_names_and_never_read_only(self):
        import install_v28 as I
        I.EXEC_NAMESPACES = ["data"]
        q = json.dumps({})
        files, p = I.build(["valkey"], "omni-compass", "img", "auto", q, "cpp", False, "emptydir", "1Gi")
        roles = [o for o, _ in files["10-rbac.yaml"] if o["kind"] == "Role" and o["metadata"]["name"].endswith("-exec")]
        self.assertEqual([r["metadata"]["namespace"] for r in roles], ["data"])
        self.assertEqual(roles[0]["rules"], [{"apiGroups": [""], "resources": ["pods/exec"], "verbs": ["create", "get"]}])
        self.assertEqual(p["patch"], [])
        files, p = I.build(["valkey"], "omni-compass", "img", "auto", q, "cpp", True, "emptydir", "1Gi")
        self.assertFalse(any(o["metadata"]["name"].endswith("-exec") for o, _ in files["10-rbac.yaml"]))
        I.EXEC_NAMESPACES = []


if __name__ == "__main__":
    unittest.main()
