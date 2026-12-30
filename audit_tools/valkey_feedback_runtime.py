#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Measured Valkey/process and host telemetry: never ascribe host counters to Valkey.

CPU and I/O process counters are observed at five-second intervals, *not* copied
from whole-run summaries. Missing counters are None, never zero. The native arm
runs the same sampler as Omni. Unit and scope contracts are explicit.
"""
from __future__ import annotations
import json
import math
import os
import pathlib
import subprocess
import time

HZ = os.sysconf("SC_CLK_TCK")
REQUIRED = ("mean_response_ms", "server_cpu_us_per_op", "client_cpu_us_per_op",
            "combined_cpu_us_per_op", "disk_read_bytes_per_op",
            "disk_write_bytes_per_op", "host_iowait_pct", "backlog")
SCOPE = {
    "mean_response_ms": ("application", "ms", "governing_cost"),
    "server_cpu_us_per_op": ("valkey_process", "us/op", "verified_component"),
    "client_cpu_us_per_op": ("benchmark_process", "us/op", "verified_component"),
    "combined_cpu_us_per_op": ("server_plus_client", "us/op", "governing_cost"),
    "disk_read_bytes_per_op": ("valkey_process", "read_bytes/op", "governing_cost"),
    "disk_write_bytes_per_op": ("valkey_process", "write_bytes/op", "governing_cost"),
    "host_iowait_pct": ("whole_runner", "pct", "environmental_safety_context"),
    "backlog": ("benchmark", "operations", "safety_constraint"),
    "valkey_rss_bytes": ("valkey_process", "bytes", "diagnostic"),
    "governor_cpu_us_per_op": ("governor_process", "us/op", "overhead_accounting"),
}
HEADER = ("t,p95_ms,fail,nodes,power_w,pending,pods,tail_required,"
          "tail_p99,tail_p999,tail_p9999,tail_max,feedback_required,"
          + ",".join(REQUIRED) + ",valkey_rss_bytes,governor_cpu_us_per_op")


def posix_cpu(pid):
    """Ticks from a precise process PID; read errors are not equal to zero."""
    try:
        content = pathlib.Path(f"/proc/{int(pid)}/stat").read_text()
        tail = content.rsplit(")", 1)[1].split()
        return (int(tail[11]) + int(tail[12])) / HZ
    except (ValueError, IndexError, OSError, TypeError):
        return None


def host_cpu():
    try:
        line = pathlib.Path("/proc/stat").read_text().splitlines()[0].split()
        if line[0] != "cpu":
            return None
        values = [int(v) for v in line[1:]]
        return sum(values[:8]), values[4]  # exclude guest counters already counted in user/nice
    except (ValueError, IndexError, OSError):
        return None


def proc_server():
    """Fetch server counters; never scrape the host PID as though it were Valkey."""
    try:
        cmd = ["kubectl", "-n", "data", "exec", "deploy/valkey", "--", "sh", "-c",
               "cat /proc/1/io; echo OMNI_CPU; valkey-cli --raw INFO cpu; "
               "echo OMNI_MEMORY; grep VmRSS /proc/1/status"]
        text = subprocess.check_output(cmd, text=True, timeout=12, stderr=subprocess.DEVNULL)
        raw_io, rest = text.split("OMNI_CPU\n", 1)
        raw_cpu, raw_mem = rest.split("OMNI_MEMORY\n", 1)
        io = {}
        for line in raw_io.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                if key.strip() in ("read_bytes", "write_bytes"):
                    io[key.strip()] = int(value.strip())
        cpu = {}
        for line in raw_cpu.splitlines():
            if ":" in line:
                key, value = line.strip().split(":", 1)
                if key in ("used_cpu_user", "used_cpu_sys"):
                    cpu[key] = float(value)
        if any(k not in io for k in ("read_bytes", "write_bytes")) or any(
                k not in cpu for k in ("used_cpu_user", "used_cpu_sys")):
            return None
        rss = None
        for line in raw_mem.splitlines():
            if line.startswith("VmRSS:"):
                rss = int(line.split()[1]) * 1024
        return {"cpu_s": cpu["used_cpu_user"] + cpu["used_cpu_sys"],
                "read_bytes": io["read_bytes"], "write_bytes": io["write_bytes"],
                "rss_bytes": rss}
    except (subprocess.SubprocessError, OSError, ValueError, KeyError):
        return None


def pid_file_cpu(path):
    if not path:
        return None
    try:
        pid = int(pathlib.Path(path).read_text().strip())
        return posix_cpu(pid)
    except (ValueError, OSError):
        return None


class Sampler:
    def __init__(self, client_pid_file, governor_pid_file=None):
        self.client_pid_file = client_pid_file
        self.governor_pid_file = governor_pid_file
        self.prev = None
        self.rows = []

    def snapshot(self):
        return {"ts": time.monotonic(), "server": proc_server(),
                "client_cpu_s": pid_file_cpu(self.client_pid_file),
                "governor_cpu_s": pid_file_cpu(self.governor_pid_file),
                "host": host_cpu()}

    @staticmethod
    def rate(now, before, unit, ops):
        if not isinstance(now, (int, float)) or not isinstance(before, (int, float)):
            return None
        delta = now - before
        if not math.isfinite(delta) or delta < 0 or not math.isfinite(ops) or ops <= 0:
            return None
        return delta * unit / ops

    def observe(self, interval, r):
        cur = self.snapshot()
        prev = self.prev
        self.prev = cur
        ops = float(r.get("ops_s", 0)) * interval
        out = {k: None for k in (*REQUIRED, "valkey_rss_bytes", "governor_cpu_us_per_op")}
        mean = r.get("mean_us")
        if type(mean) in (int, float) and math.isfinite(mean) and mean > 0:
            out["mean_response_ms"] = mean / 1000.0
        backlog = r.get("backlog", r.get("pending"))
        if type(backlog) in (int, float) and math.isfinite(backlog) and backlog >= 0:
            out["backlog"] = backlog
        if cur["server"] is not None:
            out["valkey_rss_bytes"] = cur["server"]["rss_bytes"]
        if prev:
            s0, s1 = prev["server"], cur["server"]
            if s0 is not None and s1 is not None:
                out["server_cpu_us_per_op"] = self.rate(s1["cpu_s"], s0["cpu_s"], 1e6, ops)
                for name, key in (("disk_read_bytes_per_op", "read_bytes"),
                                  ("disk_write_bytes_per_op", "write_bytes")):
                    out[name] = self.rate(s1[key], s0[key], 1, ops)
            # kvbench captures its own CPU delta while alive, including the last interval.
            # Never infer it from a vanished PID or reuse a preceding reading.
            cpu = (r.get("sys") or {}).get("client_cpu_s")
            if type(cpu) in (int, float):
                out["client_cpu_us_per_op"] = self.rate(cpu, 0.0, 1e6, ops)
            out["governor_cpu_us_per_op"] = self.rate(cur["governor_cpu_s"], prev["governor_cpu_s"], 1e6, ops)
            n, c = out["server_cpu_us_per_op"], out["client_cpu_us_per_op"]
            if n is not None and c is not None:
                out["combined_cpu_us_per_op"] = n + c
            h0, h1 = prev["host"], cur["host"]
            if h0 is not None and h1 is not None:
                total, wait = h1[0] - h0[0], h1[1] - h0[1]
                if total > 0 and 0 <= wait <= total:
                    out["host_iowait_pct"] = 100.0 * wait / total
        return out


def reconcile(row):
    """A verifiable result, never a universal discovery guarantee."""
    status = {}
    for k in REQUIRED:
        v = row.get(k)
        status[k] = ("VERIFIED" if type(v) in (int, float) and math.isfinite(v)
                     and v >= 0 and (v > 0 if k in ("mean_response_ms",
                                                "server_cpu_us_per_op",
                                                "client_cpu_us_per_op",
                                                "combined_cpu_us_per_op") else True)
                     else "MISSING_OR_INVALID")
    return {"required": len(REQUIRED), "verified": sum(v == "VERIFIED" for v in status.values()),
            "coverage": sum(v == "VERIFIED" for v in status.values()) / len(REQUIRED),
            "fields": status, "semantics": {k: dict(zip(("scope", "unit", "role"), v))
                                            for k, v in SCOPE.items()}}


def regression():
    assert posix_cpu(-1) is None
    s = Sampler(None)
    expected = {k: 1.0 for k in REQUIRED}
    assert reconcile(expected)["coverage"] == 1
    expected["host_iowait_pct"] = None
    assert reconcile(expected)["coverage"] < 1
    expected["host_iowait_pct"] = float("nan")
    assert reconcile(expected)["fields"]["host_iowait_pct"] == "MISSING_OR_INVALID"
    # Unattributed host iowait cannot be presented as Valkey-specific CPU consumption.
    assert SCOPE["host_iowait_pct"][0] == "whole_runner"
    assert SCOPE["disk_write_bytes_per_op"][0] == "valkey_process"
    assert s.observe(5., {"ops_s": 0, "mean_us": 1})["combined_cpu_us_per_op"] is None


if __name__ == "__main__":
    regression()
    print("Valkey process/host telemetry contract: local regression PASS")
