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

# The Valkey bridge flushes its one application row BEFORE committing the tick.
# Consume that committed row now, rather than waiting an extra five seconds.
# Legacy multi-app feeds keep the original next-tick barrier.
change("source/tools/govern_v28.py",
       '        while len(self.rows) >= 2:\n',
       '''        if self.rows and self.rows[0].get("feedback_required") == "1":
            self.off_a, self.head_a, late = self._read(self.apps, self.off_a, self.head_a)
            for r in late:
                self.app_rows.setdefault(r["t"], []).append(r)
        while self.rows and (len(self.rows) >= 2 or self.rows[0].get("feedback_required") == "1"):
''')
change("source/tools/govern_v28.py",
       '            if r.get("feedback_required") == "1":\n                tick["feedback_required"] = 1\n',
       '''            if r.get("feedback_required") == "1":
                # A committed tick without exactly its Valkey app row is invalid.
                tick["feedback_required"] = int(len(apps) == 1 and apps[0].get("app") == "valkey")
''')
change("source/cpp/v28/omni_wire.cpp",
       '    while (rows.size() >= 2) {',
       '''    if (!rows.empty() && rows.front()["feedback_required"] == "1")
      for (auto& r : read(apps, off_a, head_a)) app_rows[r["t"]].push_back(r);
    while (!rows.empty() && (rows.size() >= 2 || rows.front()["feedback_required"] == "1")) {''')
change("source/cpp/v28/omni_wire.cpp",
       '        s.o->emplace_back("feedback_required", int_j(1));',
       '        s.o->emplace_back("feedback_required", int_j(as.size() == 1 && as.front()["app"] == "valkey"));')

# Valkey only: guard the reversible probe even during settling. A stop cannot
# approve a move. The unchanged A/B/A judge still decides every surviving trial.
pyfile = "source/omni_v28/brain.py"
cppfile = "source/cpp/v28/brain.hpp"
anchor = '        if t < tr["t0"] + tr["settle"]:\n'
change(pyfile, anchor, '''        if (tr["phase"] == "B" and tr["side"] == "give-back" and len(tr["m"]) == 1
                and tr["m"][0][1] == 0 and self.ms[tr["m"][0][0]]["id"] == "V28-0498"
                and "cpu_combined" in cost):
            # Ignore the transition reading and one complete settling sample.
            if t > tr["t0"] + P["tick_s"]:
                recent = tr.setdefault("protect", [])
                recent.append(cost)
                if len(recent) == 12:
                    left, right = recent[:6], recent[6:]
                    tr["protect"] = right
                    useful = False
                    cause = ""
                    for key in ("speed", "speed_mean", "tail_p99", "tail_p999", "tail_p9999", "cpu_combined"):
                        def avg(rows):
                            return sum(row[key] for row in rows) / len(rows)
                        base = avg(tr["A1"])
                        x, y = avg(left), avg(right)
                        if min(x, y) > base * (1.0 + P["allow"]):
                            cause = "latency_guard_" + key
                            break
                        if key in ("speed", "speed_mean", "cpu_combined") and (x + y) / 2 < base * (1.0 - P["tol"]):
                            useful = True
                    # Maximum is an extreme, not an average of the per-tick maxima.
                    # Use the final judge's existing no-observed-maximum-loss rule
                    # on two consecutive windows before ending a reversible probe.
                    base_max = max(row["tail_max"] for row in tr["A1"])
                    if not cause and min(max(row["tail_max"] for row in left),
                                         max(row["tail_max"] for row in right)) > base_max:
                        cause = "latency_guard_tail_max"
                    if cause or not useful:
                        i, _, target, _ = tr["m"][0]
                        self.refused[(i, target)] = t + P["recheck_s"]
                        self._end(t, write, events, cause or "latency_guard_no_response")
                        return
''' + anchor)
anchor = '  std::vector<Cost> batch, A1, B, A2;'
change(cppfile, anchor, anchor + '\n  std::vector<Cost> protect;')
anchor = '    if (t < tr.t0 + tr.settle) return;'
change(cppfile, anchor, '''    if (tr.phase == "B" && tr.side == "give-back" && tr.m.size() == 1 &&
        tr.m[0].d0 == 0 && ms[tr.m[0].i].id == "V28-0498" && cost.count("cpu_combined") &&
        t > tr.t0 + P.tick_s) {
      tr.protect.push_back(cost);
      if (tr.protect.size() == 12) {
        bool useful = false;
        std::string cause;
        for (const std::string key : {"speed", "speed_mean", "tail_p99", "tail_p999", "tail_p9999", "cpu_combined"}) {
          double base = 0, x = 0, y = 0;
          for (const auto& row : tr.A1) base += row.at(key);
          base /= tr.A1.size();
          for (int i = 0; i < 6; ++i) {
            x += tr.protect[i].at(key);
            y += tr.protect[i+6].at(key);
          }
          x /= 6; y /= 6;
          if (std::min(x,y) > base * (1.0 + P.allow)) {
            cause = "latency_guard_" + key;
            break;
          }
          if ((key == "speed" || key == "speed_mean" || key == "cpu_combined") &&
              (x+y)/2 < base * (1.0 - P.tol)) useful = true;
        }
        double base_max = 0, x_max = 0, y_max = 0;
        for (const auto& row : tr.A1) base_max = std::max(base_max, row.at("tail_max"));
        for (int i = 0; i < 6; ++i) {
          x_max = std::max(x_max, tr.protect[i].at("tail_max"));
          y_max = std::max(y_max, tr.protect[i+6].at("tail_max"));
        }
        if (cause.empty() && std::min(x_max,y_max) > base_max)
          cause = "latency_guard_tail_max";
        tr.protect.erase(tr.protect.begin(), tr.protect.begin()+6);
        if (!cause.empty() || !useful) {
          refused[{tr.m[0].i, tr.m[0].d1}] = t + P.recheck_s;
          end_trial(t, write, events, cause.empty() ? "latency_guard_no_response" : cause);
          return;
        }
      }
    }
''' + anchor)

# Optional input normalization only. Keep original SLO pressure, safety vetoes,
# raw costs and judgement unchanged. Never fit this reference to scored data.
change(pyfile, '        bare = slo / 10.0', '''        bare = slo / 10.0
        ref = self.P.get("latency_reference_ms", 0.0)''')
change(pyfile, '        pos = max(pos, min(2.0, pending', '''        if ref > 0 and p95 > 0:
            pos = max(pos, p95 / (p95 + ref))
        pos = max(pos, min(2.0, pending''')
change(cppfile, '  double slo_ms = 500.0,', '''  double latency_reference_ms = 0.0;
  double slo_ms = 500.0,''')
change(cppfile, '      {"slo_ms", &o.slo_ms},', '''      {"latency_reference_ms", &o.latency_reference_ms},
      {"slo_ms", &o.slo_ms},''')
change(cppfile, '    double pos = std::max(0.0, (p95 - bare) / (slo - bare));',
       '''    double pos = std::max(0.0, (p95 - bare) / (slo - bare));
    if (P.latency_reference_ms > 0 && p95 > 0)
      pos = std::max(pos, p95 / (p95 + P.latency_reference_ms));''')
# Give the opposite direction the same early rollback protection.
change(pyfile, 'tr["side"] == "give-back" and len(tr["m"]) == 1',
       'tr["side"] in ("give-back", "spend") and len(tr["m"]) == 1')
change(cppfile, 'tr.side == "give-back" && tr.m.size() == 1',
       '(tr.side == "give-back" || tr.side == "spend") && tr.m.size() == 1')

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
