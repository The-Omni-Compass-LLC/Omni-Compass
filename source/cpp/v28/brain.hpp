// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The omni-v28 brain in C++, the twin of omni_v28/brain.py (read its header for the rules): one body, one brain; the
// compass law (the engine's CompassLaw, omnicompass/compass_law.py, the same arithmetic in the same order) gives each part
// its force; two layers (eleventh stamp): every silo names its own loudest wire and the top layer moves them all at once
// as one trial, A B A after a settling time each, judged on the body's cost per piece of work against the A before and the
// A after alike; a whole is kept when the whole body is better (the mean change over every cost, each reading counted once,
// past the 0.5% floor, its own 95% upper bound below zero; seventeenth and eighteenth stamps), a GAIN survives Holm, failures
// never rise, no part is harmed past its cushion and no cost is missing from a phase,
// and a whole refused is halved and each half tried again, down to one wire; a trial whose load moved is not judged; kept
// steps re-tested together; at the body's wall the trial ends and every give-back walks back one step a tick; a part at its
// own line ends only a trial with a wire of that part. tools/brain_v28_parity.py proves the two twins decide the same, tick for tick.
#pragma once
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <map>
#include <optional>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

#include "jsonv28.hpp"
#include "omnicompass/student_t.hpp"   // the engine's Student's t (cpp/src/student_t.cpp), a sealed twin

