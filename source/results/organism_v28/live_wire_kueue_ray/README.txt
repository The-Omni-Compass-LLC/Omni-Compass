© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Kueue's Ray queue, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0), Kueue v0.21.2's own object definitions (its release
manifests). The body (KUEUE_RAY_FIXTURE.yaml): the standard stack's own Ray queue (standard/kueue_local.py, one copy:
17 cores and 68 GiB) and its flavor.

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 4 settings read on the queue, each by one muscle: its own
                         quotas (V28-0334 cores, V28-0335 memory, moved toward less: their range ends at the stack's own)
                         and the general queue's preemption and ordering (V28-0157, V28-0158, moved toward more); every
                         move inside its range and the asked way; the queue back as it was on the kill switch and after a
                         hard kill by the watchdog.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

A fault this run found, fixed in both twins before the run kept here: the queue's quotas were reached by two muscles,
its own (V28-0334, V28-0335) and the general ClusterQueue wires (V28-0155, V28-0156), which name every queue; the two
would have stepped one setting from two ladders. A wire that names its object now owns that field of it, and a kind's
general wire leaves it (tools/wire_v28.py claimed, cpp/v28/omni_wire.cpp CLAIMS); across the whole table this was the
only setting two muscles reached.

Rerun: kubectl apply -f KUEUE_RAY_FIXTURE.yaml (on Kueue's definitions); tools/wire_v28_livetest.py --managers kueue [--cpp].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
