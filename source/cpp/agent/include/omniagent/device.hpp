// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The card, as the agent reads and writes it. Two ways in, the same answers:
//   nvml   NVIDIA's own driver library (libnvidia-ml.so.1, loaded at run time; nothing to install beyond the driver)
//   smi    the nvidia-smi program, exactly as omni_controller/gpu_governor.py calls it (the Python governor's own path)
// Every reading and every write the Python governor makes has its call here, field for field.
#pragma once
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace omniagent {

// what omni_controller/gpu_governor.py query() returns for one card
struct Reading {
  double draw{}, temp{}, util{}, limit{}, min{}, clock_mhz{}, enforced{};
};

struct CmdResult {
  int rc{};
  std::string err;   // the driver's own words, at most 300 characters
};

// the fields snapshot() records before any write (omni_controller/gpu_governor.py SNAPSHOT)
inline const std::vector<std::string> SNAPSHOT_FIELDS = {"power.limit", "enforced.power.limit", "power.default_limit",
                                                         "power.min_limit", "power.max_limit", "persistence_mode",
                                                         "power.management"};
// the thermal and hardware slowdown bits of the clock-limit reasons (omni_controller/gpu_governor.py HEAT_BITS)
inline constexpr unsigned long long HEAT_BITS = 0x8ULL | 0x20ULL | 0x40ULL | 0x80ULL;
bool slowed(const std::optional<std::string>& reason);

class Device {
 public:
  virtual ~Device() = default;
  virtual std::string name() const = 0;
  virtual int count() = 0;                                             // cards the driver lists (0: none readable)
  virtual std::optional<Reading> query(int g, bool enforced) = 0;      // nullopt: the card cannot be read
  virtual std::map<std::string, std::string> snapshot(int g) = 0;      // field -> value, "unsupported" where refused
  virtual std::optional<std::string> throttle(int g) = 0;              // the clock-limit reasons, a hex mask
  virtual std::optional<double> top_clock(int g) = 0;                  // clocks.max.sm
  virtual std::optional<double> default_limit(int g) = 0;              // power.default_limit
  virtual int min_clock(int g) = 0;                                    // lowest supported graphics clock; 300 if unknown
  virtual CmdResult lock_clocks(int g, int lo_mhz, int hi_mhz) = 0;    // nvidia-smi -lgc LO,HI
  virtual CmdResult reset_clocks(int g) = 0;                           // nvidia-smi -rgc
  virtual CmdResult set_limit(int g, int watts) = 0;                   // nvidia-smi -pl W
  // the commands that put the card back if this process dies without doing it (the watchdog runs them)
  virtual std::vector<std::vector<std::string>> restore_commands(int g, double start_w) = 0;
};

std::unique_ptr<Device> make_smi_device(const std::string& smi);
std::unique_ptr<Device> make_nvml_device(std::string* why);   // nullptr (and why) when the driver library is not there

}  // namespace omniagent
