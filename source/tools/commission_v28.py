#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Read-only commissioning inventory for Kubernetes, Linux and GPU.
Legacy work/cost feeds cannot establish safe live authority or matched workloads.
Returns nonzero after inventory to indicate commissioning withheld.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from omnicompass import master  # noqa: E402
from omni_v28 import guard as G  # noqa: E402
from omni_v28.commission import Foreign, Stopped, feed_window, screen  # noqa: E402
from omni_v28.commission_host import HOST_KINDS, ChipPlug, LinuxPlug  # noqa: E402
from omni_v28.commission_kube import KUBE_KINDS, KubePlug  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--plug", choices=["kube", "linux", "chip"], default="kube")
    ap.add_argument("--knobs", type=Path, help="kube: the fields to screen (JSON list)")
    ap.add_argument("--cgroup", help="linux: the control group's folder")
    ap.add_argument("--gpu", type=int, default=0, help="chip: the card's index")
    ap.add_argument("--nvidia-smi", default="nvidia-smi")
    ap.add_argument("--feed", type=Path, required=True)
    ap.add_argument("--window", type=float, default=60.0)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--pairs", type=int, default=4)
    ap.add_argument("--cost", default="nodes", help="the feed column counted as the cost (over the work)")
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.plug == "kube":
        if not a.knobs:
            ap.error("--plug kube needs --knobs")
        plug, kinds = KubePlug(json.loads(a.knobs.read_text()), kubectl=a.kubectl), KUBE_KINDS
    elif a.plug == "linux":
        if not a.cgroup:
            ap.error("--plug linux needs --cgroup")
        plug, kinds = LinuxPlug(a.cgroup), HOST_KINDS
    else:
        plug, kinds = ChipPlug(a.gpu, a.nvidia_smi), HOST_KINDS
    # These legacy feeds contain only work/cost and cannot establish matched
    # entitlement, correctness, ownership or physical realization. Inventory
    # is useful but is not permission to mutate any live system.
    a.out.mkdir(parents=True, exist_ok=True)
    levers = plug.levers()
    receipt = {"scope":"read_only_inventory", "levers":levers,
               "result":{"stopped":"live authority and independent replay/correctness/entitlement qualification not integrated",
                         "moved":[], "pairs":[], "writes":0}}
    (a.out / "COMMISSION.json").write_text(json.dumps(receipt, indent=1))
    print("COMMISSION: read-only inventory; live writes not authorized")
    return 2


if __name__ == "__main__":
    sys.exit(main())
