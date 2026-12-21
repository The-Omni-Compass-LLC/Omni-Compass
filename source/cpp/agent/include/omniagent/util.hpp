// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// Python's own small rules, so the agent reads text and rounds numbers exactly as the Python governor does.
#pragma once
#include <cmath>
#include <optional>
#include <string>
#include <vector>

namespace omniagent {

std::string py_strip(const std::string& s);                      // str.strip()
std::vector<std::string> py_splitlines(const std::string& s);    // str.splitlines()
std::optional<double> py_float(const std::string& s);            // float(s), nullopt where Python raises ValueError
std::optional<long long> py_int(const std::string& s);           // int(s)
inline double py_round0(double x) { return std::nearbyint(x); }  // round(x): to the nearest, halves to even
double now_s();                                                  // time.time()

}  // namespace omniagent
