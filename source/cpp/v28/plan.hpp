// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The v28 wire's planning (the twin of omni_v28/wires.py): quantities, bounds, one move, the patches and the
// hand-backs. Shared by omni_wire_plan (cpp/v28/wire.cpp, the parity tool) and omni_wire (cpp/v28/omni_wire.cpp).
#pragma once
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace omniv28 {

using Row = std::map<std::string, std::string>;

std::vector<Row> read_csv(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  std::stringstream ss;
  ss << in.rdbuf();
  const std::string s = ss.str();
  std::vector<std::vector<std::string>> recs;
  std::vector<std::string> rec;
  std::string field;
  bool quoted = false, any = false;
  for (size_t i = 0; i < s.size(); ++i) {
    char c = s[i];
    if (quoted) {
      if (c == '"') {
        if (i + 1 < s.size() && s[i + 1] == '"') { field += '"'; ++i; } else { quoted = false; }
      } else { field += c; }
      continue;
    }
    if (c == '"') { quoted = true; any = true; }
    else if (c == ',') { rec.push_back(field); field.clear(); any = true; }
    else if (c == '\n' || c == '\r') {
      if (c == '\r' && i + 1 < s.size() && s[i + 1] == '\n') ++i;
      if (any || !field.empty()) { rec.push_back(field); recs.push_back(rec); }
      rec.clear(); field.clear(); any = false;
    } else { field += c; any = true; }
  }
  if (any || !field.empty()) { rec.push_back(field); recs.push_back(rec); }
  std::vector<Row> rows;
  for (size_t r = 1; r < recs.size(); ++r) {
    Row row;
    for (size_t k = 0; k < recs[0].size(); ++k) row[recs[0][k]] = k < recs[r].size() ? recs[r][k] : "";
    rows.push_back(row);
  }
  return rows;
}

const std::string NOT_SET = "not set";

struct Val {
  enum Kind { INT, FLOAT, STR, NOTSET } t = NOTSET;
  long long i = 0;
  double f = 0;
  std::string s;       // the string, or a float's own text as Python's repr writes it
};

std::string jstr(const std::string& s) {
  std::string o = "\"";
  for (unsigned char c : s) {
    switch (c) {
      case '"': o += "\\\""; break;
      case '\\': o += "\\\\"; break;
      case '\n': o += "\\n"; break;
      case '\r': o += "\\r"; break;
      case '\t': o += "\\t"; break;
      default:
        // a control character escaped; every other byte as it is (UTF-8 letters stay letters: escaping each byte of
        // a multi-byte letter on its own would turn "é" into two other letters when read back)
        if (c < 0x20) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); o += b; }
        else o += static_cast<char>(c);
    }
  }
  return o + "\"";
}

std::string json(const Val& v) {
  switch (v.t) {
    case Val::INT: return std::to_string(v.i);
    case Val::FLOAT: return v.s;
    case Val::STR: return jstr(v.s);
    default: return jstr(NOT_SET);
  }
}

std::string strip(const std::string& s) {
  size_t a = s.find_first_not_of(" \t\r\n\f\v"), b = s.find_last_not_of(" \t\r\n\f\v");
  return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}

// a plain number written with a decimal point ("1.0", "0.5"), not a multiple of the snapshot's value ("0.5x"):
// ^-?\d+\.\d+ at the start, and no "x" anywhere (omni_v28.wires._decimal_text)
bool decimal_text(const std::string& raw) {
  std::string t = strip(raw);
  if (t.find('x') != std::string::npos) return false;
  size_t i = 0;
  if (i < t.size() && t[i] == '-') ++i;
  size_t d0 = i;
  while (i < t.size() && std::isdigit(static_cast<unsigned char>(t[i]))) ++i;
  if (i == d0 || i >= t.size() || t[i] != '.') return false;
  size_t f0 = ++i;
  while (i < t.size() && std::isdigit(static_cast<unsigned char>(t[i]))) ++i;
  return i > f0;
}

