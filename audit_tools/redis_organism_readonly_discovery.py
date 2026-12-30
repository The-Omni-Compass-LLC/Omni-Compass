#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE and source/DISCLOSURES.md.
"""Read-only frozen-engine transfer-discovery of a Redis-protocol organism.

This is a protocol-level inspector, NOT a Dragonfly adapter or a governing
qualification. It uses the SAME commands for Valkey and Dragonfly; it cannot
perform CONFIG SET, scale, writes, commission or make performance claims.
Use it before any target-specific adaptation, and preserve its initial receipt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

INFO_CATEGORIES = {
    "cpu": ("used_cpu_user", "used_cpu_sys", "used_cpu_user_children", "used_cpu_sys_children"),
    "memory": ("used_memory", "used_memory_rss", "maxmemory", "mem_fragmentation_ratio"),
    "operation": ("total_commands_processed", "instantaneous_ops_per_sec", "keyspace_hits", "keyspace_misses"),
    "reliability": ("rejected_connections", "total_error_replies", "evicted_keys"),
    "persistence": ("rdb_last_save_time", "aof_enabled", "rdb_bgsave_in_progress"),
    "replication": ("connected_slaves", "master_repl_offset"),
}
REQUIRED_FAMILIES = (
    "customer_latency", "completed_work", "process_cpu", "client_cpu", "governor_cpu",
    "disk_io", "host_iowait", "memory", "network", "backlog", "correctness",
    "capacity", "restore", "actual_energy", "actual_expenditure",
)
METRIC = re.compile(r"^([A-Za-z_:][A-Za-z0-9_:]*)\s+(?:\{[^}]*\}\s+)?[-+0-9.eE]+(?:\s|$)")


def info_keys(text):
    """Only report measurement NAMES; do not copy user data or credentials."""
    result = set()
    for line in text.splitlines():
        if not line or line.startswith("#") or line.startswith("\r"):
            continue
        if ":" not in line:
            continue
        key, _ = line.split(":", 1)
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key.strip()):
            result.add(key.strip())
    return sorted(result)


def prometheus_names(text):
    result = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name = line.split("{", 1)[0].split(" ", 1)[0]
        if METRIC.match(line) or re.fullmatch(r"[A-Za-z_:][A-Za-z0-9_:]*", name):
            if re.fullmatch(r"[A-Za-z_:][A-Za-z0-9_:]*", name):
                result.add(name)
    return sorted(result)


def run_read_only(host, port, command, timeout=10):
    if not shutil.which("redis-cli"):
        return {"status": "UNAVAILABLE", "reason": "redis_cli_not_installed"}
    # Never pass a password or other secret on the process command line.
    # The isolated nonproduction qualification container must use local access.
    cmd = ["redis-cli", "-h", host, "-p", str(port), "--raw", *command]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNAVAILABLE", "reason": type(exc).__name__}
    if result.returncode or result.stdout.strip().startswith(("ERR ", "NOAUTH", "NOPERM")):
        return {"status": "UNAVAILABLE", "reason": "server_refused_read_only_command"}
    return {"status": "OBSERVED", "text": result.stdout}


def http_metric_names(url):
    if not url:
        return {"status": "NOT_REQUESTED", "names": []}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "text/plain"}),
                                    timeout=10) as response:
            if response.status != 200:
                return {"status": "UNAVAILABLE", "reason": "non_200_response", "names": []}
            data = response.read(2_000_001)
            if len(data) > 2_000_000:
                return {"status": "UNAVAILABLE", "reason": "oversized_metrics", "names": []}
            names = prometheus_names(data.decode("utf-8", errors="replace"))
            return {"status": "OBSERVED" if names else "UNAVAILABLE", "names": names}
    except (urllib.error.URLError, ValueError, TimeoutError, OSError):
        return {"status": "UNAVAILABLE", "reason": "metrics_endpoint_unavailable", "names": []}


def capture(host, port, metrics_url, source_fingerprint):
    commands = [["PING"], ["INFO", "ALL"], ["CONFIG", "GET", "*"], ["COMMAND", "COUNT"]]
    results = {cmd[0] + ("_" + cmd[1] if len(cmd) > 1 else ""): run_read_only(host, port, cmd)
               for cmd in commands}
    info = info_keys(results["INFO_ALL"].get("text", "")) if results["INFO_ALL"]["status"] == "OBSERVED" else []
    config = results["CONFIG_GET"]
    # No CONFIG values are persisted: they can contain sensitive information.
    conf_lines = config.get("text", "").splitlines() if config["status"] == "OBSERVED" else []
    conf_keys = sorted({x.strip() for x in conf_lines[::2] if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", x.strip())})
    prom = http_metric_names(metrics_url)
    observed = {
        "redis_protocol": results["PING"]["status"] == "OBSERVED" and results["PING"].get("text", "").strip() == "PONG",
        "info_keys": info,
        "config_key_names": conf_keys,
        "command_count": results["COMMAND_COUNT"].get("text", "").strip() if results["COMMAND_COUNT"]["status"] == "OBSERVED" else None,
        "prometheus_metric_names": prom["names"],
    }
    fam = {k: sorted(set(v) & set(info)) for k, v in INFO_CATEGORIES.items()}
    return {
        "identity": "external_redis_protocol_organism",
        "stage": "INITIAL_READ_ONLY_TRANSFER_DISCOVERY",
        "engine_fingerprint_reference": source_fingerprint,
        "is_frozen_qualified_engine": False,  # set only from verified Valkey qualification artifact
        "interface_methods": {"redis_protocol": results["PING"]["status"],
                              "info": results["INFO_ALL"]["status"],
                              "config_get": results["CONFIG_GET"]["status"],
                              "command_count": results["COMMAND_COUNT"]["status"],
                              "prometheus": prom["status"]},
        "discovered": observed,
        "discovered_info_families": fam,
        "required_feedback_families": list(REQUIRED_FAMILIES),
        "semantics_verified": False,
        "feedback_connected_to_v28": False,
        "writable_settings_verified": False,
        "bidirectional_commissioning": False,
        "native_restoration_tested": False,
        "governing_executed": False,
        "customer_benchmark_executed": False,
        "actuator_writes": 0,
        "test_class": "read_only_protocol_introspection",
        "transfer_verdict": "NOT_ESTABLISHED",
        "abstention": "NO_AUTHORIZED_ACTUATORS",
        "important": "Discovered telemetry and CONFIG GET values are not proof of a working feedback or writable control path.",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "trigger_sha": os.getenv("GITHUB_SHA"),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=6379)
    p.add_argument("--metrics-url", default="http://127.0.0.1:6379/metrics")
    p.add_argument("--engine-fingerprint", required=True)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        p.error("Initial discovery is limited to an isolated local test organism")
    receipt = capture(args.host, args.port, args.metrics_url, args.engine_fingerprint)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"transfer_verdict": receipt["transfer_verdict"],
                      "interfaces": receipt["interface_methods"],
                      "actuator_writes": 0,
                      "receipt": str(args.output)}))
    # A read-only discovery result may be informative even if the organism is absent.
    # This script deliberately never returns an approval to enable governing.


if __name__ == "__main__":
    main()
