# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The machine's own plugs for the commissioning mechanism (omni_v28/commission.py, nineteenth stamp).

LinuxPlug   one control group of the Linux kernel (cgroup v2: a container, a pod, a service): its processor share
            (cpu.weight), its processor ceiling (the quota in cpu.max; "max" means no ceiling and is never touched) and
            its memory soft ceiling (memory.high; only raised, never from "max"). Read and written as the kernel's own
            files; the kernel refuses what it does not take.
ChipPlug    one graphics card through NVIDIA's own tool: its power limit, read with its own lowest and highest, stepped a
            tenth each way inside them. The clock ceiling is not offered: the card does not report a locked ceiling
            back, so the one-writer rule (a lever written only if it still holds what Omni left there) cannot be kept.

Neither can test a value at the source in the same write: the mechanism uses them only where the operator grants it sole
control of those levers (exclusive), and otherwise abstains. The body's work and cost come from the governor's feed as
for every plug (omni_v28/commission.py feed_window).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

HOST_KINDS = ("capacity", "power", "memory")


class LinuxPlug:
    atomic = False           # the kernel's files have no test-and-set: used only with sole control granted
    FILES = {"cpu.weight": "capacity", "cpu.max": "capacity", "memory.high": "memory"}

    def __init__(self, cgroup):
        self.dir = Path(cgroup)

    def _raw(self, f):
        return (self.dir / f).read_text().strip()

    def read(self, lever):
        raw = self._raw(lever)
        return raw.split()[0] if lever == "cpu.max" else raw

    def write(self, lever, value, expect=None):
        """The file is read first and left alone if it no longer holds what Omni expects (a check, not an atomic test:
        the kernel's files have none)."""
        try:
            if expect is not None and self.read(lever) != str(expect):
                return False
            text = f"{value} {self._raw('cpu.max').split()[1]}" if lever == "cpu.max" else str(value)
            (self.dir / lever).write_text(text + "\n")
            return True
        except (OSError, IndexError):
            return False

    def levers(self):
        return [{"lever": f, "kind": k, "value": self.read(f), "live": True}
                for f, k in self.FILES.items() if (self.dir / f).exists()]


class ChipPlug:
    atomic = False           # the card's tool has no test-and-set: used only with sole control granted

    def __init__(self, index=0, nvidia_smi="nvidia-smi", run=subprocess.run):
        self.i, self.smi, self.run = str(index), nvidia_smi, run

    def _q(self):
        r = self.run([self.smi, "-i", self.i, "--query-gpu=power.limit,power.min_limit,power.max_limit",
                      "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20, check=True)
        return [float(x) for x in r.stdout.strip().split(",")]

    def read(self, lever):
        return str(int(round(self._q()[0])))

    def write(self, lever, value, expect=None):
        if expect is not None and self.read(lever) != str(expect):      # a check, not an atomic test
            return False
        r = self.run([self.smi, "-i", self.i, "-pl", str(value)], capture_output=True, text=True, timeout=20, check=False)
        return r.returncode == 0

    def levers(self):
        cur, lo, hi = self._q()
        steps = sorted({int(round(min(hi, cur * 1.1))), int(round(max(lo, cur * 0.9)))} - {int(round(cur))})
        return [{"lever": "power_limit", "kind": "power", "value": str(int(round(cur))), "live": True,
                 "notches": [str(s) for s in steps]}]
