# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
#
# The chip agent (cpp/agent): built on the engine's C++ (the omnicompass library), linked to the NVIDIA driver library at
# run time only, so it builds on any Linux machine with a C++20 compiler and no NVIDIA software installed.
add_library(omniagent STATIC src/json.cpp src/util.cpp src/device_smi.cpp src/device_nvml.cpp src/latency.cpp src/master.cpp
            src/agent.cpp)
target_include_directories(omniagent PUBLIC include)
target_link_libraries(omniagent PUBLIC omnicompass ${CMAKE_DL_LIBS})
add_executable(omni_gpu_agent tools/omni_gpu_agent.cpp)
target_link_libraries(omni_gpu_agent PRIVATE omniagent)
