© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

A machine's own settings, wired through the node agent, live (class L), 26 December 2026

The node agent (cpp/v28/node.cpp, omni_node; its DaemonSet tools/install_v28.py --node-agent, its image
deploy/v28/Dockerfile.node) runs on each machine and is reached only through its own command, run by the governor
inside its pod with kubectl exec. It touches only the settings its table names (v28/node_fields_v28.csv) and refuses
anything else; a value the kernel or the kubelet refuses leaves nothing changed.

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0). The body (NODE_FIXTURE.yaml): the agent's pod on a KWOK
node, and KWOK's Exec object that runs its commands as real local processes on this machine, so every sysctl and /sys
write below went to this machine's own Linux kernel (6.18), and every kubelet write to a kubelet configuration file
written as kubeadm writes one (KUBELET_CONFIG.yaml), each new file then read and checked by the real kubelet 1.37.4 in
place of its restart (fixture_restart.sh: the kubelet stops at its lock file, which cannot be taken, after it has read
and validated the file and before it touches anything; a file it refuses is put back by the agent).

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): 27 wires, 25 settings read (18 kubelet keys, 6 sysctls,
                         transparent huge pages); the scheduler's two debugfs files stay native here (debugfs is not
                         mounted on this machine); the kubelet's reservations and parallel pulls, not written in the file
                         and with no number to step from, have no step; 18 moved; every move inside its range and the
                         asked way; the machine and the file back as they were on the kill switch and after a hard kill
                         by the watchdog (machine_before.txt, machine_after.txt: the same).
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.
kubelet_checks.log       each kubelet file written in both runs and the real kubelet's answer: 122 taken, 0 refused.

Two faults this run found, fixed in both twins before the run kept here: the kubelet's cpuCFSQuotaPeriod, a Go duration
in milliseconds, was written as a bare number ("119"), which the kubelet refuses; a setting measured in milliseconds is
now written with its unit unless it is named as a count ("cpuCFSQuotaPeriod: 119ms"; maxTTFTPenaltyMs and
replica.fetch.wait.max.ms stay numbers). And a named choice whose native value is a description ("the host's") offered
that description as a choice; it no longer does.

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
