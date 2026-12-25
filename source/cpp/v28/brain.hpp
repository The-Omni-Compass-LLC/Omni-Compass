// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The omni-v28 brain in C++, the twin of omni_v28/brain.py (read its header for the rules): one body, one brain; the
// compass law (the engine's CompassLaw, omnicompass/compass_law.py, the same arithmetic in the same order) gives each part
// its force; one trial at a time, A B A after a settling time each, judged on the body's cost per piece of work against
// the A before and the A after alike; a step is kept only with a GAIN somewhere, no LOSS anywhere and nothing shown worse
// past the 2% verdict; a trial whose load moved is not judged; kept steps re-tested; at the wall the trial ends and every
// give-back walks back one step a tick. tools/brain_v28_parity.py proves the two twins decide the same, tick for tick.
#pragma once
#include <cmath>
#include <cstdio>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

#include "jsonv28.hpp"

namespace omniv28 {
namespace brain {

constexpr double Z95 = 1.96;
inline const std::string BODY = "body";

struct Params {
  double slo_ms = 500.0, center = 0.3, cushion = 0.05, tau_s = 60.0, tick_s = 5.0, release = -0.2, fail_line = 0.01,
         settle_s = 120.0, batch_ticks = 6.0, batches = 6.0, limit = 3.0, tol = 0.005, allow = 0.02,
         part_cushion = 0.05, recheck_s = 1800.0;
};

inline double num(const J* v, double dflt = 0.0) {
  if (!v) return dflt;
  if (v->t == J::INT) return static_cast<double>(v->i);
  if (v->t == J::DBL) return v->d;
  if (v->t == J::BOOL) return v->b ? 1.0 : 0.0;
  return dflt;
}

inline Params params_from(const J* p) {
  Params o;
  if (!p || p->t != J::OBJ) return o;
  std::pair<const char*, double*> keys[] = {
      {"slo_ms", &o.slo_ms}, {"center", &o.center}, {"cushion", &o.cushion}, {"tau_s", &o.tau_s},
      {"tick_s", &o.tick_s}, {"release", &o.release}, {"fail_line", &o.fail_line}, {"settle_s", &o.settle_s},
      {"batch_ticks", &o.batch_ticks}, {"batches", &o.batches}, {"limit", &o.limit}, {"tol", &o.tol}, {"allow", &o.allow},
      {"part_cushion", &o.part_cushion}, {"recheck_s", &o.recheck_s}};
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

inline std::optional<std::tuple<double, double, double>> interval(const std::vector<std::optional<double>>& ref,
                                                                  const std::vector<std::optional<double>>& got) {
  auto a = log_stats(ref), b = log_stats(got);
  if (!a || !b) return std::nullopt;
  double d = b->m - a->m;
  if (std::isinf(a->var) || std::isinf(b->var)) return std::make_tuple(d, -INFINITY, INFINITY);
  double se = std::sqrt(a->var / static_cast<double>(a->n) + b->var / static_cast<double>(b->n));
  return std::make_tuple(d, d - Z95 * se, d + Z95 * se);
}

inline Cost batch_mean(const std::vector<Cost>& ticks) {
  std::set<std::string> keys;
  for (auto& c : ticks)
    for (auto& [k, _] : c) keys.insert(k);
  Cost out;
  for (auto& k : keys) {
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

struct Muscle { std::string id, part; int max_more = 0, max_less = 0; };

struct Reading { std::string word; std::vector<double> bounds; };
struct Judgement { bool ok; std::vector<std::pair<std::string, Reading>> body; std::vector<std::string> harm; };

struct Trial {
  int i = 0;
  std::string side, phase;
  int d0 = 0, d1 = 0;
  double t0 = 0.0;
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
  std::map<std::pair<int, int>, double> refused;
  std::map<std::string, Law> laws;
  std::optional<Trial> trial;
  double smooth = 0.3, kd = 0.0;

  Brain(std::vector<Muscle> muscles, Params p) : P(p), ms(std::move(muscles)) {
    depth.assign(ms.size(), 0);
    judged.assign(ms.size(), 0.0);
    last_trial.assign(ms.size(), -INFINITY);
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
  // worse against either; keep: a GAIN, no LOSS, every body change's estimate within +tol and its 95% upper bound within
  // +allow, no part LOSS beyond its cushion
  using Pair = std::pair<const std::vector<Cost>*, const std::vector<Cost>*>;
  Judgement judge(const std::vector<Pair>& pairs) const {
    double tau = std::log(1.0 + P.tol), cap = std::log(1.0 + P.allow), cush = std::log(1.0 + P.part_cushion);
    std::vector<std::set<std::string>> sets;
    for (auto& pr : pairs)
      for (const std::vector<Cost>* side : {pr.first, pr.second}) {
        std::set<std::string> ks;
        for (auto& b : *side) for (auto& [k, _] : b) ks.insert(k);
        sets.push_back(ks);
      }
    Judgement j{true, {}, {}};
    bool gain = false;
    for (auto& k : sets[0]) {
      bool everywhere = true;
      for (auto& ks : sets) if (!ks.count(k)) { everywhere = false; break; }
      if (!everywhere || (!k.empty() && k[0] == '~')) continue;
      std::vector<std::tuple<double, double, double>> ivs;
      bool none = false;
      for (auto& pr : pairs) {
        std::vector<std::optional<double>> a, b;
        for (auto& x : *pr.first) { auto it = x.find(k); a.push_back(it == x.end() ? std::nullopt : std::optional<double>(it->second)); }
        for (auto& x : *pr.second) { auto it = x.find(k); b.push_back(it == x.end() ? std::nullopt : std::optional<double>(it->second)); }
        auto iv = interval(a, b);
        if (!iv) { none = true; continue; }
        ivs.push_back(*iv);
      }
      if (none) continue;
      if (k.find(':') != std::string::npos) {
        bool h = false;
        for (auto& iv : ivs) if (std::get<1>(iv) > cush) h = true;
        if (h) { j.harm.push_back(k); j.ok = false; }
        continue;
      }
      bool loss = false, all_gain = true;
      double dmax = -INFINITY, himax = -INFINITY;
      for (auto& iv : ivs) {
        if (std::get<1>(iv) > 0.0) loss = true;
        if (!(std::get<2>(iv) < 0.0)) all_gain = false;
        dmax = std::max(dmax, std::get<0>(iv));
        himax = std::max(himax, std::get<2>(iv));
      }
      std::string w = loss ? "LOSS" : (all_gain ? "GAIN" : "STEADY");
      Reading r{w, {}};
      for (auto& iv : ivs) { r.bounds.push_back(std::get<1>(iv)); r.bounds.push_back(std::get<2>(iv)); }
      j.body.push_back({k, r});
      if (w == "LOSS" || dmax > tau || himax > cap) j.ok = false;
      if (w == "GAIN") gain = true;
    }
    j.ok = j.ok && gain;
    return j;
  }

  // B's mean work inside the span of the two A's, widened by the allowance; false if a phase read no work
  bool balanced(const Trial& tr) const {
    double w[3];
    const std::vector<Cost>* ph[3] = {&tr.A1, &tr.B, &tr.A2};
    for (int k = 0; k < 3; ++k) {
      std::vector<double> xs;
      for (auto& b : *ph[k]) { auto it = b.find("~work"); if (it != b.end()) xs.push_back(it->second); }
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
    bool wall = body_pos >= wall_line;
    std::map<std::string, double> F;
    Cost cost;
    double work = num(s.get("work"));
    if (work > 0.0) {
      cost["~work"] = work;
      cost["machines"] = num(s.get("nodes")) / work;
      cost["energy"] = num(s.get("power_w")) / work;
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
      if (pp >= wall_line) wall = true;
      cost["speed:" + name] = pp95;
      cost["failed:" + name] = pfail + 0.001;
    }
    Law& body_law = laws.at(BODY);
    bool calm = !wall && F_body < P.release && body_law.p < P.center;
    bool had_trial = trial.has_value();

    if (wall) {
      if (trial) {
        int i = trial->i;
        if (trial->phase == "B") write(i, trial->d0);
        if (trial->side != "recheck") refused[{i, trial->d1}] = t + P.recheck_s;
        last_trial[i] = t;
        events.push_back(ev_move("wall", i, trial->d0, trial->d1));
        trial.reset();
      }
      for (size_t i = 0; i < ms.size(); ++i) {
        if (depth[i] < 0) {
          refused[{static_cast<int>(i), depth[i]}] = t + P.recheck_s;
          depth[i] += 1;
          judged[i] = t;
          write(static_cast<int>(i), depth[i]);
          events.push_back("{\"kind\":\"brake\",\"muscle\":" + jstr(ms[i].id) + ",\"to\":" + std::to_string(depth[i]) + "}");
        }
      }
    } else if (trial) {
      run_trial(t, cost, write, events);
    }
    if (!wall && !had_trial && !trial) grant(t, F, F_body, calm, events);

    std::string o = "{\"t\":" + fnum(t) + ",\"p\":" + fnum(body_law.p) + ",\"F\":" + fnum(F_body) +
                    ",\"wall\":" + (wall ? "1" : "0") + ",\"trial\":" + (trial ? jstr(ms[trial->i].id) : "null") +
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
  std::string ev_move(const char* kind, int i, int d0, int d1) const {
    return std::string("{\"kind\":\"") + kind + "\",\"muscle\":" + jstr(ms[i].id) + ",\"from\":" + std::to_string(d0) +
           ",\"to\":" + std::to_string(d1) + "}";
  }
  std::string ev_judged(const char* kind, int i, int d0, int d1, const Judgement& j) const {
    std::string o = std::string("{\"kind\":\"") + kind + "\",\"muscle\":" + jstr(ms[i].id) + ",\"from\":" +
                    std::to_string(d0) + ",\"to\":" + std::to_string(d1) + ",\"body\":{";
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

  template <class W>
  void run_trial(double t, const Cost& cost, W& write, std::vector<std::string>& events) {
    Trial& tr = *trial;
    int i = tr.i;
    double span = P.settle_s + P.limit * P.batches * P.batch_ticks * P.tick_s;
    if (t - tr.t0 > span) {
      if (tr.phase == "B") write(i, tr.d0);
      last_trial[i] = t;
      events.push_back(ev_move("abandon", i, tr.d0, tr.d1));
      trial.reset();
      return;
    }
    if (t < tr.t0 + P.settle_s) return;
    tr.batch.push_back(cost);
    if (static_cast<double>(tr.batch.size()) < P.batch_ticks) return;
    tr.cur().push_back(batch_mean(tr.batch));
    tr.batch.clear();
    if (static_cast<double>(tr.cur().size()) < P.batches) return;
    if (tr.phase == "A1") { tr.phase = "B"; tr.t0 = t; write(i, tr.d1); return; }
    if (tr.phase == "B") { tr.phase = "A2"; tr.t0 = t; write(i, tr.d0); return; }
    if (!balanced(tr)) {
      last_trial[i] = t;
      events.push_back(ev_move("load moved", i, tr.d0, tr.d1));
      trial.reset();
      return;
    }
    if (tr.side == "recheck") {
      Judgement j = judge({{&tr.B, &tr.A1}, {&tr.B, &tr.A2}});
      if (j.ok) {
        judged[i] = t;
        events.push_back(ev_judged("step stays", i, tr.d0, tr.d1, j));
      } else {
        refused[{i, tr.d0}] = t + P.recheck_s;
        depth[i] = tr.d1;
        judged[i] = t;
        write(i, tr.d1);
        events.push_back(ev_judged("pulled back", i, tr.d0, tr.d1, j));
      }
    } else {
      Judgement j = judge({{&tr.A1, &tr.B}, {&tr.A2, &tr.B}});
      if (j.ok) {
        depth[i] = tr.d1;
        judged[i] = t;
        write(i, tr.d1);
        events.push_back(ev_judged("keep", i, tr.d0, tr.d1, j));
      } else {
        refused[{i, tr.d1}] = t + P.recheck_s;
        events.push_back(ev_judged("refuse", i, tr.d0, tr.d1, j));
      }
    }
    last_trial[i] = t;
    trial.reset();
  }

  double refused_until(int i, int d) const {
    auto it = refused.find({i, d});
    return it == refused.end() ? -INFINITY : it->second;
  }

  void grant(double t, const std::map<std::string, double>& F, double F_body, bool calm, std::vector<std::string>& events) {
    std::optional<std::tuple<int, std::string, int>> pick;
    std::optional<double> best_j;
    for (size_t i = 0; i < ms.size(); ++i) {
      int d = depth[i];
      if (d == 0 || t - judged[i] < P.recheck_s) continue;
      if (d > 0 && !calm) continue;
      if (!best_j || judged[i] < *best_j) {
        pick = std::make_tuple(static_cast<int>(i), std::string("recheck"), d - (d > 0 ? 1 : -1));
        best_j = judged[i];
      }
    }
    if (!pick) {
      std::optional<double> best_u;
      double best_l = 0.0;
      for (size_t i = 0; i < ms.size(); ++i) {
        const Muscle& mu = ms[i];
        double f = F_body;
        if (mu.part != BODY) {
          auto it = F.find(mu.part);
          if (it != F.end()) f = it->second;
        }
        int d = depth[i];
        std::optional<std::tuple<double, std::string, int>> cand;
        if (f > 0.0 && d >= 0 && d < mu.max_more && refused_until(static_cast<int>(i), d + 1) <= t)
          cand = std::make_tuple(f, std::string("spend"), d + 1);
        else if (calm && f < 0.0 && d <= 0 && -d < mu.max_less && refused_until(static_cast<int>(i), d - 1) <= t)
          cand = std::make_tuple(-f, std::string("give-back"), d - 1);
        if (!cand) continue;
        double u = std::get<0>(*cand);
        if (!best_u || u > *best_u || (u == *best_u && last_trial[i] < best_l)) {
          best_u = u;
          best_l = last_trial[i];
          pick = std::make_tuple(static_cast<int>(i), std::get<1>(*cand), std::get<2>(*cand));
        }
      }
    }
    if (!pick) return;
    auto [i, side, d1] = *pick;
    Trial tr;
    tr.i = i; tr.side = side; tr.d0 = depth[i]; tr.d1 = d1; tr.phase = "A1"; tr.t0 = t;
    trial = tr;
    events.push_back("{\"kind\":\"trial\",\"muscle\":" + jstr(ms[i].id) + ",\"side\":" + jstr(side) + ",\"from\":" +
                     std::to_string(depth[i]) + ",\"to\":" + std::to_string(d1) + "}");
  }
};

inline std::vector<Muscle> muscles_from(const J* arr) {
  std::vector<Muscle> out;
  if (!arr || arr->t != J::ARR) return out;
  for (auto& m : *arr->a) {
    Muscle x;
    if (const J* v = m.get("id")) x.id = v->s;
    if (const J* v = m.get("part")) x.part = v->s;
    x.max_more = static_cast<int>(num(m.get("max_more")));
    x.max_less = static_cast<int>(num(m.get("max_less")));
    out.push_back(x);
  }
  return out;
}

}  // namespace brain
}  // namespace omniv28