namespace omniv28 {
namespace brain {

constexpr double Z95 = 1.96;
constexpr double HOLM_ALPHA = 0.025;   // the family's one-sided error for the gains read at once (fifteenth stamp, F2)
inline const std::string BODY = "body";
// the guard's own limit, known to the brain (the twenty-second stamp; omni_v28/brain.py OFF_SHARE, the guard's
// Limits share): at most this share of the muscles away from native at once, never less than one
inline constexpr double OFF_SHARE = 0.5;

struct Params {
  double slo_ms = 500.0, center = 0.5, cushion = 0.05, tau_s = 60.0, tick_s = 5.0, release = -0.2, fail_line = 0.01,
         settle_s = 120.0, settle_floor_s = 10.0, settle_cap_s = 600.0, batch_ticks = 6.0, batches = 6.0, limit = 3.0,
         tol = 0.005, allow = 0.02, part_cushion = 0.05, recheck_s = 1800.0, alarm_s = 900.0;
};

inline double num(const J* v, double dflt = 0.0) {
  if (!v) return dflt;
  if (v->t == J::INT) return static_cast<double>(v->i);
  if (v->t == J::DBL) return v->d;
  if (v->t == J::BOOL) return v->b ? 1.0 : 0.0;
  return dflt;
}

// the rule's own numbers (eighteenth stamp, the founder's order of 2 January 2027): a run may set its line and its clock,
// never what counts as better or how much worse is allowed; a locked number set to another value is refused
inline Params params_from(const J* p) {
  Params o;
  if (!p || p->t != J::OBJ) return o;
  const Params engine;
  std::pair<const char*, double> locked[] = {
      {"center", engine.center}, {"cushion", engine.cushion}, {"release", engine.release},
      {"fail_line", engine.fail_line}, {"tol", engine.tol}, {"allow", engine.allow}, {"part_cushion", engine.part_cushion}};
  for (auto& [k, v] : locked)
    if (const J* x = p->get(k))
      if (num(x, v) != v)
        throw std::runtime_error(std::string("locked in the engine (eighteenth stamp): ") + k + " refused");
  std::pair<const char*, double*> keys[] = {
      {"slo_ms", &o.slo_ms}, {"center", &o.center}, {"cushion", &o.cushion}, {"tau_s", &o.tau_s},
      {"tick_s", &o.tick_s}, {"release", &o.release}, {"fail_line", &o.fail_line}, {"settle_s", &o.settle_s},
      {"settle_floor_s", &o.settle_floor_s}, {"settle_cap_s", &o.settle_cap_s}, {"batch_ticks", &o.batch_ticks}, {"batches", &o.batches}, {"limit", &o.limit}, {"tol", &o.tol}, {"allow", &o.allow},
      {"part_cushion", &o.part_cushion}, {"recheck_s", &o.recheck_s}, {"alarm_s", &o.alarm_s}};
  for (auto& [k, dst] : keys)
    if (const J* v = p->get(k)) *dst = num(v, *dst);
  return o;
}

// the engine's compass law for one part (Band(0, 1), kp 1, authority 1)
struct Law {
  double center = 0.3, cushion = 0.05, dt = 5.0, kp = 1.0, kd = 0.0, authority = 1.0, smooth = 0.5;
  bool has_p = false;
  double p = 0.0, v = 0.0;
  double force(double reading) {
    double pos = (reading - 0.0) / (1.0 - 0.0);
    if (has_p) v = smooth * v + (1.0 - smooth) * (pos - p) / dt;
    p = pos;
    has_p = true;
    if (pos >= 1.0 - cushion) return authority;
    double raw = kp * (pos - center) + kd * v;
    double f = authority * std::tanh(raw / authority);
    if (f < 0.0 && v > 0.0 && pos > center) f = 0.0;
    return f;
  }
};

using Cost = std::map<std::string, double>;   // a tick's or a batch's costs, by name (sorted, as Python's sorted())

inline double mean(const std::vector<double>& xs) {
  double s = 0.0;
  for (double x : xs) s += x;
  return s / static_cast<double>(xs.size());
}

struct Stats { double m, var; size_t n; };
inline std::optional<Stats> log_stats(const std::vector<std::optional<double>>& xs) {
  std::vector<double> ls;
  for (auto& x : xs)
    if (x && *x > 0.0) ls.push_back(std::log(*x));
  if (ls.empty()) return std::nullopt;
  double m = mean(ls);
  if (ls.size() < 2) return Stats{m, INFINITY, ls.size()};
  double s = 0.0;
  for (double x : ls) s += (x - m) * (x - m);
  return Stats{m, s / static_cast<double>(ls.size() - 1), ls.size()};
}

// two costs whose logs differ by one constant in every batch, to this much, are one reading (eighteenth stamp)
constexpr double SAME = 1e-9;
using Series = std::vector<std::optional<double>>;
// true if two costs move in exact proportion: read in the same batches, their logs one constant apart in all of them
inline bool same_reading(const Series& s, const Series& t) {
  bool any = false;
  double lo = 0.0, hi = 0.0;
  for (size_t i = 0; i < s.size() && i < t.size(); ++i) {
    if (s[i].has_value() != t[i].has_value()) return false;
    if (!s[i]) continue;
    double d = *s[i] - *t[i];
    if (!any) { lo = hi = d; any = true; }
    else {
      if (d < lo) lo = d;
      if (d > hi) hi = d;
    }
  }
  return any && hi - lo <= SAME;
}

// (d, se2, df): the change in mean log cost, its squared standard error (infinite where a side has one sample) and the
// Welch-Satterthwaite degrees of freedom, at least one
struct Welch { double d, se2; int df; };
inline std::optional<Welch> welch(const std::vector<std::optional<double>>& ref, const std::vector<std::optional<double>>& got) {
  auto a = log_stats(ref), b = log_stats(got);
  if (!a || !b) return std::nullopt;
  double d = b->m - a->m;
  if (std::isinf(a->var) || std::isinf(b->var)) return Welch{d, INFINITY, 1};
  double va = a->var / static_cast<double>(a->n), vb = b->var / static_cast<double>(b->n);
  double se2 = va + vb;
  if (se2 <= 0.0) return Welch{d, 0.0, 1};
  int df = static_cast<int>(std::floor(se2 * se2 / (va * va / (static_cast<double>(a->n) - 1.0) +
                                                    vb * vb / (static_cast<double>(b->n) - 1.0))));
  return Welch{d, se2, std::max(1, df)};
}

inline std::optional<std::tuple<double, double, double>> interval(const std::vector<std::optional<double>>& ref,
                                                                  const std::vector<std::optional<double>>& got,
                                                                  std::optional<double> z = std::nullopt) {
  auto w = welch(ref, got);
  if (!w) return std::nullopt;
  double d = w->d, se2 = w->se2;
  if (std::isinf(se2)) return std::make_tuple(d, -INFINITY, INFINITY);
  if (se2 <= 0.0) return std::make_tuple(d, d, d);
  // Student's t at the Welch-Satterthwaite degrees of freedom (fifteenth stamp); z given: the clock's drift check's
  // fixed width
  double q = z ? *z : omnicompass::t95(w->df);
  double se = std::sqrt(se2);
  return std::make_tuple(d, d - q * se, d + q * se);
}

// the one-sided p-value that got's mean log cost is below ref's; 1 where nothing can be read
inline double lower_p(const std::vector<std::optional<double>>& ref, const std::vector<std::optional<double>>& got) {
  auto w = welch(ref, got);
  if (!w || std::isinf(w->se2)) return 1.0;
  if (w->se2 <= 0.0) return w->d < 0.0 ? 0.0 : 1.0;
  double t = w->d / std::sqrt(w->se2);
  double tail = (1.0 - omnicompass::t_coverage(std::fabs(t), static_cast<double>(w->df))) / 2.0;
  return t < 0.0 ? tail : 1.0 - tail;
}

// Holm's step-down: the names rejected, smallest p first (ties by name), each against alpha / (the number not yet
// rejected), stopping at the first that fails
inline std::set<std::string> holm(const std::map<std::string, double>& ps, double alpha) {
  std::vector<std::pair<double, std::string>> order;
  for (auto& [k, p] : ps) order.push_back({p, k});
  std::sort(order.begin(), order.end());
  std::set<std::string> out;
  size_t m = order.size();
  for (size_t j = 0; j < m; ++j) {
    if (!(order[j].first <= alpha / static_cast<double>(m - j))) break;
    out.insert(order[j].second);
  }
  return out;
}

// a cost counted per unit of work (machines, energy, a measured resource)
inline bool per_work(const std::string& k) { return k == "machines" || k == "energy" || k.rfind("resource_", 0) == 0; }

// one batch: each cost's mean over the ticks that read it; a cost per unit of work is the batch's total over the batch's
// total work (nineteenth stamp), never the mean of each tick's own ratio
inline Cost batch_mean(const std::vector<Cost>& ticks) {
  std::set<std::string> keys;
  for (auto& c : ticks)
    for (auto& [k, _] : c) keys.insert(k);
  Cost out;
  for (auto& k : keys) {
    if (per_work(k)) {
      double n = 0.0, w = 0.0;
      for (auto& c : ticks) {
        auto it = c.find(k), wt = c.find("~work");
        if (it != c.end() && wt != c.end()) {
          n += it->second * wt->second;
          w += wt->second;
        }
      }
      if (w > 0.0) {
        out[k] = n / w;
        continue;
      }
    }
    std::vector<double> xs;
    for (auto& c : ticks) {
      auto it = c.find(k);
      if (it != c.end()) xs.push_back(it->second);
    }
    out[k] = mean(xs);
  }
  return out;
}

inline std::string fnum(double x) {
  if (std::isnan(x) || std::isinf(x)) return "null";
  char b[64];
  std::snprintf(b, sizeof b, "%.6f", x);
  return b;
}

struct Muscle { std::string id, part, silo; int max_more = 0, max_less = 0; };

struct Reading { std::string word; std::vector<double> bounds; };
struct Judgement { bool ok; std::vector<std::pair<std::string, Reading>> body; std::vector<std::string> harm; };

struct Mem { int i = 0, d0 = 0, d1 = 0; std::string side; };

// one trial of the top layer: every silo's wire at once (or one half of a whole the body refused)
struct Trial {
  std::vector<Mem> m;
  std::string side, phase;
  double t0 = 0.0, settle = 0.0;   // settle: the slowest wire's own wait
  std::vector<Cost> batch, A1, B, A2;
  std::vector<Cost>& cur() { return phase == "A1" ? A1 : phase == "B" ? B : A2; }
};

struct Write { int muscle; int depth; };

class Brain {
 public:
  Params P;
  std::vector<Muscle> ms;
  std::vector<int> depth;
  std::vector<double> judged, last_trial;
  std::vector<double> settle;            // each wire's own settling time, learned from its trials
  std::map<std::pair<int, int>, double> refused;
  std::map<std::string, Law> laws;
  std::optional<Trial> trial;
  std::vector<std::vector<Mem>> queue;   // the halves of refused wholes, tried next, first half first
  std::optional<double> calm_since;      // when the body's present calm began
  double last_give = -INFINITY;          // when a step giving capacity back was last tried
  double alarmed = -INFINITY;            // when the push-without-pull alarm was last raised
  double smooth = 0.3, kd = 0.0;

