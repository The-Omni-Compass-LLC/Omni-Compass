© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Valkey's live settings, wired through its own command in its pod, live (class L), 26 December 2026

The cluster: a Kubernetes 1.37.4 API server (kwokctl v0.8.0, with KWOK's Exec objects). The body (VALKEY_FIXTURE.yaml):
a StatefulSet of two Valkey pods; kubectl exec into each pod goes through the API server to KWOK, which runs the
command as a real local process: valkey-cli built from Valkey's 9.2.2 source, talking to a real Valkey 9.2.2 server
(valkey-0 to one on port 6379, valkey-1 to one on port 6380; fixture_valkey-cli.sh picks the server by the Exec
object's work directory). Every read is "valkey-cli -e CONFIG GET <setting>", every write "valkey-cli -e CONFIG SET
<setting> <value>" (-e: a refusal exits non-zero), every hand-back the same SET at the snapshot's value. The pod objects
are never written; CONFIG REWRITE is never sent, so a restarted pod comes back with its own configuration file.

LIVE_WIRE_TEST.json      the Python governor (tools/wire_v28.py): watch, recommend, auto with the kill switch, auto
                         killed outright and the watchdog's restore. 6 wires, 12 settings read (6 on each server); idle
                         timeout stays native where it is 0 (Valkey's own: never close an idle client; a step would start
                         closing them); the other 5 moved on both servers. Every move inside its range and the asked way;
                         both servers back to their values both times.
LIVE_WIRE_TEST_CPP.json  the same with the C++ governor (omni_wire): the same, and its plan line for line the Python's.

One step was refused by Valkey itself, on both servers, in both twins: maxclients 29,800 ("the operating system is not
able to handle the specified number of clients, try with 19968": this machine's open-file limit is 20,000). Nothing
changed; the setting stayed at the last value Valkey took (19,900) and was never stepped again (the rule in both
governors: a step the server itself refuses takes the steps beyond it away), then was handed back to 10,000. The live
test lists such steps apart ("steps the server itself refused") and fails a run where a refused setting is stepped again.

Permissions (tools/install_v28.py --exec-namespaces): pods/exec only in the namespaces the operator names, never in a
read-only install; the pods are read, never patched. Rerun: tools/wire_v28_livetest.py --managers valkey [--cpp].

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
