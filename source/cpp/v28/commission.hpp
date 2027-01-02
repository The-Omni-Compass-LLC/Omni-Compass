// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
// Self-wiring, commissioning: the C++ twin of omni_v28/commission.py (the twenty-fifth stamp). The same three hands (read
// a lever, write a lever the system may refuse, measure the body for a window) and the same mechanism, line for line:
// the screen (native, notch, native, repeated; a lever kept only where the 95% interval of its repeats excludes zero),
// the sham beside it, the pairs (the fold-over 00 10 01 11 11 01 10 00 and the interaction on the log scale), one writer
// (a lever that holds a value Omni did not leave is someone else's: Foreign, nothing overwritten), the master switch read
// before every move (Stopped, the hand-back never blocked), every write held to the lever's declared envelope, a memory
// setting only raised, time values stepped in their own unit, the deadline after which no new try starts. Floats are
// summed as Python's sum() sums them (Neumaier's compensated sum from Python 3.12, left to right before), numbers are
// written as Python's repr writes them, and Student's t is the engine's own (cpp/src/student_t.cpp), so the two twins
// agree to the last bit: tools/commission_v28_parity.py and tests/test_stamp25_v28.py hold them to it.
#pragma once
#include <algorithm>
#include <charconv>
#include <cmath>
#include <cstdio>
#include <exception>
#include <functional>
#include <map>
#include <math.h>
#include <optional>
#include <regex>
#include <string>
#include <vector>

#include "jsonv28.hpp"
#include "omnicompass/student_t.hpp"