  Brain(std::vector<Muscle> muscles, Params p) : P(p), ms(std::move(muscles)) {
    depth.assign(ms.size(), 0);
    judged.assign(ms.size(), 0.0);
    last_trial.assign(ms.size(), -INFINITY);
    settle.assign(ms.size(), P.settle_s);
    double pace = P.tick_s / 60.0;
    smooth = pace == 1.0 ? 0.3 : std::pow(0.3, pace);
    double k = std::max(0.0, 2.0 * std::sqrt(1.0 * P.tau_s / 60.0) - 1.0) * 60.0;
    kd = k * 3.0;
  }

  Law& law(const std::string& part) {
    auto it = laws.find(part);
    if (it == laws.end()) {
      Law l;
      l.center = P.center; l.cushion = P.cushion; l.dt = P.tick_s; l.kp = 1.0; l.kd = kd; l.smooth = smooth;
      it = laws.emplace(part, l).first;
    }
    return it->second;
  }

  // the pods waiting, as the engine's Kubernetes governor reads them (omni_controller/controller.py, its queue ratio): their
  // share of the pods there, at most 2; a reading that does not count its pods (0) reads one waiting pod as the body waiting
  double position(double p95, double fail, long long pending, long long pods = 0) const {
    double slo = P.slo_ms, bare = slo / 10.0;
    double pos = std::max(0.0, (p95 - bare) / (slo - bare));
    pos = std::max(pos, std::min(2.0, static_cast<double>(pending) / static_cast<double>(std::max<long long>(1, pods))));
    if (fail >= P.fail_line || p95 >= slo) pos = 1.0;
    return pos;
  }

