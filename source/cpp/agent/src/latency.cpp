// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// C++ twin of omni_controller/muscles.py latency_sense and latency_window. Every line here has its Python line.
#include "omniagent/latency.hpp"

#include <sys/stat.h>

#include <algorithm>
#include <cmath>
#include <fstream>
#include <limits>
#include <sstream>

#include "omniagent/util.hpp"

namespace omniagent {

namespace {

std::vector<std::string> fields(const std::string& line) {
  std::vector<std::string> v;
  std::string cur;
  bool q = false;
  for (size_t i = 0; i < line.size(); ++i) {
    char c = line[i];
    if (q) {
      if (c == '"' && i + 1 < line.size() && line[i + 1] == '"') { cur += '"'; ++i; }
      else if (c == '"') q = false;
      else cur += c;
    } else if (c == '"') {
      q = true;
    } else if (c == ',') {
      v.push_back(cur); cur.clear();
    } else {
      cur += c;
    }
  }
  v.push_back(cur);
  return v;
}

std::optional<double> mtime(const std::string& path) {
  struct stat st {};
  if (stat(path.c_str(), &st) != 0) return std::nullopt;
  return static_cast<double>(st.st_mtim.tv_sec) + static_cast<double>(st.st_mtim.tv_nsec) / 1e9;
}

double num(const CsvRow& r, const std::string& k) {
  auto it = r.find(k);
  auto v = it == r.end() ? std::nullopt : py_float(it->second);
  return v ? *v : std::numeric_limits<double>::quiet_NaN();
}

bool is_ok(const CsvRow& r) {
  auto it = r.find("ok");
  return it != r.end() && it->second == "1";
}

}  // namespace

std::optional<std::vector<CsvRow>> read_csv(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  if (!in) return std::nullopt;
  std::stringstream ss;
  ss << in.rdbuf();
  std::vector<std::string> lines;
  std::string text = ss.str(), cur;
  for (size_t i = 0; i < text.size(); ++i) {
    if (text[i] == '\n') { if (!cur.empty() && cur.back() == '\r') cur.pop_back(); lines.push_back(cur); cur.clear(); }
    else cur += text[i];
  }
  if (!cur.empty()) { if (cur.back() == '\r') cur.pop_back(); lines.push_back(cur); }
  std::vector<CsvRow> rows;
  std::vector<std::string> head;
  bool have_head = false;
  for (const auto& l : lines) {
    if (l.empty()) continue;                       // csv.DictReader skips empty rows
    auto f = fields(l);
    if (!have_head) { head = f; have_head = true; continue; }
    CsvRow r;
    for (size_t i = 0; i < head.size() && i < f.size(); ++i) r[head[i]] = f[i];
    rows.push_back(std::move(r));
  }
  return rows;
}

Sense latency_sense(const std::string& path, double window_s, std::optional<double> now) {
  const double inf = std::numeric_limits<double>::infinity(), nan = std::numeric_limits<double>::quiet_NaN();
  auto mt = mtime(path);
  auto rows = read_csv(path);
  if (!mt || !rows) return {nan, 0, 0, inf, true};
  const double age = (now ? *now : now_s()) - *mt;
  if (rows->empty()) return {nan, 0, 0, age, true};
  const double t_end = num(rows->back(), "elapsed_seconds");
  std::vector<double> ms;
  long fails = 0;
  for (const auto& r : *rows) {
    if (!(num(r, "elapsed_seconds") >= t_end - window_s)) continue;
    if (is_ok(r)) ms.push_back(num(r, "latency_ms"));
    else ++fails;
  }
  std::sort(ms.begin(), ms.end());
  const double p95 = ms.empty() ? nan : ms[std::min(ms.size() - 1, static_cast<size_t>(0.95 * static_cast<double>(ms.size())))];
  return {p95, static_cast<long>(ms.size()), fails, age, age > 2.0 * window_s || ms.empty()};
}

Window latency_window(const std::string& path, double window_s, std::optional<double> now) {
  auto mt = mtime(path);
  auto rows = read_csv(path);
  if (!mt || !rows) return {{}, true};
  const double age = (now ? *now : now_s()) - *mt;
  if (rows->empty()) return {{}, true};
  const double t_end = num(rows->back(), "elapsed_seconds");
  std::vector<double> ms;
  for (const auto& r : *rows)
    if (is_ok(r) && num(r, "elapsed_seconds") >= t_end - window_s) ms.push_back(num(r, "latency_ms"));
  return {ms, age > 2.0 * window_s || ms.empty()};
}

}  // namespace omniagent
