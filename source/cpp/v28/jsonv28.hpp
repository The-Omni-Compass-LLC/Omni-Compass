// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni-v28's small JSON reader and writer, shared by omni_wire (the wires and the governor) and omni_brain (the brain's
// parity driver). Enough for what kubectl writes, the snapshot, the brain's config and the senses.
#pragma once
#include <algorithm>
#include <cctype>
#include <cstring>
#include <map>
#include <memory>
#include <optional>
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

// a flag written as two words ("--name", "value"; the twenty-third stamp, omni_v28/wires.py word_value): the item after
// it is its value when it is text and not itself a flag (a negative number is a value)
inline bool word_value(const JArr& a, size_t i) {
  if (i + 1 >= a.size() || a[i + 1].t != J::STR) return false;
  const std::string& x = a[i + 1].s;
  if (x.empty() || x[0] != '-') return true;
  size_t k = 1, digits = 0;
  while (k < x.size() && std::isdigit(static_cast<unsigned char>(x[k]))) { ++k; ++digits; }
  if (!digits) return false;
  if (k == x.size()) return true;
  if (x[k] != '.') return false;
  size_t frac = 0;
  for (++k; k < x.size() && std::isdigit(static_cast<unsigned char>(x[k])); ++k) ++frac;
  return frac > 0 && k == x.size();
}

