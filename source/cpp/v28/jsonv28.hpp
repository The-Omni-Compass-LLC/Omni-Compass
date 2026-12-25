// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni-v28's small JSON reader and writer, shared by omni_wire (the wires and the governor) and omni_brain (the brain's
// parity driver). Enough for what kubectl writes, the snapshot, the brain's config and the senses.
#pragma once
#include <cctype>
#include <cstring>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "plan.hpp"

namespace omniv28 {

// ---------------------------------------------------------------------------------------------------------------
// JSON (enough to read what kubectl writes and the snapshot this tool writes)
struct J;
using JObj = std::vector<std::pair<std::string, J>>;
using JArr = std::vector<J>;
struct J {
  enum T { NUL, BOOL, INT, DBL, STR, ARR, OBJ } t = NUL;
  bool b = false;
  long long i = 0;
  double d = 0;
  std::string s;                       // a string, or a number's own text
  std::shared_ptr<JArr> a;
  std::shared_ptr<JObj> o;
  const J* get(const std::string& k) const {
    if (t != OBJ) return nullptr;
    for (auto& [key, v] : *o)
      if (key == k) return &v;
    return nullptr;
  }
};

struct Parser {
  const std::string& s;
  size_t p = 0;
  explicit Parser(const std::string& x) : s(x) {}
  void ws() { while (p < s.size() && std::isspace(static_cast<unsigned char>(s[p]))) ++p; }
  std::string str() {
    std::string out;
    ++p;
    while (p < s.size() && s[p] != '"') {
      char c = s[p++];
      if (c != '\\') { out += c; continue; }
      char e = s[p++];
      switch (e) {
        case 'n': out += '\n'; break;
        case 't': out += '\t'; break;
        case 'r': out += '\r'; break;
        case 'b': out += '\b'; break;
        case 'f': out += '\f'; break;
        case 'u': {
          unsigned cp = std::stoul(s.substr(p, 4), nullptr, 16);
          p += 4;
          if (cp >= 0xD800 && cp <= 0xDBFF && s.compare(p, 2, "\\u") == 0) {
            unsigned lo = std::stoul(s.substr(p + 2, 4), nullptr, 16);
            p += 6;
            cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
          }
          if (cp < 0x80) out += static_cast<char>(cp);
          else if (cp < 0x800) { out += static_cast<char>(0xC0 | (cp >> 6)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          else if (cp < 0x10000) { out += static_cast<char>(0xE0 | (cp >> 12)); out += static_cast<char>(0x80 | ((cp >> 6) & 0x3F)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          else { out += static_cast<char>(0xF0 | (cp >> 18)); out += static_cast<char>(0x80 | ((cp >> 12) & 0x3F)); out += static_cast<char>(0x80 | ((cp >> 6) & 0x3F)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          break;
        }
        default: out += e;
      }
    }
    ++p;
    return out;
  }
  J val() {
    ws();
    J v;
    if (p >= s.size()) return v;
    char c = s[p];
    if (c == '{') {
      v.t = J::OBJ; v.o = std::make_shared<JObj>(); ++p; ws();
      if (s[p] == '}') { ++p; return v; }
      while (true) {
        ws(); std::string k = str(); ws(); ++p;   // ':'
        v.o->emplace_back(k, val()); ws();
        if (s[p] == ',') { ++p; continue; }
        ++p; break;
      }
    } else if (c == '[') {
      v.t = J::ARR; v.a = std::make_shared<JArr>(); ++p; ws();
      if (s[p] == ']') { ++p; return v; }
      while (true) {
        v.a->push_back(val()); ws();
        if (s[p] == ',') { ++p; continue; }
        ++p; break;
      }
    } else if (c == '"') {
      v.t = J::STR; v.s = str();
    } else if (s.compare(p, 4, "true") == 0) { v.t = J::BOOL; v.b = true; p += 4; }
    else if (s.compare(p, 5, "false") == 0) { v.t = J::BOOL; p += 5; }
    else if (s.compare(p, 4, "null") == 0) { p += 4; }
    else {
      size_t q = p;
      while (q < s.size() && (std::isdigit(static_cast<unsigned char>(s[q])) || std::strchr("+-.eE", s[q]))) ++q;
      v.s = s.substr(p, q - p);
      if (v.s.find_first_of(".eE") == std::string::npos) { v.t = J::INT; v.i = std::stoll(v.s); }
      else { v.t = J::DBL; v.d = std::stod(v.s); }
      p = q;
    }
    return v;
  }
};

inline J parse(const std::string& s) { Parser ps(s); return ps.val(); }

inline std::string dump(const J& v) {
  switch (v.t) {
    case J::NUL: return "null";
    case J::BOOL: return v.b ? "true" : "false";
    case J::INT: return std::to_string(v.i);
    case J::DBL: return v.s;
    case J::STR: return jstr(v.s);
    case J::ARR: {
      std::string o = "[";
      for (size_t k = 0; k < v.a->size(); ++k) o += (k ? "," : "") + dump((*v.a)[k]);
      return o + "]";
    }
    default: {
      std::string o = "{";
      for (size_t k = 0; k < v.o->size(); ++k) o += (k ? "," : "") + jstr((*v.o)[k].first) + ":" + dump((*v.o)[k].second);
      return o + "}";
    }
  }
}

inline bool equal(const J& x, const J& y) {     // object keys in any order, as json.dumps(sort_keys=True) compares them
  if (x.t != y.t) {
    if ((x.t == J::INT || x.t == J::DBL) && (y.t == J::INT || y.t == J::DBL))
      return (x.t == J::INT ? static_cast<double>(x.i) : x.d) == (y.t == J::INT ? static_cast<double>(y.i) : y.d);
    return false;
  }
  switch (x.t) {
    case J::NUL: return true;
    case J::BOOL: return x.b == y.b;
    case J::INT: return x.i == y.i;
    case J::DBL: return x.d == y.d;
    case J::STR: return x.s == y.s;
    case J::ARR:
      if (x.a->size() != y.a->size()) return false;
      for (size_t k = 0; k < x.a->size(); ++k) if (!equal((*x.a)[k], (*y.a)[k])) return false;
      return true;
    default:
      if (x.o->size() != y.o->size()) return false;
      for (auto& [k, v] : *x.o) { const J* w = y.get(k); if (!w || !equal(v, *w)) return false; }
      return true;
  }
}


// ---------------------------------------------------------------------------------------------------------------
// a setting in a manager's own start-up: a flag in its container's arguments ("--name=value") or a variable in its
// environment ({"name", "value"}); the twin of omni_v28/wires.py list_value, list_set, list_patch, list_handback. The
// manager reads it at its start: the container's whole list is written back with the one item set, on condition the
// list is still the one read; the hand-back writes the list as snapshotted, or removes it if the container had none.
enum class ListKind { ARGS, ENV };

inline J jstring(const std::string& s) { J v; v.t = J::STR; v.s = s; return v; }

// 0: not set; 1: found (its value in out); 2: there, but not a value this wire moves (a variable read from a secret)
inline int list_value(ListKind k, const J* items, const std::string& name, std::string& out) {
  if (!items || items->t != J::ARR) return 0;
  for (const J& it : *items->a) {
    if (k == ListKind::ARGS && it.t == J::STR && it.s.rfind(name + "=", 0) == 0) { out = it.s.substr(name.size() + 1); return 1; }
    if (k == ListKind::ENV && it.t == J::OBJ) {
      const J* n = it.get("name");
      if (n && n->t == J::STR && n->s == name) {
        const J* v = it.get("value");
        if (v && v->t == J::STR && !it.get("valueFrom")) { out = v->s; return 1; }
        return 2;
      }
    }
  }
  return 0;
}

inline J list_set(ListKind k, const J* items, const std::string& name, const std::string& nv) {
  J out; out.t = J::ARR; out.a = std::make_shared<JArr>();
  if (items && items->t == J::ARR)
    for (const J& it : *items->a) {
      J c = it;
      if (it.t == J::OBJ) { c.o = std::make_shared<JObj>(*it.o); }   // a copy: the snapshot's own list is never changed
      out.a->push_back(c);
    }
  for (J& it : *out.a) {
    if (k == ListKind::ARGS && it.t == J::STR && it.s.rfind(name + "=", 0) == 0) { it.s = name + "=" + nv; return out; }
    if (k == ListKind::ENV && it.t == J::OBJ) {
      const J* n = it.get("name");
      if (n && n->t == J::STR && n->s == name) {
        for (auto& kv : *it.o) if (kv.first == "value") { kv.second = jstring(nv); return out; }
        it.o->push_back({"value", jstring(nv)});
        return out;
      }
    }
  }
  if (k == ListKind::ARGS) {
    out.a->push_back(jstring(name + "=" + nv));
  } else {
    J o; o.t = J::OBJ; o.o = std::make_shared<JObj>();
    o.o->push_back({"name", jstring(name)});
    o.o->push_back({"value", jstring(nv)});
    out.a->push_back(o);
  }
  return out;
}

// a new value as a start-up list holds it: text; a bare number of a duration setting (unit "s" or "h") gets its unit
// (omni_v28/wires.py list_text)
inline std::string list_text(const Val& v, const std::string& unit) {
  std::string t = v.t == Val::INT ? std::to_string(v.i) : v.t == Val::FLOAT ? fmt_number(v.f) : v.s;
  if (unit == "s" || unit == "h") {
    double num; std::string suf; bool dot;
    if (parse_qty(t, num, suf, dot) && suf.empty()) t += unit;
  }
  return t;
}

inline std::string list_patch(const std::string& pointer, const J* old_items, const J& new_items) {
  std::string ops = "[";
  if (old_items) ops += "{\"op\":\"test\",\"path\":" + jstr(pointer) + ",\"value\":" + dump(*old_items) + "},";
  return ops + "{\"op\":\"add\",\"path\":" + jstr(pointer) + ",\"value\":" + dump(new_items) + "}]";
}

inline std::string list_handback(const std::string& pointer, const J* original) {
  if (!original) return "[{\"op\":\"remove\",\"path\":" + jstr(pointer) + "}]";
  return "[{\"op\":\"add\",\"path\":" + jstr(pointer) + ",\"value\":" + dump(*original) + "}]";
}

}  // namespace omniv28
