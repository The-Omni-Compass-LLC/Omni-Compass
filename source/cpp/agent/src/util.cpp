// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
#include "omniagent/util.hpp"

#include <cctype>
#include <cerrno>
#include <chrono>
#include <cstdlib>

namespace omniagent {

std::string py_strip(const std::string& s) {
  size_t a = 0, b = s.size();
  while (a < b && std::isspace(static_cast<unsigned char>(s[a]))) ++a;
  while (b > a && std::isspace(static_cast<unsigned char>(s[b - 1]))) --b;
  return s.substr(a, b - a);
}

std::vector<std::string> py_splitlines(const std::string& s) {
  std::vector<std::string> v;
  size_t a = 0;
  for (size_t i = 0; i < s.size(); ++i) {
    if (s[i] == '\n' || s[i] == '\r') {
      v.push_back(s.substr(a, i - a));
      if (s[i] == '\r' && i + 1 < s.size() && s[i + 1] == '\n') ++i;
      a = i + 1;
    }
  }
  if (a < s.size()) v.push_back(s.substr(a));
  return v;
}

std::optional<double> py_float(const std::string& raw) {
  std::string s = py_strip(raw);
  if (s.empty()) return std::nullopt;
  for (char c : s) if (c == 'x' || c == 'X') return std::nullopt;     // Python's float() takes no hexadecimal
  errno = 0;
  char* end = nullptr;
  double v = std::strtod(s.c_str(), &end);
  if (end != s.c_str() + s.size()) return std::nullopt;
  return v;
}

std::optional<long long> py_int(const std::string& raw) {
  std::string s = py_strip(raw);
  if (s.empty()) return std::nullopt;
  size_t i = (s[0] == '+' || s[0] == '-') ? 1 : 0;
  if (i == s.size()) return std::nullopt;
  for (size_t k = i; k < s.size(); ++k) if (!std::isdigit(static_cast<unsigned char>(s[k])) && s[k] != '_') return std::nullopt;
  std::string d;
  for (char c : s) if (c != '_') d += c;
  return std::strtoll(d.c_str(), nullptr, 10);
}

double now_s() {
  return std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count();
}

}  // namespace omniagent
