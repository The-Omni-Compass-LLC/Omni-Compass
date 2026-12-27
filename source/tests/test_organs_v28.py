# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The organs (omni_v28/organs.py): the knobs the wires table gives the engine's proven governors go to them and to no one
else, and each organ is started with the wiring its receipts ran on."""
import csv
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omni_v28 import organs as O  # noqa: E402


def wires():
    return list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))


def fake_kubectl(d: Path, hpas, nodes, resize=True):
    """A kubectl that answers the three reads the Kubernetes organ makes, from canned JSON."""
    (d / "hpa.json").write_text(json.dumps({"items": hpas}))
    (d / "nodes.json").write_text(json.dumps({"items": nodes}))
    (d / "api.json").write_text(json.dumps({"resources": [{"name": "pods"}] + ([{"name": "pods/resize"}] if resize else [])}))
    p = d / "kubectl"
    p.write_text("#!/bin/sh\n"
                 f'case "$*" in\n'
                 f'  *"get hpa"*) cat {d}/hpa.json ;;\n'
                 f'  *"get --raw"*) cat {d}/api.json ;;\n'
                 f'  *"-o name"*) python3 -c "import json;[print(\'node/\'+n[\'metadata\'][\'name\']) for n in '
                 f'json.load(open(\'{d}/nodes.json\'))[\'items\'] if n[\'metadata\'].get(\'labels\',{{}}).get(\'type\')==\'kwok\']" ;;\n'
                 f'  *"get nodes"*) cat {d}/nodes.json ;;\n'
                 f'esac\n')
    p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return str(p)


def hpa(ns, name, ref=None):
    return {"metadata": {"namespace": ns, "name": name},
            "spec": {"scaleTargetRef": {"kind": "Deployment", "name": ref or name}}}


def node(name, version, kwok=True):
    return {"metadata": {"name": name, "labels": {"type": "kwok"} if kwok else {}},
            "status": {"nodeInfo": {"kubeletVersion": version}}}


class Organs(unittest.TestCase):
    def test_split_gives_each_knob_one_owner(self):
        w = wires()
        brain, organs = O.split(w)
        self.assertEqual(len(organs["k8s"]), 99)
        self.assertEqual(len(organs["chip"]), 2)
        self.assertEqual(len(brain) + 99 + 2, len(w))
        ids = [x["muscle_id"] for x in brain] + [x["muscle_id"] for v in organs.values() for x in v]
        self.assertEqual(len(ids), len(set(ids)))           # no knob with two owners
        for x in organs["k8s"]:
            self.assertEqual(x["object"], "HorizontalPodAutoscaler")

    def test_sensed_takes_every_copy_and_only_the_tables_services(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            kc = fake_kubectl(d, [hpa("boutique-001", "adservice"), hpa("boutique-010", "adservice"),
                                  hpa("boutique-001", "not-in-table"), hpa("other", "adservice")],
                              [node("n1", "kwok-v0.8.0")])
            k8s = O.split(wires())[1]["k8s"]
            org = O.KubeOrgan(d / "state", k8s, kc, d / "feed")
            self.assertEqual(org.sensed(), ["boutique-001/adservice", "boutique-010/adservice"])

    def test_wiring_is_the_receipts_and_conveyance_waits_for_resize(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            kc = fake_kubectl(d, [hpa("boutique-001", "adservice")], [node("n1", "kwok-v0.8.0")])
            org = O.KubeOrgan(d / "state", O.split(wires())[1]["k8s"], kc, d / "feed")
            (argv, restore), = org.commands(True)
            for flag, value in (("--law", "compass"), ("--dial", "save"), ("--interval", "60"), ("--mode", "nodepool")):
                self.assertEqual(argv[argv.index(flag) + 1], value)
            self.assertIn("--closure", argv)
            self.assertNotIn("--cap-deployments", argv)      # a kubelet it cannot read as v1.27 or later: no resize
            self.assertEqual(restore[-1], "--restore-only")
            (argv_w, _), = org.commands(False)
            self.assertEqual(argv_w[argv_w.index("--mode") + 1], "observe")
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            kc = fake_kubectl(d, [hpa("boutique-001", "adservice")], [node("n1", "v1.34.1")])
            org = O.KubeOrgan(d / "state", O.split(wires())[1]["k8s"], kc, d / "feed")
            (argv, _), = org.commands(True)
            self.assertEqual(argv[argv.index("--cap-deployments") + 1], "boutique-001/adservice")

    def test_chip_organ_idle_without_a_card(self):
        with tempfile.TemporaryDirectory() as t:
            org = O.ChipOrgan(Path(t), O.split(wires())[1]["chip"], Path(t), smi="no-such-nvidia-smi")
            self.assertEqual(org.commands(True), [])

    def test_plan_names_the_organs_of_the_managers_wired(self):
        def plan(managers):
            r = subprocess.run([sys.executable, "-m", "omni_v28.organs", "plan", "--state", "/tmp", "--feed", "/tmp",
                                "--managers", managers], cwd=ROOT, capture_output=True, text=True, check=True)
            return json.loads(r.stdout)
        self.assertEqual(len(plan("hpa,keda,kueue")["k8s"]), 99)
        self.assertNotIn("k8s", plan("keda,kueue"))


class GuardView(unittest.TestCase):
    """The governor's reading check (tools/govern_v28.py guard_view): a real reading passes whole, parts and all; an
    impossible number anywhere in it, at the top or in one part, is refused."""

    def test_real_reading_passes_and_impossible_ones_do_not(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import govern_v28 as g  # noqa: E402
        s = {"t": 12.0, "p95": 233.1, "fail": 0.0, "nodes": 63, "power_w": 15000.0, "pending": 2, "work": 218917.0,
             "parts": {"boutique": {"p95": 180.0, "fail": 0.0}, "hotel": {"p95": 3000.0, "fail": 0.01}}}
        self.assertEqual(g.guard_view(s), "")
        self.assertIn("p95_ms is negative", g.guard_view({**s, "parts": {**s["parts"], "hotel": {"p95": -1.0, "fail": 0.0}}}))
        self.assertIn("outside 0..1", g.guard_view({**s, "fail": 1.5}))
        self.assertIn("ten minutes", g.guard_view({**s, "p95": 700000.0}))
        self.assertIn("not finite", g.guard_view({**s, "nodes": float("nan")}))


class BrainWall(unittest.TestCase):
    """The brain reads pods waiting as the engine's Kubernetes governor does (its queue ratio): their share of the pods
    there, so one waiting pod among thousands is not the wall; a reading without a pod count keeps the strict rule; a
    part at its line or its failure line is the wall whatever waits."""

    def test_waiting_pods_are_a_share(self):
        from omni_v28.brain import Brain
        b = Brain([{"id": "x", "part": "body", "max_more": 1, "max_less": 1}], {})
        wall = 1.0 - b.P["cushion"]
        self.assertLess(b.position(200.0, 0.0, 3, 5000), wall)
        self.assertGreaterEqual(b.position(200.0, 0.0, 3, 0), wall)
        self.assertGreaterEqual(b.position(200.0, 0.0, 4900, 5000), wall)
        self.assertGreaterEqual(b.position(600.0, 0.0, 0, 5000), wall)
        self.assertGreaterEqual(b.position(200.0, 0.05, 0, 5000), wall)


if __name__ == "__main__":
    unittest.main()
