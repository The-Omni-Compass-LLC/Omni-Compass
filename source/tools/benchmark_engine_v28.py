# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 benchmark engine: one harness over every layer of the 1,385-muscle organism, native and Omni on top.

The benchmark engine is the organism, the load fed by the founder's Monte Carlo jump generator (standard/montecarlo.py),
and both arms on the same day. The product engine is the same governor with none of this: on a company's own cluster it
reads the company's own gauges (tools/feed_prom_v28.py) and wires itself (tools/discover_v28.py, tools/install_v28.py).

Every muscle has one destination (docs/organism_map_v28.csv, `kind`): real software on the cluster, real data software,
the 8-GPU machines, the machine's own system, a real controller on its field's standard simulator, or our own model. Each
layer is listed with what runs it today, so nothing is claimed that is not built:

  python3 tools/benchmark_engine_v28.py plan                 the layers, their muscles, what runs each, what is not built
  python3 tools/benchmark_engine_v28.py tower --seeds 11 12 13   the whole organism as modelled bodies (class S)
  python3 tools/benchmark_engine_v28.py cluster --copies 1 --rep A --mc-base B --managers DIR --out DIR
                                                             the real software on KWOK nodes, both arms, one drawn day

The plan is written to results/organism_v28/BENCHMARK_ENGINE.json and .md on every `plan`.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.legal import stamp  # noqa: E402

MAP = ROOT / "docs" / "organism_map_v28.csv"
TESTS = ROOT / "v28" / "wire_tests_v28.csv"
OUT = ROOT / "results" / "organism_v28"

# what runs each destination today; "built" only where a runner exists and has been run on this stamp's tables
LAYERS = {
    "cluster": {"name": "real software on the cluster", "class": "S on KWOK nodes, 10 copies (the founder's order: 10 everywhere); L on a small real cluster",
                "runner": "standard/rehearsal.sh (both arms, A/B/C, a Monte Carlo day each with mc_base); on GitHub "
                          "benchmark-reps.yml, suite standard-organism",
                "status": "built: the 103 services and the managers' settings live-tested in both governors run here; the "
                          "tower's cluster kinds still run as modelled bodies (the tower layer) until their real software "
                          "is in the stack"},
    "data": {"name": "real data software in the cluster", "class": "L (the real software running)",
             "runner": "real runners from earlier engines, each on the compass law over the knob an operator sets once: "
                       "tools/run_pgbench.py (PostgreSQL behind PgBouncer), tools/run_redis.py (Redis), tools/run_kafka.py "
                       "(Kafka), tools/run_ycsb.py and tools/run_sysbench.py (the standard database loads); their wires "
                       "tests/test_store_wires.py",
             "status": "to bring onto the v28 brain (stage 2): each family's full settings (PostgreSQL, Kafka, Redis, "
                       "OpenSearch and Qdrant, Spark, the JVM apps, Orthanc, HAPI FHIR, Varnish, Bitcoin Core regtest), "
                       "each read in its maker's documentation, the same wires and commissioning as the cluster"},
    "gpu": {"name": "the 8-GPU machines", "class": "S on GitHub (the modelled card); L with the card's meter on 8x H100 / 8x B200",
            "runner": "the C++ chip agent cpp/agent/tools/omni_gpu_agent.cpp (NVML and nvidia-smi, every card of a machine, "
                      "proven to decide as the Python governor), tools/run_hil.py (the stacks with the real card inside), "
                      "tools/run_gpu_card.py (the modelled card, class S)",
            "status": "the agent is built; to bring the GPU families' 130 settings (vLLM, llm-d, the card, the power "
                      "manager) onto the v28 brain; the real runs on the 8-card machines on the founder's word, cost first"},
    "host": {"name": "the machine's own system (power, CPU frequency)", "class": "L, P with the processor's own meter",
             "runner": "tools/run_cpu_power.py (the kernel's own CPU frequency governor, energy from the processor's meter)",
             "status": "the runner is built; to bring the host families' 53 settings onto the v28 brain; needs a real host "
                       "(bare metal: GitHub's machines are virtual)"},
    "sil": {"name": "a real native controller on its field's standard simulator", "class": "S (the physics simulated, the "
            "controller real: software in the loop)",
            "runner": "real simulators with runners from earlier engines on the compass law: tools/run_citylearn.py "
                      "(CityLearn), tools/run_mujoco.py (MuJoCo), tools/run_pandapower.py (pandapower), tools/run_swarm.py "
                      "(gym-pybullet-drones); tools/run_kil.py runs the organism with a real Kubernetes cluster inside",
            "status": "to bring onto the v28 brain (stage 3): the 20 families' 317 settings on their simulators, the four "
                      "built first"},
    "modelled": {"name": "stays our own model", "class": "S, said on every row", "runner": "tools/run_organism_v28.py",
                 "status": "built"},
}


