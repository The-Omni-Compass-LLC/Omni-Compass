#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Commission a Kubernetes body's levers (self-wiring steps 7 and 8, nineteenth stamp): which move the body, and how
they act together. The engine's mechanism (omni_v28/commission.py) through its Kubernetes plug
(omni_v28/commission_kube.py); every write is logged in the guard's chain, the master switch is read before each, and
every lever is handed back.

  python3 tools/commission_v28.py --knobs KNOBS.json --feed FEED.csv [--window 60] [--reps 3] [--pairs 4]
                                  [--cost nodes] [--kubectl kubectl] --out DIR

KNOBS.json: a list of {"lever", "kind", "resource", "namespace", "name", "pointer"} (discovery's or the unseen-stack
reader's candidates, or the wires tables'). FEED.csv: the governor's feed (tools/feed_prom_v28.py or the plant).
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
from omni_v28.commission import Foreign, screen  # noqa: E402
from omni_v28.commission_kube import KUBE_KINDS, KubePlug, feed_window  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--knobs", type=Path, required=True)
    ap.add_argument("--feed", type=Path, required=True)
    ap.add_argument("--window", type=float, default=60.0)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--pairs", type=int, default=4)
    ap.add_argument("--cost", default="nodes", help="the feed column counted as the cost (over the work)")
    ap.add_argument("--kubectl", default="kubectl")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    plug = KubePlug(json.loads(a.knobs.read_text()), kubectl=a.kubectl)
    a.out.mkdir(parents=True, exist_ok=True)
    chain = G.Chain(a.out / "commission_chain.jsonl", b"")

    def write(lever, value):
        if master.is_off():
            raise SystemExit("master switch OFF: commissioning stopped; every lever written so far was handed back")
        ok = plug.write(lever, value)
        chain.append({"lever": lever, "to": str(value), "taken": ok})
        return ok

    levers = plug.levers()
    try:
        out = screen(levers, plug.read, write, lambda: feed_window(a.feed, a.window, a.cost), max(2, a.reps),
                     max(0, a.pairs), kinds=KUBE_KINDS)
    except Foreign as e:
        out = {"stopped": f"{e}: found at a value Omni did not write; left alone, nothing overwritten"}
    (a.out / "COMMISSION.json").write_text(json.dumps({"levers": levers, "result": out}, indent=1))
    print("COMMISSION " + json.dumps({"levers": len(levers), "moved": out.get("moved"), "pairs": len(out.get("pairs", [])),
                                      "stopped": out.get("stopped")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
