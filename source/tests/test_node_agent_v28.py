# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The node agent (cpp/v28/node.cpp): it touches only the settings its table names, reads and writes a sysctl, writes a
key into the kubelet's file and takes it out again so the file reads byte for byte as before, restarts the kubelet on
each new file and puts the file back when the restart fails. Built and run here on a scratch tree (OMNI_NODE_PROC, a
scratch kubelet file, a restart command that succeeds or fails)."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("g++"), "no C++ compiler")
class NodeAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.bin = cls.tmp / "omni_node"
        subprocess.run(["g++", "-std=c++17", "-O1", "-Wall", "-Wextra", "-Werror", str(ROOT / "cpp/v28/node.cpp"),
                        "-o", str(cls.bin)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.d = Path(tempfile.mkdtemp(dir=self.tmp))
        (self.d / "proc/sys/net/core").mkdir(parents=True)
        (self.d / "proc/sys/net/core/somaxconn").write_text("4096\n")
        self.kcfg = self.d / "config.yaml"
        self.orig = "apiVersion: kubelet.config.k8s.io/v1beta1\nkind: KubeletConfiguration\nmaxPods: 110\n"
        self.kcfg.write_text(self.orig)
        (self.d / "ok.sh").write_text("#!/bin/sh\necho r >> \"$(dirname \"$0\")/restarts\"\n")
        (self.d / "bad.sh").write_text("#!/bin/sh\nexit 1\n")
        for s in ("ok.sh", "bad.sh"):
            os.chmod(self.d / s, 0o755)
        self.env = dict(os.environ, OMNI_NODE_FIELDS=str(ROOT / "v28/node_fields_v28.csv"), OMNI_NODE_PROC=str(self.d / "proc"),
                        OMNI_NODE_KUBELET_CONFIG=str(self.kcfg), OMNI_NODE_KUBELET_RESTART=str(self.d / "ok.sh"))

    def run_(self, *a, env=None):
        return subprocess.run([str(self.bin), *a], capture_output=True, text=True, env=env or self.env)

    def test_only_its_table(self):
        r = self.run_("get", "sysctl", "kernel.hostname")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not a setting this agent's table names", r.stderr)
        self.assertNotEqual(self.run_("set", "sysctl", "net.core.somaxconn", "1;reboot").returncode, 0)

    def test_a_sysctl_read_and_written(self):
        self.assertEqual(self.run_("get", "sysctl", "net.core.somaxconn").stdout, "net.core.somaxconn\n4096\n")
        self.assertEqual(self.run_("set", "sysctl", "net.core.somaxconn", "8192").returncode, 0)
        self.assertEqual((self.d / "proc/sys/net/core/somaxconn").read_text(), "8192\n")

    def test_a_kubelet_key_in_and_out_byte_for_byte(self):
        self.assertEqual(self.run_("get", "kubelet", "systemReserved.memory").stdout, "")     # not written: nothing
        self.assertEqual(self.run_("set", "kubelet", "systemReserved.memory", "512Mi").returncode, 0)
        self.assertIn("systemReserved:\n  memory: 512Mi", self.kcfg.read_text())
        self.assertEqual(self.run_("get", "kubelet", "systemReserved.memory").stdout, "systemReserved.memory\n512Mi\n")
        self.assertEqual(self.run_("unset", "kubelet", "systemReserved.memory").returncode, 0)
        self.assertEqual(self.kcfg.read_text(), self.orig)
        self.assertEqual((self.d / "restarts").read_text().count("r"), 2)                     # one restart a change

    def test_a_restart_that_fails_puts_the_file_back(self):
        env = dict(self.env, OMNI_NODE_KUBELET_RESTART=str(self.d / "bad.sh"))
        r = self.run_("set", "kubelet", "maxPods", "120", env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.kcfg.read_text(), self.orig)


if __name__ == "__main__":
    unittest.main()