def plan() -> dict:
    rows = list(csv.DictReader(MAP.open()))
    tested = list(csv.DictReader(TESTS.open()))
    layers = []
    for kind, info in LAYERS.items():
        fam = [r for r in rows if r["kind"] == kind]
        layers.append({"kind": kind, **info, "families": len(fam), "muscles": sum(int(r["muscles"]) for r in fam),
                       "examples": [f"{r['family']}: {r['plugs_into']}" for r in fam[:4]]})
    retired = [r for r in rows if r["kind"] == "out"]
    whole = {"layer": "the whole organism as modelled bodies (the tower layer)", "muscles": 1385, "class": "S",
             "runner": "tools/run_organism_v28.py (realm harness: native, watch, Omni on top with the kill switch)",
             "status": "built"}
    return {"organism": sum(x["muscles"] for x in layers), "layers": layers, "whole": whole,
            "retired": {"families": len(retired), "muscles": "their 78 numbers kept, never reused"},
            "live_tested_pairs": len(tested),
            "product_engine": "the same governor without the Monte Carlo: tools/feed_prom_v28.py reads the company's "
                              "Prometheus; tools/discover_v28.py and tools/install_v28.py wire it; cpp/v28/omni_wire.cpp "
                              "governs"}


def write_plan(doc: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "BENCHMARK_ENGINE.json").write_text(json.dumps(doc, indent=1) + "\n")
    L = ["# The omni-v28 benchmark engine: every layer of the organism", "",
         f"{doc['organism']:,} muscles, each with one destination (`docs/organism_map_v28.csv`). Built means a runner exists "
         "and runs on this stamp's tables; nothing else is claimed.", "",
         "| Destination | Families | Muscles | Class | Runs it today | Status |", "|---|---:|---:|---|---|---|"]
    for x in doc["layers"]:
        L.append(f"| {x['name']} | {x['families']} | {x['muscles']:,} | {x['class']} | {x['runner'] or 'nothing yet'} | "
                 f"{x['status']} |")
    w = doc["whole"]
    L += ["", f"Beside the layers: {w['layer']}, {w['muscles']:,} muscles, class {w['class']}, run by {w['runner']}: "
          f"{w['status']}.", "", f"The product engine: {doc['product_engine']}.", ""]
    (OUT / "BENCHMARK_ENGINE.md").write_text("\n".join(stamp(L)) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    t = sub.add_parser("tower"); t.add_argument("--seeds", type=int, nargs="+", default=[11, 12, 13])
    t.add_argument("--out", default=str(OUT))
    c = sub.add_parser("cluster"); c.add_argument("--copies", type=int, default=1); c.add_argument("--rep", default="A")
    c.add_argument("--mc-base", default=""); c.add_argument("--managers", required=True); c.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        doc = plan()
        write_plan(doc)
        for x in doc["layers"]:
            print(f"{x['name']:58s} {x['muscles']:5d}  {x['status'][:70]}")
        print(f"{'all':58s} {doc['organism']:5d}")
        return 0
    if a.cmd == "tower":
        return subprocess.call([sys.executable, str(ROOT / "tools" / "run_organism_v28.py"), "--seeds",
                                *map(str, a.seeds), "--out", a.out])
    import os
    env = dict(os.environ, STD_MC_BASE=str(a.mc_base))
    return subprocess.call(["bash", str(ROOT / "standard" / "rehearsal.sh"), str(a.copies), a.rep, a.managers, a.out],
                           cwd=str(ROOT), env=env)


if __name__ == "__main__":
    sys.exit(main())
