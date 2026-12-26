#!/bin/sh
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# test fixture: the kubelet "restart" on its new file, run here as the real kubelet 1.37.4 reading and checking the file
# (it stops at its lock file, which cannot be taken, before it touches anything): 0 when the kubelet takes the file
out=$(/root/dl-kubelet/kubelet --config=/root/nodetest/config.yaml --lock-file=/nonexistent-omni-lock-dir/kubelet.lock \
      --root-dir=/root/nodetest/kroot --cert-dir=/root/nodetest/kroot/pki 2>&1)
sha=$(sha256sum /root/nodetest/config.yaml | cut -c1-16)
if echo "$out" | grep -q "unable to acquire file lock"; then
  echo "$sha taken" >> /root/nodetest/kubelet_checks.log; exit 0
fi
echo "$sha refused: $(echo "$out" | grep 'command failed' | tail -1)" >> /root/nodetest/kubelet_checks.log; exit 1
