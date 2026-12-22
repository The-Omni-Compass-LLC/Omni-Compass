# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""KWOK settings of the standard organism: the CPU reading of every pod (a ClusterResourceUsage whose expression is the
plant's demand formula, standard/plant.py) and the pod stages (KWOK's own fast stages; a Job's pod completes after the
run time its annotation omni.io/run-ms gives). Usage:
  python3 standard/usage.py usage --traces TRACES.json --t0 UNIX --out usage.yaml
  python3 standard/usage.py stages --kwok-src DIR --out kwok-config.yaml   (DIR: KWOK's kustomize/stage/pod/fast at the pinned tag)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant import STEP_S, TRACE_NAMES  # noqa: E402


def usage(traces: dict, t0: float) -> dict:
    mult = [traces[n]["multiplier"] if n in traces else [1.0] * 24 for n in TRACE_NAMES]
    table = "[" + ",".join("[" + ",".join(f"{v:.4f}" for v in row) + "]" for row in mult) + "]"
    k = f"((UnixSecond(Now()) - {t0:.1f}) / {STEP_S:.1f})"
    idx = f"({k} < 0.0 ? 0 : ({k} >= 23.0 ? 23 : int({k})))"
    a = 'pod.metadata.annotations'
    expr = (f'("omni.io/fixed-m" in {a}) ? Quantity({a}["omni.io/fixed-m"] + "m") : '
            f'((("omni.io/r" in {a}) && int({a}["omni.io/r"]) > 0) '
            f'? Quantity(string(int(double({a}["omni.io/u100"]) / 100.0 * double({a}["omni.io/req-m"]) '
            f'* {table}[int({a}["omni.io/trace"])][{idx}] / double({a}["omni.io/r"]))) + "m") '
            f': Quantity(string(int(double({a}["omni.io/req-m"]) * 0.5)) + "m"))')
    return {"apiVersion": "kwok.x-k8s.io/v1alpha1", "kind": "ClusterResourceUsage", "metadata": {"name": "omni-standard-organism"},
            "spec": {"selector": {"matchNamespaces": []}, "usages": [{"usage": {"cpu": {"expression": expr},
                                                                              "memory": {"value": "128Mi"}}}]}}


def stages(src: Path) -> list:
    """KWOK's default stages as kwokctl loads them for the binary runtime (node-initialize, the heartbeat with a lease,
    and the three fast pod stages), with the one change: a Job's pod completes after its omni.io/run-ms."""
    out = [yaml.safe_load((src / f"{n}.yaml").read_text()) for n in ("node-initialize", "node-heartbeat-with-lease")]
    for name in ("pod-ready", "pod-complete", "pod-delete"):
        d = yaml.safe_load((src / f"{name}.yaml").read_text())
        if name == "pod-complete":
            d["spec"]["delay"] = {"durationMilliseconds": 1000,
                                  "durationFrom": {"expressionFrom": '.metadata.annotations["omni.io/run-ms"]'}}
        out.append(d)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("usage"); u.add_argument("--traces", required=True); u.add_argument("--t0", type=float, required=True)
    u.add_argument("--out", required=True)
    s = sub.add_parser("stages"); s.add_argument("--kwok-src", required=True); s.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "usage":
        doc = usage(json.loads(Path(a.traces).read_text())["traces"], a.t0)
        doc["spec"].pop("selector")
        Path(a.out).write_text(yaml.safe_dump(doc, width=100000))
    else:
        Path(a.out).write_text("---\n".join(yaml.safe_dump(d, sort_keys=False) for d in stages(Path(a.kwok_src))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
