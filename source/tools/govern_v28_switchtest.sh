#!/bin/bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The omni-v28 governor's live switch on a running stack (C++, omni_wire --mode govern-watch --mode-file):
# WATCH (nothing written) -> AUTO (it governs and writes) -> WATCH (every setting handed back, read again by the Python
# snapshot as referee) -> AUTO -> the wires table altered while running (everything handed back, exit 3).
#   tools/govern_v28_switchtest.sh OMNI_WIRE KUBECTL KUBECONFIG FEED_DIR OUT_DIR     (run from the source folder)
# Writes OUT_DIR/LIVE_SWITCH_TEST.json. A test of the mechanism on one copy, never a benchmark.
set -u
BIN=$1; K=$2; export KUBECONFIG=$3; FEED=$4; OUT=$5
rm -rf $OUT; mkdir -p $OUT/switch
export OMNI_MASTER_OFF=$OUT/switch/OFF OMNI_REGISTRY=$OUT/switch/running
cp v28/wires_v28.csv $OUT/wires.csv; cp v28/wires_more_v28.csv v28/wire_objects_v28.csv $OUT/   # the tables the governor reads beside its wires table
P='{"settle_s": 20, "batch_ticks": 2, "batches": 3, "recheck_s": 240}'
python3 tools/wire_v28.py --managers hpa,keda,kueue,karpenter --mode watch --state $OUT/s0 --kubectl $K >/dev/null
echo WATCH > $OUT/mode
$BIN --wires $OUT/wires.csv --managers hpa,keda,kueue,karpenter --mode govern-watch --mode-file $OUT/mode --feed $FEED --state $OUT/gov --params "$P" --kubectl $K > $OUT/gov.log 2>&1 &
PID=$!
sleep 25; echo AUTO > $OUT/mode; echo "switched to AUTO at $(date +%T)"
for i in $(seq 1 30); do n=$(grep -c '"ok":true' $OUT/gov/writes.jsonl 2>/dev/null); [ "${n:-0}" -ge 1 ] && break; sleep 5; done
sleep 5; python3 tools/wire_v28.py --managers hpa,keda,kueue,karpenter --mode watch --state $OUT/mid --kubectl $K >/dev/null
echo WATCH > $OUT/mode; echo "switched to WATCH at $(date +%T)"; sleep 15
python3 tools/wire_v28.py --managers hpa,keda,kueue,karpenter --mode watch --state $OUT/s1 --kubectl $K >/dev/null
echo AUTO > $OUT/mode; sleep 10; echo "# tamper" >> $OUT/wires.csv; echo "tampered at $(date +%T)"
wait $PID; echo "governor exit $?"
python3 tools/wire_v28.py --managers hpa,keda,kueue,karpenter --mode watch --state $OUT/s2 --kubectl $K >/dev/null
python3 - $OUT <<'PY'
import json, sys
sys.path.insert(0, "tools")
from wire_v28_livetest import same
o = sys.argv[1]
ld = lambda n: json.load(open(f"{o}/{n}/snapshot.json"))
s0 = ld("s0")
w = [json.loads(x) for x in open(f"{o}/gov/writes.jsonl")]
hb = [json.loads(x) for x in open(f"{o}/gov/handbacks.jsonl")]
rec = {"writes": len(w), "writes ok": sum(x["ok"] for x in w), "moved at the mid read": len(same(s0, ld("mid"))["settings_differ"]),
       "after switch to WATCH": same(s0, ld("s1")), "after tamper stop": same(s0, ld("s2")), "hand-backs": hb,
       "summary": json.load(open(f"{o}/gov/summary.json"))}
rec["all held"] = rec["writes ok"] > 0 and all(x["ok"] for x in w) and rec["after switch to WATCH"]["equal"] and rec["after tamper stop"]["equal"]
json.dump(rec, open(f"{o}/LIVE_SWITCH_TEST.json", "w"), indent=1, default=str)
print(json.dumps({k: rec[k] for k in ("writes", "writes ok", "all held")}), [h["why"] for h in hb], rec["summary"]["events"])
PY
tail -6 $OUT/gov.log
