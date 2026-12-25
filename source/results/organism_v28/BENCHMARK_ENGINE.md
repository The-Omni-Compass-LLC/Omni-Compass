# The omni-v28 benchmark engine: every layer of the organism

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

1,385 muscles, each with one destination (`docs/organism_map_v28.csv`). Built means a runner exists and runs on this stamp's tables; nothing else is claimed.

| Destination | Families | Muscles | Class | Runs it today | Status |
|---|---:|---:|---|---|---|
| real software on the cluster | 40 | 581 | S on KWOK nodes, 10 copies (the founder's order: 10 everywhere); L on a small real cluster | standard/rehearsal.sh (both arms, A/B/C, a Monte Carlo day each with mc_base); on GitHub benchmark-reps.yml, suite standard-organism | built: the 103 services and the managers' settings live-tested in both governors run here; the tower's cluster kinds still run as modelled bodies (the tower layer) until their real software is in the stack |
| real data software in the cluster | 10 | 145 | L on a small real cluster | nothing yet | not built (stage 2): PostgreSQL, Kafka, Redis, OpenSearch and Qdrant, Spark, the JVM apps, Orthanc, HAPI FHIR, Varnish, Bitcoin Core regtest, Envoy Gateway, Istio, Prometheus and OpenTelemetry |
| the 8-GPU machines | 9 | 130 | S on GitHub (no GPU); L with the card's meter on 8x H100 / 8x B200 | nothing yet | not built for v28: needs the 8-card machines (paid, on the founder's word, cost first) |
| the machine's own system (power, CPU frequency) | 3 | 53 | L, P with a meter | nothing yet | not built for v28: needs a real host |
| a real native controller on its field's standard simulator | 20 | 317 | S (the physics simulated, the controller real: software in the loop) | four simulators have runners from earlier engines on the compass law, one knob each: tools/run_citylearn.py (CityLearn), tools/run_mujoco.py (MuJoCo), tools/run_pandapower.py (pandapower), tools/run_swarm.py (gym-pybullet-drones) | not built on the v28 brain: the 20 families' settings on their simulators (stage 3) |
| stays our own model | 12 | 159 | S, said on every row | tools/run_organism_v28.py | built |

Beside the layers: the whole organism as modelled bodies (the tower layer), 1,385 muscles, class S, run by tools/run_organism_v28.py (realm harness: native, watch, Omni on top with the kill switch): built.

The product engine: the same governor without the Monte Carlo: tools/feed_prom_v28.py reads the company's Prometheus; tools/discover_v28.py and tools/install_v28.py wire it; cpp/v28/omni_wire.cpp governs.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