// ^(-?\d+(?:\.\d+)?)([A-Za-z%]*)$
bool parse_qty(const std::string& t, double& num, std::string& suffix, bool& has_dot) {
  size_t i = 0;
  if (i < t.size() && t[i] == '-') ++i;
  size_t d0 = i;
  while (i < t.size() && std::isdigit(static_cast<unsigned char>(t[i]))) ++i;
  if (i == d0) return false;
  has_dot = false;
  if (i < t.size() && t[i] == '.') {
    size_t d1 = ++i;
    while (i < t.size() && std::isdigit(static_cast<unsigned char>(t[i]))) ++i;
    if (i == d1) return false;
    has_dot = true;
  }
  size_t n_end = i;
  while (i < t.size() && (std::isalpha(static_cast<unsigned char>(t[i])) || t[i] == '%')) ++i;
  if (i != t.size()) return false;
  num = std::stod(t.substr(0, n_end));
  suffix = t.substr(n_end);
  return true;
}

struct Qty { double n; std::string suffix; std::string kind; };

// a setting measured in time takes a Go duration ("2m", "1h30m", "500ms"): read in the wire's own unit, whatever unit the
// operator wrote it in, and written back in that unit (omni_v28/wires.py go_in_unit: the same parts, the same sums)
inline double time_unit(const std::string& u) {
  if (u == "ns") return 1e-9;
  if (u == "us") return 1e-6;
  if (u == "ms") return 1e-3;
  if (u == "s") return 1.0;
  if (u == "h") return 3600.0;
  return 0.0;
}
inline std::optional<double> go_in_unit(const std::string& text, const std::string& unit) {
  if (time_unit(unit) == 0.0) return std::nullopt;
  std::string t = text;
  size_t b = t.find_first_not_of(" \t\r\n\f\v"), e = t.find_last_not_of(" \t\r\n\f\v");
  t = b == std::string::npos ? "" : t.substr(b, e - b + 1);
  if (t.empty()) return std::nullopt;
  std::vector<std::pair<std::string, std::string>> parts;
  size_t i = 0;
  while (i < t.size()) {
    size_t s = i;
    while (i < t.size() && t[i] >= '0' && t[i] <= '9') ++i;
    if (i == s) return std::nullopt;
    if (i < t.size() && t[i] == '.') {
      size_t d = ++i;
      while (i < t.size() && t[i] >= '0' && t[i] <= '9') ++i;
      if (i == d) return std::nullopt;
    }
    std::string num = t.substr(s, i - s), u;
    if (t.compare(i, 2, "ns") == 0 || t.compare(i, 2, "us") == 0 || t.compare(i, 2, "ms") == 0) { u = t.substr(i, 2); i += 2; }
    else if (i < t.size() && (t[i] == 's' || t[i] == 'm' || t[i] == 'h')) { u = t.substr(i, 1); i += 1; }
    else return std::nullopt;
    parts.emplace_back(num, u);
  }
  if (parts.size() == 1 && parts[0].second == unit) return std::stod(parts[0].first);
  double secs = 0.0;
  for (auto& [n, u] : parts) secs += std::stod(n) * (u == "m" ? 60.0 : time_unit(u));
  return secs / time_unit(unit);
}

std::optional<Qty> quantity(const Val& v) {
  if (v.t == Val::INT) return Qty{static_cast<double>(v.i), "", "int"};
  if (v.t == Val::FLOAT) return Qty{v.f, "", "float"};
  if (v.t == Val::STR) {
    if (v.s == NOT_SET) return std::nullopt;
    double n; std::string suf; bool dot;
    if (parse_qty(strip(v.s), n, suf, dot)) return Qty{n, suf, dot ? "str-float" : "str-int"};
  }
  return std::nullopt;
}

std::string fmt_number(double x) {
  char b[64];
  std::snprintf(b, sizeof b, "%.4f", x);
  std::string s = b;
  while (!s.empty() && s.back() == '0') s.pop_back();
  if (!s.empty() && s.back() == '.') s.pop_back();
  if (s == "-0" || s.empty()) return "0";
  return s;
}

