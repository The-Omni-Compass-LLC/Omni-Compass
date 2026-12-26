// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_guard: the C++ guard's checks one JSON line at a time on stdin, for the twin check against omni_v28/guard.py
// (tools/guard_v28_parity.py) and for an operator's own checks:
//   {"op":"verify","token":..,"key":..,"cluster":..,"now":..,"used":[..]}  ->  {"ok":..,"why":..}
//   {"op":"hmac","key":..,"msg":..}                                         ->  {"mac":..}
//   {"op":"issue","key":..,"cluster":..,"not_after":..,"nonce":..}         ->  {"token":..}
//   {"op":"sane","tick":[[k,v],..]}                                         ->  {"why":..}
//   {"op":"chain_verify","path":..,"key":..|null}                           ->  {"ok":..,"line":..,"why":..}
//   {"op":"seal","root":..,"fingerprint":..}                                ->  {"bad":[[path,why],..]}
#include "notice.hpp"
#include <iostream>

#include "guard.hpp"

using namespace omniv28;

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty()) continue;
    J q = parse(line);
    std::string op = q.get("op")->s;
    auto S = [&](const char* k) { const J* v = q.get(k); return v && v->t == J::STR ? v->s : std::string(); };
    if (op == "verify") {
      std::set<std::string> used;
      if (const J* u = q.get("used"); u && u->t == J::ARR) for (auto& x : *u->a) used.insert(x.s);
      const J* nv = q.get("now");
      double now = nv->t == J::INT ? static_cast<double>(nv->i) : nv->d;
      auto [ok, why] = guard::verify(S("token"), S("key"), S("cluster"), now, used);
      std::cout << "{\"ok\":" << (ok ? "true" : "false") << ",\"why\":" << jstr(why) << "}\n";
    } else if (op == "hmac") {
      std::cout << "{\"mac\":" << jstr(guard::hmac_hex(S("key"), S("msg"))) << "}\n";
    } else if (op == "issue") {
      std::cout << "{\"token\":" << jstr(guard::issue(S("key"), S("cluster"), q.get("not_after")->i, S("nonce"))) << "}\n";
    } else if (op == "sane") {
      std::vector<std::pair<std::string, std::string>> tick;
      for (auto& kv : *q.get("tick")->a) tick.emplace_back((*kv.a)[0].s, (*kv.a)[1].s);
      std::cout << "{\"why\":" << jstr(guard::sane_tick(tick)) << "}\n";
    } else if (op == "chain_verify") {
      const J* k = q.get("key");
      bool keyed = k && k->t == J::STR;
      auto r = guard::verify_chain(S("path"), keyed ? k->s : "", keyed);
      std::cout << "{\"ok\":" << (r.ok ? "true" : "false") << ",\"line\":" << r.line << ",\"why\":" << jstr(r.why) << "}\n";
    } else if (op == "seal") {
      auto bad = guard::seal_check(S("root"), S("fingerprint"));
      std::string o = "[";
      for (size_t i = 0; i < bad.size(); ++i) o += std::string(i ? "," : "") + "[" + jstr(bad[i].first) + "," + jstr(bad[i].second) + "]";
      std::cout << "{\"bad\":" << o << "]}\n";
    } else {
      std::cout << "{\"error\":" << jstr("unknown op " + op) << "}\n";
    }
    std::cout.flush();
  }
  return 0;
}