  // pairs: (reference, moved), the A before and the A after each against B; GAIN only if better against both, LOSS if
  // worse against either; keep (seventeenth stamp, the founder's order of 1 January 2027: the whole system is judged,
  // one cost may be given up for the good of the whole): the whole body better, the mean change over every body cost
  // read (equal weights, log scale) past the 0.5% floor against both references; a GAIN Holm keeps; no LOSS on
  // "failed"; no part LOSS beyond its cushion (the wall, in tick, ends any trial whose body reaches its line)
  using Pair = std::pair<const std::vector<Cost>*, const std::vector<Cost>*>;
  Judgement judge(const std::vector<Pair>& pairs) const {
    // eighteenth stamp (2 January 2027): a cost read in one phase and missing from another gives no verdict; the same
    // reading twice counts once; failures never rise; the whole body's mean change must pass the floor and its own 95%
    // upper bound (the mean of the costs' errors, the fewest degrees of freedom among them) must be below zero
    double tau = std::log(1.0 + P.tol), cush = std::log(1.0 + P.part_cushion);
    std::vector<std::set<std::string>> sets;
    for (auto& pr : pairs)
      for (const std::vector<Cost>* side : {pr.first, pr.second}) {
        std::set<std::string> ks;
        for (auto& b : *side) for (auto& [k, _] : b) ks.insert(k);
        sets.push_back(ks);
      }
    std::set<std::string> uni, inter;
    for (auto& ks : sets) uni.insert(ks.begin(), ks.end());
    for (auto& k : uni) {
      bool everywhere = true;
      for (auto& ks : sets) if (!ks.count(k)) { everywhere = false; break; }
      if (everywhere) inter.insert(k);
    }
    Judgement j{true, {}, {}};
    bool gain = false;
    for (auto& k : uni)
      if (!inter.count(k) && !(!k.empty() && k[0] == '~')) { j.harm.push_back("missing " + k); j.ok = false; }
    std::map<std::string, double> ps;
    std::vector<std::vector<double>> est, se;
    std::vector<std::pair<std::string, Series>> counted;
    std::map<std::string, std::string> copy_of;
    std::vector<std::vector<int>> dfs;
    for (auto& k : inter) {
      if (!k.empty() && k[0] == '~') continue;
      std::vector<std::tuple<double, double, double>> ivs;
      std::vector<Welch> ws;
      bool none = false;
      double pk = -INFINITY;
      for (auto& pr : pairs) {
        std::vector<std::optional<double>> a, b;
        for (auto& x : *pr.first) { auto it = x.find(k); a.push_back(it == x.end() ? std::nullopt : std::optional<double>(it->second)); }
        for (auto& x : *pr.second) { auto it = x.find(k); b.push_back(it == x.end() ? std::nullopt : std::optional<double>(it->second)); }
        auto iv = interval(a, b);
        if (!iv) { none = true; continue; }
        ivs.push_back(*iv);
        ws.push_back(*welch(a, b));
        pk = std::max(pk, lower_p(a, b));
      }
      if (none) { j.harm.push_back("missing " + k); j.ok = false; continue; }
      if (k.find(':') != std::string::npos) {
        bool h = false;
        for (auto& iv : ivs) if (std::get<1>(iv) > cush) h = true;
        if (k.rfind("failed:", 0) == 0)
          for (auto& iv : ivs) if (std::get<0>(iv) > 0.0) h = true;
        if (h) { j.harm.push_back(k); j.ok = false; }
        continue;
      }
      bool loss = false, all_gain = true;
      std::vector<double> e, sek;
      std::vector<int> dfk;
      for (auto& iv : ivs) {
        if (std::get<1>(iv) > 0.0) loss = true;
        if (!(std::get<2>(iv) < 0.0)) all_gain = false;
        e.push_back(std::get<0>(iv));
      }
      std::string w = loss ? "LOSS" : (all_gain ? "GAIN" : "STEADY");
      Reading r{w, {}};
      for (auto& iv : ivs) { r.bounds.push_back(std::get<1>(iv)); r.bounds.push_back(std::get<2>(iv)); }
      j.body.push_back({k, r});
      if (k == "failed") {
        bool rose = false;
        for (auto& iv : ivs) if (std::get<0>(iv) > 0.0) rose = true;
        if (rose) { j.harm.push_back("failed rose"); j.ok = false; }   // failures never rise, by any amount
      }
      Series series;                                   // the cost's log in every batch of every phase, in one fixed order
      for (auto& pr : pairs)
        for (const std::vector<Cost>* side : {pr.first, pr.second})
          for (auto& x : *side) {
            auto it = x.find(k);
            series.push_back(it != x.end() && it->second > 0.0 ? std::optional<double>(std::log(it->second)) : std::nullopt);
          }
      const std::string* twin = nullptr;
      for (auto& [j, c] : counted) if (same_reading(series, c)) { twin = &j; break; }
      if (twin) { copy_of[k] = *twin; continue; }      // the same reading twice (e.g. energy copying machines): once
      counted.push_back({k, series});
      ps[k] = pk;                                      // better against both references: the larger p (F2)
      for (auto& wv : ws) { sek.push_back(std::sqrt(wv.se2)); dfk.push_back(wv.df); }
      est.push_back(e);
      se.push_back(sek);
      dfs.push_back(dfk);
    }
    // the whole body: the mean change over the costs counted and its own 95% upper bound, against each reference
    std::vector<double> whole, upper;
    if (!est.empty())
      for (size_t q = 0; q < pairs.size(); ++q) {
        double m = 0.0, er = 0.0;
        int df = 0;
        bool first = true;
        for (size_t c = 0; c < est.size(); ++c) {
          m += est[c][q];
          er += se[c][q];
          df = first ? dfs[c][q] : std::min(df, dfs[c][q]);
          first = false;
        }
        m = m / static_cast<double>(est.size());
        er = er / static_cast<double>(est.size());
        whole.push_back(m);
        upper.push_back(std::isinf(er) ? INFINITY : m + omnicompass::t95(df) * er);
      }
    bool better = !whole.empty();
    for (double w : whole) if (!(w < -tau)) better = false;
    for (double u : upper) if (!(u < 0.0)) better = false;
    if (!better) j.ok = false;
    if (!whole.empty()) {
      std::vector<double> wb = whole;
      wb.insert(wb.end(), upper.begin(), upper.end());
      j.body.push_back({"~whole", Reading{better ? "GAIN" : "STEADY", wb}});
    }
    // a GAIN stands only where Holm's correction across every body cost counted here also rejects "no better"
    auto passed = holm(ps, HOLM_ALPHA);
    for (auto& [k, r] : j.body)
      if (!k.empty() && k[0] != '~' && r.word == "GAIN") {
        auto c = copy_of.find(k);                      // a copy stands or falls with the cost it copies
        if (passed.count(c == copy_of.end() ? k : c->second)) gain = true;
        else r.word = "STEADY";
      }
    j.ok = j.ok && gain;
    return j;
  }