// Python's repr of float(fmt_number(x)) for the numbers the wires produce (at most four decimals)
std::string float_repr(const std::string& fmt) {
  return fmt.find('.') == std::string::npos ? fmt + ".0" : fmt;
}

Val like(const std::string& kind, const std::string& suffix, double x) {
  Val v;
  if (kind == "int" || kind == "str-int") {
    long long n = static_cast<long long>(std::nearbyint(x));        // round half to even, as Python's round
    if (kind == "int") { v.t = Val::INT; v.i = n; }
    else { v.t = Val::STR; v.s = std::to_string(n) + suffix; }
  } else if (kind == "float") {
    v.t = Val::FLOAT;
    std::string f = fmt_number(x);
    v.f = std::stod(f);
    v.s = float_repr(f);
  } else {
    v.t = Val::STR;
    v.s = fmt_number(x) + suffix;
  }
  return v;
}

std::optional<double> bound(const std::string& text, std::optional<double> base, long long copies) {
  std::string t = strip(text);
  double n; std::string suf; bool dot;
  if (parse_qty(t, n, suf, dot) && suf.empty()) return n;
  const std::string ac = " a copy";
  if (t.size() > ac.size() && t.compare(t.size() - ac.size(), ac.size(), ac) == 0) {
    std::string num = t.substr(0, t.size() - ac.size());
    if (parse_qty(num, n, suf, dot) && suf.empty()) return n * static_cast<double>(copies);
  }
  for (const std::string head : {"the stack's", "stack"}) {
    if (t.compare(0, head.size(), head) == 0) {
      std::string rest = t.substr(head.size());
      if (!base) return std::nullopt;
      if (rest.empty()) return *base * 1.0;
      if (rest.compare(0, 3, " x ") == 0) {
        std::string k = rest.substr(3);
        if (parse_qty(k, n, suf, dot) && suf.empty() && k[0] != '-') return *base * n;
      }
      return std::nullopt;
    }
  }
  return std::nullopt;
}

// the unit a written start-up value carries: "s" or "h" for a Go duration; none for a whole count of seconds, a flag or
// key named so (--poll-period-seconds, --max-graceful-termination-sec) (omni_v28/wires.py duration_unit)
inline std::string duration_unit(const std::string& field, const std::string& unit) {
  if (unit != "s" && unit != "h" && unit != "ms") return "";
  std::string f = field;
  for (auto& c : f) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  while (!f.empty() && f.back() == '}') f.pop_back();
  auto ends = [&](const std::string& e) { return f.size() >= e.size() && f.compare(f.size() - e.size(), e.size(), e) == 0; };
  if (unit == "ms") return ends("ms") || ends("millis") || ends("milliseconds") ? "" : unit;
  for (const char* end : {"-sec", "-seconds", "_sec", "_seconds", "seconds"}) {
    const std::string e = end;
    if (f.size() >= e.size() && f.compare(f.size() - e.size(), e.size(), e) == 0) return "";
  }
  return unit;
}

// a named choice's documented alternatives, in order: its low, its native default where that is neither, its high
// (omni_v28/wires.py choices)
inline std::vector<std::string> choices_of(const Row& w) {
  auto trim = [](std::string v) {
    size_t a = v.find_first_not_of(" \t\r\n"), b = v.find_last_not_of(" \t\r\n");
    return a == std::string::npos ? std::string() : v.substr(a, b - a + 1);
  };
  std::string nd = w.at("native_default");
  nd = trim(nd.substr(0, nd.find(" (")));
  if (nd.find(' ') != std::string::npos || nd.find('\'') != std::string::npos) nd.clear();   // a native that describes
  const std::string unit = duration_unit(w.count("field") ? w.at("field") : "", w.count("unit") ? w.at("unit") : "");
  std::vector<std::string> out;
  for (const std::string& raw : {w.at("low"), nd, w.at("high")}) {
    std::string v = trim(raw);
    if (!v.empty() && !unit.empty()) {          // a number among them carries the setting's own duration unit
      Val q; q.t = Val::STR; q.s = v;
      auto qq = quantity(q);
      if (qq && qq->suffix.empty()) v += unit;
    }
    if (!v.empty() && std::find(out.begin(), out.end(), v) == out.end()) out.push_back(v);
  }
  return out;
}

