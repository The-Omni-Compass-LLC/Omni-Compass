// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
// omni_commission --case-test: the C++ commissioning twin (commission.hpp) on seeded cases, one JSON case a line on
// standard input, one JSON answer a line on standard output. Each case carries its levers, the mechanism's options and a
// body both twins model the same way (tools/commission_v28_parity.py writes the cases and the Python twin's answers):
// the body's work and cost from each lever's value and each pair's, a noise sequence, readings missing or at zero, writes
// refused and writes taken though reported refused (each from a given write on), another writer changing a lever after
// a given write, the master switch turning OFF at a given read, the clock the number of windows measured. The answer:
// the screen's result or the error it raised, every write that reached the system in order, the levers' values at the
// end, the windows measured.
#include "notice.hpp"
#include <cmath>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#include "commission.hpp"

using namespace omniv28;
using namespace omniv28::commission;

namespace {

std::string text_of(const J* v) {                  // str(x) of a JSON string or number, as Python writes it
  if (!v) return "";
  if (v->t == J::STR) return v->s;
  if (v->t == J::INT) return std::to_string(v->i);
  if (v->t == J::DBL) return py_repr(v->d);
  return "";
}
std::optional<std::string> opt_text(const J* v) {
  if (!v || v->t == J::NUL) return std::nullopt;
  return text_of(v);
}
double dbl(const J& v) { return v.t == J::INT ? static_cast<double>(v.i) : v.d; }

struct Body {
  std::vector<std::string> names;
  std::map<std::string, std::string> state;
  double lw0 = 0, lc0 = 0;
  struct Eff { std::string lever, value; double w, c; };
  struct Inter { std::string la, va, lb, vb; double w, c; };
  std::vector<Eff> effects;
  std::vector<Inter> inter;
  std::vector<std::pair<double, double>> noise;
  std::vector<long long> missing, zero;
  struct From { std::string lever, value; long long k; };   // refused (or misreported) from write k on
  std::vector<From> refuse, lie;
  struct Other { long long k; std::string lever, value; };
  std::vector<Other> foreign;
  long long measures = 0, writes = 0, stops = 0, stop_at = -1;
  J log = jarr();