  // B's mean load inside the span of the two A's, widened by the allowance; false if a phase read none. The load is the
  // work offered where every batch of the trial measured it (nineteenth stamp), else the work done
  bool balanced(const Trial& tr) const {
    double w[3];
    const std::vector<Cost>* ph[3] = {&tr.A1, &tr.B, &tr.A2};
    bool offered = true;
    for (int k = 0; k < 3; ++k) {
      if (ph[k]->empty()) offered = false;
      for (auto& b : *ph[k]) if (!b.count("~offered")) offered = false;
    }
    const std::string key = offered ? "~offered" : "~work";
    for (int k = 0; k < 3; ++k) {
      std::vector<double> xs;
      for (auto& b : *ph[k]) { auto it = b.find(key); if (it != b.end()) xs.push_back(it->second); }
      if (xs.empty()) return false;
      w[k] = mean(xs);
    }
    double lo = std::min(w[0], w[2]) * (1.0 - P.allow), hi = std::max(w[0], w[2]) * (1.0 + P.allow);
    return lo <= w[1] && w[1] <= hi;
  }

  // one tick: the senses in (the JSON object), the decision line out
  std::string tick(const J& s) {
    double t = num(s.get("t"));
    std::vector<Write> writes;
    std::vector<std::string> events;
    auto write = [&](int i, int d) {
      for (auto& w : writes) if (w.muscle == i) { w.depth = d; return; }
      writes.push_back({i, d});
    };
    double p95 = num(s.get("p95")), fail = num(s.get("fail"));
    long long pending = static_cast<long long>(num(s.get("pending")));
    long long pods = static_cast<long long>(num(s.get("pods")));
    double body_pos = position(p95, fail, pending, pods);
    double F_body = law(BODY).force(body_pos);
    double wall_line = 1.0 - P.cushion;
    bool wall = body_pos >= wall_line;                 // the body at its line
    std::set<std::string> walled;                      // the parts at their own line
    std::map<std::string, double> F;
    Cost cost;
    double work = num(s.get("work"));
    if (work > 0.0) {
      cost["~work"] = work;
      cost["machines"] = num(s.get("nodes")) / work;
      cost["energy"] = num(s.get("power_w")) / work;
      // optional measured resource totals for a window (seventeenth stamp): "resource_<name>" per unit of work
      if (const J* rc = s.get("resource_costs"); rc && rc->t == J::OBJ)
        for (auto& [name, v] : *rc->o) {
          bool ident = !name.empty() && !std::isdigit(static_cast<unsigned char>(name[0]));
          for (char ch : name) if (!(std::isalnum(static_cast<unsigned char>(ch)) || ch == '_')) ident = false;
          double x = num(&v);
          if (ident && std::isfinite(x) && x > 0.0) cost["resource_" + name] = x / work;
        }
    }
    // the work offered, where the feed measures it apart from the work done (nineteenth stamp)
    if (const J* ov = s.get("offered_work"); ov && (ov->t == J::INT || ov->t == J::DBL)) {
      double x = num(ov);
      if (std::isfinite(x) && x > 0.0) cost["~offered"] = x;
    }
    if (p95 > 0.0) cost["speed"] = p95;
    cost["failed"] = fail + 0.001;
    std::map<std::string, const J*> parts;
    if (const J* ps = s.get("parts"); ps && ps->t == J::OBJ)
      for (auto& [k, v] : *ps->o) parts[k] = &v;
    for (auto& [name, q] : parts) {
      double pp95 = num(q->get("p95")), pfail = num(q->get("fail"));
      if (!(pp95 > 0.0)) continue;
      double pp = position(pp95, pfail, 0);
      F[name] = law(name).force(pp);
      if (pp >= wall_line) walled.insert(name);
      cost["speed:" + name] = pp95;
      cost["failed:" + name] = pfail + 0.001;
    }
    Law& body_law = laws.at(BODY);
    bool calm = !wall && F_body < P.release && body_law.p < P.center;
    bool had_trial = trial.has_value();
    auto hit = [&](size_t i) { return wall || walled.count(ms[i].part) > 0; };

    if (trial) {
      bool any = false;
      for (auto& m : trial->m) if (hit(static_cast<size_t>(m.i))) { any = true; break; }
      if (any) end_trial(t, write, events, "wall");
    }
    if (wall) queue.clear();
    if (wall || !walled.empty()) {
      for (size_t i = 0; i < ms.size(); ++i) {
        if (depth[i] < 0 && hit(i)) {
          refused[{static_cast<int>(i), depth[i]}] = t + P.recheck_s;
          depth[i] += 1;
          judged[i] = t;
          write(static_cast<int>(i), depth[i]);
          events.push_back("{\"kind\":\"brake\",\"muscle\":" + jstr(ms[i].id) + ",\"to\":" + std::to_string(depth[i]) + "}");
        }
      }
    }
    self_check(t, calm, events);
    if (trial) run_trial(t, cost, write, events);
    if (!wall && !had_trial && !trial) grant(t, F, F_body, calm, walled, events);

    std::string o = "{\"t\":" + fnum(t) + ",\"p\":" + fnum(body_law.p) + ",\"F\":" + fnum(F_body) +
                    ",\"wall\":" + (wall ? "1" : "0") + ",\"trial\":" + (trial ? jstr(ms[trial->m[0].i].id) : "null") +
                    ",\"writes\":[";
    for (size_t k = 0; k < writes.size(); ++k)
      o += (k ? "," : "") + std::string("[") + jstr(ms[writes[k].muscle].id) + "," + std::to_string(writes[k].depth) + "]";
    o += "],\"events\":[";
    for (size_t k = 0; k < events.size(); ++k) o += (k ? "," : "") + events[k];
    last_writes = writes;
    return o + "]}";
  }

