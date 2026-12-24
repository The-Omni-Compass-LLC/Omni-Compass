// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_wire_plan: the v28 wire's planning in C++, the twin of omni_v28/wires.py (plan_move, patch_for, plan_handback).
//
//   omni_wire_plan --wires v28/wires_v28.csv < cases.tsv > results.jsonl
//
// Each case line: muscle_id <TAB> value as JSON (an integer, a number with at most four decimals, a string, or the string
// "not set") <TAB> copies <TAB> direction (more|less) <TAB> step. Each result line: the JSON array
// [move, merge patch, JSON patch, merge hand-back, JSON hand-back], written as Python's json.dumps writes it, so
// tools/wire_v28_parity.py can compare the bytes.
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace {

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
        if (c < 0x20 || c >= 0x7f) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); o += b; }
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

std::string plan_move(const Row& w, const Val& value, long long copies, const std::string& direction, double step,
                      Val& out_value) {
  const std::string more = w.at("more_capacity");
  if (more != "+" && more != "-") return "{\"refused\":" + jstr("a named choice: moved only by the brain's trial, not by a direction") + "}";
  std::optional<Qty> q;
  bool not_set = value.t == Val::STR && value.s == NOT_SET;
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
  if (not_set) {
    bool integral = std::floor(base) == base;
    bool as_string = w.count("write_as") && w.at("write_as") == "string";
    kind = as_string ? (integral ? "str-int" : "str-float") : (integral ? "int" : "float");
    suffix = "";
  }
  auto lo = bound(w.at("low"), base, copies), hi = bound(w.at("high"), base, copies);
  if (!lo || !hi) return "{\"refused\":" + jstr("the safe range cannot be sized here") + "}";
  double l = *lo, h = *hi;
  if (l > h) std::swap(l, h);
  int sign = (more == "+" ? 1 : -1) * (direction == "more" ? 1 : -1);
  double x = std::min(h, std::max(l, base + sign * step * (h - l)));
  out_value = like(kind, suffix, x);
  return "{\"value\":" + json(out_value) + ",\"low\":" + json(like(kind, suffix, l)) + ",\"high\":" +
         json(like(kind, suffix, h)) + "}";
}

std::string merge_doc(const std::string& pointer, const std::string& value_json) {
  std::vector<std::string> keys;
  std::string k;
  for (char c : pointer + "/") {
    if (c == '/') { if (!k.empty()) keys.push_back(k); k.clear(); } else k += c;
  }
  std::string doc = value_json;
  for (auto it = keys.rbegin(); it != keys.rend(); ++it) doc = "{" + jstr(*it) + ":" + doc + "}";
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

Val parse_value(const std::string& j) {
  Val v;
  if (!j.empty() && j[0] == '"') {
    std::string s;
    for (size_t i = 1; i + 1 < j.size(); ++i) {
      if (j[i] == '\\' && i + 2 < j.size()) { s += j[++i]; } else s += j[i];
    }
    v.t = Val::STR; v.s = s;
  } else if (j.find_first_of(".eE") != std::string::npos) {
    v.t = Val::FLOAT; v.f = std::stod(j); v.s = j;
  } else {
    v.t = Val::INT; v.i = std::stoll(j);
  }
  return v;
}

}  // namespace

int main(int argc, char** argv) {
  std::string wires_path = "v28/wires_v28.csv";
  for (int i = 1; i + 1 < argc; ++i)
    if (std::string(argv[i]) == "--wires") wires_path = argv[++i];
  std::map<std::string, Row> wires;
  for (auto& r : read_csv(wires_path)) wires[r["muscle_id"]] = r;
  const std::string a_ptr = "/spec/a/b", absent = "/spec/a", l_ptr = "/spec/l/0/v", gp = "/spec/l/0/name", gv = "cpu";
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty()) continue;
    std::vector<std::string> f;
    std::string cell;
    std::istringstream is(line);
    while (std::getline(is, cell, '\t')) f.push_back(cell);
    if (f.size() < 5 || !wires.count(f[0])) { std::cout << "null\n"; continue; }
    Val value = parse_value(f[1]);
    long long copies = std::stoll(f[2]);
    double step = std::stod(f[4]);
    Val nv;
    std::string move = plan_move(wires[f[0]], value, copies, f[3], step, nv);
    bool moved = move.rfind("{\"value\":", 0) == 0;
    bool not_set = value.t == Val::STR && value.s == NOT_SET;
    std::string pm = moved ? patch_for(a_ptr, false, not_set, nv, nullptr, nullptr) : "null";
    std::string pj = moved ? patch_for(l_ptr, true, not_set, nv, &gp, &gv) : "null";
    std::string hm = plan_handback(value, false, a_ptr, not_set ? absent : "", nullptr, nullptr);
    std::string hj = plan_handback(value, true, l_ptr, "", &gp, &gv);
    std::cout << "[" << move << "," << pm << "," << pj << "," << hm << "," << hj << "]\n";
  }
  return 0;
}
