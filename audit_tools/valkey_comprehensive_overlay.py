#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see source/LICENSE, source/NOTICE, source/DISCLOSURES.md.
"""Strict candidate-only source realization, *after* the two preserved overlays.

No change is made to the sealed V28 manifest. The live benchmark stores
git diff, post-overlay hashes and complete wiring disclosures. If upstream
code changes unexpectedly, this installer REFUSES to alter it.
"""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("mean_response_ms", "server_cpu_us_per_op", "client_cpu_us_per_op",
            "combined_cpu_us_per_op", "disk_read_bytes_per_op",
            "disk_write_bytes_per_op", "host_iowait_pct", "backlog")
POSITIVE = ("mean_response_ms", "server_cpu_us_per_op",
            "client_cpu_us_per_op", "combined_cpu_us_per_op")
SCOPED_OBJECTIVES = ("mean_response_ms", "combined_cpu_us_per_op",
                     "disk_read_bytes_per_op", "disk_write_bytes_per_op")


def change(path, old, new):
    p = ROOT / path
    source = p.read_text()
    if source.count(old) != 1:
        raise RuntimeError(f"Refusing ambiguous/unexpected code at {path}: anchor count {source.count(old)}")
    p.write_text(source.replace(old, new, 1))


# Python's existing whole-body A/B/A interval judgement is retained without changed tolerances.
# Add attributable measurements as additional body costs, with no double count of CPU.
p = "source/omni_v28/brain.py"
anchor = '            cost["~tail_complete"] = float(bool(s.get("tail_required")) and complete_latency(cost))\n'
addition = '''            # Comprehensive Valkey feedback must be present for *every* active wire.
            # The recorded server + client components are visible, but combined CPU
            # is the single CPU objective (no triple-counting an improvement).
            required = ("mean_response_ms", "server_cpu_us_per_op",
                        "client_cpu_us_per_op", "combined_cpu_us_per_op",
                        "disk_read_bytes_per_op", "disk_write_bytes_per_op",
                        "host_iowait_pct", "backlog")
            positive = ("mean_response_ms", "server_cpu_us_per_op",
                        "client_cpu_us_per_op", "combined_cpu_us_per_op")
            complete = s.get("feedback_required") == 1
            for key in required:
                v = s.get(key)
                valid = (type(v) in (int, float) and math.isfinite(v) and
                         (v > 0 if key in positive else v >= 0))
                if not valid:
                    complete = False
                else:
                    cost["~observed_" + key] = float(v)
            cost["~tail_complete"] = float(bool(cost["~tail_complete"]) and complete)
            if complete:
                cost["speed_mean"] = float(s["mean_response_ms"])
                cost["cpu_combined"] = float(s["combined_cpu_us_per_op"])
                cost["disk_read_per_op"] = float(s["disk_read_bytes_per_op"]) + 1e-6
                cost["disk_write_per_op"] = float(s["disk_write_bytes_per_op"]) + 1e-6
                # Host iowait is whole-runner scope, NOT an app-attributed cost.
                # It remains a required safety/context signal, not a claimed gain.
'''
change(p, anchor, anchor + addition)

# Convert the same candidate feed columns to Python's typed brain sense input.
p = "source/tools/govern_v28.py"
anchor = '            out.append(tick)\n        return out\n'
addition = '''            if r.get("feedback_required") == "1":
                tick["feedback_required"] = 1
                for k in ("mean_response_ms", "server_cpu_us_per_op",
                          "client_cpu_us_per_op", "combined_cpu_us_per_op",
                          "disk_read_bytes_per_op", "disk_write_bytes_per_op",
                          "host_iowait_pct", "backlog", "valkey_rss_bytes",
                          "governor_cpu_us_per_op"):
                    try:
                        value = float(r[k])
                        if math.isfinite(value) and value >= 0:
                            tick[k] = value
                    except (KeyError, ValueError, TypeError):
                        pass
'''
change(p, anchor, addition + anchor)

# Same cost objects, validation and guard behavior for the C++ twin.
p = "source/cpp/v28/brain.hpp"
anchor = '      cost["~tail_complete"] = complete && num(s.get("tail_required")) != 0.0 && complete_latency(cost) ? 1.0 : 0.0;\n'
addition = '''      // The wire identity, not the caller, makes the feedback mandatory.
      bool all_feedback = num(s.get("feedback_required")) == 1.0;
      for (auto key : {"mean_response_ms", "server_cpu_us_per_op",
                        "client_cpu_us_per_op", "combined_cpu_us_per_op",
                        "disk_read_bytes_per_op", "disk_write_bytes_per_op",
                        "host_iowait_pct", "backlog"}) {
        const J* v = s.get(key);
        bool positive = std::string(key) == "mean_response_ms" || std::string(key) == "server_cpu_us_per_op" ||
            std::string(key) == "client_cpu_us_per_op" || std::string(key) == "combined_cpu_us_per_op";
        double d = num(v);
        bool valid = v && (v->t == J::INT || v->t == J::DBL) && std::isfinite(d) &&
                     (positive ? d > 0.0 : d >= 0.0);
        if (!valid) all_feedback = false;
        else cost["~observed_" + std::string(key)] = d;
      }
      if (!all_feedback) cost["~tail_complete"] = 0.0;
      else {
        cost["speed_mean"] = num(s.get("mean_response_ms"));
        cost["cpu_combined"] = num(s.get("combined_cpu_us_per_op"));
        cost["disk_read_per_op"] = num(s.get("disk_read_bytes_per_op")) + 1e-6;
        cost["disk_write_per_op"] = num(s.get("disk_write_bytes_per_op")) + 1e-6;
        // Whole-runner iowait is received and required, not falsely attributed.
      }
'''
change(p, anchor, anchor + addition)

# Add typed CSV -> JSON to the C++ executor as the Python twin already does.
p = "source/cpp/v28/omni_wire.cpp"
anchor = '      s.o->emplace_back("parts", ps);\n      out.push_back(s);\n'
addition = '''      if (r["feedback_required"] == "1") {
        s.o->emplace_back("feedback_required", int_j(1));
        for (auto k : {"mean_response_ms", "server_cpu_us_per_op",
                        "client_cpu_us_per_op", "combined_cpu_us_per_op",
                        "disk_read_bytes_per_op", "disk_write_bytes_per_op",
                        "host_iowait_pct", "backlog",
                        "valkey_rss_bytes", "governor_cpu_us_per_op"}) {
          try {
            size_t consumed = 0; double value = std::stod(r[k], &consumed);
            if (consumed == r[k].size() && std::isfinite(value) && value >= 0.0)
              s.o->emplace_back(k, num_j(value));
          } catch (const std::exception&) { /* missing: the brain refuses active control */ }
        }
      }
'''
change(p, anchor, '      s.o->emplace_back("parts", ps);\n' + addition + '      out.push_back(s);\n')

changed = ("source/omni_v28/brain.py", "source/tools/govern_v28.py",
           "source/cpp/v28/brain.hpp", "source/cpp/v28/omni_wire.cpp")
receipt = {"candidate": "unreleased-v28-valkey-comprehensive-feedback",
           "base_version": "omni-v28", "required": list(REQUIRED),
           "objective": list(SCOPED_OBJECTIVES),
           "host_iowait": "required context only; whole-runner metric, not Valkey-attributed",
           "sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                      for name in changed},
           "sealed_v28_manifest_unchanged": True}
out = ROOT / "valkey-evidence" / "COMPREHENSIVE_OVERLAY.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt, indent=2))
