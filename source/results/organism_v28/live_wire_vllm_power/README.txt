© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

vLLM's engine arguments and the Intel Kubernetes Power Manager's objects, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0). The bodies:
VLLM_FIXTURE.yaml        a vLLM v0.36.0 server's Deployment (vllm serve), its engine arguments in the container's args at
                         v0.36.0's own defaults for the server on a card below 70 GB (vllm/engine/arg_utils.py,
                         vllm/config/scheduler.py, read at the v0.36.0 tag); its pods are KWOK's.
POWER_FIXTURE.yaml       the Power Manager v2.5.0's objects as its README writes them, on the object definitions of its
                         release (config/crd/bases at v2.5.0): its three shared profiles, the shared pool on one of them,
                         the machine's uncore frequencies and its C-states, and its controller's Deployment.

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): watch, recommend, auto with the kill switch, auto
                         killed outright and the watchdog's restore. 25 settings read on 7 objects; 8 moved
                         (vLLM's sequences, its scheduling policy, its long-prefill threshold and prefill interval; the
                         profiles' energy preference and the shared pool's profile); every move inside its range and the
                         asked way; every object back as it was, on the kill switch and after a hard kill by the watchdog.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

Left as they are, by the wires' own rules: the frequencies (their safe range is the host's own, which the object does not
give), the C-states (a map of the host's states, none of the wire's named choices), vLLM's arguments the operator did not
set (the card's batch size, the engine's memory share, the model's context length, the KV offload buffer).

Two faults this run found, fixed before the run kept here:
- vLLM v0.36.0 has no --swap-space (its argument list at the tag): the setting is retired under its number
  (V28-0230, "g: gone from the release the stack pins") and --kv-offloading-size, the job it had, takes the next number
  (V28-0528); vLLM would refuse to start with the old one. Two defaults read anew from v0.36.0: the batch size is the
  card's, the memory share the engine's (1.0 with the extensible KV cache, else 0.92), both moved only where set.
- in the mode where the operator names the direction, a setting at the end of its range was written again at the same
  number ("--watermark=0.0" as "0"), which restarts a server that reads it at launch for nothing; both twins now leave it,
  as the governor's ladders always did.

Rerun: tools/wire_v28_livetest.py --managers vllm,power-manager [--cpp omni_wire].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
