#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# One repetition of the standard organism on one machine: the makers' files fetched and checked, the four public
# recordings read, then native and Omni on top back to back (A and C: native first; B: Omni first), then the pair's
# scorecard. Class S: real control plane and managers, KWOK nodes, modelled load (docs/STANDARD_ORGANISM_PREREGISTRATION.md).
# Usage: bash standard/rehearsal.sh COPIES REP MANAGERS_DIR OUT_DIR
set -euo pipefail
COPIES="${1:?COPIES}"; REP="${2:?REP}"; MGR="$(cd "${3:?MANAGERS_DIR}" && pwd)"; OUT="${4:?OUT_DIR}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
chmod +x "$MGR"/bin/* 2>/dev/null || true
export PATH="$MGR/bin:$PATH"
RUN="$OUT/copies-$COPIES-rep-$REP"; mkdir -p "$RUN"
cp "$MGR/VERSIONS.txt" "$RUN/MANAGER_VERSIONS.txt" 2>/dev/null || true
if [ -f "$MGR/sources/SOURCES.json" ]; then cp -r "$MGR/sources" "$RUN/sources"         # read once by the build job
else HELM="$MGR/bin/helm" bash standard/fetch.sh "$RUN/sources"; fi
if [ -f "$MGR/traces/TRACES.json" ]; then mkdir -p "$RUN/traces"; cp "$MGR/traces/TRACES.json" "$RUN/traces/"
else python3 standard/traces.py --out "$RUN/traces" --cache "$OUT/trace-cache"; fi
case "$REP" in B) order="omni native" ;; *) order="native omni" ;; esac
warm=480; [ "$COPIES" -ge 50 ] && warm=1200
# the machine's own memory, disk and load into the job's live log every two minutes: GitHub streams the log as it is
# written, so a machine that shuts down mid-run (25 December, run 51804463939: two 100-copy runners lost, their files with
# them) still leaves its last readings behind
( while sleep 120; do
    echo "[meter] $(date -u +%H:%M:%S) memory $(free -m | awk '/^Mem:/{print $3 " of " $2 " MiB used, " $7 " available"}'),\
 swap $(free -m | awk '/^Swap:/{print $3 " of " $2 " MiB"}'), disk $(df -h "$OUT" | awk 'NR==2{print $3 " of " $2 " used, " $4 " free"}'),\
 load $(cut -d' ' -f1-3 /proc/loadavg)"
  done ) &
METER=$!
trap 'kill "$METER" 2>/dev/null || true' EXIT
# the benchmark's Monte Carlo, built in (standard/montecarlo.py; docs/STANDARD_ORGANISM_PREREGISTRATION.md, 6f and 6g): with
# STD_MC_BASE a seed, repetition A meets run 0's drawn day, B run 1's, C run 2's, both arms of a repetition the same day;
# STD_MC_BASE "recorded" or unset, the recorded day
mc=()
if [ -n "${STD_MC_BASE:-}" ] && [ "${STD_MC_BASE}" != "recorded" ]; then
  case "$REP" in A) k=0 ;; B) k=1 ;; C) k=2 ;; *) k=0 ;; esac
  mc=(--mc-base "$STD_MC_BASE" --mc-run "$k")
fi
for arm in $order; do
  extra=()
  [ -n "${OMNI_ENGINE:-}" ] && extra+=(--omni-engine "$OMNI_ENGINE")
  # one manager a job, each with work of its own in the organism (the founder's orders of 25 December: "only the best";
  # never stack managers that do the same job, nor run one with nothing to do: their static would be native's cost and a
  # saving on it a saving on waste): the place of a pod, Kubernetes' own scheduler; the count of a web service's pods by
  # its CPU, the HPA (with the metrics server); the count of a queue consumer's or a function's pods by its queue, down to
  # none, KEDA; a pod's memory, VPA (applying: recommender, updater, admission controller; memory only where the HPA scales
  # by CPU); the machines, Karpenter; the batch jobs' queue, Kueue; the DNS service's size by the cluster's, the
  # cluster-proportional autoscaler. Out of the organism, each proven on its own work with Omni on top of it alone: the
  # cluster autoscaler (Karpenter's job), JobSet, LeaderWorkerSet, Argo Workflows and KubeRay (no work of theirs in the
  # organism: its batch work is Kubernetes Jobs, queued by Kueue), and, as before, Volcano, the capacity plugin, Koordinator,
  # the descheduler and Knative. Their own files kept by standard/build_managers.sh under MANAGERS_DIR/src; the same in
  # both arms
  S="$MGR/src"
  stack=(--keda --kueue --no-descheduler --vpa-apply --node-manager karpenter --karpenter-src "$S/karpenter" --cpa)
  if ! python3 standard/run_arm.py --arm "$arm" --copies "$COPIES" --sources "$RUN/sources" --traces "$RUN/traces/TRACES.json" \
       --managers "$MGR/bin" --kwokctl "$MGR/bin/kwokctl" --out "$RUN/$arm" --warmup-s "$warm" "${stack[@]}" "${extra[@]}" "${mc[@]}" \
       > "$RUN/$arm.log" 2>&1; then
    echo "arm $arm ended with an error (its log is kept: $arm.log)" | tee -a "$RUN/ERRORS.txt"
  fi
  tail -5 "$RUN/$arm.log" || true
  rm -rf "$RUN/$arm/kwok" "$RUN/$arm/work"/objs-* "$RUN/$arm/work/organism.yaml"
done
rm -rf "$OUT/trace-cache"
python3 standard/score.py "$RUN" --out "$RUN/SCORE.json" | tee "$RUN/SCORE.txt" || echo "scorecard failed" | tee -a "$RUN/ERRORS.txt"
if [ -s "$RUN/ERRORS.txt" ]; then cat "$RUN/ERRORS.txt"; exit 1; fi     # an arm that broke fails the job: never a green run
