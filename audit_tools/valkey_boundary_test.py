#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Regression checks for exit-time CPU readings and complete scored windows."""
import json
import tempfile
from pathlib import Path
from valkey_feedback_runtime import Sampler, reconcile, REQUIRED
from valkey_wiring_verdict import check


def sample(i):
    return dict(server=dict(cpu_s=i, rss_bytes=1024, read_bytes=0, write_bytes=0),
                host=(1000*i, 0), governor_cpu_s=None, client_cpu_s=None)


def test_coverage():
    sampler = Sampler(None)
    sampler.prev = sample(0)
    rows = []
    for i in range(1, 221):
        sampler.snapshot = lambda: sample(i)
        r = dict(sys=dict(client_cpu_s=.5), ops_s=8000, mean_us=2000, backlog=0)
        d = sampler.observe(5., r)
        assert d["client_cpu_us_per_op"] == 12.5
        assert d["combined_cpu_us_per_op"] == 37.5
        rows.append(dict(t=15+5*i, measured={k:d[k] for k in REQUIRED}, **reconcile(d),
                         tail_valid=True, tail=dict(p95_ms=3., p99_ms=4., p999_ms=5., p9999_ms=6., max_ms=7.)))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"readings"
        def verdict(records):
            path.write_text("".join(json.dumps(row)+"\n" for row in records))
            return check(path)["status"]
        assert verdict(rows) == "PASS"
        assert verdict(rows[1:]) == verdict(rows[:-1]) == "FAIL"
        assert verdict(rows[:-1]+rows[-2:-1]) == "FAIL"
        for i in [0, 219]:
            broken = rows.copy()
            broken[i] = dict(rows[i], coverage=.75)
            assert verdict(broken) == "FAIL"
    sampler.snapshot = lambda: sample(221)
    del r["sys"]
    assert sampler.observe(5., r)["combined_cpu_us_per_op"] is None


if __name__ == "__main__":
    test_coverage()
    print("220/220 required, missing or duplicate boundaries rejected")
