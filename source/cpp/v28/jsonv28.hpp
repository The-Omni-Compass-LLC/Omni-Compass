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


// ---------------------------------------------------------------------------------------------------------------
// a setting in a manager's configuration file in a ConfigMap key: the one line holding it found by its indented key path
// and rewritten (or inserted under its parent); every other byte as it was (omni_v28/wires.py yaml_keys, yaml_get,
// yaml_set: the same lines, the same way)
inline std::vector<std::string> yaml_keys(const std::string& field) {
  std::vector<std::string> out; std::string cur;
  for (size_t i = 0; i < field.size(); ++i) {
    char ch = field[i];
    if (ch == '[') {
      size_t j = field.find(']', i);
      if (!cur.empty()) { out.push_back(cur); cur.clear(); }
      out.push_back(field.substr(i + 1, j - i - 1));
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

// the setting's value as written; nullopt when the key is not in the document
inline std::optional<std::string> yaml_get(const std::string& text, const std::vector<std::string>& keys) {
  for (auto& y : yaml_scan(split_lines(text))) if (y.path == keys && y.has_val) return y.val;
  return std::nullopt;
}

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
