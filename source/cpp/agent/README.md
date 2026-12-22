> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# The C++ chip agent

`omni_gpu_agent` is Omni-Compass on one NVIDIA card, written in C++. It sits on top of the card's own firmware, which keeps
boosting and protecting the chip, and holds the two settings the card already accepts: the **clock ceiling** (how high boost
may climb) and the **power limit**. It talks to the card through NVIDIA's own driver library (NVML, `libnvidia-ml.so.1`),
the library `nvidia-smi` itself is built on, or through the `nvidia-smi` program.

It makes **the same decisions as the Python chip governor** (`omni_controller/gpu_compass.py`), the one that made the chip
receipts. That is proved, not claimed: `tests/test_cpp_gpu_agent.py` runs the two side by side on one stand-in card, tick by
tick, and every decision, every verdict, every write the card receives and the restore must be identical, through both the
driver library and `nvidia-smi`. A deliberately broken agent (one that tightens the clock while the card reports heat) is run
through the same test and must be caught (`verify.py`).

| | |
|---|---|
| Source | `cpp/agent/` (this folder): `src/agent.cpp` is the decision loop, line for line with `gpu_compass.py` |
| The engine's math | the engine's own C++ (`cpp/src/`): the compass law, the edge, the verdict, Student's t, each proved against its Python |
| Engine | the chip rules of **omni-v27** (`OMNI_V27.json`). The agent is new code beside the fingerprint, not inside it; the next engine version fingerprints it |
| Proof | `tests/test_cpp_gpu_agent.py` (decisions), `tests/test_cpp_gpu_agent_switch.py` (kill switch, watchdog, modes), both run by `verify.py` |

## Build

Any Linux machine with a C++20 compiler (g++ 11 or newer, or clang++ 14 or newer). No NVIDIA software is needed to build:
the agent loads the driver library when it starts.

```bash
bash cpp/agent/build.sh                 # prints the path of the built agent (CMake if present, else the compiler alone)
```

## Run

```bash
omni_gpu_agent --mode watch --gpus 0 --latency-file probe.csv --slo-ms 800     # decide and record; write nothing
omni_gpu_agent --mode recommend --gpus 0 --latency-file probe.csv --slo-ms 800 # ... and report the settings it would hold
sudo omni_gpu_agent --mode auto --gpus 0 --latency-file probe.csv --slo-ms 800 # hold the card's two wires (needs root)
omni_gpu_agent --mode off                                                       # nothing: no authority taken
```

| Mode | What it does |
|---|---|
| `off` | Takes no authority. Reads and writes nothing. |
| `watch` | Reads the card and the workload, makes every decision, records it in the audit, **writes nothing**. Start here. |
| `recommend` | Watch, plus at the end the clock ceiling and power limit it would hold, and how many settings it would have written. |
| `auto` | Writes its decisions to the card (`cap` is accepted too, the Python governor's word). |

Several cards, one process: `--gpus 3` governs card 3, `--gpus 0,1,2,3` those four, `--gpus all` every card the driver
lists. Each card keeps its own decisions, its own audit (`audit.jsonl` becomes `audit-0.jsonl`, `audit-1.jsonl`, ...) and its
own restore; a card whose write is refused hands back alone while the others go on; one kill switch stops them all, and the
watchdog holds every card's restore commands. `tests/test_cpp_gpu_agent.py` holds three cards in one process, each under its
own load, to three Python governors, decision for decision; `tests/test_cpp_gpu_agent_switch.py` kills a three-card agent
outright and checks the watchdog puts all three back.

**The workload's response times** come from a probe file the workload writes, one row per request:
`elapsed_seconds,latency_ms,ok[,service_ms]` (`service_ms`, the card's own time on the request, feeds the verdict's paired
trials on the `save` dial). Without a probe file the agent reads the service as calm.

**The flags** are the Python governor's, with its defaults: `--dial max|save`, `--interval`, `--duration`, `--audit`,
`--kill-file`, `--latency-file`, `--slo-ms`, `--latency-window-s`, `--race-util`, `--learn-samples`, `--floor-w`,
`--clock-min-share`, `--allow`, `--verdict-samples`, `--verdict-every`, `--verdict-recheck`, `--up-gain`, `--down-gain`,
`--lid-headroom`, `--min-change-mhz`, `--min-change-w`. Added: `--backend auto|nvml|smi` (default `auto`: the driver library
when it is there), `--smi PATH`, `--metrics-file PATH` (Prometheus text, rewritten every decision, for node_exporter's
textfile collector), `--stdin-steps` (one decision per line on standard input, for step-by-step trials).

## Stop, and the kill switch

Every stop puts the card back as it was read at start: clocks reset, the start power limit written and read back.

| How | What happens |
|---|---|
| `python3 tools/omni_switch.py off` | The master switch: every Omni-Compass governor on the machine, Python or C++, stops and restores. |
| the kill file (`--kill-file`, default `/tmp/omni-gpu-kill`) | This agent stops and restores. |
| `SIGTERM` or Ctrl-C | The same. |
| the agent is killed outright (`kill -9`, a crash) | It cannot restore itself. At start it registered the commands that do (`OMNI_REGISTRY`); the watchdog, `python3 tools/omni_switch.py watchdog`, runs them. Run the watchdog as its own service. |
| the switch is OFF when it starts | It refuses and touches nothing (exit 1). |

**Guards**, as in the Python governor: blind (the card or the probe unreadable or stale) means fail up, the ceiling to the
top and the limit to the start; heat (the card reports a thermal or hardware slowdown) means never tighten; another writer
(a power limit that is neither the agent's nor the start) means observe only from then on (exit 5); every write is read back.

Exit codes: 0 clean, 1 refused at start, 3 restore failed, 4 a write refused, 5 another writer.

## Your own receipt, on your own card

A receipt from someone else's machine opens the door; yours is the one that counts. The paired bench runs your workload
three ways on your card, native, Omni watching, and Omni on top, the order rotated every repetition, measured by the card's
own meter and your workload's own response times, with every raw file and its SHA-256:

```bash
sudo OMNI_ENGINE=cpp WORKLOAD_CMD="your command, writing \$OUT_DIR/latency.csv" bash scripts/gpu_paired.sh
```

`results/gpu/run-<time>/GPU_REPS.md` then reads every gauge by the one key (GAIN, STEADY, LOSS, power given, the runs
disagree) with its 95% interval. Run it three times on separate days (A, B and C) and `tools/confirm_abc.py` gives the
three-run reading. Omni-Compass never supplies its own outcome: energy is the card's meter, work is your workload's count.

## In the chip workflow

`lambda-gpu.yml` takes `engine: cpp` on its run page: the agent is built on the rented machine from the commit being run,
its binary's SHA-256 is kept with the run, and its source files are hashed into the run's freeze record. The organisms on
the chip (`tools/run_hil.py`), the paired bench and the fault drill all honor `OMNI_ENGINE=cpp`.

## What it is not

It is not a different mechanism: it is the v27 chip mechanism in a second language, proved decision for decision. It does
not run Kubernetes or the clouds; those governors are `omni_controller/controller.py`. It does not install itself as a
service yet; a Kubernetes DaemonSet and a system service unit are the next step.

[LICENSE](../../../LICENSE) · [NOTICE](../../../NOTICE) · [DISCLOSURES.md](../../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
