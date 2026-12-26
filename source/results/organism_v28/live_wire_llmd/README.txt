© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

llm-d's inference scheduler settings, wired through its configuration file's lists, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0). The body (LLMD_FIXTURE.yaml): llm-d inference scheduler
v1.1.0's own configuration as its chart writes it (the two prefix-cache affinity filters of its latency-predictor
profile, strict at 0.99 and loose at 0.80, and the three scorers of its default profile with their weights, joined in
one file), in its ConfigMap as the chart names it for the release llm-d, and the scheduler's Deployment reading it
(restarted on each new file; its pods are KWOK's). Each setting is named by its path through the file's lists
(schedulingProfiles[].plugins[pluginRef=prefix-cache-scorer].weight; plugins[type=prefix-cache-affinity-filter].
parameters.affinityThreshold), and each list item it reaches is a setting of its own (both affinity filters).

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 5 wires, 7 settings read (3 weights, 2 values on each of
                         2 filters); every move inside its range and the asked way (the strict filter's 0.99, above the
                         range's 0.95, stays where it is toward more and steps down toward less); the file back byte for
                         byte on the kill switch and after a hard kill by the watchdog.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.
configs/                 every version of the file seen while both governors ran, and LLMD_CHECK.json: each loads in
                         PyYAML (a reader apart from the wire's own), equals the original but for the governed values,
                         and holds them inside llm-d v1.1.0's own limits (a weight a number, affinityThreshold in [0, 1],
                         maxTTFTPenaltyMs at least 0): 11 of 11.

The planner now keeps the value the operator runs inside each setting's range (both twins): before, a value outside it
was clamped into it, so a step toward more could move it down (0.99 to 0.95).

Rerun: kubectl apply -f LLMD_FIXTURE.yaml; tools/wire_v28_livetest.py --managers llm-d [--cpp]; tools/llmd_v28_check.py.

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
