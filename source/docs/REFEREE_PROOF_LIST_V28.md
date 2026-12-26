# The referee proof list: what the world is shown before anyone runs Omni-Compass on their own stack

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The founder's question (25 December, through the night): what would referees, auditors, computer scientists, CTOs,
engineers, physicists, mathematicians and scientists need to see in the benchmark of a governor for data centers, chips
and clusters, before they run it on their own stack? These 29 items, every one buildable with open-source tools (SPEC's
methods used without its software). Each item's status is kept current here; an item moves to "have" only with its
receipt named.

| # | What they expect to see | Why it matters to them | Status |
|---|---|---|---|
| 1 | A strong native: the makers' production settings, and a second native tuned by search | Did Omni beat a well-tuned native or only defaults? | not yet in v28 (the archive's tuning leagues) |
| 2 | The ceiling: the best possible result on the same day with perfect foresight | How close Omni gets | not yet |
| 3 | Which piece makes the gain: the old governor alone, the brain alone, each department alone, 60 s against 10 s | Attribution | partly (the archive's pace receipts) |
| 4 | Measured energy: CPU (RAPL), GPU (NVML), server (Redfish), per program (Kepler) | Modelled watts are not proof | partly (GPU measured; CPU and server not yet) |
| 5 | Energy and carbon standards: a 10% to 100% load curve (SPECpower's method), ISO/IEC 21031 SCI, ISO/IEC 30134 PUE, MLPerf Power | The numbers the industry compares | not yet |
| 6 | Worst-case response: p99 and p99.9 for every service | Tails decide service levels | partly (p95 and the share over 500 ms) |
| 7 | Scale: 1, 10, 100 and 1,000 copies, and real cluster sizes on the clouds | Does it hold at size? | partly (10 copies in v28) |
| 8 | Never-tuned tests: unseen days, recordings, clouds and chips | No tuning on the test | partly (unseen days; self-wiring on managers it was never tuned on, `results/organism_v28/unseen_blind_heldout`, `results/organism_v28/selfwire_heldout`) |
| 9 | Faults inside the day: machine loss, spot loss, a metrics outage, a slow API server, a governor crash; the time to hand back | Safety under failure | partly (kill switch and watchdog live-tested; no faults inside a day yet) |
| 10 | A formal proof of the safety rules (Z3 or TLA+): never outside the safe range, always hands back | Safety by proof, not by test | partly (Z3: the compass law, the verdict and the card decision, 16 proved; the guard's rules not yet) |
| 11 | Omni's own cost: CPU, memory, API calls a minute and decision time at 1,000 copies | The governor must be cheap | partly (a one-million-decision soak) |
| 12 | The model checked against reality: the same day on a small real cluster and on KWOK | Is the model honest? | not yet |
| 13 | Real AI work: vLLM serving real models on Azure's public AI traffic, MLPerf Inference's server test, training tokens per second per watt on 8-card machines | AI is the load that matters | not yet (the card receipts are power-cap tests) |
| 14 | Published research, each on its own rig: open research autoscalers with published DeathStarBench results (Autothrottle, Sinan, FIRM) | Against the literature | not yet |
| 15 | Security: kube-bench, Kubescape, Trivy, Falco, signed releases with a parts list (SBOM), attack tests on the guard | Safe to install | partly (the guard's attack tests: 6,762 of 6,762 judged alike by both twins) |
| 16 | A full disclosure report per run (SPEC's and TPC's style): every version, setting and run, threats to validity, our interest as maker | Nothing hidden | partly (receipts and `DISCLOSURES.md`) |
| 17 | Outside review: a systems conference's artifact badges, or an independent auditor rerunning it | Not marking our own work | not yet |
| 18 | Native against native on the same cluster (an A/A test), once, as the ruler's calibration | The noise floor | not yet in v28 |
| 19 | A random-move governor | The gain comes from the decisions, not from moving knobs | not yet |
| 20 | A real-time 24-hour day beside the compressed one | Managers' timers do not shrink with the day | not yet |
| 21 | A week-long run | No drift, leaks or wear | not yet |
| 22 | Other chips: AMD GPUs (ROCm) and ARM processors | Not one maker's chips only | not yet |
| 23 | GPU network (nccl-tests) and disk (fio, IO500) | Standard checks for AI machines | not yet |
| 24 | A measurement error budget: each meter's stated error | A 0.5% result needs a meter better than 0.5% | not yet |
| 25 | Machine-checked proofs (Lean) of any mathematical claim the pages make | Mathematicians accept only checked proofs | not yet |
| 26 | Open raw data with a permanent citation number (a Zenodo DOI) | Anyone can check it, forever | not yet |
| 27 | Reproducible builds: the same source gives the same binary; containers pinned by fingerprint | The software tested is the software sold | partly (the engine's fingerprint and seal) |
| 28 | Fairness between copies (Jain's index) and goodput (requests a second that meet their deadline) | Standard scheduling and AI-serving measures | not yet |
| 29 | How many runs are enough (a power analysis), written before the runs | A, B and C with 10 copies can see the effect claimed | not yet |

Items 1, 2, 3, 12 and 17 are the ones a referee checks first.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
