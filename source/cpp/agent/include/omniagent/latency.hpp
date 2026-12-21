// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The workload's own response times, read from its probe file (elapsed_seconds,latency_ms,ok[,service_ms]) exactly as
// omni_controller/muscles.py latency_sense and latency_window read it, with the same integrity rule: blind when the newest
// sample is older than two windows or the window holds no successful request.
#pragma once
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace omniagent {

using CsvRow = std::map<std::string, std::string>;
std::optional<std::vector<CsvRow>> read_csv(const std::string& path);   // csv.DictReader; nullopt where open() fails

struct Sense { double p95; long ok, fail; double age_s; bool blind; };
Sense latency_sense(const std::string& path, double window_s, std::optional<double> now = std::nullopt);
struct Window { std::vector<double> ms; bool blind; };
Window latency_window(const std::string& path, double window_s, std::optional<double> now = std::nullopt);

}  // namespace omniagent