  std::vector<Write> last_writes;      // the last tick's writes, for the executor

 private:
  // an event of a trial, without its closing brace: the first wire, every wire, the side (a grant), the first step
  std::string ev(const char* kind, const Trial& tr, bool side = false) const {
    std::string o = std::string("{\"kind\":\"") + kind + "\",\"muscle\":" + jstr(ms[tr.m[0].i].id) + ",\"muscles\":[";
    for (size_t k = 0; k < tr.m.size(); ++k) o += (k ? "," : "") + jstr(ms[tr.m[k].i].id);
    o += "]";
    if (side) o += ",\"side\":" + jstr(tr.side);
    return o + ",\"from\":" + std::to_string(tr.m[0].d0) + ",\"to\":" + std::to_string(tr.m[0].d1);
  }
  std::string ev_judged(const char* kind, const Trial& tr, const Judgement& j) const {
    std::string o = ev(kind, tr) + ",\"body\":{";
    for (size_t k = 0; k < j.body.size(); ++k)
    {
      o += (k ? "," : "") + jstr(j.body[k].first) + ":[" + jstr(j.body[k].second.word);
      for (double x : j.body[k].second.bounds) o += "," + fnum(x);
      o += "]";
    }
    o += "},\"harm\":[";
    for (size_t k = 0; k < j.harm.size(); ++k) o += (k ? "," : "") + jstr(j.harm[k]);
    return o + "]}";
  }

  // the trial ends unjudged: its steps undone if they stand, every wire's turn spent; at the wall each moved step (not a
  // recheck's) is refused until its recheck time
  template <class W>
  void end_trial(double t, W& write, std::vector<std::string>& events, const std::string& kind) {
    Trial& tr = *trial;
    if (tr.phase == "B") for (auto& m : tr.m) write(m.i, m.d0);
    for (auto& m : tr.m) {
      if (kind == "wall" && m.side != "recheck") refused[{m.i, m.d1}] = t + P.recheck_s;
      last_trial[m.i] = t;
    }
    events.push_back(ev(kind.c_str(), tr) + "}");
    trial.reset();
  }