  static bool has(const std::vector<long long>& xs, long long j) {
    for (long long x : xs)
      if (x == j) return true;
    return false;
  }
  static bool hit(const std::vector<From>& xs, const std::string& a, const std::string& b, long long k) {
    for (auto& x : xs)
      if (x.lever == a && x.value == b && k >= x.k) return true;
    return false;
  }
  Reading measure() {
    long long j = measures++;
    Reading r;
    if (has(missing, j)) return r;
    double lw = lw0, lc = lc0;
    for (auto& n : names)
      for (auto& e : effects)
        if (e.lever == n && e.value == state[n]) { lw += e.w; lc += e.c; }
    for (auto& i : inter)
      if (state[i.la] == i.va && state[i.lb] == i.vb) { lw += i.w; lc += i.c; }
    auto& nz = noise[static_cast<size_t>(j) % noise.size()];
    lw += nz.first;
    lc += nz.second;
    r.present = true;
    r.work = py_exp(lw);
    r.cost = py_exp(lc);
    if (has(zero, j)) r.work = 0.0;
    return r;
  }
  bool write(const std::string& lever, const std::string& value, const std::string& expect) {
    long long k = ++writes;
    bool ret;
    if (state[lever] != expect) ret = false;
    else if (hit(refuse, lever, value, k)) ret = false;
    else if (hit(lie, lever, value, k)) { state[lever] = value; ret = false; }
    else { state[lever] = value; ret = true; }
    J e = jarr();
    e.a->push_back(js(lever));
    e.a->push_back(js(value));
    e.a->push_back(js(expect));
    e.a->push_back(jb(ret));
    log.a->push_back(e);
    for (auto& o : foreign)
      if (o.k == k) state[o.lever] = o.value;
    return ret;
  }
};

J run(const J& cs) {
  NEUMAIER = cs.get("neumaier") ? cs.get("neumaier")->b : true;
  std::vector<Lever> levers;
  Body body;
  for (auto& x : *cs.get("levers")->a) {
    Lever l;
    l.lever = text_of(x.get("lever"));
    l.value = text_of(x.get("value"));
    l.kind = text_of(x.get("kind"));
    l.live = x.get("live") && x.get("live")->t == J::BOOL && x.get("live")->b;
    l.envelope = opt_text(x.get("envelope"));
    l.floor = opt_text(x.get("floor"));
    if (const J* ns = x.get("notches"); ns && ns->t == J::ARR)
      for (auto& n : *ns->a) l.notches.push_back(text_of(&n));
    levers.push_back(l);
    body.names.push_back(l.lever);
    body.state[l.lever] = l.value;
  }
  const J& b = *cs.get("body");
  body.lw0 = dbl((*b.get("base")->a)[0]);
  body.lc0 = dbl((*b.get("base")->a)[1]);
  for (auto& e : *b.get("effects")->a)
    body.effects.push_back({(*e.a)[0].s, (*e.a)[1].s, dbl((*e.a)[2]), dbl((*e.a)[3])});
  for (auto& e : *b.get("inter")->a)
    body.inter.push_back({(*e.a)[0].s, (*e.a)[1].s, (*e.a)[2].s, (*e.a)[3].s, dbl((*e.a)[4]), dbl((*e.a)[5])});
  for (auto& e : *b.get("noise")->a) body.noise.push_back({dbl((*e.a)[0]), dbl((*e.a)[1])});
  for (auto& e : *b.get("missing")->a) body.missing.push_back(e.i);
  for (auto& e : *b.get("zero")->a) body.zero.push_back(e.i);
  for (auto& e : *b.get("refuse")->a) body.refuse.push_back({(*e.a)[0].s, (*e.a)[1].s, (*e.a)[2].i});
  for (auto& e : *b.get("lie")->a) body.lie.push_back({(*e.a)[0].s, (*e.a)[1].s, (*e.a)[2].i});
  for (auto& e : *b.get("foreign")->a) body.foreign.push_back({(*e.a)[0].i, (*e.a)[1].s, (*e.a)[2].s});
  Options o;
  o.reps = static_cast<int>(cs.get("reps")->i);
  o.pairs_k = static_cast<int>(cs.get("pairs_k")->i);
  o.only = opt_text(cs.get("only"));
  if (const J* k = cs.get("kinds"); k && k->t == J::ARR) {
    o.kinds.clear();
    for (auto& x : *k->a) o.kinds.push_back(x.s);
  }
  o.atomic = cs.get("atomic")->b;
  o.exclusive = cs.get("exclusive")->b;
  if (const J* d = cs.get("deadline"); d && d->t != J::NUL) o.deadline = dbl(*d);
  const J* sa = cs.get("stop_at");
  o.use_stop = sa && sa->t != J::NUL;
  if (o.use_stop) body.stop_at = sa->i;
  Hands h;
  h.read = [&](const std::string& l) { return body.state[l]; };
  h.write = [&](const std::string& l, const std::string& v, const std::string& e) { return body.write(l, v, e); };
  h.measure = [&]() { return body.measure(); };
  if (o.use_stop) h.stop = [&]() { return ++body.stops >= body.stop_at; };
  h.clock = [&]() { return static_cast<double>(body.measures); };
  J out = jobj();
  try {
    put(out, "result", screen(levers, h, o));
    put(out, "error", jnull());
    put(out, "arg", jnull());
  } catch (const HandBack& f) {
    put(out, "result", jnull());
    put(out, "error", js("HandBack"));
    put(out, "arg", js(f.lever));
  } catch (const Foreign& f) {
    put(out, "result", jnull());
    put(out, "error", js("Foreign"));
    put(out, "arg", js(f.lever));
  } catch (const Stopped& s) {
    put(out, "result", jnull());
    put(out, "error", js("Stopped"));
    put(out, "arg", js(s.lever));
  }
  J state = jarr();
  for (auto& n : body.names) state.a->push_back(jpair(n, body.state[n]));
  put(out, "state", state);
  put(out, "log", body.log);
  put(out, "measures", ji(body.measures));
  put(out, "stops", ji(body.stops));
  return out;
}

}  // namespace

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  bool test = false;
  for (int k = 1; k < argc; ++k)
    if (std::string(argv[k]) == "--case-test") test = true;
  if (!test) {
    std::cerr << "usage: omni_commission --case-test < CASES.jsonl\n";
    return 2;
  }
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.find_first_not_of(" \t\r") == std::string::npos) continue;
    std::cout << dump(run(parse(line))) << "\n";
  }
  return 0;
}
