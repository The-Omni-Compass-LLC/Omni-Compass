// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The chip agent: Omni-Compass on one card through the two wires the card already accepts (the clock ceiling and the power
// limit), on top of the card's own firmware, which keeps boosting and protecting the chip. It is the C++ form of
// omni_controller/gpu_compass.py, decision for decision: the same reading of the card and of the workload's response times,
// the same law (the compass law, cpp/src/compass_law.cpp), the same balance point (the edge, cpp/src/edge.cpp), the same
// paired trial before any step below the top (the verdict, cpp/src/verdict.cpp), the same guards, the same writes, the same
// restore, and the same audit records. tests/test_cpp_gpu_agent.py runs the two side by side on one card and checks that
// every decision is the same.
#pragma once
#include <fstream>
#include <memory>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

#include "omniagent/device.hpp"
#include "omniagent/json.hpp"
#include "omniagent/latency.hpp"
#include "omnicompass/compass_law.hpp"
#include "omnicompass/edge.hpp"
#include "omnicompass/verdict.hpp"

namespace omniagent {

// the modes a person sets. off: no authority, nothing read or written. watch: every decision made and recorded, nothing
// written (Python's watch). recommend: watch, and at the end the settings it would have held. auto: decisions written to
// the card (Python's cap).
enum class Mode { off, watch, recommend, autopilot };
Mode parse_mode(const std::string& s);     // off, watch, recommend, auto (or cap, the Python governor's word)
const char* mode_word(Mode m);             // the Python governor's word in the audit: watch or cap

struct Args {
  Mode mode = Mode::watch;
  std::string dial = "max";                // max: the ceiling stays at the top while the card serves; save: the tune-down
  int gpu = 0;
  double interval = 2.0, duration = 0.0;
  std::string audit = "gpu_compass_audit.jsonl";
  std::string kill_file = "/tmp/omni-gpu-kill";
  std::string latency_file;
  double slo_ms = 0.0, latency_window_s = 5.0, race_util = 0.95;
  long learn_samples = 15;
  double floor_w = 0.0, clock_min_share = 0.0, allow = 0.02;
  long verdict_samples = 30, verdict_every = 8, verdict_recheck = 900;
  double up_gain = 0.10;
  std::optional<double> down_gain;
  double lid_headroom = 0.10, min_change_mhz = 15.0, min_change_w = 3.0;
  std::string metrics_file;                // Prometheus text file (node_exporter's textfile collector), rewritten each decision
};

struct WriteFailed : std::runtime_error { using std::runtime_error::runtime_error; };
struct Refused : std::runtime_error { using std::runtime_error::runtime_error; };   // no authority taken at start

class GpuAgent {
 public:
  GpuAgent(const Args& a, std::shared_ptr<Device> dev);   // one device (the driver) shared by every card's agent
  void step();
  bool restore();
  void audit(const JsonObj& rec);
  void recommendation();                   // recommend mode: the settings it would hold now
  bool foreign() const { return foreign_; }
  double start_w() const { return start_; }
  int gpu() const { return g_; }
  Device& device() { return *dev_; }

 private:
  std::pair<std::optional<double>, std::optional<Sense>> position(double util);
  std::vector<double> service_costs();
  void learn(const std::optional<Reading>& r);
  std::pair<std::optional<double>, std::optional<double>> native() const;
  void write_clock(double mhz, const std::string& why);
  void write_limit(double w, const std::string& why);
  void metrics(const std::optional<Reading>& r, std::optional<double> p, double ceiling, double lid, const std::string& who);

  Args a_;
  std::shared_ptr<Device> dev_;
  int g_;
  std::ofstream log_;
  long writes_ = 0, would_writes_ = 0;
  bool foreign_ = false, clock_set_ = false, enforced_ok_ = false, capped_ = false;
  double start_, expect_, top_, floor_w_, c_lo_;
  int c_floor_;
  double ceiling_, written_ceiling_;
  std::vector<double> busy_clk_, busy_draw_;
  double prof_down_, prof_center_ = 0.4, prof_floor_ = 1.0;
  omnicompass::Verdict verdict_;
  std::optional<double> svc_t_;
  omnicompass::CompassLaw brain_;
  omnicompass::Edge edge_;
  double last_ceiling_ = 0.0, last_lid_ = 0.0;
};

}  // namespace omniagent
