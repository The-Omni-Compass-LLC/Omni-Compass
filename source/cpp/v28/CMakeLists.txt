# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
#
# omni-v28's C++ pieces, built on their own so the omni-v27 engine files (fingerprinted) are not touched.
cmake_minimum_required(VERSION 3.16)
project(OmniCompassV28 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_STANDARD 20)
add_executable(omni_discover discover.cpp)
target_compile_options(omni_discover PRIVATE -O2 -Wall -Wextra)
add_executable(omni_wire_plan wire.cpp)
target_compile_options(omni_wire_plan PRIVATE -O2 -Wall -Wextra)
# the live executor uses the C++ chip agent's master switch and registry (cpp/agent/src/master.cpp), so the kill switch
# and the watchdog treat the Python and the C++ wires alike
add_executable(omni_wire omni_wire.cpp ../agent/src/master.cpp ../agent/src/json.cpp ../agent/src/util.cpp ../src/student_t.cpp ../src/verdict.cpp)
target_include_directories(omni_wire PRIVATE ../agent/include ../include)
target_compile_options(omni_wire PRIVATE -O2 -Wall -Wextra -ffp-contract=off)
# the brain (cpp/v28/brain.hpp, the twin of omni_v28/brain.py) as a filter for the parity proof
add_executable(omni_brain brain_main.cpp ../src/student_t.cpp ../src/verdict.cpp)
target_include_directories(omni_brain PRIVATE ../include)
add_executable(omni_guard guard_main.cpp)   # the guard's checks, for the twin check and the operator
add_executable(omni_feed feed.cpp)        # the gauges from a company's own Prometheus (twin of tools/feed_prom_v28.py)
add_executable(omni_node node.cpp)        # the node agent: a machine's own settings, only those its table names
target_compile_options(omni_node PRIVATE -O2 -Wall -Wextra)
target_compile_options(omni_brain PRIVATE -O2 -Wall -Wextra -ffp-contract=off)
