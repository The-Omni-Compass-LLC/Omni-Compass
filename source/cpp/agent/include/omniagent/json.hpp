// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The agent's audit and registry records: a JSON value with its keys kept in the order written, as Python's json.dumps
// writes a dict. Floats are written shortest round-trip (Python's repr), NaN as NaN and infinities as Infinity.
#pragma once
#include <cstdint>
#include <initializer_list>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <variant>
#include <vector>

namespace omniagent {

struct Json;
using JsonObj = std::vector<std::pair<std::string, Json>>;
using JsonArr = std::vector<Json>;

struct Json {
  std::variant<std::nullptr_t, bool, long long, double, std::string, std::shared_ptr<JsonArr>, std::shared_ptr<JsonObj>> v;
  Json() : v(nullptr) {}
  Json(std::nullptr_t) : v(nullptr) {}
  Json(bool b) : v(b) {}
  Json(int i) : v(static_cast<long long>(i)) {}
  Json(long i) : v(static_cast<long long>(i)) {}
  Json(long long i) : v(i) {}
  Json(double d) : v(d) {}
  Json(const char* s) : v(std::string(s)) {}
  Json(std::string s) : v(std::move(s)) {}
  Json(JsonArr a) : v(std::make_shared<JsonArr>(std::move(a))) {}
  Json(JsonObj o) : v(std::make_shared<JsonObj>(std::move(o))) {}
  static Json obj(std::initializer_list<std::pair<std::string, Json>> kv) { return Json(JsonObj(kv)); }
  static Json arr(std::initializer_list<Json> xs) { return Json(JsonArr(xs)); }
  static Json opt(const std::optional<double>& d) { return d ? Json(*d) : Json(); }
  static Json strings(const std::vector<std::string>& xs) {
    JsonArr a;
    for (const auto& s : xs) a.emplace_back(s);
    return Json(std::move(a));
  }
  std::string dump() const;
};

std::string json_number(double d);      // a float as Python's repr writes it in JSON
std::string json_string(const std::string& s);

}  // namespace omniagent
