#!/bin/sh
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The omni-v28 governor container's entry (deploy/v28/Dockerfile; written into the pod by tools/install_v28.py).
# First the watchdog: a governor killed outright left its hand-back commands registered on the state volume, and they
# run now, before anything else. If any record is left after it (a setting it could not put back), the governor does
# not start: it would take the moved value for the original. The pod then fails where the operator sees it. Then the
# governor itself, as this process (exec), so the stop signal reaches it and it hands everything back.
# Every path can be set (OMNI_ROOT, OMNI_FEED, OMNI_STATE, OMNI_MODE_FILE, OMNI_KUBECTL, OMNI_WIRE), so the same script is tested
# outside a container (tools/install_v28_test.py).
set -eu
ROOT=${OMNI_ROOT:-/opt/omni}
FEED=${OMNI_FEED:-/feed}
STATE=${OMNI_STATE:-/state}
MODE_FILE=${OMNI_MODE_FILE:-/etc/omni-mode/mode}
KUBECTL=${OMNI_KUBECTL:-kubectl}
WIRE=${OMNI_WIRE:-$ROOT/bin/omni_wire}
MANAGERS=${OMNI_MANAGERS:-auto}   # self-wiring by default: discovery decides what to wire, every 5 minutes again
PARAMS=${OMNI_PARAMS:-"{}"}
export OMNI_MASTER_OFF="${OMNI_MASTER_OFF:-$STATE/switch/OFF}" OMNI_REGISTRY="${OMNI_REGISTRY:-$STATE/switch/running}"
mkdir -p "$STATE/gov" "$(dirname "$OMNI_MASTER_OFF")" "$OMNI_REGISTRY"
python3 "$ROOT/tools/omni_switch.py" watchdog --once || true
if ls "$OMNI_REGISTRY"/*.json >/dev/null 2>&1; then
  echo "omni-v28: hand-back records are left after the watchdog (a setting it could not put back); not starting." >&2
  python3 "$ROOT/tools/omni_switch.py" status >&2 || true
  exit 1
fi
if [ "${OMNI_READ_ONLY:-0}" = 1 ]; then SWITCH=""; else SWITCH="--mode-file $MODE_FILE"; fi
CLUSTER=${OMNI_CLUSTER:-omni}
ARM=""                            # the operator's arming key and token (the Secret omni-v28-arming), when the operator made it
if [ -s /etc/omni-arming/key ] && [ -s /etc/omni-arming/token ]; then
  ARM="--arm-key /etc/omni-arming/key --arm-token-file /etc/omni-arming/token"
fi
SENSED=""                         # the wires self-wiring sensed on this body; governed only where the operator signed them
if [ -n "${OMNI_SENSED:-}" ] && [ -s "$OMNI_SENSED/SENSED_WIRES.csv" ]; then SENSED="--sensed $OMNI_SENSED"; fi
if [ "${OMNI_ENGINE:-cpp}" = cpp ]; then
  # shellcheck disable=SC2086
  exec "$WIRE" --wires "$ROOT/v28/wires_v28.csv" --managers "$MANAGERS" --mode govern-watch $SWITCH \
       --feed "$FEED" --state "$STATE/gov" --params "$PARAMS" --kubectl "$KUBECTL" --cluster "$CLUSTER" $ARM $SENSED
fi
# shellcheck disable=SC2086
exec python3 "$ROOT/tools/govern_v28.py" --managers "$MANAGERS" --mode watch $SWITCH --feed "$FEED" \
     --state "$STATE/gov" --params "$PARAMS" --kubectl "$KUBECTL" --cluster "$CLUSTER" $ARM $SENSED