  template <class W>
  void run_trial(double t, const Cost& cost, W& write, std::vector<std::string>& events) {
    Trial& tr = *trial;
    double span = tr.settle + P.limit * P.batches * P.batch_ticks * P.tick_s;
    if (t - tr.t0 > span) { end_trial(t, write, events, "abandon"); return; }
    if (t < tr.t0 + tr.settle) return;
    tr.batch.push_back(cost);
    if (static_cast<double>(tr.batch.size()) < P.batch_ticks) return;
    tr.cur().push_back(batch_mean(tr.batch));
    tr.batch.clear();
    if (static_cast<double>(tr.cur().size()) < P.batches) return;
    if (tr.phase == "A1") { tr.phase = "B"; tr.t0 = t; for (auto& m : tr.m) write(m.i, m.d1); return; }
    if (tr.phase == "B") { tr.phase = "A2"; tr.t0 = t; for (auto& m : tr.m) write(m.i, m.d0); return; }
    if (!balanced(tr)) { end_trial(t, write, events, "load moved"); return; }
    std::vector<Mem> mem = tr.m;
    std::string kind;
    Judgement j;
    if (tr.side == "recheck") {
      j = judge({{&tr.B, &tr.A1}, {&tr.B, &tr.A2}});
      if (j.ok) {
        for (auto& m : mem) judged[m.i] = t;
        kind = "step stays";
      } else if (mem.size() == 1) {
        refused[{mem[0].i, mem[0].d0}] = t + P.recheck_s;
        depth[mem[0].i] = mem[0].d1;
        judged[mem[0].i] = t;
        write(mem[0].i, mem[0].d1);
        kind = "pulled back";
      } else {
        kind = "split";
      }
    } else {
      j = judge({{&tr.A1, &tr.B}, {&tr.A2, &tr.B}});
      if (j.ok) {
        for (auto& m : mem) { depth[m.i] = m.d1; judged[m.i] = t; write(m.i, m.d1); }
        kind = "keep";
      } else if (mem.size() == 1) {
        refused[{mem[0].i, mem[0].d1}] = t + P.recheck_s;
        kind = "refuse";
      } else {
        kind = "split";
      }
    }
    if (kind == "split") {
      // the whole did not pay: each half is tried again on its own, the first half first, before anything new
      size_t h = (mem.size() + 1) / 2;
      std::vector<Mem> first(mem.begin(), mem.begin() + static_cast<long>(h)), second(mem.begin() + static_cast<long>(h), mem.end());
      queue.insert(queue.begin(), second);
      queue.insert(queue.begin(), first);
    }
    clock(tr);
    events.push_back(ev_judged(kind.c_str(), tr, j));
    for (auto& m : mem) last_trial[m.i] = t;
    trial.reset();
  }

  // each wire's own clock: B and A2 each read in two halves; a body cost still moving between them (its 95% interval
  // clear of zero) doubles every trial wire's wait, halves that agree everywhere halve it; within the floor and the cap
  void clock(const Trial& tr) {
    bool moving = false;
    for (const std::vector<Cost>* xs : {&tr.B, &tr.A2}) {
      size_t h = xs->size() / 2;
      std::set<std::string> keys;
      for (auto& b : *xs) for (auto& kv : b) keys.insert(kv.first);
      for (auto& k : keys) {
        if (k.rfind("~", 0) == 0 || k.find(':') != std::string::npos) continue;
        std::vector<std::optional<double>> first, second;
        for (size_t q = 0; q < xs->size(); ++q) {
          auto it = (*xs)[q].find(k);
          std::optional<double> v;
          if (it != (*xs)[q].end()) v = it->second;
          (q < h ? first : second).push_back(v);
        }
        auto iv = interval(first, second, Z95);     // errs toward "still moving": a longer wait is the safe side
        if (iv && (std::get<1>(*iv) > 0.0 || std::get<2>(*iv) < 0.0)) moving = true;
      }
    }
    double st = tr.settle;
    for (auto& m : tr.m) {
      double& w = settle[static_cast<size_t>(m.i)];
      w = moving ? std::max(w, std::min(P.settle_cap_s, 2.0 * st)) : std::min(w, std::max(P.settle_floor_s, 0.5 * st));
    }
  }

  // push without pull: calm held for alarm_s, a kept spend standing and no give-back tried in that time raise the alarm
  // once a window, and every kept spend's recheck is brought forward to now
  void self_check(double t, bool calm, std::vector<std::string>& events) {
    if (!calm) { calm_since.reset(); return; }
    if (!calm_since) calm_since = t;
    std::vector<size_t> spent;
    for (size_t i = 0; i < ms.size(); ++i) if (depth[i] > 0) spent.push_back(i);
    if (!spent.empty() && t - *calm_since >= P.alarm_s && t - last_give >= P.alarm_s && t - alarmed >= P.alarm_s) {
      std::string o = "{\"kind\":\"alarm\",\"what\":\"push without pull\",\"muscles\":[";
      for (size_t k = 0; k < spent.size(); ++k) {
        judged[spent[k]] = -INFINITY;
        o += (k ? "," : "") + jstr(ms[spent[k]].id);
      }
      alarmed = t;
      events.push_back(o + "]}");
    }
  }

  double refused_until(int i, int d) const {
    auto it = refused.find({i, d});
    return it == refused.end() ? -INFINITY : it->second;
  }

  double force(size_t i, const std::map<std::string, double>& F, double F_body) const {
    if (ms[i].part == BODY) return F_body;
    auto it = F.find(ms[i].part);
    return it != F.end() ? it->second : F_body;
  }