namespace omniv28 {
namespace commission {

// ---------------------------------------------------------------------------------------------------------------------
// Python's arithmetic and Python's text
inline bool NEUMAIER = true;   // Python 3.12 and later: sum() of floats is Neumaier's compensated sum

inline double pysum(const std::vector<double>& xs) {
  double f = 0.0, c = 0.0;
  if (!NEUMAIER) {
    for (double x : xs) f += x;
    return f;
  }
  bool first = true;
  for (double x : xs) {
    if (first) { f = 0.0 + x; first = false; continue; }     // int 0 + the first float, then the compensated loop
    double t = f + x;
    if (std::fabs(f) >= std::fabs(x)) c += (f - t) + x;
    else c += (x - t) + f;
    f = t;
  }
  if (c != 0.0 && std::isfinite(c)) f += c;
  return f;
}

// x ** y as Python computes it: the C library's pow, called (never folded by the compiler: GCC turns pow(x, 2.0) into
// x * x, and the library's pow(x, 2.0) can differ from x * x in the last bit; the first seeded case that showed it
// is in tests/test_stamp25_v28.py)
inline double py_pow(double x, double y) {
  static double (*volatile libm)(double, double) = &::pow;
  return libm(x, y);
}
// math.log and math.exp the same way: the library's, at run time (a constant such as log(1.02) is otherwise worked out
// by the compiler, correctly rounded, where the library's may differ in the last bit)
inline double py_log(double x) {
  static double (*volatile libm)(double) = &::log;
  return libm(x);
}
inline double py_exp(double x) {
  static double (*volatile libm)(double) = &::exp;
  return libm(x);
}

// repr(float): the shortest text that reads back to the same float; fixed between 1e-4 and 1e16, else an exponent
inline std::string py_repr(double x) {
  if (std::isnan(x)) return "nan";
  if (std::isinf(x)) return x > 0 ? "inf" : "-inf";
  char buf[64];
  auto r = std::to_chars(buf, buf + sizeof buf, x, std::chars_format::scientific);
  std::string s(buf, r.ptr);
  bool neg = !s.empty() && s[0] == '-';
  if (neg) s = s.substr(1);
  size_t e = s.find('e');
  std::string mant = s.substr(0, e), digits;
  int ex = std::stoi(s.substr(e + 1));
  for (char c : mant)
    if (c != '.') digits += c;
  int decpt = ex + 1, nd = static_cast<int>(digits.size());
  std::string out;
  if (decpt <= -4 || decpt > 16) {
    out = digits.substr(0, 1);
    if (nd > 1) out += "." + digits.substr(1);
    int e2 = decpt - 1;
    char eb[16];
    std::snprintf(eb, sizeof eb, "e%c%02d", e2 < 0 ? '-' : '+', e2 < 0 ? -e2 : e2);
    out += eb;
  } else if (decpt <= 0) {
    out = "0." + std::string(-decpt, '0') + digits;
  } else if (decpt < nd) {
    out = digits.substr(0, decpt) + "." + digits.substr(decpt);
  } else {
    out = digits + std::string(decpt - nd, '0') + ".0";
  }
  return (neg ? "-" : "") + out;
}

// str(int(x)) for a finite float with no fraction: its exact digits
inline std::string int_text(double x) {
  char buf[400];
  std::snprintf(buf, sizeof buf, "%.0f", x);
  std::string s = buf;
  return s == "-0" ? "0" : s;
}

// a non-negative decimal integer plus or minus one, or doubled, or halved (floor): Python's exact integers
inline std::string dec_inc(std::string s) {
  int k = static_cast<int>(s.size()) - 1;
  while (k >= 0 && s[k] == '9') s[k--] = '0';
  if (k < 0) return "1" + s;
  ++s[k];
  return s;
}
inline std::string dec_dec(std::string s) {                  // s >= 1
  int k = static_cast<int>(s.size()) - 1;
  while (k >= 0 && s[k] == '0') s[k--] = '9';
  --s[k];
  size_t b = 0;
  while (b + 1 < s.size() && s[b] == '0') ++b;
  return s.substr(b);
}
inline std::string dec_double(const std::string& s) {
  std::string out;
  int carry = 0;
  for (int k = static_cast<int>(s.size()) - 1; k >= 0; --k) {
    int d = (s[k] - '0') * 2 + carry;
    out += static_cast<char>('0' + d % 10);
    carry = d / 10;
  }
  if (carry) out += static_cast<char>('0' + carry);
  std::reverse(out.begin(), out.end());
  return out;
}
inline std::string dec_half(const std::string& s) {
  std::string out;
  int rem = 0;
  for (char c : s) {
    int d = rem * 10 + (c - '0');
    out += static_cast<char>('0' + d / 2);
    rem = d % 2;
  }
  size_t b = 0;
  while (b + 1 < out.size() && out[b] == '0') ++b;
  return out.substr(b);
}
// the exact integer n = int(x) (x finite, no fraction) plus delta (+1 or -1), as Python's str(n + delta)
inline std::string int_plus(double x, int delta) {
  std::string t = int_text(x);
  bool neg = !t.empty() && t[0] == '-';
  std::string mag = neg ? t.substr(1) : t;
  if (!neg) {
    if (delta > 0) return dec_inc(mag);
    if (mag == "0") return "-1";
    return dec_dec(mag);
  }
  if (delta < 0) return "-" + dec_inc(mag);
  std::string m = dec_dec(mag);                              // -(mag) + 1 = -(mag - 1)
  return m == "0" ? "0" : "-" + m;
}

inline bool is_ws(char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f'; }
inline std::string strip(const std::string& s) {
  size_t b = 0, e = s.size();
  while (b < e && is_ws(s[b])) ++b;
  while (e > b && is_ws(s[e - 1])) --e;
  return s.substr(b, e - b);
}
inline std::string lower(std::string s) {
  for (char& c : s)
    if (c >= 'A' && c <= 'Z') c = static_cast<char>(c - 'A' + 'a');
  return s;
}

// float(str(v).strip()): Python's float grammar (digits with single underscores between them, a point, an exponent,
// inf, infinity and nan in any case, a sign); nullopt for anything else
inline std::optional<double> num(const std::string& v) {
  std::string s = strip(v);
  if (s.empty()) return std::nullopt;
  size_t p = 0;
  std::string clean;
  if (s[p] == '+' || s[p] == '-') clean += s[p++];
  std::string rest = lower(s.substr(p));
  if (rest == "inf" || rest == "infinity") return clean == "-" ? -INFINITY : INFINITY;
  if (rest == "nan") return clean == "-" ? -NAN : NAN;
  auto digits = [&](bool& any) {                            // digit (["_"] digit)*
    any = false;
    while (p < s.size() && std::isdigit(static_cast<unsigned char>(s[p]))) {
      clean += s[p++];
      any = true;
      if (p + 1 < s.size() && s[p] == '_' && std::isdigit(static_cast<unsigned char>(s[p + 1]))) ++p;
    }
    return true;
  };
  bool intpart = false, frac = false;
  digits(intpart);
  if (p < s.size() && s[p] == '.') {
    clean += s[p++];
    digits(frac);
  }
  if (!intpart && !frac) return std::nullopt;
  if (p < s.size() && (s[p] == 'e' || s[p] == 'E')) {
    clean += s[p++];
    if (p < s.size() && (s[p] == '+' || s[p] == '-')) clean += s[p++];
    bool ex = false;
    digits(ex);
    if (!ex) return std::nullopt;
  }
  if (p != s.size()) return std::nullopt;
  return std::strtod(clean.c_str(), nullptr);
}

// a time value as a program takes it ("30s", "500ms", "2m", "1h"): its number and unit; the pattern of commission.py
inline bool duration(const std::string& s, double& t, std::string& unit) {
  static const std::regex D("^([0-9]+(?:\\.[0-9]+)?)(ms|s|m|h)$");
  std::smatch m;
  if (!std::regex_match(s, m, D)) return false;
  t = std::strtod(m[1].str().c_str(), nullptr);
  unit = m[2].str();
  return true;
}

// (number, unit): a plain number with unit "", a time value with its own; has = false for anything else
struct Mag { bool has = false; double v = 0; std::string unit; };
inline Mag magnitude(const std::string& value) {
  Mag m;
  if (auto x = num(value)) { m.has = true; m.v = *x; return m; }
  double t;
  std::string u;
  if (duration(strip(value), t, u)) { m.has = true; m.v = t; m.unit = u; }
  return m;
}

inline bool is_integer(double x) { return std::isfinite(x) && std::floor(x) == x; }

inline std::string with_unit(double x, const std::string& unit) {
  return (is_integer(x) ? int_text(x) : py_repr(x)) + unit;
}

inline const std::vector<std::string> SCREEN_KINDS = {"threads", "batching", "pacing", "layout", "memory"};

// the neighbours of a setting's value, one step each way (commission.py notches, the same)
inline std::vector<std::string> notches(const std::string& value, const std::string& kind,
                                        const std::optional<std::string>& envelope) {
  std::string s = lower(strip(value));
  if (s == "yes" || s == "no") {
    if (kind == "memory") return {};
    return {s == "yes" ? "no" : "yes"};
  }
  std::optional<double> v = num(value);
  double t;
  std::string unit;
  if (!v && kind != "memory" && duration(strip(value), t, unit)) {
    if (t <= 0.0) return {};
    std::vector<std::string> out = {with_unit(t * 2.0, unit)};
    if (t >= 2.0) out.push_back(with_unit(t / 2.0, unit));
    return out;
  }
  if (!v || !std::isfinite(*v)) return {};
  double x = *v;
  if (kind == "memory") {
    std::optional<double> cap = envelope ? num(*envelope) : std::nullopt;
    if (x <= 0 || !cap || *cap <= x) return {};
    double tt = *cap < x * 2.0 ? *cap : x * 2.0;           // Python's min: the first of two equals
    return {is_integer(tt) ? int_text(tt) : py_repr(tt)};
  }
  if (is_integer(x)) {
    if (x < 8) {
      std::vector<std::string> out = {int_plus(x, +1)};
      if (x >= 1) out.push_back(int_plus(x, -1));
      return out;
    }
    std::string mag = int_text(x);                          // x >= 8: exact doubling and floor halving
    return {dec_double(mag), dec_half(mag)};
  }
  return {py_repr(x * 2.0), py_repr(x / 2.0)};
}

// ---------------------------------------------------------------------------------------------------------------------
// the hands, the readings and the verdict arithmetic
struct Reading {
  bool present = false;
  double work = 0, cost = 0;
};
inline bool good(const Reading& m) {
  return m.present && std::isfinite(m.work) && m.work > 0.0 && std::isfinite(m.cost) && m.cost > 0.0;
}

struct Hands {
  std::function<std::string(const std::string&)> read;
  std::function<bool(const std::string&, const std::string&, const std::string&)> write;   // lever, value, expect
  std::function<Reading()> measure;
  std::function<bool()> stop;          // empty: no master switch given
  std::function<double()> clock;
};

struct Foreign { std::string lever; };
struct HandBack : Foreign {};   // Omni's own value the system would not take back (commission.py HandBack)
struct Stopped { std::string lever; };

struct Iv { bool has = false; double m = 0, lo = 0, hi = 0; };
inline Iv interval_of(const std::vector<double>& xs) {
  Iv r;
  size_t n = xs.size();
  if (n < 2) return r;
  double m = pysum(xs) / static_cast<double>(n);
  std::vector<double> sq;
  for (double x : xs) sq.push_back(py_pow(x - m, 2.0));
  double sd = py_pow(pysum(sq) / static_cast<double>(n - 1), 0.5);
  double h = omnicompass::t95(static_cast<int>(n - 1)) * sd / py_pow(static_cast<double>(n), 0.5);
  r.has = true;
  r.m = m;
  r.lo = m - h;
  r.hi = m + h;
  return r;
}
inline bool clears(const Iv& iv) { return iv.has && (iv.lo > 0.0 || iv.hi < 0.0); }

// ---------------------------------------------------------------------------------------------------------------------
// JSON out, as json.dumps writes the Python twin's result
inline J jnull() { return J(); }
inline J jb(bool b) { J v; v.t = J::BOOL; v.b = b; return v; }
inline J ji(long long i) { J v; v.t = J::INT; v.i = i; return v; }
inline J jd(double d) {
  J v;
  v.t = J::DBL;
  v.d = d;
  v.s = std::isnan(d) ? "NaN" : std::isinf(d) ? (d > 0 ? "Infinity" : "-Infinity") : py_repr(d);
  return v;
}
inline J js(const std::string& s) { return jstring(s); }
inline J jarr() { J v; v.t = J::ARR; v.a = std::make_shared<JArr>(); return v; }
inline J jobj() { J v; v.t = J::OBJ; v.o = std::make_shared<JObj>(); return v; }
inline void put(J& o, const std::string& k, J v) { o.o->emplace_back(k, std::move(v)); }
inline J jiv(const Iv& iv) {
  if (!iv.has) return jnull();
  J a = jarr();
  a.a->push_back(jd(iv.m));
  a.a->push_back(jd(iv.lo));
  a.a->push_back(jd(iv.hi));
  return a;
}
inline J jpair(const std::string& a, const std::string& b) {
  J x = jarr();
  x.a->push_back(js(a));
  x.a->push_back(js(b));
  return x;
}

// ---------------------------------------------------------------------------------------------------------------------
// one writer, the screen of one lever, the pair test (commission.py set_lever, screen_lever, pair_test)
inline bool set_lever(Hands& h, const std::string& lever, const std::string& expect, const std::string& value,
                      bool use_stop) {
  if (h.read(lever) != expect) throw Foreign{lever};
  if (use_stop && h.stop && h.stop()) throw Stopped{lever};
  if (!h.write(lever, value, expect)) {
    std::string now = h.read(lever);
    if (now != expect && now != value) throw Foreign{lever};
    return false;
  }
  return h.read(lever) == value;
}

// Omni's value (at) back to the lever's original, read back (commission.py hand_back)
inline void hand_back(Hands& h, const std::string& lever, const std::string& at, const std::string& original) {
  if (set_lever(h, lever, at, original, false)) return;
  std::string now = h.read(lever);
  if (now == original) return;
  if (now == at) throw HandBack{{lever + " (held at " + at + ")"}};
  throw Foreign{lever};
}

inline J screen_lever(Hands& h, const std::string& lever, const std::string& original, const std::string& notch,
                      int reps, bool use_stop) {
  std::vector<double> dw, dc;
  int missing = 0;
  bool stops = use_stop && static_cast<bool>(h.stop);
  for (int r = 0; r < reps; ++r) {
    if (stops && h.stop()) throw Stopped{lever};
    Reading a1 = h.measure();
    if (!set_lever(h, lever, original, notch, use_stop)) {
      std::string now = h.read(lever);
      if (now == notch) hand_back(h, lever, notch, original);
      else if (now != original) throw Foreign{lever};
      J row = jobj();
      put(row, "lever", js(lever));
      put(row, "notch", js(notch));
      put(row, "refused", jb(true));
      return row;
    }
    Reading b = h.measure();
    hand_back(h, lever, notch, original);
    if (stops && h.stop()) throw Stopped{lever};
    Reading a2 = h.measure();
    if (!(good(a1) && good(b) && good(a2))) {
      ++missing;
      continue;
    }
    dw.push_back(py_log(b.work) - (py_log(a1.work) + py_log(a2.work)) / 2.0);
    dc.push_back(py_log(b.cost) - (py_log(a1.cost) + py_log(a2.cost)) / 2.0);
  }
  Iv work = interval_of(dw), cost = interval_of(dc);
  bool ok = missing == 0;
  double l2 = py_log(1.02);
  bool better = ok && work.has && cost.has &&
                ((work.lo > 0.0 && cost.hi < l2) || (cost.hi < 0.0 && work.lo > -l2));
  J row = jobj();
  put(row, "lever", js(lever));
  put(row, "notch", js(notch));
  put(row, "refused", jb(false));
  put(row, "repeats", ji(static_cast<long long>(dw.size())));
  put(row, "missing", ji(missing));
  put(row, "work", jiv(work));
  put(row, "cost", jiv(cost));
  put(row, "moved", jb(ok && (clears(work) || clears(cost))));
  put(row, "better", jb(better));
  return row;
}

inline J pair_test(Hands& h, const std::string& la, const std::string& oa, const std::string& na, const std::string& lb,
                   const std::string& ob, const std::string& nb, int reps, bool use_stop) {
  static const char* ORDER[8] = {"00", "10", "01", "11", "11", "01", "10", "00"};
  static const char* STATES[4] = {"00", "10", "01", "11"};
  std::map<std::string, std::string> cur = {{la, oa}, {lb, ob}};
  std::map<std::string, std::vector<double>> rows[2];       // work, cost: A, B, I
  int missing = 0;
  bool refused = false;
  std::exception_ptr err;
  try {
    for (int r = 0; r < reps && !refused; ++r) {
      std::map<std::string, std::vector<double>> y[2];
      for (const char* st : ORDER) {
        struct Side { const std::string* lever; char on; const std::string* orig; const std::string* notch; };
        Side sides[2] = {{&la, st[0], &oa, &na}, {&lb, st[1], &ob, &nb}};
        for (auto& sd : sides) {
          const std::string& want = sd.on == '1' ? *sd.notch : *sd.orig;
          if (cur[*sd.lever] != want) {
            if (!set_lever(h, *sd.lever, cur[*sd.lever], want, use_stop && want != *sd.orig)) {
              std::string now = h.read(*sd.lever);
              if (now == want) cur[*sd.lever] = want;       // reported refused yet taken: handed back below
              else if (now != cur[*sd.lever]) throw Foreign{*sd.lever};   // someone else's value, never written over
              refused = true;
              break;
            }
            cur[*sd.lever] = want;
          }
        }
        if (refused) break;
        Reading g = h.measure();
        if (good(g)) {
          y[0][st].push_back(py_log(g.work));
          y[1][st].push_back(py_log(g.cost));
        } else {
          ++missing;
        }
      }
      if (refused) break;
      bool empty = false;
      for (const char* st : STATES)
        if (y[0][st].empty()) empty = true;
      if (empty) continue;
      for (int k = 0; k < 2; ++k) {
        std::map<std::string, double> m;
        for (const char* st : STATES) m[st] = pysum(y[k][st]) / static_cast<double>(y[k][st].size());
        rows[k]["A"].push_back((m["10"] + m["11"] - m["00"] - m["01"]) / 2.0);
        rows[k]["B"].push_back((m["01"] + m["11"] - m["00"] - m["10"]) / 2.0);
        rows[k]["I"].push_back(m["11"] - m["10"] - m["01"] + m["00"]);
      }
    }
  } catch (...) {
    err = std::current_exception();
  }
  // every lever handed back on its own; those that could not be are named after all were tried
  std::vector<std::string> held;
  bool back = false;
  std::pair<const std::string*, const std::string*> backs[2] = {{&la, &oa}, {&lb, &ob}};
  for (auto& [lever, orig] : backs) {
    if (cur[*lever] != *orig) {
      try {
        hand_back(h, *lever, cur[*lever], *orig);
        cur[*lever] = *orig;
      } catch (const HandBack& e) {
        held.push_back(e.lever);
        back = true;
      } catch (const Foreign&) {
        held.push_back(*lever);
      }
    }
  }
  if (!held.empty()) {
    std::string j;
    for (size_t k = 0; k < held.size(); ++k) j += (k ? "," : "") + held[k];
    if (back) throw HandBack{{j}};
    throw Foreign{j};
  }
  if (err) std::rethrow_exception(err);
  J out = jobj();
  put(out, "pair", jpair(la, lb));
  if (refused) {
    put(out, "refused", jb(true));
    return out;
  }
  put(out, "notches", jpair(na, nb));
  put(out, "from", jpair(oa, ob));
  put(out, "refused", jb(false));
  put(out, "missing", ji(missing));
  Iv ivs[2][3];
  const char* names[3] = {"A", "B", "I"};
  for (int k = 0; k < 2; ++k) {
    J e = jobj();
    for (int q = 0; q < 3; ++q) {
      ivs[k][q] = interval_of(rows[k][names[q]]);
      put(e, names[q], jiv(ivs[k][q]));
    }
    put(out, k == 0 ? "work" : "cost", e);
  }
  if (missing) {
    put(out, "together", js("no verdict: a reading was missing"));
    return out;
  }
  const Iv &iw = ivs[0][2], &ic = ivs[1][2];
  bool helps = (iw.has && iw.lo > 0.0) || (ic.has && ic.hi < 0.0);
  bool hurts = (iw.has && iw.hi < 0.0) || (ic.has && ic.lo > 0.0);
  put(out, "together", js(helps && hurts ? "the runs disagree" : helps ? "help each other" :
                          hurts ? "get in each other's way" : "act apart (no interaction beyond the noise)"));
  return out;
}

// ---------------------------------------------------------------------------------------------------------------------
// a lever as the plug names it, the envelope, and the screen over them all (commission.py within, screen)
struct Lever {
  std::string lever, value, kind;
  bool live = false;
  std::optional<std::string> envelope, floor;
  std::vector<std::string> notches;   // trial values the plug names; empty: the mechanism's own notches
};

inline bool within(const Lever& x, const std::string& value) {
  Mag vm = magnitude(value);
  std::optional<double> base = num(x.value);
  if (vm.has && !std::isfinite(vm.v)) return false;
  if (x.kind == "memory") {
    std::optional<double> v = num(value);
    std::optional<double> cap = x.envelope ? num(*x.envelope) : std::nullopt;
    return v && base && cap && *base < *v && *v <= *cap;
  }
  const std::pair<const std::optional<std::string>*, bool> bounds[2] = {{&x.envelope, true}, {&x.floor, false}};
  for (auto& [bound, above] : bounds) {
    if (*bound) {
      Mag b = magnitude(**bound);
      if (!vm.has || !b.has || vm.unit != b.unit || (above ? vm.v > b.v : vm.v < b.v)) return false;
    }
  }
  return true;
}

struct Options {
  int reps = 3, pairs_k = 3;
  std::optional<std::string> only;
  std::vector<std::string> kinds = SCREEN_KINDS;
  bool use_stop = false, atomic = true, exclusive = false;
  std::optional<double> deadline;
};

inline J screen(const std::vector<Lever>& levers, Hands& hands, const Options& o) {
  if (!o.atomic && !o.exclusive) {
    J out = jobj();
    put(out, "refused", js("this plug cannot test the value at the source in the same write; without sole control "
                           "granted by the operator (exclusive) the mechanism abstains and writes nothing"));
    put(out, "screened", jarr());
    put(out, "sham", jobj());
    put(out, "moved", jarr());
    put(out, "pairs", jarr());
    return out;
  }
  std::map<std::string, const Lever*> spec;
  for (auto& x : levers) spec[x.lever] = &x;               // the last of a name, as a dict comprehension keeps it
  Hands h = hands;
  auto inner = hands.write;
  h.write = [&spec, inner](const std::string& lever, const std::string& value, const std::string& expect) {
    auto it = spec.find(lever);
    if (it != spec.end() && value != it->second->value && !within(*it->second, value)) return false;
    return inner(lever, value, expect);
  };
  std::vector<J> rows;
  J untried = jarr();
  auto late = [&]() { return o.deadline && h.clock() > *o.deadline; };
  std::optional<std::regex> only;
  if (o.only && !o.only->empty()) only = std::regex(*o.only);
  for (auto& x : levers) {
    if (!x.live || std::find(o.kinds.begin(), o.kinds.end(), x.kind) == o.kinds.end()) continue;
    if (only && !std::regex_search(x.lever, *only)) continue;
    std::vector<std::string> ns = !x.notches.empty() ? x.notches : notches(x.value, x.kind, x.envelope);
    for (auto& notch : ns) {
      if (notch == x.value) {                                 // a trial value the lever already holds: nothing to try
        J row = jobj();
        put(row, "lever", js(x.lever));
        put(row, "notch", js(notch));
        put(row, "refused", jb(true));
        put(row, "why", js("the lever already holds it: nothing to try"));
        rows.push_back(row);
        continue;
      }
      if (!within(x, notch)) {
        J row = jobj();
        put(row, "lever", js(x.lever));
        put(row, "notch", js(notch));
        put(row, "refused", jb(true));
        put(row, "why", js("outside the envelope declared for this lever"));
        rows.push_back(row);
        continue;
      }
      if (late()) {
        J u = jobj();
        put(u, "lever", js(x.lever));
        put(u, "notch", js(notch));
        untried.a->push_back(u);
        continue;
      }
      rows.push_back(screen_lever(h, x.lever, x.value, notch, o.reps, o.use_stop));
    }
  }
  // the sham: the machine's own noise, native against native (it decides nothing)
  std::vector<double> sw, sc;
  int sham_n = late() ? 0 : o.reps;
  for (int r = 0; r < sham_n; ++r) {
    Reading a1 = h.measure(), b = h.measure(), a2 = h.measure();
    if (good(a1) && good(b) && good(a2)) {
      sw.push_back(py_log(b.work) - (py_log(a1.work) + py_log(a2.work)) / 2.0);
      sc.push_back(py_log(b.cost) - (py_log(a1.cost) + py_log(a2.cost)) / 2.0);
    }
  }
  auto field = [](const J& r, const char* k) { return r.get(k); };
  auto size = [&](const J& r) {
    const J* w = field(r, "work");
    const J* c = field(r, "cost");
    double a = (w && w->t == J::ARR) ? std::fabs((*w->a)[0].d) : 0.0;
    double b = (c && c->t == J::ARR) ? std::fabs((*c->a)[0].d) : 0.0;
    return std::max(a, b);                                   // Python's max: the first of two equals
  };
  struct Box { std::vector<std::string> order; std::map<std::string, std::pair<double, std::string>> v; };
  Box moved, still;
  for (auto& r : rows) {
    if (r.get("refused")->b) continue;
    Box& box = r.get("moved")->b ? moved : still;
    const std::string& lv = r.get("lever")->s;
    double sz = size(r);
    auto it = box.v.find(lv);
    if (it == box.v.end()) {
      box.order.push_back(lv);
      box.v[lv] = {sz, r.get("notch")->s};
    } else if (sz > it->second.first) {
      it->second = {sz, r.get("notch")->s};
    }
  }
  for (auto& lv : moved.order) {
    if (still.v.erase(lv)) still.order.erase(std::find(still.order.begin(), still.order.end(), lv));
  }
  std::map<std::string, std::string> first;
  for (auto& r : rows) {
    if (r.get("refused")->b) continue;
    const std::string& lv = r.get("lever")->s;
    if (!moved.v.count(lv) && !first.count(lv)) first[lv] = r.get("notch")->s;
  }
  std::map<std::string, std::string> orig;
  for (auto& x : levers) orig[x.lever] = x.value;
  std::vector<std::string> top = moved.order;
  std::stable_sort(top.begin(), top.end(), [&](const std::string& a, const std::string& b) {
    return -moved.v[a].first < -moved.v[b].first;
  });
  if (static_cast<int>(top.size()) > o.pairs_k) top.resize(std::max(0, o.pairs_k));
  std::vector<std::string> st = still.order;
  std::sort(st.begin(), st.end());
  std::vector<std::string> extra;
  for (auto& k : st)
    if (std::find(top.begin(), top.end(), k) == top.end()) extra.push_back(k);
  int room = std::max(0, o.pairs_k - static_cast<int>(top.size()));
  for (int k = 0; k < static_cast<int>(extra.size()) && k < room; ++k) top.push_back(extra[k]);
  std::map<std::string, std::string> notch_of;
  for (auto& k : top) notch_of[k] = moved.v.count(k) ? moved.v[k].second : first[k];
  J pair_rows = jarr(), together = jarr();
  for (size_t i = 0; i < top.size(); ++i) {
    for (size_t j = i + 1; j < top.size(); ++j) {
      const std::string &a = top[i], &b = top[j];
      if (late()) {
        J u = jobj();
        put(u, "pair", jpair(a, b));
        untried.a->push_back(u);
        continue;
      }
      J p = pair_test(h, a, orig[a], notch_of[a], b, orig[b], notch_of[b], o.reps, o.use_stop);
      pair_rows.a->push_back(p);
      if (!p.get("refused")->b && p.get("together") && p.get("together")->s == "help each other")
        together.a->push_back(*p.get("pair"));
    }
  }
  J out = jobj(), screened = jarr(), sham = jobj(), mv = jarr();
  for (auto& r : rows) screened.a->push_back(r);
  put(sham, "work", jiv(interval_of(sw)));
  put(sham, "cost", jiv(interval_of(sc)));
  std::vector<std::string> ms = moved.order;
  std::sort(ms.begin(), ms.end());
  for (auto& k : ms) mv.a->push_back(js(k));
  put(out, "screened", screened);
  put(out, "sham", sham);
  put(out, "moved", mv);
  put(out, "pairs", pair_rows);
  put(out, "together", together);
  put(out, "untried", untried);
  return out;
}

}  // namespace commission
}  // namespace omniv28
