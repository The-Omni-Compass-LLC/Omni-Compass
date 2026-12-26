© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

CoreDNS's settings, wired inside its Corefile, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0), with kubeadm's own CoreDNS ConfigMap (COREDNS_CONFIGMAP.yaml,
from cmd/kubeadm/app/phases/addons/dns/manifests.go, rendered with cluster.local).

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): watch, recommend, auto with the kill switch, auto
                         killed outright and the watchdog's restore. 11 wires, 8 settings read and moved, 3 left native
                         by CoreDNS's own rules (prefetch is off in kubeadm's Corefile; the success line's minimum TTL
                         can be written only beside a TTL that follows the cache line's). Every move inside its range
                         and the asked way; the Corefile back byte for byte both times.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.
live_corefiles/          every version of the Corefile seen while both governors ran (polled once a second), and
                         COREDNS_CHECK.json: CoreDNS 1.15.0 (the release binary, its published checksum checked) started
                         on each and answered kubernetes.default.svc.cluster.local with the API server's own address
                         for the service: 10 of 10.
ladder_corefiles/        every Corefile the brain's steps can write from kubeadm's (each setting at every rung both
                         ways, alone, and all at their first, middle and last rung together), and CoreDNS's check of
                         each: 109 of 109. A control: CoreDNS refuses "cache 0" and "max_concurrent -1", and the check
                         fails both.

The copy CoreDNS ran differs from each kept Corefile only in the server's port, the health, ready and metrics ports,
and the kubernetes plugin's kubeconfig line (tools/coredns_v28_check.py running_copy); none of them is a setting.
Rerun: tools/coredns_v28_check.py ladder / watch / check; tools/wire_v28_livetest.py --managers coredns [--cpp].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
