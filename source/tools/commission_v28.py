#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Commission a body's levers (self-wiring steps 7 and 8, nineteenth stamp): which move the body, and how
they act together. The engine's mechanism (omni_v28/commission.py) through one of its plugs: Kubernetes objects
(omni_v28/commission_kube.py), a Linux control group or a card's power limit (omni_v28/commission_host.py); every write is logged in the guard's chain, the master switch is read before each, and
every lever is handed back.

  python3 tools/commission_v28.py --plug kube --knobs KNOBS.json --feed FEED.csv [--window 60] [--reps 3] [--pairs 4]
                                  [--cost nodes] [--kubectl kubectl] --out DIR
  python3 tools/commission_v28.py --plug linux --cgroup /sys/fs/cgroup/PATH --feed FEED.csv --cost resource_cpu_seconds --out DIR
  python3 tools/commission_v28.py --plug chip --gpu 0 --feed FEED.csv --cost power_w --out DIR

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
from omni_v28.commission import Foreign, HandBack, Stopped, engine_sealed, feed_window, screen  # noqa: E402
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
    ap.add_argument("--exclusive", action="store_true", help="linux, chip: the operator grants the mechanism sole "
                    "control of these levers (those plugs cannot test a value at the source; without it they abstain)")
    ap.add_argument("--envelope", action="append", default=[], metavar="LEVER=MAX",
                    help="the most a lever may be set to (a memory lever is raised only inside its envelope)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    engine, unsealed = engine_sealed()
    if unsealed:
        ap.error(f"the engine's commissioning code differs from its fingerprint ({', '.join(unsealed)}): nothing is written")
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
    a.out.mkdir(parents=True, exist_ok=True)
    chain = G.Chain(a.out / "commission_chain.jsonl", b"")

    def write(lever, value, expect=None):
        ok = plug.write(lever, value, expect)
        chain.append({"lever": lever, "to": str(value), "expected": str(expect), "taken": ok})
        return ok

    levers = plug.levers()
    env = dict(e.split("=", 1) for e in a.envelope)
    for x in levers:
        if x["lever"] in env:
            x["envelope"] = env[x["lever"]]
    chain.append({"exclusive_granted": bool(a.exclusive), "plug": a.plug, "envelopes": env})
    try:
        out = screen(levers, plug.read, write, lambda: feed_window(a.feed, a.window, a.cost), max(2, a.reps),
                     max(0, a.pairs), kinds=kinds, stop=master.is_off, atomic=plug.atomic, exclusive=a.exclusive)
    except HandBack as e:                              # Omni's own value the system would not take back
        out = {"stopped": f"{e}: the system refused Omni's hand-back; the value named is Omni's: hand it back by "
                          "hand", "hand_back_refused": str(e)}
    except Foreign as e:
        out = {"stopped": f"{e}: found at a value Omni did not write; left alone, nothing overwritten"}
    except Stopped as e:
        out = {"stopped": f"the master switch went OFF at {e}: nothing new tried, every lever handed back"}
    (a.out / "COMMISSION.json").write_text(json.dumps({"engine": engine, "levers": levers, "result": out}, indent=1))
    print("COMMISSION " + json.dumps({"levers": len(levers), "moved": out.get("moved"), "pairs": len(out.get("pairs", [])),
                                      "together": out.get("together"), "stopped": out.get("stopped"),
                                      "refused": out.get("refused")}))
    return 3 if out.get("hand_back_refused") else 0   # a value of Omni's left in the system: the operator must act


if __name__ == "__main__":
    sys.exit(main())