// every setting that can be turned has a ladder (omni_v28/wires.py plan_move): a capacity side steps toward more or less
// capacity; a named choice through its alternatives in order; a numeric choice through its range, "more" the higher
std::string plan_move(const Row& w, const Val& value, long long copies, const std::string& direction, double step,
                      Val& out_value) {
  const std::string more = w.at("more_capacity");
  if (direction != "more" && direction != "less")
    return "{\"refused\":" + jstr("unknown direction '" + direction + "'") + "}";
  bool not_set = value.t == Val::STR && value.s == NOT_SET;
  int side = 0;
  if (more == "choice") {
    Val lv, hv;
    lv.t = Val::STR; lv.s = w.at("low"); hv.t = Val::STR; hv.s = w.at("high");
    if (!quantity(lv) || !quantity(hv)) {                     // a named choice
      auto opts = choices_of(w);
      std::string cur;
      if (not_set) {
        cur = w.at("native_default"); cur = cur.substr(0, cur.find(" ("));
        size_t a = cur.find_first_not_of(" \t\r\n"), b = cur.find_last_not_of(" \t\r\n");
        cur = a == std::string::npos ? std::string() : cur.substr(a, b - a + 1);
      } else if (value.t == Val::STR) {
        cur = value.s;
      }
      auto it = std::find(opts.begin(), opts.end(), cur);
      if (cur.empty() || it == opts.end())
        return "{\"refused\":" + jstr("the present value is none of its documented choices") + "}";
      long long n = static_cast<long long>(std::floor(step * 10 + 1e-9));
      long long i = it - opts.begin(), j = i + (direction == "more" ? n : -n);
      j = std::min<long long>(static_cast<long long>(opts.size()) - 1, std::max<long long>(0, j));
      out_value.t = Val::STR; out_value.s = opts[j];
      return "{\"value\":" + jstr(opts[j]) + ",\"low\":" + jstr(opts.front()) + ",\"high\":" + jstr(opts.back()) + "}";
    }
    side = 1;                                                 // a numeric choice: "more" the higher number
  } else if (more == "+" || more == "-") {
    side = more == "+" ? 1 : -1;
  } else {
    return "{\"refused\":" + jstr("no ladder for a setting marked '" + more + "'") + "}";
  }
  std::optional<Qty> q;
  if (not_set) {
    std::string nd = w.at("native_default");
    Val d; d.t = Val::STR; d.s = nd.substr(0, nd.find(' '));
    q = quantity(d);
  } else {
    q = quantity(value);
  }
  if (!q) return "{\"refused\":" + jstr("the present value is not a number this wire can move") + "}";
  double base = q->n;
  std::string suffix = q->suffix, kind = q->kind;
  if (!not_set && value.t == Val::STR) {   // a duration, read in the wire's own unit
    const std::string u = w.count("unit") ? w.at("unit") : "";
    if (auto g = go_in_unit(value.s, u)) { base = *g; suffix = u; kind = std::floor(base) == base ? "str-int" : "str-float"; }
  }
  {   // a documented "no limit" value: a step from it would set a limit
    const std::string nd = w.at("native_default"), tag = " (none)";
    if (nd.size() > tag.size() && nd.compare(nd.size() - tag.size(), tag.size(), tag) == 0) {
      Val d; d.t = Val::STR; d.s = nd.substr(0, nd.find(' '));
      auto sq = quantity(d);
      if (sq && sq->n == base) return "{\"refused\":" + jstr("the present value means no limit; a step would set one") + "}";
    }
  }
  // a decimal native default or bound ("1.0", "0.5") makes the setting decimal, whatever the operator wrote
  const std::string ndd = w.at("native_default");
  const bool decimal = decimal_text(ndd.substr(0, ndd.find(' '))) || decimal_text(w.at("low")) || decimal_text(w.at("high"));
  if (!not_set && decimal && suffix.empty() && (kind == "int" || kind == "str-int"))   // the operator's "4" on a decimal setting
    kind = kind == "int" ? "float" : "str-float";
  if (not_set) {
    bool integral = std::floor(base) == base && !decimal;
    bool as_string = w.count("write_as") && w.at("write_as") == "string";
    kind = as_string ? (integral ? "str-int" : "str-float") : (integral ? "int" : "float");
    suffix = "";
  }
  auto lo = bound(w.at("low"), base, copies), hi = bound(w.at("high"), base, copies);
  if (!lo || !hi) return "{\"refused\":" + jstr("the safe range cannot be sized here") + "}";
  double l = *lo, h = *hi;
  if (l > h) std::swap(l, h);
  l = std::min(l, base); h = std::max(h, base);   // the value the operator runs is inside the range (omni_v28/wires.py)
  int sign = side * (direction == "more" ? 1 : -1);
  double x = std::min(h, std::max(l, base + sign * step * (h - l)));
  out_value = like(kind, suffix, x);
  return "{\"value\":" + json(out_value) + ",\"low\":" + json(like(kind, suffix, l)) + ",\"high\":" +
         json(like(kind, suffix, h)) + "}";
}