// 0: not set; 1: found (its value in out); 2: there, but not a value this wire moves (a variable read from a secret)
inline int list_value(ListKind k, const J* items, const std::string& name, std::string& out) {
  if (!items || items->t != J::ARR) return 0;
  for (size_t i = 0; i < items->a->size(); ++i) {
    const J& it = (*items->a)[i];
    if (k == ListKind::ARGS && it.t == J::STR && it.s.rfind(name + "=", 0) == 0) { out = it.s.substr(name.size() + 1); return 1; }
    if (k == ListKind::ARGS && it.t == J::STR && it.s == name && word_value(*items->a, i)) { out = (*items->a)[i + 1].s; return 1; }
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
  for (size_t i = 0; i < out.a->size(); ++i) {
    J& it = (*out.a)[i];
    if (k == ListKind::ARGS && it.t == J::STR && it.s.rfind(name + "=", 0) == 0) { it.s = name + "=" + nv; return out; }
    if (k == ListKind::ARGS && it.t == J::STR && it.s == name && word_value(*out.a, i)) { (*out.a)[i + 1].s = nv; return out; }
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
  if (unit == "s" || unit == "h" || unit == "ms") {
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


// ---------------------------------------------------------------------------------------------------------------
// a setting in a manager's configuration file in a ConfigMap key: the one line holding it found by its indented key path
// and rewritten (or inserted under its parent); every other byte as it was (omni_v28/wires.py yaml_keys, yaml_get,
// yaml_set: the same lines, the same way)
// a bracket that selects list items ("[]", "[k=v]", "[#3;k=v]"), not a key holding dots (omni_v28/wires.py _is_sel)
inline bool yaml_is_sel(const std::string& inner) {
  return inner.empty() || inner.find('=') != std::string::npos || (!inner.empty() && inner[0] == '#');
}

inline std::vector<std::string> yaml_keys(const std::string& field) {
  std::vector<std::string> out; std::string cur;
  for (size_t i = 0; i < field.size(); ++i) {
    char ch = field[i];
    if (ch == '[') {
      size_t j = field.find(']', i);
      if (!cur.empty()) { out.push_back(cur); cur.clear(); }
      std::string inner = field.substr(i + 1, j - i - 1);
      out.push_back(yaml_is_sel(inner) ? "[" + inner + "]" : inner);
      i = j;
      continue;
    }
    if (ch == '.') { if (!cur.empty()) out.push_back(cur); cur.clear(); }
    else cur += ch;
  }
  if (!cur.empty()) out.push_back(cur);
  return out;
}

inline std::vector<std::string> split_lines(const std::string& t) {
  std::vector<std::string> out; std::string cur;
  for (char c : t) { if (c == '\n') { out.push_back(cur); cur.clear(); } else cur += c; }
  out.push_back(cur);
  return out;
}

inline std::string join_lines(const std::vector<std::string>& ls) {
  std::string o;
  for (size_t i = 0; i < ls.size(); ++i) o += (i ? "\n" : "") + ls[i];
  return o;
}

inline bool ws(char c) { return c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '\f' || c == '\v'; }

inline std::string rstrip_ws(const std::string& s) { size_t e = s.size(); while (e && ws(s[e - 1])) --e; return s.substr(0, e); }
inline std::string strip_ws(const std::string& s) { size_t b = 0; while (b < s.size() && ws(s[b])) ++b; return rstrip_ws(s.substr(b)); }

// the key line grammar of the Python twin's _YKEY: a quoted key, or a plain one up to the first colon; then a colon at
// the end, or a colon, whitespace and the rest
inline bool yaml_key_line(const std::string& b, std::string& key, bool& has_rest, std::string& rest) {
  size_t p = 0;
  if (b.empty()) return false;
  if (b[0] == '"' || b[0] == '\'') {
    size_t q = b.find(b[0], 1);
    if (q == std::string::npos) return false;
    key = b.substr(1, q - 1); p = q + 1;
    while (p < b.size() && ws(b[p])) ++p;
    if (p >= b.size() || b[p] != ':') return false;
  } else {
    if (ws(b[0]) || b[0] == ':' || b[0] == '#') return false;
    size_t c = b.find_first_of(":#");
    if (c == std::string::npos || b[c] != ':') return false;
    key = strip_ws(b.substr(0, c)); p = c;
  }
  ++p;                                    // past the colon
  if (p == b.size()) { has_rest = false; return true; }
  if (!ws(b[p])) return false;
  while (p < b.size() && ws(b[p])) ++p;
  has_rest = true; rest = b.substr(p);
  return true;
}

struct YLine { size_t i; size_t ind; std::vector<std::string> path; bool has_val; std::string val; };

inline std::vector<YLine> yaml_scan(const std::vector<std::string>& lines) {
  std::vector<std::pair<size_t, std::string>> stack;
  std::vector<YLine> out;
  for (size_t i = 0; i < lines.size(); ++i) {
    const std::string& ln = lines[i];
    size_t ind = 0; while (ind < ln.size() && ln[ind] == ' ') ++ind;
    std::string body = ln.substr(ind);
    if (body.empty() || body[0] == '#' || body.rfind("- ", 0) == 0 || body == "-") continue;
    std::string key, rest; bool has_rest = false;
    if (!yaml_key_line(rstrip_ws(body), key, has_rest, rest)) continue;
    while (!stack.empty() && stack.back().first >= ind) stack.pop_back();
    std::vector<std::string> path; for (auto& [_, k] : stack) path.push_back(k);
    path.push_back(key);
    bool has_val = false; std::string val;
    if (has_rest) {
      std::string v = rest;
      if (!(v.rfind("\"", 0) == 0 || v.rfind("'", 0) == 0)) { size_t h = v.find(" #"); if (h != std::string::npos) v = v.substr(0, h); }
      val = strip_ws(v);
      has_val = !val.empty();
    }
    out.push_back({i, ind, path, has_val, val});
    if (!has_val) stack.push_back({ind, key});
  }
  return out;
}

inline bool yaml_has_sel(const std::vector<std::string>& keys) {
  for (auto& k : keys) if (!k.empty() && k[0] == '[') return true;
  return false;
}
inline std::vector<std::pair<std::string, std::optional<std::string>>> ytree_find(const std::string& text,
                                                                                  const std::vector<std::string>& keys);
inline std::optional<std::string> ytree_set(const std::string& text, const std::vector<std::string>& keys, const std::string& nv);

// the setting's value as written; nullopt when the key is not in the document
inline std::optional<std::string> yaml_get(const std::string& text, const std::vector<std::string>& keys) {
  if (yaml_has_sel(keys)) {
    auto hits = ytree_find(text, keys);
    return hits.size() == 1 ? hits[0].second : std::nullopt;
  }
  for (auto& y : yaml_scan(split_lines(text))) if (y.path == keys && y.has_val) return y.val;
  return std::nullopt;
}

// a path through a list (a selector in it) is written by ytree_set: nullopt where it cannot be placed; any other path
// always places
inline std::optional<std::string> yaml_set_opt(const std::string& text, const std::vector<std::string>& keys, const std::string& nv);

inline std::string yaml_set(const std::string& text, const std::vector<std::string>& keys, const std::string& nv) {
  auto lines = split_lines(text);
  auto scan = yaml_scan(lines);
  for (auto& y : scan)
    if (y.path == keys && y.has_val) {
      std::string body = lines[y.i].substr(y.ind);
      std::string q;
      if (!body.empty() && (body[0] == '"' || body[0] == '\'')) q = body.substr(0, body.find(body[0], 1) + 1);
      else q = body.substr(0, body.find(':'));
      std::string after = body.substr(q.size());
      size_t b = 0; while (b < after.size() && ws(after[b])) ++b;
      std::string rest = after.substr(b + 1);
      size_t rb = 0; while (rb < rest.size() && ws(rest[rb])) ++rb;
      bool quoted = rb < rest.size() && (rest[rb] == '"' || rest[rb] == '\'');
      size_t h = quoted ? std::string::npos : rest.find(" #");
      std::string tail = h == std::string::npos ? "" : rest.substr(h);
      lines[y.i] = std::string(y.ind, ' ') + q + ": " + nv + tail;
      return join_lines(lines);
    }
  size_t depth = 0, at = lines.size();
  long long pind = 0, step = 2;
  for (size_t n = keys.size() - 1; n >= 1; --n) {
    std::vector<std::string> pre(keys.begin(), keys.begin() + n);
    const YLine* hit = nullptr;
    for (auto& y : scan) if (y.path == pre && !y.has_val) { hit = &y; break; }
    if (hit) {
      depth = n; pind = static_cast<long long>(hit->ind); at = hit->i + 1;
      for (auto& y : scan)
        if (y.i > hit->i && y.path.size() == n + 1 && std::equal(pre.begin(), pre.end(), y.path.begin())) {
          step = static_cast<long long>(y.ind) - pind; break;
        }
      for (auto& y : scan)
        if (y.i > hit->i && y.path.size() > n && std::equal(pre.begin(), pre.end(), y.path.begin())) at = y.i + 1;
      break;
    }
    if (n == 1) break;
  }
  if (depth == 0) while (at > 0 && lines[at - 1].empty()) --at;
  std::vector<std::string> add;
  for (size_t k = 0; k + depth < keys.size(); ++k) {
    long long ind = depth ? pind + step * static_cast<long long>(k + 1) : 2 * static_cast<long long>(k);
    if (ind < 0) ind = 0;                 // never left of the margin
    bool last = k == keys.size() - depth - 1;
    add.push_back(std::string(static_cast<size_t>(ind), ' ') + keys[depth + k] + ":" + (last ? " " + nv : ""));
  }
  lines.insert(lines.begin() + static_cast<long>(at), add.begin(), add.end());
  return join_lines(lines);
}


// ---------------------------------------------------------------------------------------------------------------
// a setting inside a YAML configuration file reached through lists (omni_v28/wires.py _ytree_*: the same lines read the
// same way, the same places found, the same bytes written)
struct YNode;
using YP = std::shared_ptr<YNode>;
struct YEnt { std::string key; size_t line; YP node; };
struct YItem { size_t line; YP node; };
struct YNode {
  enum K { MAP, SEQ, VAL, BLOCK } k = VAL;
  long long ind = 0, last = -1;
  size_t line = 0, col = 0;
  std::string w, bare;
  std::vector<YEnt> ents;
  std::vector<YItem> items;
};
struct YRow { bool blank = true; size_t ind = 0; std::string body; };
struct YBad {};

inline bool yws(char c) { return c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '\f' || c == '\v'; }
inline std::string yrstrip(const std::string& s) { size_t e = s.size(); while (e && yws(s[e - 1])) --e; return s.substr(0, e); }
inline std::string ystrip(const std::string& s) { size_t b = 0; while (b < s.size() && yws(s[b])) ++b; return yrstrip(s.substr(b)); }
inline bool ydash(const std::string& b) { return b == "-" || b.rfind("- ", 0) == 0; }

inline bool ytree_rows(const std::string& text, std::vector<YRow>& rows) {
  for (auto& ln : split_lines(text)) {
    size_t i = 0; while (i < ln.size() && ln[i] == ' ') ++i;
    std::string body = ln.substr(i);
    if (!body.empty() && body[0] == '\t') return false;
    std::string b = yrstrip(body);
    if (b == "---" || b == "..." || body.rfind("--- ", 0) == 0 || body.rfind("%", 0) == 0) return false;
    YRow r;
    if (!b.empty() && b[0] != '#') { r.blank = false; r.ind = i; r.body = b; }
    rows.push_back(r);
  }
  return true;
}

inline void yscalar(const std::string& rest, std::string& w, std::string& bare) {
  std::string v = rest;
  if (!(v.rfind("\"", 0) == 0 || v.rfind("'", 0) == 0)) { size_t h = v.find(" #"); if (h != std::string::npos) v = v.substr(0, h); }
  v = ystrip(v);
  bare = (v.size() >= 2 && v.front() == v.back() && (v.front() == '"' || v.front() == '\'')) ? v.substr(1, v.size() - 2) : v;
  w = v;
}

// the key line grammar of the Python twin's _YKEY (yaml_key_line), the key stripped as _ytree_key strips it
inline bool ykey(const std::string& body, std::string& key, bool& has_rest, std::string& rest) {
  if (!yaml_key_line(body, key, has_rest, rest)) return false;
  if (!body.empty() && body[0] != '"' && body[0] != '\'') key = ystrip(key);
  return true;
}

struct YParser {
  std::vector<YRow> rows;
  std::map<size_t, std::string> first_body;
  size_t n = 0;
  size_t nxt(size_t i) const { while (i < n && rows[i].blank) ++i; return i; }
  std::pair<YP, size_t> block(size_t i, size_t ind) { return ydash(rows[i].body) ? seq(i, ind) : mapping(i, ind, n + 1, ""); }
  std::pair<YP, size_t> value(size_t i, bool has_rest, const std::string& rest, size_t key_col) {
    if (!has_rest || rest.empty() || rest[0] == '#') {
      size_t j = nxt(i + 1);
      if (j < n && rows[j].ind > key_col) return block(j, rows[j].ind);
      if (j < n && rows[j].ind == key_col && ydash(rows[j].body)) return seq(j, key_col);
      return {nullptr, j};
    }
    if (rest[0] == '|' || rest[0] == '>') {
      size_t j = i + 1;
      while (j < n && (rows[j].blank || rows[j].ind > key_col)) ++j;
      auto b = std::make_shared<YNode>(); b->k = YNode::BLOCK; b->line = i;
      return {b, j};
    }
    auto v = std::make_shared<YNode>(); v->k = YNode::VAL; v->line = i;
    yscalar(rest, v->w, v->bare);
    auto it = first_body.find(i);
    const std::string& body = it != first_body.end() ? it->second : rows[i].body;
    v->col = key_col + body.size() - rest.size();
    return {v, nxt(i + 1)};
  }
  std::pair<YP, size_t> mapping(size_t i, size_t ind, size_t first, const std::string& content) {
    auto m = std::make_shared<YNode>(); m->k = YNode::MAP; m->ind = static_cast<long long>(ind); m->last = static_cast<long long>(i);
    while (i < n) {
      std::string body; size_t col;
      if (i == first) { body = content; col = ind; first_body[i] = body; }
      else {
        if (rows[i].blank) { ++i; continue; }
        col = rows[i].ind; body = rows[i].body;
        if (col < ind || (col == ind && ydash(body))) break;
        if (col > ind) throw YBad{};
      }
      std::string key, rest; bool has_rest = false;
      if (!ykey(body, key, has_rest, rest)) throw YBad{};
      auto [node, j] = value(i, has_rest, rest, col);
      m->ents.push_back({key, i, node});
      m->last = std::max(m->last, static_cast<long long>(j) - 1);
      i = j;
    }
    return {m, i};
  }
  std::pair<YP, size_t> seq(size_t i, size_t ind) {
    auto s = std::make_shared<YNode>(); s->k = YNode::SEQ; s->ind = static_cast<long long>(ind); s->last = static_cast<long long>(i);
    while (i < n) {
      if (rows[i].blank) { ++i; continue; }
      size_t col = rows[i].ind; const std::string& body = rows[i].body;
      if (col != ind || !ydash(body)) { if (col > ind) throw YBad{}; break; }
      size_t c = 1; while (c < body.size() && body[c] == ' ') ++c;
      std::string content = body.substr(c);
      size_t ccol = ind + c;
      YP node; size_t j;
      std::string key, rest; bool has_rest = false;
      if (content.empty() || content[0] == '#') {
        j = nxt(i + 1);
        if (j < n && rows[j].ind > ind) { auto r = block(j, rows[j].ind); node = r.first; j = r.second; }
      } else if (ykey(content, key, has_rest, rest) && content[0] != '{' && content[0] != '[') {
        auto r = mapping(i, ccol, i, content); node = r.first; j = r.second;
      } else {
        node = std::make_shared<YNode>(); node->k = YNode::VAL; node->line = i; node->col = ccol;
        yscalar(content, node->w, node->bare);
        j = nxt(i + 1);
      }
      s->items.push_back({i, node});
      s->last = std::max(s->last, static_cast<long long>(j) - 1);
      i = j;
    }
    return {s, i};
  }
};

// the file as a tree; nullptr with ok false when unreadable here
inline YP ytree_parse(const std::string& text, bool& ok) {
  YParser p;
  ok = ytree_rows(text, p.rows);
  if (!ok) return nullptr;
  p.n = p.rows.size();
  try {
    size_t i = p.nxt(0);
    if (i >= p.n) { auto m = std::make_shared<YNode>(); m->k = YNode::MAP; m->ind = 0; m->last = -1; return m; }
    auto [root, j] = p.block(i, p.rows[i].ind);
    if (p.nxt(j) < p.n) throw YBad{};
    return root;
  } catch (const YBad&) { ok = false; return nullptr; }
}

struct YSel { bool has_idx = false; long long idx = 0; bool has_key = false; std::string k, v; };
inline YSel ytree_sel(const std::string& sel) {
  YSel o; std::string inner = sel.substr(1, sel.size() - 2);
  if (!inner.empty() && inner[0] == '#') {
    size_t semi = inner.find(';');
    std::string head = inner.substr(1, semi == std::string::npos ? std::string::npos : semi - 1);
    inner = semi == std::string::npos ? "" : inner.substr(semi + 1);
    bool dig = !head.empty() && head.size() <= 9;
    for (char c : head) if (c < '0' || c > '9') dig = false;
    o.has_idx = true; o.idx = dig ? std::stoll(head) : -1;
  }
  if (!inner.empty()) { o.has_key = true; size_t e = inner.find('='); o.k = inner.substr(0, e); o.v = e == std::string::npos ? "" : inner.substr(e + 1); }
  return o;
}
inline bool ytree_item_ok(size_t i, const YP& item, const YSel& s) {
  if (s.has_idx && static_cast<long long>(i) != s.idx) return false;
  if (!s.has_key) return true;
  if (!item || item->k != YNode::MAP) return false;
  for (auto& e : item->ents) if (e.key == s.k) return e.node && e.node->k == YNode::VAL && e.node->bare == s.v;
  return false;
}
inline std::string ytree_join(const std::vector<std::string>& path) {
  std::string out;
  for (auto& e : path) {
    if (!e.empty() && e[0] == '[') out += e;
    else if (e.find('.') != std::string::npos || e.find('[') != std::string::npos) out += "[" + e + "]";
    else out += (out.empty() ? "" : ".") + e;
  }
  return out;
}
struct YHit { std::vector<std::string> path; YP node; YP parent; std::string key; bool has_key = false; };
inline void ytree_walk(const YP& node, const std::vector<std::string>& keys, size_t k, std::vector<std::string> path,
                       std::vector<YHit>& out) {
  if (k == keys.size()) { out.push_back({path, node, nullptr, "", false}); return; }
  const std::string& key = keys[k];
  if (!key.empty() && key[0] == '[') {
    if (!node || node->k != YNode::SEQ) return;
    YSel s = ytree_sel(key);
    for (size_t i = 0; i < node->items.size(); ++i)
      if (ytree_item_ok(i, node->items[i].node, s)) {
        auto p = path;
        p.push_back(s.has_key ? "[#" + std::to_string(i) + ";" + s.k + "=" + s.v + "]" : "[#" + std::to_string(i) + "]");
        ytree_walk(node->items[i].node, keys, k + 1, p, out);
      }
    return;
  }
  if (!node || node->k != YNode::MAP) return;
  for (auto& e : node->ents)
    if (e.key == key) {
      auto p = path; p.push_back(key);
      if (k + 1 == keys.size()) out.push_back({p, e.node, node, key, true});
      else ytree_walk(e.node, keys, k + 1, p, out);
      return;
    }
  auto p = path;
  if (k + 1 == keys.size()) { p.push_back(key); out.push_back({p, nullptr, node, key, true}); }
  else { for (size_t j = k; j < keys.size(); ++j) p.push_back(keys[j]); out.push_back({p, nullptr, nullptr, "", false}); }
}

inline std::vector<std::pair<std::string, std::optional<std::string>>> ytree_find(const std::string& text,
                                                                                  const std::vector<std::string>& keys) {
  std::vector<std::pair<std::string, std::optional<std::string>>> out;
  bool ok = true; YP root = ytree_parse(text, ok);
  if (!ok) return out;
  std::vector<YHit> hits; ytree_walk(root, keys, 0, {}, hits);
  for (auto& h : hits) {
    if (!h.node) out.push_back({ytree_join(h.path), std::nullopt});
    else if (h.node->k == YNode::VAL) out.push_back({ytree_join(h.path), h.node->w});
  }
  return out;
}

// every value a field reaches through the file's lists (omni_v28/wires.py yaml_locate)
inline std::vector<std::pair<std::string, std::optional<std::string>>> yaml_locate(const std::string& text, const std::string& field) {
  auto keys = yaml_keys(field);
  if (!yaml_has_sel(keys)) return {{field, yaml_get(text, keys)}};
  return ytree_find(text, keys);
}

inline size_t ytree_back(const std::vector<std::string>& lines, size_t at) {
  while (at > 0 && ystrip(lines[at - 1]).empty()) --at;
  return at;
}

inline std::optional<std::string> ytree_set(const std::string& text, const std::vector<std::string>& keys, const std::string& nv) {
  bool ok = true; YP root = ytree_parse(text, ok);
  if (!ok) return std::nullopt;
  std::vector<YHit> hits; ytree_walk(root, keys, 0, {}, hits);
  if (hits.size() != 1) return std::nullopt;
  auto& h = hits[0];
  auto lines = split_lines(text);
  if (h.node) {
    if (h.node->k != YNode::VAL) return std::nullopt;
    std::string& ln = lines[h.node->line];
    if (h.node->col > ln.size() || ln.compare(h.node->col, h.node->w.size(), h.node->w) != 0) return std::nullopt;
    ln = ln.substr(0, h.node->col) + nv + ln.substr(h.node->col + h.node->w.size());
    return join_lines(lines);
  }
  if (h.parent) {
    size_t at = ytree_back(lines, static_cast<size_t>(h.parent->last + 1));
    lines.insert(lines.begin() + static_cast<long>(at), std::string(static_cast<size_t>(h.parent->ind), ' ') + h.key + ": " + nv);
    return join_lines(lines);
  }
  YP node = root; size_t k = 0;
  while (k < keys.size()) {
    const std::string& key = keys[k];
    if (!key.empty() && key[0] == '[') {
      if (!node || node->k != YNode::SEQ) return std::nullopt;
      YSel s = ytree_sel(key);
      std::vector<YP> items;
      for (size_t i = 0; i < node->items.size(); ++i) if (ytree_item_ok(i, node->items[i].node, s)) items.push_back(node->items[i].node);
      if (items.size() != 1) return std::nullopt;
      node = items[0]; ++k;
      continue;
    }
    if (!node || node->k != YNode::MAP) return std::nullopt;
    YP next; bool found = false;
    for (auto& e : node->ents) if (e.key == key) { next = e.node; found = true; break; }
    if (!found) break;
    node = next; ++k;
  }
  std::vector<std::string> rest(keys.begin() + static_cast<long>(k), keys.end());
  if (rest.empty() || !node || node->k != YNode::MAP) return std::nullopt;
  for (auto& x : rest) if (!x.empty() && x[0] == '[') return std::nullopt;
  size_t at = ytree_back(lines, static_cast<size_t>(node->last + 1));
  std::vector<std::string> add;
  for (size_t j = 0; j < rest.size(); ++j)
    add.push_back(std::string(static_cast<size_t>(node->ind + 2 * static_cast<long long>(j)), ' ') + rest[j] +
                  (j + 1 == rest.size() ? ": " + nv : ":"));
  lines.insert(lines.begin() + static_cast<long>(at), add.begin(), add.end());
  return join_lines(lines);
}

inline std::optional<std::string> yaml_set_opt(const std::string& text, const std::vector<std::string>& keys, const std::string& nv) {
  if (yaml_has_sel(keys)) return ytree_set(text, keys, nv);
  return yaml_set(text, keys, nv);
}

// ---------------------------------------------------------------------------------------------------------------
// a setting a server takes live by its own command inside its pod (Valkey's CONFIG SET through valkey-cli; omni_v28/
// wires.py exec_value, exec_container: the same answer read the same way, the same container chosen)
inline std::optional<std::string> exec_value(const std::string& out, const std::string& field) {
  auto lines = split_lines(out);
  for (auto& l : lines) while (!l.empty() && l.back() == '\r') l.pop_back();
  if (lines.size() >= 2 && lines[0] == field) return lines[1];
  return std::nullopt;
}

inline std::string exec_container(const J& pod, const std::string& body) {
  const J* sp = pod.get("spec"); const J* cs = sp ? sp->get("containers") : nullptr;
  if (!cs || cs->t != J::ARR || cs->a->empty()) return "";
  auto str = [](const J& c, const char* k) { const J* v = c.get(k); return v && v->t == J::STR ? v->s : std::string(); };
  for (auto& c : *cs->a) if (!body.empty() && str(c, "name").find(body) != std::string::npos) return str(c, "name");
  for (auto& c : *cs->a) if (!body.empty() && str(c, "image").find(body) != std::string::npos) return str(c, "name");
  return str((*cs->a)[0], "name");
}

// ---------------------------------------------------------------------------------------------------------------
// a setting inside CoreDNS's Corefile, named plugin[.directive]#position ("cache#0", "cache.success#2"): the root zone's
// server block read as CoreDNS's reader takes it apart, the one word of the one line rewritten, or an argument or line
// CoreDNS's own default stands for written in at that default (v28/corefile_defaults_v28.csv); every other byte as it
// was (omni_v28/wires.py corefile_field, corefile_get, corefile_why, corefile_set: the same lines, words and reasons)
struct CfField { std::string plugin, directive; size_t pos = 0; };

inline bool cf_word_char(char c) { return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_'; }
inline bool cf_digit(char c) { return c >= '0' && c <= '9'; }

inline bool corefile_field(const std::string& f, CfField& out) {
  size_t i = 0, n = f.size();
  while (i < n && cf_word_char(f[i])) ++i;
  if (i == 0) return false;
  out.plugin = f.substr(0, i); out.directive.clear();
  if (i < n && f[i] == '.') {
    size_t b = ++i;
    while (i < n && cf_word_char(f[i])) ++i;
    if (i == b) return false;
    out.directive = f.substr(b, i - b);
  }
  if (i >= n || f[i] != '#') return false;
  size_t c = ++i;
  while (i < n && cf_digit(f[i])) ++i;
  if (i == c || i != n || i - c > 9) return false;
  out.pos = static_cast<size_t>(std::stoul(f.substr(c)));
  return true;
}

struct CfRow { std::string indent; std::vector<std::string> words; std::string comment; };

inline bool cf_blank(char c) { return c == ' ' || c == '\t' || c == '\r'; }

// one line taken apart: words split on blanks, a word that starts with a quote run to its closing quote (\" inside a
// "..." word), a "#" outside a quote the comment; false when a quote does not close on its line
inline bool cf_split(const std::string& line, CfRow& r) {
  size_t i = 0, n = line.size();
  while (i < n && cf_blank(line[i])) ++i;
  r.indent = line.substr(0, i); r.words.clear(); r.comment.clear();
  while (i < n) {
    char c = line[i];
    if (cf_blank(c)) { ++i; continue; }
    if (c == '#') {
      size_t e = n;
      while (e > i && cf_blank(line[e - 1])) --e;
      r.comment = line.substr(i, e - i);
      break;
    }
    size_t j = i + 1;
    if (c == '"' || c == '`') {
      while (j < n && line[j] != c) j += (c == '"' && line[j] == '\\') ? 2 : 1;
      if (j >= n) return false;
      ++j;
    } else {
      while (j < n && !cf_blank(line[j]) && line[j] != '#') ++j;
    }
    r.words.push_back(line.substr(i, j - i));
    i = j;
  }
  return true;
}

inline std::string cf_zone(const std::string& key) {
  std::string k = key;
  size_t s = k.find("://");
  if (s != std::string::npos) k = k.substr(s + 3);
  size_t c = k.rfind(':');
  if (c != std::string::npos && c + 1 < k.size()) {
    bool digits = true;
    for (size_t i = c + 1; i < k.size(); ++i) if (!cf_digit(k[i])) digits = false;
    if (digits) k = k.substr(0, c);
  }
  return k.empty() ? "." : k;
}

struct CfLoc {
  std::string why;                       // "" when found
  std::vector<std::string> lines;
  std::vector<CfRow> rows;
  std::vector<long> close;               // the line that closes the block a line opens (-1: none)
  std::vector<size_t> depth;
  long j = -1, k = -1;                   // the plugin's line, the directive's (-1: not written)
};

inline CfLoc corefile_locate(const std::string& text, const std::string& field) {
  CfLoc L; CfField f;
  if (!corefile_field(field, f)) { L.why = "not the name of a Corefile setting (plugin[.directive]#position); left native"; return L; }
  L.lines = split_lines(text);
  L.close.assign(L.lines.size(), -1);
  std::vector<size_t> stack;
  for (size_t i = 0; i < L.lines.size(); ++i) {
    CfRow r;
    if (!cf_split(L.lines[i], r)) { L.why = "the Corefile cannot be read here (a quote left open on its line); left native"; return L; }
    L.rows.push_back(r);
    L.depth.push_back(stack.size());
    const auto& w = L.rows.back().words;
    if (w.size() == 1 && w[0] == "}") {
      if (stack.empty()) { L.why = "the braces of the Corefile do not match; left native"; return L; }
      L.close[stack.back()] = static_cast<long>(i); stack.pop_back();
      continue;
    }
    for (size_t k = 0; k < w.size(); ++k)
      if (w[k] == "}" || (w[k] == "{" && k != w.size() - 1)) { L.why = "the Corefile writes a brace inside a line; left native"; return L; }
    if (!w.empty() && w.back() == "{") stack.push_back(i);
  }
  if (!stack.empty()) { L.why = "the braces of the Corefile do not match; left native"; return L; }
  long server = -1;
  for (size_t i = 0; i < L.rows.size() && server < 0; ++i) {
    const auto& w = L.rows[i].words;
    if (L.depth[i] != 0 || w.empty() || w.back() != "{") continue;
    for (size_t q = 0; q + 1 < w.size() && server < 0; ++q) {
      std::string cur;
      for (size_t c = 0; c <= w[q].size(); ++c) {
        if (c == w[q].size() || w[q][c] == ',') {
          if (!cur.empty() && cf_zone(cur) == ".") { server = static_cast<long>(i); break; }
          cur.clear();
        } else cur += w[q][c];
      }
    }
  }
  if (server < 0) { L.why = "no server block for the root zone (.) in the Corefile; left native"; return L; }
  std::vector<size_t> found;
  for (long i = server + 1; i < L.close[static_cast<size_t>(server)]; ++i)
    if (L.depth[static_cast<size_t>(i)] == 1 && !L.rows[static_cast<size_t>(i)].words.empty() &&
        L.rows[static_cast<size_t>(i)].words[0] == f.plugin) found.push_back(static_cast<size_t>(i));
  if (found.empty()) { L.why = "no " + f.plugin + " plugin in the root server block; a plugin is never added; left native"; return L; }
  if (found.size() > 1) { L.why = "the " + f.plugin + " plugin is written more than once in the root server block; left native"; return L; }
  L.j = static_cast<long>(found[0]);
  if (!f.directive.empty() && L.rows[found[0]].words.back() == "{") {
    std::vector<size_t> hits;
    for (long i = L.j + 1; i < L.close[found[0]]; ++i)
      if (L.depth[static_cast<size_t>(i)] == 2 && !L.rows[static_cast<size_t>(i)].words.empty() &&
          L.rows[static_cast<size_t>(i)].words[0] == f.directive) hits.push_back(static_cast<size_t>(i));
    if (hits.size() > 1) { L.why = "the " + f.directive + " line is written more than once in the " + f.plugin + " block; left native"; return L; }
    L.k = hits.empty() ? -1 : static_cast<long>(hits[0]);
  }
  return L;
}

inline std::vector<std::string> cf_args(const std::vector<std::string>& w) {
  if (w.empty()) return {};
  size_t end = w.back() == "{" ? w.size() - 1 : w.size();
  return std::vector<std::string>(w.begin() + 1, w.begin() + static_cast<long>(std::max<size_t>(end, 1)));
}

inline bool cf_whole(const std::string& s) {
  size_t i = (!s.empty() && (s[0] == '+' || s[0] == '-')) ? 1 : 0;
  if (i == s.size()) return false;
  for (; i < s.size(); ++i) if (!cf_digit(s[i])) return false;
  return true;
}

inline size_t cf_lead(const std::vector<std::string>& args) {
  size_t n = 0;
  while (n < args.size() && cf_whole(args[n])) ++n;
  return n;
}

using CfDefaults = std::map<std::string, std::string>;
inline std::optional<std::string> corefile_get(const std::string& text, const std::string& field, const CfDefaults& d);

// CoreDNS's own value for a setting the Corefile does not write: the table's plain value; "other#n|value" that other
// setting as written, else the value; nullopt where the table has none
inline std::optional<std::string> cf_default(const std::string& text, const std::string& field, const CfDefaults& d) {
  auto it = d.find(field);
  if (it == d.end() || it->second.empty()) return std::nullopt;
  size_t bar = it->second.find('|');
  if (bar == std::string::npos) return it->second;
  auto v = corefile_get(text, it->second.substr(0, bar), CfDefaults{});
  return v ? v : std::optional<std::string>(it->second.substr(bar + 1));
}

inline std::optional<std::string> corefile_get(const std::string& text, const std::string& field, const CfDefaults& d) {
  CfLoc L = corefile_locate(text, field);
  if (!L.why.empty()) return std::nullopt;
  CfField f; corefile_field(field, f);
  if (f.directive.empty()) {
    auto args = cf_args(L.rows[static_cast<size_t>(L.j)].words);
    return f.pos < cf_lead(args) ? std::optional<std::string>(args[f.pos]) : cf_default(text, field, d);
  }
  if (L.k < 0) {
    if (!cf_default(text, f.plugin + "." + f.directive + "#0", d)) return std::nullopt;
    return cf_default(text, field, d);
  }
  auto args = cf_args(L.rows[static_cast<size_t>(L.k)].words);
  return f.pos < args.size() ? std::optional<std::string>(args[f.pos]) : cf_default(text, field, d);
}

inline std::optional<std::string> corefile_set(const std::string& text, const std::string& field, const std::string& nv,
                                               const CfDefaults& d);

// why a setting is left native ("" when it can be moved: its value known and a new one placeable)
inline std::string corefile_why(const std::string& text, const std::string& field, const CfDefaults& d) {
  CfLoc L = corefile_locate(text, field);
  if (!L.why.empty()) return L.why;
  if (auto v = corefile_get(text, field, d)) {
    if (!corefile_set(text, field, *v, d))
      return "an argument before it is not written and has no fixed value in CoreDNS (it follows another setting, or has none); nothing is added; left native";
    return "";
  }
  CfField f; corefile_field(field, f);
  if (!f.directive.empty() && L.k < 0)
    return "no " + f.directive + " line in the " + f.plugin + " block, and its absence means off or no limit; nothing is added; left native";
  return "not written in the Corefile, and CoreDNS runs no one value for it; nothing is added; left native";
}

inline std::string cf_line(const CfRow& r, const std::vector<std::string>& words) {
  std::string o = r.indent;
  for (size_t i = 0; i < words.size(); ++i) o += (i ? " " : "") + words[i];
  return r.comment.empty() ? o : o + " " + r.comment;
}

// the Corefile with the setting at nv; nullopt where it cannot be placed without changing anything else
inline std::optional<std::string> corefile_set(const std::string& text, const std::string& field, const std::string& nv,
                                               const CfDefaults& d) {
  CfLoc L = corefile_locate(text, field);
  if (!L.why.empty()) return std::nullopt;
  CfField f; corefile_field(field, f);
  auto fill = [&](const std::string& name, size_t have, size_t upto, std::vector<std::string>& out) {
    for (size_t p = have; p < upto; ++p) {       // CoreDNS's own fixed values; one that follows another setting never
      auto it = d.find(name + "#" + std::to_string(p));                 // written in (written, it would stop following)
      if (it != d.end() && it->second.find('|') != std::string::npos) return false;
      auto v = cf_default(text, name + "#" + std::to_string(p), d);
      if (!v) return false;
      out.push_back(*v);
    }
    return true;
  };
  const size_t j = static_cast<size_t>(L.j);
  const auto& words = L.rows[j].words;
  const bool opens = words.back() == "{";
  if (f.directive.empty()) {
    auto args = cf_args(words);
    size_t lead = cf_lead(args);
    if (f.pos < lead) args[f.pos] = nv;
    else {
      std::vector<std::string> more;
      if (!fill(f.plugin, lead, f.pos, more)) return std::nullopt;
      more.push_back(nv);
      args.insert(args.begin() + static_cast<long>(lead), more.begin(), more.end());
    }
    std::vector<std::string> nw{words[0]};
    nw.insert(nw.end(), args.begin(), args.end());
    if (opens) nw.push_back("{");
    L.lines[j] = cf_line(L.rows[j], nw);
    return join_lines(L.lines);
  }
  const std::string name = f.plugin + "." + f.directive;
  if (L.k >= 0) {
    const size_t k = static_cast<size_t>(L.k);
    const auto& dw = L.rows[k].words;
    auto args = cf_args(dw);
    if (f.pos < args.size()) args[f.pos] = nv;
    else {
      if (!fill(name, args.size(), f.pos, args)) return std::nullopt;
      args.push_back(nv);
    }
    std::vector<std::string> nw{dw[0]};
    nw.insert(nw.end(), args.begin(), args.end());
    if (dw.back() == "{") nw.push_back("{");
    L.lines[k] = cf_line(L.rows[k], nw);
    return join_lines(L.lines);
  }
  if (!cf_default(text, name + "#0", d)) return std::nullopt;
  std::vector<std::string> more;
  if (!fill(name, 0, f.pos, more)) return std::nullopt;
  std::string line = f.directive;
  for (auto& m : more) line += " " + m;
  line += " " + nv;
  if (opens) {
    std::string indent = L.rows[j].indent + "    ";
    for (long i = L.j + 1; i < L.close[j]; ++i)
      if (L.depth[static_cast<size_t>(i)] == 2 && !L.rows[static_cast<size_t>(i)].words.empty()) { indent = L.rows[static_cast<size_t>(i)].indent; break; }
    L.lines.insert(L.lines.begin() + L.close[j], indent + line);
  } else {
    std::vector<std::string> nw = words; nw.push_back("{");
    L.lines[j] = cf_line(L.rows[j], nw);
    std::vector<std::string> add{L.rows[j].indent + "    " + line, L.rows[j].indent + "}"};
    L.lines.insert(L.lines.begin() + static_cast<long>(j) + 1, add.begin(), add.end());
  }
  return join_lines(L.lines);
}

}  // namespace omniv28
