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
  [ -n "${OMNI_MANAGERS:-}" ] && [ "${OMNI_MANAGERS}" != "auto" ] && extra+=(--omni-managers "$OMNI_MANAGERS")
  [ "${OMNI_SPLIT:-}" = "yes" ] && extra+=(--omni-split)
  [ -n "${STD_OMNI_DIAL:-}" ] && extra+=(--omni-dial "$STD_OMNI_DIAL")
  # one manager a job, each with work of its own in the organism, never two doing the same job (the founder's orders of
  # 25 December: "only the best"; never stack managers that do the same job: their static would be native's cost and a
  # saving on it a saving on waste), and nothing a real stack runs left out (25 December, late night: "if it's something that's used
  # and is in a tower and a stack, then it's still supposed to be there"): the place of a pod, Kubernetes' own scheduler;
  # the count of a web service's pods by its CPU, the HPA (with the metrics server); the count of a queue consumer's or a
  # function's pods by its queue, down to none, KEDA; a pod's memory, VPA (applying: recommender, updater, admission
  # controller; memory only where the HPA scales by CPU); the machines, Karpenter; the batch queue, Kueue (the batch jobs
  # and the Ray clusters); a Ray cluster, KubeRay; a group of a leader and its workers, LeaderWorkerSet; a set of jobs run
  # as one, JobSet; a workflow of steps, Argo Workflows; the DNS service's size by the cluster's, the cluster-proportional
  # autoscaler. The cluster autoscaler is the machines' manager on Google's cloud (Karpenter's job here, never both); the
  # rivals of these (Volcano, the capacity plugin, Koordinator, the descheduler, Knative) each proven on its own work with
  # Omni on top of it alone; every other software the v28 wires reach, the same in both arms (--bodies,
  # standard/bodies_local.py; docs/STANDARD_ORGANISM_PREREGISTRATION.md, 6k). Their own files kept by
  # standard/build_managers.sh under MANAGERS_DIR/src; the same in both arms
  S="$MGR/src"
  # STD_STACK: small (the scheduler, the copy autoscaler and the machines: what version 26's Azure receipt had), typical
  # (about ten: those, KEDA, the memory autoscaler, the batch queue, the DNS autoscaler and DNS), full (every kind once)
  case "${STD_STACK:-full}" in
    small) stack=(--no-descheduler --node-manager karpenter --karpenter-src "$S/karpenter") ;;
    typical) stack=(--keda --kueue --no-descheduler --vpa-apply --node-manager karpenter --karpenter-src "$S/karpenter" --cpa) ;;
    # together: every kind once, as full, and where real stacks run more than one manager on the same silo, both work
    # on it (preregistration 6p): the descheduler moves pods beside the scheduler and Karpenter, VPA sets CPU beside the
    # HPA on the same services, and scheduler-plugins' capacity plugin schedules the batch jobs Kueue admits
    together) stack=(--keda --kueue --kueue-ray --vpa-apply --vpa-full --node-manager karpenter --karpenter-src "$S/karpenter"
              --kuberay --kuberay-src "$S/kuberay" --lws --lws-src "$S/lws" --jobset --jobset-src "$S/jobset" --cpa
              --argo --argo-src "$S/argo" --bodies --schedplug --schedplug-src "$S/schedplug") ;;
    # company: the together stack inside the layers a company's platform team sets around every workload (priority classes,
    # disruption budgets, team quotas, limit ranges; preregistration 6q), the same in both arms
    company) stack=(--keda --kueue --kueue-ray --vpa-apply --vpa-full --node-manager karpenter --karpenter-src "$S/karpenter"
              --kuberay --kuberay-src "$S/kuberay" --lws --lws-src "$S/lws" --jobset --jobset-src "$S/jobset" --cpa
              --argo --argo-src "$S/argo" --bodies --schedplug --schedplug-src "$S/schedplug" --company) ;;
    # methods: the company stack with the rival methods running as native managers (preregistration 6s): half the HPA's
    # services handed to the published methods (every controller drawn by the run's seed), Adam tuning their use target,
    # utility maximization dividing each team's ceiling; Omni-Compass governs every method's own parameters on top
    methods) stack=(--keda --kueue --kueue-ray --vpa-apply --vpa-full --node-manager karpenter --karpenter-src "$S/karpenter"
              --kuberay --kuberay-src "$S/kuberay" --lws --lws-src "$S/lws" --jobset --jobset-src "$S/jobset" --cpa
              --argo --argo-src "$S/argo" --bodies --schedplug --schedplug-src "$S/schedplug" --company
              --methods "${STD_METHODS:-mc}") ;;
    *) stack=(--keda --kueue --kueue-ray --no-descheduler --vpa-apply --node-manager karpenter --karpenter-src "$S/karpenter"
              --kuberay --kuberay-src "$S/kuberay" --lws --lws-src "$S/lws" --jobset --jobset-src "$S/jobset" --cpa
              --argo --argo-src "$S/argo" --bodies) ;;
  esac
  if [ "${STD_STACK:-}" = methods ] && [ "${STD_METHODS:-mc}" = selftune ] && ! python3 -c "import selftune_core" 2>/dev/null; then
    # Microsoft's SelfTune (MIT), from its own source at a pinned commit, and the numpy it needs
    python3 -m pip install --quiet numpy \
      "selftune_core @ git+https://github.com/microsoft/SelfTune@aa62e7ddef8f4d3c91cc03a184aaaaef140debff#subdirectory=python"
  fi
  # each new machine starts for STD_BOOT_S seconds (90) before it is Ready, as a cloud's does, the same in both arms
  # (preregistration 6v)
  if ! python3 standard/run_arm.py --arm "$arm" --copies "$COPIES" --sources "$RUN/sources" --traces "$RUN/traces/TRACES.json" \
       --managers "$MGR/bin" --kwokctl "$MGR/bin/kwokctl" --out "$RUN/$arm" --warmup-s "$warm" "${stack[@]}" "${extra[@]}" "${mc[@]}" \
       --boot-s "${STD_BOOT_S:-90}" \
       > "$RUN/$arm.log" 2>&1; then
    echo "arm $arm ended with an error (its log is kept: $arm.log)" | tee -a "$RUN/ERRORS.txt"
  fi
  tail -5 "$RUN/$arm.log" || true
  # every workload with no ready copy at the end of the day, into the job log (run_arm.py stuck_workloads)
  grep -E "^stuck at the end|^  stuck " "$RUN/$arm.log" | sed "s/^/[$arm] /" | head -42 || true
  # what the governor did, from its own records, into the job's log (its files may not be reachable where the result is
  # read; the log always is)
  if [ "$arm" = omni ]; then
    if [ -f "$RUN/omni/gov/summary.json" ] || [ ! -d "$RUN/omni/gov" ]; then python3 tools/gov_summary_v28.py "$RUN/omni/gov" || true
    else for d in "$RUN"/omni/gov/*/; do [ -d "$d" ] && python3 tools/gov_summary_v28.py "$d" || true; done; fi
  fi
  rm -rf "$RUN/$arm/kwok" "$RUN/$arm/work"/objs-* "$RUN/$arm/work/organism.yaml"
  # the node body's kubelet check writes its own keys as root (standard/bodies_local.py, --cert-dir): never in the artifact
  # (27 December: run 41's A and C stopped at the upload, unable to read work/node/kroot/pki/kubelet.key)
  if [ -d "$RUN/$arm/work/node/kroot" ]; then
    sudo -n rm -rf "$RUN/$arm/work/node/kroot" 2>/dev/null || rm -rf "$RUN/$arm/work/node/kroot" || true
  fi
done
rm -rf "$OUT/trace-cache"
python3 standard/score.py "$RUN" --out "$RUN/SCORE.json" | tee "$RUN/SCORE.txt" || echo "scorecard failed" | tee -a "$RUN/ERRORS.txt"
# the static each arm's own processes added over the day, side by side (shown, not judged; never credited to Omni:
# run_arm.py Static): the managers' processor seconds, Omni's own, and the API server's requests
python3 -c '
import json, sys
from pathlib import Path
run = Path(sys.argv[1]); s = {}
for arm in ("native", "omni"):
    f = run / arm / "static.json"
    if f.exists():
        s[arm] = json.loads(f.read_text())
for k, what in (("processor_s_managers", "managers processor s"), ("processor_s_omni", "Omni processor s"),
                ("processor_s_total", "all processor s"), ("api_requests", "API server requests")):
    print(f"static  {what:22s} " + "  ".join(f"{arm} {s[arm].get(k)}" for arm in s))
' "$RUN" | tee -a "$RUN/SCORE.txt" || true
if [ -s "$RUN/ERRORS.txt" ]; then cat "$RUN/ERRORS.txt"; exit 1; fi     # an arm that broke fails the job: never a green run