// a key as a JSON pointer writes it (RFC 6901: "~" as "~0", "/" as "~1"), and back (omni_v28/wires.py ptr_key, key_of)
inline std::string ptr_key(const std::string& k) {
  std::string o;
  for (char c : k) { if (c == '~') o += "~0"; else if (c == '/') o += "~1"; else o += c; }
  return o;
}
inline std::string key_of(const std::string& p) {
  std::string o;
  for (size_t i = 0; i < p.size(); ++i) {
    if (p[i] == '~' && i + 1 < p.size() && p[i + 1] == '1') { o += '/'; ++i; }
    else if (p[i] == '~' && i + 1 < p.size() && p[i + 1] == '0') { o += '~'; ++i; }
    else o += p[i];
  }
  return o;
}

std::string merge_doc(const std::string& pointer, const std::string& value_json) {
  std::vector<std::string> keys;
  std::string k;
  for (char c : pointer + "/") {
    if (c == '/') { if (!k.empty()) keys.push_back(k); k.clear(); } else k += c;
  }
  std::string doc = value_json;
  for (auto it = keys.rbegin(); it != keys.rend(); ++it) doc = "{" + jstr(key_of(*it)) + ":" + doc + "}";
  return doc;
}

// [type, body] as Python writes the tuple through json.dumps
std::string patch_for(const std::string& pointer, bool in_list, bool old_not_set, const Val& nv,
                      const std::string* guard_path, const std::string* guard_value) {
  bool new_not_set = nv.t == Val::NOTSET || (nv.t == Val::STR && nv.s == NOT_SET);
  if (!in_list) return "[\"merge\"," + jstr(merge_doc(pointer, new_not_set ? "null" : json(nv))) + "]";
  std::string ops = "[";
  if (guard_path) ops += "{\"op\":\"test\",\"path\":" + jstr(*guard_path) + ",\"value\":" + jstr(*guard_value) + "},";
  if (new_not_set) ops += "{\"op\":\"remove\",\"path\":" + jstr(pointer) + "}";
  else ops += std::string("{\"op\":\"") + (old_not_set ? "add" : "replace") + "\",\"path\":" + jstr(pointer) +
              ",\"value\":" + json(nv) + "}";
  ops += "]";
  return "[\"json\"," + jstr(ops) + "]";
}

std::string plan_handback(const Val& original, bool in_list, const std::string& pointer, const std::string& absent,
                          const std::string* gp, const std::string* gv) {
  bool not_set = original.t == Val::STR && original.s == NOT_SET;
  Val none; none.t = Val::NOTSET;
  if (not_set && !in_list) return patch_for(absent.empty() ? pointer : absent, false, false, none, nullptr, nullptr);
  return patch_for(pointer, in_list, not_set, original, gp, gv);
}

}  // namespace omniv28
