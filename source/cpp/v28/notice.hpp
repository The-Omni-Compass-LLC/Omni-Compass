// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
// The owners' notice, built into the engine (the twin of omni_v28/notice.py): every omni-v28 program carries it, prints
// it on --notice, writes it to the log it starts and to its state directory (NOTICE.txt). tests/test_notice_v28.py holds
// these words to tools/legal.py's, word for word.
#pragma once
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>

namespace omninotice {
inline const char* const OWNER = "Dubra Software Inc. / The Omni-Compass LLC";
inline const char* const NOTICE = "© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com";
inline const char* const LICENSE_ID = "LicenseRef-OmniCompass-Evaluation-1.0";   // the SPDX identifier scanners read
inline const char* const FILES = "LICENSE, NOTICE and DISCLOSURES.md travel with every copy; www.omni-compass.com";

// --notice anywhere on the command line: the caller prints the notice and stops
inline bool wanted(int argc, char** argv) {
  for (int i = 1; i < argc; ++i)
    if (std::strcmp(argv[i], "--notice") == 0) return true;
  return false;
}
inline int print() { std::cout << NOTICE << "\n"; return 0; }
// at a program's start: one line on its log (standard error, never the output a caller reads) and, given its state
// directory, NOTICE.txt there
inline void announce(const std::string& program, const std::string& state_dir = "") {
  std::cerr << program << ": " << NOTICE << std::endl;
  if (!state_dir.empty())
    std::ofstream(state_dir + "/NOTICE.txt") << NOTICE << "\n\nOwner: " << OWNER << ". License: " << LICENSE_ID << ". "
                                              << FILES << "\n";
}
}  // namespace omninotice
