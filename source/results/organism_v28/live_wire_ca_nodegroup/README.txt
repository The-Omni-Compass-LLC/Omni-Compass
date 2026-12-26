© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The cluster autoscaler's node group sizes and its flags, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0). The body (CA_FIXTURE.yaml) is the standard stack's own
(standard/run_arm.py ca): the kwok provider's templates ConfigMap, a JSON list of Node templates whose annotations
carry each node group's sizes (cluster-autoscaler.kwok.nodegroup/max-count 10, min-count 2), its config, and the
autoscaler's Deployment with the stack's own arguments (its pods are KWOK's). The node group sizes are read and written
inside the templates' JSON (the annotation's name holds a "/", written in the JSON pointer as "~1", RFC 6901); the
autoscaler is restarted on them (an annotation on its pod template, removed on the hand-back). In a cloud the same
sizes are the node pool's minimum and maximum.

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 23 settings read (the 21 flags and the 2 sizes); the
                         maximum moved, the minimum held at the floor of 2 machines (its range is 2 to the stack's own,
                         so it has no step); every move inside its range and the asked way; the cluster back to the
                         start on the kill switch and after a hard kill by the watchdog.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

This run found a fault, fixed in both twins before these runs: the stack writes --scale-down-unneeded-time and
--scale-down-delay-after-add as "2m", and the wires measure them in seconds; "2m" was read as 2, so a step wrote "60m"
(an hour) where it meant 60 seconds. A duration is now read in its wire's unit (2m = 120 s) and written in it ("294s",
"60s"), and the live test judges every move in the wire's unit.

Rerun: kubectl apply -f CA_FIXTURE.yaml; tools/wire_v28_livetest.py --managers cluster-autoscaler [--cpp].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
