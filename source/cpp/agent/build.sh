#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
#
# Builds the C++ chip agent from this checkout's source (once; later calls reuse it) and prints its path:
#   AGENT="$(bash cpp/agent/build.sh)"
# With CMake when the machine has it, else the compiler alone. Several runs starting at once (one per card) build it once:
# the build holds a lock. Needs a C++20 compiler (g++ 10 or newer, or clang++ 12 or newer); no NVIDIA software, since the
# agent loads the driver library when it starts.
set -euo pipefail
cd "$(dirname "$0")/../.."
B="${OMNI_AGENT_BUILD_DIR:-cpp/build-agent}"
BIN="$B/agent/omni_gpu_agent"
mkdir -p "$B"
exec 9> "$B/.lock"
flock 9
if [ ! -x "$BIN" ]; then
  if command -v cmake > /dev/null; then
    cmake -S cpp -B "$B" -DCMAKE_BUILD_TYPE=Release > "$B/build.log" 2>&1
    cmake --build "$B" --target omni_gpu_agent -j "$(nproc 2>/dev/null || echo 2)" >> "$B/build.log" 2>&1
  else
    CXX="$(command -v g++ || command -v clang++)"
    mkdir -p "$B/agent"
    "$CXX" -std=c++20 -O2 -I cpp/include -I cpp/agent/include cpp/src/*.cpp cpp/agent/src/*.cpp cpp/agent/tools/omni_gpu_agent.cpp \
      -o "$BIN" -ldl > "$B/build.log" 2>&1
  fi
fi
[ -x "$BIN" ] || { echo "the C++ chip agent did not build: see $B/build.log" >&2; exit 1; }
echo "$PWD/$BIN"
