© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The DNS autoscaler's parameters, all of them, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0). The body (CPA_FIXTURE.yaml): the standard stack's own
ConfigMap kube-system/dns-autoscaler (its "linear" document, standard/more_managers_local.py) and the
cluster-proportional-autoscaler v1.11.0's Deployment with the stack's own arguments (its pods are KWOK's).

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 6 settings read (the five of the linear document and the
                         poll period), 5 moved, among them linear.includeUnschedulableNodes (V28-0352, not written in the
                         document: set, then taken out again on the hand-back), which the earlier run
                         (results/organism_v28/live_wire_cpa) predates; every move inside its range and the asked way;
                         the document and the flags back as they were on the kill switch and after a hard kill.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

Rerun: kubectl apply -f CPA_FIXTURE.yaml; tools/wire_v28_livetest.py --managers cpa [--cpp].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
