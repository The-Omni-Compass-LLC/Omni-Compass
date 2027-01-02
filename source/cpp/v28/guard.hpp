// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The omni-v28 guard, C++ twin of omni_v28/guard.py: the arming token (HMAC-SHA256, its cluster, its expiry, never twice),
// the executor's own limits on every write, the hash-chained and signed audit file, the sanity of a reading, and the seal
// of the tables against the release's fingerprint. Off is always allowed and needs nothing; on, and every write, need proof.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include "jsonv28.hpp"
#include "sha256.hpp"

namespace omniv28 {
namespace guard {

inline const char* PREFIX = "omni-v28-arm";
inline const char* VERSION = "v1";
constexpr long long MAX_ARM_S = 24LL * 3600;
inline const std::string GENESIS(64, '0');

inline std::string unhex(const std::string& h) {
  std::string out;
  for (size_t i = 0; i + 1 < h.size(); i += 2) out.push_back(static_cast<char>(std::stoi(h.substr(i, 2), nullptr, 16)));
  return out;
}

// HMAC-SHA256 (RFC 2104), hex, on the repository's own SHA-256
inline std::string hmac_hex(const std::string& key_in, const std::string& msg) {
  std::string key = key_in.size() > 64 ? unhex(sha256_hex(key_in)) : key_in;
  key.resize(64, '\0');
  std::string ipad(64, '\0'), opad(64, '\0');
  for (int i = 0; i < 64; ++i) { ipad[i] = static_cast<char>(key[i] ^ 0x36); opad[i] = static_cast<char>(key[i] ^ 0x5c); }
  return sha256_hex(opad + unhex(sha256_hex(ipad + msg)));
}

// constant-time comparison of two hex strings
inline bool same_digest(const std::string& a, const std::string& b) {
  if (a.size() != b.size()) return false;
  unsigned char d = 0;
  for (size_t i = 0; i < a.size(); ++i) d |= static_cast<unsigned char>(a[i] ^ b[i]);
  return d == 0;
}

inline std::vector<std::string> split(const std::string& s, char c) {
  std::vector<std::string> out;
  std::string cur;
  for (char ch : s) { if (ch == c) { out.push_back(cur); cur.clear(); } else cur.push_back(ch); }
  out.push_back(cur);
  return out;
}

inline std::string strip(const std::string& s) {
  size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
  return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}

inline std::string issue(const std::string& key, const std::string& cluster, long long not_after, const std::string& nonce) {
  std::string body = std::string(PREFIX) + ":" + VERSION + ":" + cluster + ":auto:" + std::to_string(not_after) + ":" + nonce;
  return body + ":" + hmac_hex(key, body);
}

// {true, nonce} for a token this governor may act on now; {false, why} otherwise (omni_v28/guard.py verify)
inline std::pair<bool, std::string> verify(const std::string& token, const std::string& key, const std::string& cluster,
                                           double now, const std::set<std::string>& used) {
  auto p = split(strip(token), ':');
  if (p.size() != 7 || p[0] != PREFIX) return {false, "not an arming token"};
  if (p[1] != VERSION) return {false, "version '" + p[1] + "' is not 'v1'"};
  std::string body = p[0] + ":" + p[1] + ":" + p[2] + ":" + p[3] + ":" + p[4] + ":" + p[5];
  if (!same_digest(p[6], hmac_hex(key, body))) return {false, "its signature is not the operator's key's"};
  if (p[2] != cluster) return {false, "issued for the cluster '" + p[2] + "', not '" + cluster + "'"};
  if (p[3] != "auto") return {false, "it arms '" + p[3] + "', not auto"};
  if (p[4].empty() || p[4].find_first_not_of("0123456789") != std::string::npos) return {false, "its expiry is not a time"};
  long long t = std::stoll(p[4]);
  if (t <= now) return {false, "it has expired"};
  if (t - now > MAX_ARM_S) return {false, "it reaches more than 24 hours ahead"};
  if (p[5].size() < 16 || p[5].find_first_not_of("0123456789abcdef") != std::string::npos)
    return {false, "its nonce is not 16 or more hex digits"};
  if (used.count(p[5])) return {false, "it was already used once"};
  return {true, p[5]};
}

// a reading the body can show ("") or why not (omni_v28/guard.py sane_tick); values as their text
inline std::string sane_tick(const std::vector<std::pair<std::string, std::string>>& tick) {
  std::map<std::string, double> v;
  for (auto& [k, s] : tick) {
    if (k == "t") continue;
    char* end = nullptr;
    std::string t = strip(s);
    double x = std::strtod(t.c_str(), &end);
    if (t.empty() || end != t.c_str() + t.size()) return k + " is not a number";
    if (!std::isfinite(x)) return k + " is not finite";
    v[k] = x;
  }
  for (const char* k : {"p95_ms", "alloc_m", "use_m", "power_w", "price_h", "work", "work_check", "nodes", "schedulable", "pending",
                        "pods", "writes", "jobs"})
    if (v.count(k) && v[k] < 0) return std::string(k) + " is negative";
  if (v.count("fail") && !(v["fail"] >= 0.0 && v["fail"] <= 1.0)) return "the failed share is outside 0..1";
  if (v.count("p95_ms") && v["p95_ms"] > 600000) return "a response time past ten minutes";
  if (v.count("schedulable") && v.count("nodes") && v["schedulable"] > v["nodes"]) return "more schedulable machines than machines";
  // two meters of the same work (eighteenth stamp): a gap past a tenth between them refuses the reading
  if (v.count("work") && v.count("work_check")) {
    double top = std::max(std::fabs(v["work"]), std::fabs(v["work_check"]));
    if (top > 0.0 && std::fabs(v["work"] - v["work_check"]) > 0.10 * top) return "two meters of work disagree";
  }
  return "";
}

// the audit file: one JSON line a record holding the SHA-256 of the line before it, a tab, its HMAC-SHA256 ("-" no key)
struct Chain {
  std::string path, key, prev = GENESIS;
  Chain(const std::string& p, const std::string& k) : path(p), key(k) {
    std::ifstream f(path);
    std::string line, last;
    while (std::getline(f, line)) if (!line.empty()) last = line;
    if (!last.empty()) prev = sha256_hex(last);
  }
  // body: a JSON object without its closing brace's last field; "prev" is added here
  std::string append(const std::string& fields_json_without_braces) {
    std::string body = "{" + fields_json_without_braces + (fields_json_without_braces.empty() ? "" : ",") +
                       "\"prev\":\"" + prev + "\"}";
    std::string line = body + "\t" + (key.empty() ? std::string("-") : hmac_hex(key, body));
    std::ofstream(path, std::ios::app) << line << "\n";
    prev = sha256_hex(line);
    return line;
  }
};

// {true, lines, ""} or {false, first bad line, why} (omni_v28/guard.py verify_chain); either twin's file
struct ChainCheck { bool ok; long long line; std::string why; };
inline ChainCheck verify_chain(const std::string& path, const std::string& key, bool keyed) {
  std::ifstream f(path);
  std::string line, prev = GENESIS;
  long long n = 0;
  while (std::getline(f, line)) {
    ++n;
    size_t tab = line.rfind('\t');
    if (tab == std::string::npos) return {false, n, "no signature field"};
    std::string body = line.substr(0, tab), sig = line.substr(tab + 1);
    J rec;
    try { rec = parse(body); } catch (...) { return {false, n, "not a record"}; }
    const J* pv = rec.get("prev");
    if (!pv || pv->t != J::STR || pv->s != prev) return {false, n, "it does not hold the hash of the line before it"};
    if (keyed && !same_digest(sig, hmac_hex(key, body))) return {false, n, "its signature is not the key's"};
    prev = sha256_hex(line);
  }
  return {true, n, ""};
}

// the executor's own check of every write, apart from the brain (omni_v28/guard.py Limits)
struct Limits {
  int writes_per_min = 30, trip_after = 3, refusals = 0;
  size_t max_off = 1;
  std::vector<double> times;
  std::set<std::string> off;
  Limits(size_t muscles, int wpm = 30, double share = 0.5, int trip = 3)
      : writes_per_min(wpm), trip_after(trip), max_off(std::max<size_t>(1, static_cast<size_t>(muscles * share))) {}
  static bool num(const std::string& s, double& x) {
    std::string t = strip(s);
    while (!t.empty() && std::string("smhKMGTiB%").find(t.back()) != std::string::npos) t.pop_back();
    t = strip(t);
    char* end = nullptr;
    x = std::strtod(t.c_str(), &end);
    return !t.empty() && end == t.c_str() + t.size() && std::isfinite(x);
  }
  std::string check(double now, const std::string& muscle, int depth, const std::string& value, const std::string& low,
                    const std::string& high, bool commissioned, const std::set<std::string>& barred) {
    std::string why;
    std::string dir = depth > 0 ? "more" : depth < 0 ? "less" : "";
    double x, lo, hi;
    if (!commissioned) why = "the muscle was not commissioned";
    else if (!dir.empty() && barred.count(dir)) why = "toward " + dir + " is barred by commissioning";
    else if (num(value, x) && num(low, lo) && num(high, hi) && !(std::min(lo, hi) <= x && x <= std::max(lo, hi)))
      why = "the value " + value + " is outside the safe range " + low + ".." + high;
    if (why.empty() && depth != 0) {
      std::vector<double> keep;
      for (double t : times) if (now - t < 60.0) keep.push_back(t);
      times = keep;
      if (static_cast<int>(times.size()) >= writes_per_min) why = "more than " + std::to_string(writes_per_min) + " writes a minute";
      else if (!off.count(muscle) && off.size() >= max_off)
        why = "more than " + std::to_string(max_off) + " muscles away from native at once";
    }
    if (!why.empty()) { ++refusals; return why; }
    if (depth != 0) { times.push_back(now); off.insert(muscle); }
    else off.erase(muscle);
    return "";
  }
  bool tripped() const { return refusals >= trip_after; }
};

// the sealed tables that differ from the release's fingerprint (omni_v28/guard.py seal_check)
inline std::vector<std::pair<std::string, std::string>> seal_check(const std::string& root, const std::string& fingerprint) {
  static const char* SEALED[] = {"v28/wires_v28.csv", "v28/wire_objects_v28.csv", "v28/list_defaults_v28.csv",
                                 "v28/wire_tests_v28.csv", "v28/catalog_v28.csv", "v28/managers_v28.csv",
                                 "v28/discovery_v28.csv"};
  std::ifstream f(fingerprint);
  std::stringstream ss; ss << f.rdbuf();
  J fp = parse(ss.str());
  const J* files = fp.get("files");
  std::vector<std::pair<std::string, std::string>> bad;
  for (const char* rel : SEALED) {
    const J* want = files ? files->get(rel) : nullptr;
    std::string path = root + "/" + rel;
    std::ifstream probe(path);
    if (!want) bad.emplace_back(rel, "not in the release's fingerprint");
    else if (!probe.good()) bad.emplace_back(rel, "missing");
    else if (sha256_file(path) != want->s) bad.emplace_back(rel, "differs from the release's fingerprint");
  }
  return bad;
}

}  // namespace guard
}  // namespace omniv28