  void grant(double t, const std::map<std::string, double>& F, double F_body, bool calm, const std::set<std::string>& walled,
             std::vector<std::string>& events) {
    // a queued step is tried only while it still stands where it was proposed and its side is still asked for
    auto still = [&](const Mem& m) {
      if (depth[m.i] != m.d0 || walled.count(ms[m.i].part)) return false;
      if (m.side == "recheck") return !(m.d0 > 0 && !calm);
      if (refused_until(m.i, m.d1) > t) return false;
      double f = force(static_cast<size_t>(m.i), F, F_body);
      return m.side == "spend" ? f > 0.0 : (calm && f < 0.0);
    };
    const size_t cap = std::max<size_t>(1, static_cast<size_t>(ms.size() * OFF_SHARE));   // the guard's limit
    size_t away = 0;
    for (int d : depth) away += d != 0 ? 1 : 0;
    auto room = [&](int i, int d1) {
      // a step that takes a native muscle away from native fits only while the count stays within the limit
      if (depth[static_cast<size_t>(i)] != 0 || d1 == 0) return true;
      if (away >= cap) return false;
      ++away;
      return true;
    };
    std::vector<Mem> mem;
    while (!queue.empty() && mem.empty()) {             // the halves of a whole the body refused come first
      std::vector<Mem> q = queue.front();
      queue.erase(queue.begin());
      for (auto& m : q) if (still(m) && room(m.i, m.d1)) mem.push_back(m);
    }
    if (mem.empty()) {                                  // then every kept step due its recheck, together
      for (size_t i = 0; i < ms.size(); ++i) {
        int d = depth[i];
        if (d == 0 || t - judged[i] < P.recheck_s || walled.count(ms[i].part)) continue;
        if (d > 0 && !calm) continue;                   // stepping a spend back gives capacity back: calm only
        mem.push_back({static_cast<int>(i), d, d - (d > 0 ? 1 : -1), "recheck"});
      }
    }
    if (mem.empty()) {                                  // then each silo's own loudest wire, all at once
      struct Best { double u, l; int i; std::string side; int d1; };
      std::map<std::string, Best> best;
      for (size_t i = 0; i < ms.size(); ++i) {
        const Muscle& mu = ms[i];
        if (walled.count(mu.part)) continue;
        double f = force(i, F, F_body);
        int d = depth[i];
        std::optional<std::tuple<double, std::string, int>> cand;
        if (f > 0.0 && d >= 0 && d < mu.max_more && refused_until(static_cast<int>(i), d + 1) <= t)
          cand = std::make_tuple(f, std::string("spend"), d + 1);
        else if (calm && f < 0.0 && d <= 0 && -d < mu.max_less && refused_until(static_cast<int>(i), d - 1) <= t)
          cand = std::make_tuple(-f, std::string("give-back"), d - 1);
        if (!cand) continue;
        std::string silo = mu.silo.empty() ? mu.id : mu.silo;
        double u = std::get<0>(*cand);
        auto it = best.find(silo);
        if (it == best.end() || u > it->second.u || (u == it->second.u && last_trial[i] < it->second.l))
          best[silo] = Best{u, last_trial[i], static_cast<int>(i), std::get<1>(*cand), std::get<2>(*cand)};
      }
      // loudest first (then the one tried longest ago, then the table's order) while the guard's limit has room
      std::vector<Best> order;
      for (auto& kv : best) order.push_back(kv.second);
      std::sort(order.begin(), order.end(), [](const Best& x, const Best& y) {
        if (x.u != y.u) return x.u > y.u;
        if (x.l != y.l) return x.l < y.l;
        return x.i < y.i;
      });
      for (auto& b : order) if (room(b.i, b.d1)) mem.push_back({b.i, depth[b.i], b.d1, b.side});
      std::sort(mem.begin(), mem.end(), [](const Mem& x, const Mem& y) { return x.i < y.i; });
    }
    if (mem.empty()) return;
    bool same = true;
    for (auto& m : mem) if (m.side != mem[0].side) same = false;
    for (auto& m : mem)                                 // a step giving capacity back is tried
      if (m.side == "give-back" || (m.side == "recheck" && m.d0 > 0)) { last_give = t; break; }
    double st = 0.0;
    for (size_t k = 0; k < mem.size(); ++k) {           // the slowest wire's own wait: every reaction inside it
      double w = settle[static_cast<size_t>(mem[k].i)];
      if (k == 0 || w > st) st = w;
    }
    Trial tr;
    tr.m = mem; tr.side = same ? mem[0].side : std::string("mixed"); tr.phase = "A1"; tr.t0 = t; tr.settle = st;
    trial = tr;
    events.push_back(ev("trial", *trial, true) + ",\"settle\":" + fnum(st) + "}");
  }
};

inline std::vector<Muscle> muscles_from(const J* arr) {
  std::vector<Muscle> out;
  if (!arr || arr->t != J::ARR) return out;
  for (auto& m : *arr->a) {
    Muscle x;
    if (const J* v = m.get("id")) x.id = v->s;
    if (const J* v = m.get("part")) x.part = v->s;
    if (const J* v = m.get("silo"); v && v->t == J::STR) x.silo = v->s;
    x.max_more = static_cast<int>(num(m.get("max_more")));
    x.max_less = static_cast<int>(num(m.get("max_less")));
    out.push_back(x);
  }
  return out;
}

}  // namespace brain
}  // namespace omniv28
