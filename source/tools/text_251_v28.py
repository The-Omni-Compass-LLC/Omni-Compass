#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The founder's 251 (#1,108 to #1,358), as given in the chat of 24 December 2026, set row for row against what is built.

  python3 tools/text_251_v28.py            writes v28/text_251_map.csv and prints the counts
  python3 tools/text_251_v28.py --check    rebuilds and compares (fails if the file differs)

The 251 are taken word for word from the founder's upload (v28/text_251.csv: number, group, name, what). Each row is read
honestly for what it is and where it stands today:

  kind      setting (a knob a manager or a device has), reading (a gauge the brain takes in), omni (a part of Omni-Compass
            itself), workload (the work the organism runs), none (no such setting exists)
  status    wired live            moved and handed back by the v28 wires on the live stack, under the kill switch (tested)
            in the stack, wire to build   its manager runs in the stack; the setting sits in a flag, a config file or is a
                                  named choice, whose wire is not built yet
            in the table, manager to add  in v28/wires_v28.csv; its manager is not in the stack yet
            to add                a real setting not yet in the wires table
            needs the card        needs the 8-card machine (Hopper or Blackwell); the chip agent (cpp/agent) already moves
                                  the card's power limit and clocks through NVML
            needs the clouds      needs the three clouds (federation, spot, regions)
            needs other hardware  needs hardware this stack has none of (switches, a BMC, RDT, NVMe-oF, radios)
            in the tower          the 1,107 already carry it as a modelled muscle (class S)
            out by the rule (x)   the written rule leaves it out: (a) acts only on failure, (b) nothing to act on in either
                                  arm, (c) an on/off switch, (d) a second copy, (e) acts only at start-up; or it is not
                                  capacity, pace, placement or admission (security, telemetry, the workload's own spec)
            built / not built     for Omni's own parts
            in the stack / not in the stack   for workloads
  wires     the v28 wires (v28/wires_v28.csv muscle ids) that carry the row, where there are any
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "v28" / "text_251.csv"
OUT = ROOT / "v28" / "text_251_map.csv"

S, R, O, W, N = "setting", "reading", "omni", "workload", "none"
LIVE, STACK, TABLE, ADD = "wired live", "in the stack, wire to build", "in the table, manager to add", "to add"
CARD, CLOUDS, HW, TOWER = "needs the card", "needs the clouds", "needs other hardware", "in the tower"
BUILT, NOTBUILT = "built", "not built"
INSTACK, NOTSTACK = "in the stack", "not in the stack"


def out(x):
    return f"out by the rule ({x})"


# node: (kind, status, wire match, note). A wire match is a list of (software contains, field contains), or
# "svc:<object kind>" for the per-service wires of every scaled service of that kind.
MAP = {
    1108: (S, LIVE, "svc:HorizontalPodAutoscaler", "one wire per scaled service: 99 pod autoscalers, every copy"),
    1109: (S, out("b"), [], "the stack's pod autoscalers scale on CPU only; no memory target in either arm"),
    1110: (S, ADD, [], "each pod autoscaler's floor"),
    1111: (S, ADD, [], "each pod autoscaler's ceiling"),
    1112: (S, ADD, [], "each pod autoscaler's own scale-up window (behavior)"),
    1113: (S, STACK, [("pod scaler", "downscale-stabilization"), ("KEDA", "scaleDown.stabilizationWindowSeconds")],
           "the controller's flag (wire to build); KEDA's own scale-down window is wired live"),
    1114: (S, out("c"), [], "the VPA runs in recommend mode in both arms"),
    1115: (S, out("b"), [], "recommend mode: a cap on a recommendation moves nothing"),
    1116: (S, out("b"), [], "recommend mode: a cap on a recommendation moves nothing"),
    1117: (S, STACK, [("descheduler", "descheduling-interval")], "a flag of the descheduler"),
    1118: (S, STACK, [("descheduler", "args.thresholds.cpu")], "in the descheduler's policy file"),
    1119: (S, out("not a setting"), [], "cordoning is an action the managers take; Omni moves their settings"),
    1120: (S, out("b"), [], "the stack has no ResourceQuota in either arm"),
    1121: (S, CARD, [], "a GPU quota needs GPUs"),
    1122: (S, out("e"), [], "acts only during a rollout"),
    1123: (O, "built in omni-v27, not yet a v28 wire", [], "the head-room pods (omni-v27, deploy/kind/omni-headroom.yaml)"),
    1124: (S, LIVE, [("Karpenter", "consolidateAfter")], ""),
    1125: (S, STACK, [("Karpenter", "consolidationPolicy")], "a named choice: the brain's trial over choices is to build"),
    1126: (S, LIVE, [("Karpenter", "spec.limits.cpu")], ""),
    1127: (S, LIVE, [("Karpenter", "spec.limits.memory")], ""),
    1128: (S, CARD, [], "a GPU limit needs GPUs"),
    1129: (S, STACK, [("Karpenter", "capacity-type")], "a named choice; KWOK offers on-demand only, the clouds offer spot"),
    1130: (S, LIVE, [("Karpenter", "budgets[].nodes")], ""),
    1131: (S, STACK, [("Karpenter", "BATCH_IDLE_DURATION")], "an environment flag of Karpenter"),
    1132: (S, LIVE, [("KEDA", "pollingInterval")], ""),
    1133: (S, LIVE, [("KEDA", "cooldownPeriod")], ""),
    1134: (S, LIVE, [("KEDA", "minReplicaCount")], ""),
    1135: (S, LIVE, [("KEDA", "maxReplicaCount")], ""),
    1136: (S, NOTSTACK, [], "KEDA's HTTP add-on is not in the stack"),
    1137: (S, LIVE, "svc:ScaledObject", "the queue and function scalers' own targets (4 KEDA services, every copy)"),
    1138: (S, out("a"), [], "acts only when the metric source fails"),
    1139: (S, LIVE, [("Kueue", "resources[cpu].nominalQuota")], ""),
    1140: (S, CARD, [], "a GPU quota needs GPUs"),
    1141: (S, out("b"), [], "one ClusterQueue, no cohort: nothing to borrow in either arm"),
    1142: (S, STACK, [("Kueue", "preemption.withinClusterQueue")], "a named choice"),
    1143: (S, CLOUDS, [], "MultiKueue needs several clusters"),
    1144: (R, "a reading", [], "the batch queue's depth"),
    1145: (S, TABLE, [("KubeRay", "minReplicas")], ""),
    1146: (S, TABLE, [("KubeRay", "maxReplicas")], ""),
    1147: (S, TABLE, [("KubeRay", "idleTimeoutSeconds")], ""),
    1148: (S, TABLE, [("KubeRay", "upscalingMode")], ""),
    1149: (S, out("e"), [], "set when the Ray head starts"),
    1150: (S, NOTSTACK, [], "Ray Serve is not in the stack"),
    1151: (S, ADD, [], "Koordinator's node amplification ratio"),
    1152: (S, TABLE, [("Koordinator", "cpuSuppressThresholdPercent")], ""),
    1153: (S, TABLE, [("Koordinator", "memoryEvictThresholdPercent")], ""),
    1154: (S, HW, [], "needs Intel RDT cache allocation"),
    1155: (S, HW, [], "needs Intel RDT memory bandwidth allocation"),
    1156: (S, TABLE, [("Koordinator", "highThresholds.cpu"), ("Koordinator", "lowThresholds.cpu")], ""),
    1157: (S, ADD, [], "Koordinator's gang scheduling timeout"),
    1158: (S, ADD, [], "Volcano's queue weight"),
    1159: (S, CARD, [("Volcano", "spec.capability.cpu")], "the GPU ceiling needs GPUs; the CPU ceiling is in the table"),
    1160: (S, out("the workload's own spec"), [], "a job's own quorum"),
    1161: (S, out("c"), [], ""),
    1162: (S, out("c"), [], ""),
    1163: (S, out("a"), [], ""),
    1164: (S, out("telemetry"), [], "how often a gauge is read, not capacity"),
    1165: (S, out("telemetry"), [], ""),
    1166: (R, "a reading", [], ""),
    1167: (R, "a reading", [], "the brain reads the 95th percentile, from a Prometheus through tools/feed_prom_v28.py "
                               "(tested live against Prometheus 3.17.0)"),
    1168: (R, "a reading", [], "the brain reads the work served, the same way"),
    1169: (R, "a reading", [], "the brain reads the failed share, the same way"),
    1170: (R, "a reading", [], "read as the machines' power when the cluster runs Kepler (v28/feed_prom_example_kube.json); "
                               "the stack's power is modelled (class S); a meter needs the host"),
    1171: (R, "a reading", [], ""),
    1188: (R, "a reading", [], ""), 1189: (R, "a reading", [], ""), 1190: (R, "a reading", [], ""),
    1191: (R, "a reading", [], ""), 1192: (R, "a reading", [], ""),
    1193: (S, CARD, [("GPU Operator", "mig.config")], ""),
    1194: (S, CARD, [("GPU Operator", "timeSlicing")], ""),
    1195: (N, "no such setting", [], "the chip agent governs the eight cards as one body"),
    1196: (S, HW, [], "needs a sched_ext kernel and a BPF scheduler on the host"),
    1197: (N, "no such setting", [], "not a standard sched_ext knob"),
    1198: (S, TABLE, [("Power Manager", "spec.epp")], "needs the host (bare metal)"),
    1199: (S, out("the workload's own spec"), [], "Kubernetes sets cpu.max from each pod's limit"),
    1200: (S, out("the workload's own spec"), [], "Kubernetes sets memory.high from each pod's spec"),
    1201: (S, HW, [], "a host block-device limit"),
    1202: (S, HW, [], "a host kernel choice"),
    1203: (S, HW, [], "needs the server's BMC (bare metal)"),
}
for n in range(1172, 1180):
    MAP[n] = (S, CARD, [("GPU Operator", "LockedClocks (upper)")], f"card {n - 1172}; the chip agent's clock wire")
for n in range(1180, 1188):
    MAP[n] = (S, CARD, [("GPU Operator", "PowerManagementLimit")], f"card {n - 1180}; the chip agent's power wire")
for n in range(1204, 1209):
    MAP[n] = (S, CLOUDS, [], "multi-cloud federation (Karmada)")
MAP.update({
    1209: (S, CLOUDS, [], "cross-cluster tunnels"), 1210: (S, NOTSTACK, [], "Envoy Gateway is not in the stack"),
    1211: (S, out("a"), [], "acts only on unhealthy endpoints"), 1212: (S, NOTSTACK, [], "Envoy Gateway is not in the stack"),
    1213: (S, NOTSTACK, [], "needs the Cilium network (KWOK has none)"), 1214: (S, out("c"), [], ""),
    1215: (S, HW, [], "needs RoCE switches"), 1216: (S, out("a"), [], "acts only on a deadlock"),
    1217: (S, out("the workload's own spec"), [], "a training job's own NCCL setting; needs the card"),
    1218: (S, out("the workload's own spec"), [], "needs the card"), 1219: (S, out("the workload's own spec"), [], "needs the card"),
    1220: (S, NOTSTACK, [], "Rook-Ceph is not in the stack"), 1221: (S, NOTSTACK, [], "Rook-Ceph is not in the stack"),
    1222: (S, NOTSTACK, [], "Rook-Ceph is not in the stack"), 1223: (S, HW, [], "needs NVMe-over-Fabrics"),
    1224: (S, NOTSTACK, [], "MinIO is not in the stack"), 1225: (S, out("the workload's own spec"), [], "needs the card"),
    1226: (S, out("the workload's own spec"), [], ""), 1227: (S, HW, [], "a hypervisor's setting"),
    1228: (S, out("e"), [], "set at boot"), 1229: (S, NOTSTACK, [], "Slurm is not in the stack"),
    1230: (S, out("the workload's own spec"), [], ""), 1231: (S, HW, [], "needs a quantum processor"),
    1232: (S, HW, [], "needs a 5G core"), 1233: (S, HW, [], "needs radios"),
    1234: (S, NOTSTACK, [], "PostgreSQL's knobs are in the separate live data-store benchmarks (class L), not this stack"),
    1235: (S, NOTSTACK, [], "as #1,234"), 1236: (S, NOTSTACK, [], "as #1,234"), 1237: (S, NOTSTACK, [], "as #1,234"),
    1238: (S, NOTSTACK, [], ""), 1239: (S, NOTSTACK, [], ""), 1240: (S, NOTSTACK, [], ""), 1241: (S, NOTSTACK, [], ""),
    1242: (S, NOTSTACK, [], "Redis's knobs are in the live data-store benchmarks (class L); a named choice"),
    1243: (S, NOTSTACK, [], "Kafka's knobs are in the live data-store benchmarks (class L)"),
    1244: (S, NOTSTACK, [], "as #1,243"), 1245: (S, NOTSTACK, [], "as #1,243"),
    1246: (S, NOTSTACK, [], "Flink is not in the stack"), 1247: (S, NOTSTACK, [], "Flink is not in the stack"),
    1248: (S, NOTSTACK, [], ""), 1249: (S, TOWER, [], "demand response, modelled"),
    1250: (R, "a reading", [], ""), 1251: (R, "a reading", [], ""),
    1252: (S, TOWER, [], "the battery, modelled"), 1253: (S, TOWER, [], "the battery, modelled"),
    1254: (S, TOWER, [], "the battery, modelled"), 1255: (S, TOWER, [], "cooling, modelled"),
    1256: (S, TOWER, [], "cooling, modelled"), 1257: (R, "a reading", [], ""), 1258: (S, TOWER, [], "chillers, modelled"),
    1259: (R, "a reading", [], ""), 1260: (R, "a reading", [], ""), 1261: (R, "a reading", [], ""),
    1262: (R, "a reading", [], ""), 1263: (S, TOWER, [], "the grid's reactive power, modelled"),
    1264: (S, out("security"), [], "security controls are not Omni's to move"), 1265: (S, out("security"), [], ""),
    1266: (S, out("security"), [], ""), 1267: (S, out("security"), [], ""), 1268: (S, out("security"), [], ""),
    1269: (S, out("security"), [], ""),
    1270: (O, BUILT, [], "the shield's rate limit (omnicompass/shield.py); in v28 one trial at a time in the body"),
    1271: (O, BUILT, [], "the shield's step limit; in v28 one step is a tenth of the wire's safe range"),
    1272: (O, BUILT, [], "no language model in the loop: the brain is deterministic arithmetic, nothing to inject"),
    1273: (O, NOTBUILT, [], ""),
    1274: (O, BUILT, [], "the compass law's wall at 0.95 (omnicompass/compass_law.py; the v28 brain's wall)"),
    1275: (O, NOTBUILT, [], "the planned formal proof (docs/OMNI_V28_PLAN.md section 7)"),
    1276: (O, BUILT, [], "the v28 brain's per-part guard: a step that harms any part is refused even if the body gains"),
    1277: (O, BUILT, [], "the registry's lease and the watchdog; no decision without a fresh tick"),
    1278: (O, BUILT, [], "C++ against Python, decision for decision (BRAIN_PARITY.json, WIRE_PARITY.json, the live test)"),
    1279: (O, BUILT, [], "snapshot once, hand back exactly (tools/wire_v28.py, omni_wire)"),
    1280: (O, BUILT, [], "the master switch and the watchdog (omnicompass/master.py, tools/omni_switch.py)"),
    1281: (O, "built in part", [], "the engine's fingerprint (tools/omni_version.py) and the release manifest; not live"),
    1282: (O, "built differently", [], "trials of a tenth of the wire's range, judged by the 2% verdict"),
    1283: (O, NOTBUILT, [], "the settling time is fixed"),
    1284: (O, NOTBUILT, [], "audit logs and release checksums today"),
    1285: (O, NOTBUILT, [], ""),
    1286: (O, NOTBUILT, [], "the managers' own limits (Karpenter's) cap the spend today"),
    1287: (O, BUILT, [], "the brain makes no outside call"),
    1288: (O, "not in the v28 brain", [], "the compass law is the law; the six-state core stays in the engine"),
})
for n in range(1289, 1299):
    MAP[n] = (W, CARD, [], "")
MAP.update({
    1299: (W, INSTACK, [], "TeaStore (its services are wired live)"), 1300: (W, INSTACK, [], "TeaStore"),
    1301: (W, INSTACK, [], "TeaStore"), 1302: (W, INSTACK, [], "TeaStore"),
    1303: (W, INSTACK, [], "DeathStarBench social network"), 1304: (W, INSTACK, [], "DeathStarBench hotel reservation"),
    1305: (W, INSTACK, [], "the Alibaba 2018 batch trace (2018, not 2023)"), 1306: (W, INSTACK, [], "the Google 2011 trace"),
    1307: (W, NOTSTACK, [], "a real CNCF tool, can be added"), 1308: (W, NOTSTACK, [], ""),
    1309: (W, INSTACK, [], "TPC-DS query jobs (run times modelled on KWOK nodes)"), 1310: (W, INSTACK, [], "TPC-C"),
    1311: (W, INSTACK, [], "YCSB"), 1312: (W, INSTACK, [], "OpenMessaging (the queue consumers)"),
    1313: (W, NOTSTACK, [], ""), 1314: (W, NOTSTACK, [], ""), 1315: (W, CARD, [], ""), 1316: (W, CLOUDS, [], ""),
    1317: (W, NOTSTACK, [], ""),
    1323: (W, NOTSTACK, [], "the kill-switch and SIGKILL drills are run instead"),
    1325: (W, CLOUDS, [], ""), 1329: (W, "needs a metered host", [], ""), 1330: (W, HW, [], ""), 1331: (W, CARD, [], ""),
    1335: (W, CARD, [], ""), 1336: (W, CARD, [], ""), 1337: (W, CARD, [], ""),
    1339: (W, TOWER, [], "battery muscles modelled; PyBaMM itself not run"), 1340: (W, TOWER, [], "modelled"),
    1342: (W, TOWER, [], "robot arms modelled"), 1345: (W, TOWER, [], "drones modelled"),
    1356: (W, NOTBUILT, [], "the planned formal proof"),
})
for n in list(range(1318, 1323)) + [1324, 1326, 1327, 1328, 1332, 1333, 1334, 1338, 1341, 1343, 1344, 1346] + \
        list(range(1347, 1356)) + [1357, 1358]:
    MAP.setdefault(n, (W, NOTSTACK, [], ""))


def wires_for(match, wires):
    if isinstance(match, str) and match.startswith("svc:"):
        kind = match[4:]
        return [w["muscle_id"] for w in wires if w["group"] == "scaled service" and w["object"] == kind]
    ids = []
    for sw, field in match:
        ids += [w["muscle_id"] for w in wires if w["group"] == "manager setting" and sw in w["software"]
                and field in w["field"] and w["muscle_id"] not in ids]
    return ids


def build():
    rows = list(csv.DictReader(TEXT.open()))
    wires = list(csv.DictReader((ROOT / "v28" / "wires_v28.csv").open()))
    assert len(rows) == 251 and sorted(int(r["node"]) for r in rows) == list(range(1108, 1359))
    assert sorted(MAP) == list(range(1108, 1359)), sorted(set(range(1108, 1359)) - set(MAP))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["node", "group", "name", "what", "kind", "status", "wires", "note"])
    for r in rows:
        kind, status, match, note = MAP[int(r["node"])]
        ids = wires_for(match, wires)
        if match and not ids:
            raise SystemExit(f"#{r['node']}: no wire matches {match}")
        w.writerow([r["node"], r["group"], r["name"], r["what"], kind, status,
                    " ".join(ids) if len(ids) <= 8 else f"{len(ids)} wires: {ids[0]} .. {ids[-1]}", note])
    return buf.getvalue()


def counts(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    c = {}
    for r in rows:
        c.setdefault(r["kind"], {}).setdefault(r["status"], 0)
        c[r["kind"]][r["status"]] += 1
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    text = build()
    if a.check:
        ok = OUT.exists() and OUT.read_text() == text
        print("text_251_map.csv", "OK" if ok else "DIFFERS")
        return 0 if ok else 1
    OUT.write_text(text)
    for kind, st in counts(text).items():
        print(kind, sum(st.values()), dict(sorted(st.items(), key=lambda x: -x[1])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
