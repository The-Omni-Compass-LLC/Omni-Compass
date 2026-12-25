# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The machine menu of the standard organism's KWOK nodes and its prices (the founder's order of 25 December: the
stack as the industry runs it; Karpenter chooses among machine types by price, as it does in every cloud).

Sizes 2, 4, 8, 16 and 32 cores at 4 GiB a core, amd64 Linux. On-demand at 0.048 dollars a core-hour (the 8-core type at
0.384, the single type every earlier run used, so every earlier bill reads the same); spot at 30% of on-demand, a
round figure inside the 60-90% discounts the three clouds publish for spot capacity. The same menu and prices in both
arms; modelled (class S), never a cloud's bill.

Used by standard/karpenter_local.py (the instance types it offers) and standard/plant.py (each ready machine's price
an hour, written in ticks.csv as price_h; standard/score.py bills by it)."""
from __future__ import annotations

ON_DEMAND_PER_CORE_H = 0.048
SPOT_FRACTION = 0.30
SIZES = (2, 4, 8, 16, 32)
GIB_PER_CORE = 4


def type_name(cores: int) -> str:
    return f"std{cores}-amd64-linux"


MENU = {type_name(c): {"cores": c, "mem_gi": c * GIB_PER_CORE, "on-demand": round(ON_DEMAND_PER_CORE_H * c, 4),
                       "spot": round(ON_DEMAND_PER_CORE_H * c * SPOT_FRACTION, 4)} for c in SIZES}


def price_of(labels: dict, cpu_m: float) -> float:
    """A ready machine's price an hour: its menu type and capacity type, else (a machine outside the menu, the cluster
    autoscaler's fixed 8-core group) on-demand by its cores."""
    t = MENU.get((labels or {}).get("node.kubernetes.io/instance-type", ""))
    cap = (labels or {}).get("karpenter.sh/capacity-type", "on-demand")
    if t:
        return t.get(cap, t["on-demand"])
    return round(ON_DEMAND_PER_CORE_H * cpu_m / 1000.0, 4)
