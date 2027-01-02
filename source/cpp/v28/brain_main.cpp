// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_brain: the omni-v28 brain's C++ twin as a filter, senses in and decisions out, one JSON line each; the same
// command line and the same lines as python3 -m omni_v28.brain (tools/brain_v28_parity.py compares them).
//
//   omni_brain --config CONFIG.json < SENSES.jsonl > DECISIONS.jsonl
#include "notice.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

#include "brain.hpp"

using namespace omniv28;

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  std::string config;
  for (int k = 1; k < argc; ++k) {
    std::string a = argv[k];
    if (a == "--config" && k + 1 < argc) config = argv[++k];
  }
  if (config.empty()) {
    std::cerr << "usage: omni_brain --config CONFIG.json < SENSES.jsonl\n";
    return 2;
  }
  std::ifstream in(config);
  std::stringstream ss;
  ss << in.rdbuf();
  J cfg = parse(ss.str());
  brain::Params params;
  try {
    params = brain::params_from(cfg.get("params"));
  } catch (const std::exception& e) {   // a locked number of the rule set to another value: refused, nothing decided
    std::cerr << e.what() << "\n";
    return 2;
  }
  brain::Brain b(brain::muscles_from(cfg.get("muscles")), params);
  std::string line;
  std::ios::sync_with_stdio(false);
  while (std::getline(std::cin, line)) {
    if (line.find_first_not_of(" \t\r\n") == std::string::npos) continue;
    std::cout << b.tick(parse(line)) << "\n";
  }
  return 0;
}
