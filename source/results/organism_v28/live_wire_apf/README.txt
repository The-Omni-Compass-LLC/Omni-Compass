© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The API server's priority levels (API Priority and Fairness), live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0) and its own suggested priority levels. Each write carries
the level's keep-as-written annotation (apf.kubernetes.io/autoupdate-spec "false", so the server does not put its own
defaults back over it), and the hand-back puts the annotation back as it stood. A level's handSize is held to 7, the
server's own limit for its queues (shufflesharding: ceil(log2(queues) * handSize) at most 60).

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 18 settings read, 12 moved; every move inside its range
                         and the asked way; the levels back to their values and annotations on the kill switch and after
                         a hard kill by the watchdog.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

This run replaces the first one, made earlier the same day on a Kubernetes 1.36.1 API server (kwokctl's own version);
both held.

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
