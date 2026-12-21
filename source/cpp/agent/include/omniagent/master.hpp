// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The kill switch, shared with every Python governor (omnicompass/master.py, tools/omni_switch.py): the master switch file
// (OMNI_MASTER_OFF, default /tmp/omni-compass/OFF), and the registry of running governors (OMNI_REGISTRY, default
// <switch dir>/running), one JSON record per process with the commands that put every setting back and a lease renewed
// every decision. `python3 tools/omni_switch.py off` stops this agent exactly as it stops a Python governor, and the
// watchdog (`python3 tools/omni_switch.py watchdog`) runs this agent's restore commands if it dies without running them.
#pragma once
#include <string>
#include <vector>

namespace omniagent::master {

std::string switch_path();
std::string registry_dir();
bool is_off();                 // true when the switch is OFF, or when it cannot be read: in doubt, hand back
std::string reason();
// returns an empty string when the switch is on; otherwise the refusal the agent prints before taking any authority
std::string refusal(const std::string& name);
void register_running(const std::string& name, const std::vector<std::vector<std::string>>& restore, double stale_s);
void heartbeat();
void unregister();

}  // namespace omniagent::master
