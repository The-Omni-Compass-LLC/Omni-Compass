#!/bin/sh
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# test fixture: the Valkey server for the pod whose KWOK Exec work directory this is (/root/valkeyrun/PORT)
port=$(basename "$PWD")
case "$port" in 6379|6380) ;; *) port=6379 ;; esac
exec /root/dl-valkey/src/valkey-9.2.2/src/valkey-cli -p "$port" "$@"
