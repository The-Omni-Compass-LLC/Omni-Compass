# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""A new machine starts for a while before it is Ready, as a cloud's does (preregistration 6v; the same in both arms).
KWOK's stages: node-boot reads a new node Ready False at once, node-initialize turns it Ready after the boot time;
Karpenter's NodePool puts the not-ready mark on its new nodes as a kubelet registers with it; the cluster autoscaler's
template is born starting. With no boot time the stages are KWOK's own, unchanged. Checked live on a KWOK cluster on 27
December (Karpenter: a node launched, the waiting pods placed only when it turned Ready 31 s later with a 30 s boot)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "standard"))
import karpenter_local  # noqa: E402
import usage  # noqa: E402


def stage(name, kind="Node"):
    return {"apiVersion": "kwok.x-k8s.io/v1alpha1", "kind": "Stage", "metadata": {"name": name},
            "spec": {"resourceRef": {"apiGroup": "v1", "kind": kind},
                     "selector": {"matchExpressions": [{"key": ".status.phase", "operator": "NotIn", "values": ["x"]}]},
                     "next": {"statusTemplate": "phase: Running\n"}}}


class MachineStart(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="mstart")
        src = Path(self.tmp.name)
        for n in ("node-initialize", "node-heartbeat-with-lease"):
            (src / f"{n}.yaml").write_text(yaml.safe_dump(stage(n)))
        for n in ("pod-ready", "pod-complete", "pod-delete"):
            (src / f"{n}.yaml").write_text(yaml.safe_dump(stage(n, "Pod")))
        self.src = src

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_boot_time_leaves_kwoks_own_stages(self):
        out = usage.stages(self.src)
        self.assertEqual([d["metadata"]["name"] for d in out],
                         ["node-initialize", "node-heartbeat-with-lease", "pod-ready", "pod-complete", "pod-delete"])
        self.assertEqual(out[0], stage("node-initialize"))

    def test_boot_time_starts_every_new_machine(self):
        out = usage.stages(self.src, 90.0)
        names = [d["metadata"]["name"] for d in out]
        self.assertEqual(names[:2], ["node-boot", "node-initialize"])
        boot, init = out[0], out[1]
        # node-boot: a node with no Ready reading reads Ready False, reason the starting word, at once
        self.assertEqual(boot["spec"]["selector"]["matchExpressions"][0]["operator"], "DoesNotExist")
        self.assertNotIn("delay", boot["spec"])
        tmpl = boot["spec"]["next"]["statusTemplate"]
        self.assertIn('status: "False"', tmpl)
        self.assertIn(f'reason: "{usage.BOOTING}"', tmpl)
        self.assertIn('type: "Ready"', tmpl)
        # node-initialize: only a starting node, after the boot time, and its template KWOK's own
        sel = init["spec"]["selector"]["matchExpressions"][0]
        self.assertEqual((sel["operator"], sel["values"]), ("In", [usage.BOOTING]))
        self.assertTrue(sel["key"].endswith("| .reason"))
        self.assertEqual(init["spec"]["delay"], {"durationMilliseconds": 90000})
        self.assertEqual(init["spec"]["next"], stage("node-initialize")["spec"]["next"])
        # the stages write as KWOK reads them
        yaml.safe_load(yaml.safe_dump(boot))

    def test_both_node_managers_bring_up_starting_machines(self):
        pool = karpenter_local.objects(10, "8", boot=True)[1]
        self.assertEqual(pool["spec"]["template"]["spec"]["startupTaints"],
                         [{"key": "node.kubernetes.io/not-ready", "effect": "NoSchedule"}])
        self.assertNotIn("startupTaints", karpenter_local.objects(10, "8")[1]["spec"]["template"]["spec"])
        text = (ROOT / "standard" / "run_arm.py").read_text()
        self.assertIn(f'BOOTING = "{usage.BOOTING}"', text)          # the same word in the autoscaler's template
        self.assertIn('"--boot-s", str(self.a.boot_s)', text)
        self.assertIn('--boot-s "${STD_BOOT_S:-90}"', (ROOT / "standard" / "rehearsal.sh").read_text())


if __name__ == "__main__":
    unittest.main()
