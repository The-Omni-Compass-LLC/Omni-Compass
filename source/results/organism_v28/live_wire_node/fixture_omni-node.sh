#!/bin/sh
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# test fixture: the node agent as its DaemonSet pod runs it, pointed at this machine and its test kubelet file
export OMNI_NODE_FIELDS=/root/wt-stage2/source/v28/node_fields_v28.csv
export OMNI_NODE_KUBELET_CONFIG=/root/nodetest/config.yaml
export OMNI_NODE_KUBELET_RESTART=/root/nodetest/restart.sh
exec /root/v28build-s3/omni_node "$@"
