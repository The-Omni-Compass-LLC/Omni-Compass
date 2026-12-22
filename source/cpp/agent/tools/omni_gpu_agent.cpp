// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_gpu_agent: Omni-Compass on NVIDIA cards, in C++, on top of each card's own firmware: one card (--gpus 0), several
// (--gpus 0,1,2,3) or every card the driver lists (--gpus all), one process; with several cards each card's audit and
// metrics file take its number (audit.jsonl -> audit-0.jsonl, audit-1.jsonl, ...).
//
//   omni_gpu_agent --mode watch --gpus 0 --latency-file probe.csv --slo-ms 800           decide and record, write nothing
//   omni_gpu_agent --mode recommend ...                                                  ... and report the settings it would hold
//   omni_gpu_agent --mode auto ...                                                       hold the card's two wires (root)
//   omni_gpu_agent --mode off                                                            nothing: no authority taken
//
// The flags are omni_controller/gpu_compass.py's flags, with the same defaults, plus:
//   --backend auto|nvml|smi   the driver library (NVML, the default when the driver is there) or the nvidia-smi program
//   --metrics-file PATH       a Prometheus text file rewritten every decision (node_exporter's textfile collector)
//   --stdin-steps             one decision per line read on standard input, "step" printed after each (step-by-step
//                             trials, and tests/test_cpp_gpu_agent.py, which runs it beside the Python governor)
// Stops on: the kill file, SIGTERM or SIGINT, the master switch (python3 tools/omni_switch.py off), --duration. Every stop
// puts the card back as it was read at start (clocks reset, the start power limit, read back). If the process is killed
// without that, the watchdog (python3 tools/omni_switch.py watchdog) runs the restore commands it registered.
// Exit: 0 clean, 1 refused at start (no authority taken), 3 restore failed, 4 a write refused, 5 another writer.
#include <signal.h>
#include <sys/stat.h>
#include <unistd.h>

#include <chrono>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <map>
#include <string>
#include <thread>

#include "omniagent/agent.hpp"
#include "omniagent/master.hpp"
#include "omniagent/util.hpp"

using namespace omniagent;

namespace {
volatile sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }
bool exists(const std::string& p) {
  struct stat st {};
  return !p.empty() && stat(p.c_str(), &st) == 0;
}
const char* NAME = "GPU agent (C++, two wires)";

void usage() {
  std::cout << "omni_gpu_agent [--mode off|watch|recommend|auto] [--dial max|save] [--gpus N] [--backend auto|nvml|smi]\n"
               "  [--smi PATH] [--interval S] [--duration S] [--audit PATH] [--kill-file PATH] [--latency-file PATH]\n"
               "  [--slo-ms MS] [--latency-window-s S] [--race-util U] [--learn-samples N] [--floor-w W]\n"
               "  [--clock-min-share F] [--allow F] [--verdict-samples N] [--verdict-every N] [--verdict-recheck N]\n"
               "  [--up-gain F] [--down-gain F] [--lid-headroom F] [--min-change-mhz MHZ] [--min-change-w W]\n"
               "  [--metrics-file PATH] [--stdin-steps]\n"
               "Evaluation and Simulation use only; any commercialization or monetization requires a signed, paid\n"
               "Omni-Compass Enterprise License. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com\n";
}
}  // namespace

int main(int argc, char** argv) {
  Args a;
  const char* env_dial = std::getenv("OMNI_DIAL");
  if (env_dial) a.dial = env_dial;
  const char* env_smi = std::getenv("NVIDIA_SMI");
  std::string smi = env_smi ? env_smi : "nvidia-smi";
  std::string backend = "auto", gpus = "0", mode = "watch";
  std::map<std::string, std::string> kv;
  bool stdin_steps = false;
  for (int i = 1; i < argc; ++i) {
    std::string s = argv[i];
    if (s == "-h" || s == "--help") { usage(); return 0; }
    if (s == "--stdin-steps") { stdin_steps = true; continue; }
    if (s.rfind("--", 0) != 0) { std::cerr << "unexpected argument: " << s << "\n"; return 2; }
    auto eq = s.find('=');
    if (eq != std::string::npos) { kv[s.substr(2, eq - 2)] = s.substr(eq + 1); continue; }
    if (i + 1 >= argc) { std::cerr << s << " needs a value\n"; return 2; }
    kv[s.substr(2)] = argv[++i];
  }
  try {
    for (const auto& [k, v] : kv) {
      if (k == "mode") mode = v;
      else if (k == "dial") { if (v != "max" && v != "save") throw std::invalid_argument("--dial must be max or save"); a.dial = v; }
      else if (k == "gpus") gpus = v;
      else if (k == "backend") backend = v;
      else if (k == "smi") smi = v;
      else if (k == "interval") a.interval = std::stod(v);
      else if (k == "duration") a.duration = std::stod(v);
      else if (k == "audit") a.audit = v;
      else if (k == "kill-file") a.kill_file = v;
      else if (k == "latency-file") a.latency_file = v;
      else if (k == "slo-ms") a.slo_ms = std::stod(v);
      else if (k == "latency-window-s") a.latency_window_s = std::stod(v);
      else if (k == "race-util") a.race_util = std::stod(v);
      else if (k == "learn-samples") a.learn_samples = std::stol(v);
      else if (k == "floor-w") a.floor_w = std::stod(v);
      else if (k == "clock-min-share") a.clock_min_share = std::stod(v);
      else if (k == "allow") a.allow = std::stod(v);
      else if (k == "verdict-samples") a.verdict_samples = std::stol(v);
      else if (k == "verdict-every") a.verdict_every = std::stol(v);
      else if (k == "verdict-recheck") a.verdict_recheck = std::stol(v);
      else if (k == "up-gain") a.up_gain = std::stod(v);
      else if (k == "down-gain") a.down_gain = std::stod(v);
      else if (k == "lid-headroom") a.lid_headroom = std::stod(v);
      else if (k == "min-change-mhz") a.min_change_mhz = std::stod(v);
      else if (k == "min-change-w") a.min_change_w = std::stod(v);
      else if (k == "metrics-file") a.metrics_file = v;
      else throw std::invalid_argument("unknown flag --" + k);
    }
    a.mode = parse_mode(mode);
    a.gpu = gpus == "all" ? 0 : std::stoi(gpus.substr(0, gpus.find(',')));
  } catch (const std::exception& e) {
    std::cerr << "omni_gpu_agent: " << e.what() << "\n";
    return 2;
  }
  if (a.mode == Mode::off) {
    std::cout << "omni_gpu_agent: mode off: no authority taken, nothing read or written\n";
    return 0;
  }
  const std::string refused = master::refusal(NAME);
  if (!refused.empty()) { std::cerr << refused << "\n"; return 1; }

  std::shared_ptr<Device> dev;
  std::string why;
  if (backend == "nvml" || backend == "auto") dev = make_nvml_device(&why);
  if (!dev && backend == "nvml") { std::cerr << "omni_gpu_agent: " << why << "\n"; return 1; }
  if (!dev) dev = make_smi_device(smi);

  // the cards: one, a list (0,1,2,3), or all the driver lists. One agent per card, all in this one process, each with its
  // own decisions, audit and restore, all under one kill switch: the multi-card form of the one-governor-per-card runs
  std::vector<int> cards;
  if (gpus == "all") {
    for (int g = 0; g < dev->count(); ++g) cards.push_back(g);
  } else {
    size_t at = 0;
    while (at <= gpus.size()) {
      size_t comma = gpus.find(',', at);
      std::string one = gpus.substr(at, comma == std::string::npos ? std::string::npos : comma - at);
      if (!one.empty()) cards.push_back(std::stoi(one));
      if (comma == std::string::npos) break;
      at = comma + 1;
    }
  }
  if (cards.empty()) { std::cerr << "omni_gpu_agent: no card to govern\n"; return 1; }
  auto per_card = [&](const std::string& path, int g) {
    if (cards.size() == 1 || path.empty()) return path;
    auto dot = path.rfind('.');
    auto slash = path.rfind('/');
    if (dot == std::string::npos || (slash != std::string::npos && dot < slash)) return path + "-" + std::to_string(g);
    return path.substr(0, dot) + "-" + std::to_string(g) + path.substr(dot);
  };
  std::vector<std::unique_ptr<GpuAgent>> govs;
  for (int g : cards) {
    Args ag = a;
    ag.gpu = g;
    ag.audit = per_card(a.audit, g);
    ag.metrics_file = per_card(a.metrics_file, g);
    try {
      govs.push_back(std::make_unique<GpuAgent>(ag, dev));
    } catch (const std::exception& e) {
      std::cerr << "card " << g << ": " << e.what() << "\n";
      for (auto& done : govs) done->restore();          // a card refused at start: the ones already standing hand back
      return 1;
    }
  }
  // what puts every card back if this process dies without doing it itself (the watchdog runs it)
  std::vector<std::vector<std::string>> back;
  if (a.mode == Mode::autopilot)
    for (auto& gv : govs) {
      auto cmds = dev->restore_commands(gv->gpu(), gv->start_w());
      back.insert(back.end(), cmds.begin(), cmds.end());
    }
  master::register_running(NAME, back, std::max(60.0, 5 * a.interval));

  struct sigaction sa {};
  sa.sa_handler = on_signal;
  sigaction(SIGTERM, &sa, nullptr);
  sigaction(SIGINT, &sa, nullptr);

  const double t0 = now_s();
  std::vector<bool> active(govs.size(), true), failed(govs.size(), false), ok(govs.size(), true);
  auto any_active = [&] { for (bool x : active) if (x) return true; return false; };
  while (any_active() && !g_stop && !exists(a.kill_file) && !master::is_off() && (a.duration <= 0 || now_s() - t0 < a.duration)) {
    if (stdin_steps) {
      std::string line;
      if (!std::getline(std::cin, line)) break;
    }
    master::heartbeat();
    for (size_t i = 0; i < govs.size(); ++i) {
      if (!active[i]) continue;
      try {
        govs[i]->step();
      } catch (const WriteFailed& e) {                   // this card's arm ends and it hands back; the others go on
        govs[i]->audit({{"fatal", std::string("write failed: ") + e.what()}});
        failed[i] = true;
        active[i] = false;
        ok[i] = govs[i]->restore();
      } catch (const std::exception& e) {                // a failed decision is logged; the kill path still runs
        govs[i]->audit({{"error", e.what()}});
      }
    }
    if (stdin_steps) { std::cout << "step" << std::endl; continue; }
    const double end = now_s() + a.interval;
    while (now_s() < end && !g_stop && !exists(a.kill_file) && !master::is_off())
      std::this_thread::sleep_for(std::chrono::milliseconds(200));
  }
  for (size_t i = 0; i < govs.size(); ++i) {
    if (active[i]) ok[i] = govs[i]->restore();
    if (a.mode == Mode::recommend) govs[i]->recommendation();
  }
  master::unregister();
  bool foreign = false, all_ok = true, any_failed = false;
  for (size_t i = 0; i < govs.size(); ++i) {
    foreign = foreign || govs[i]->foreign();
    all_ok = all_ok && ok[i];
    any_failed = any_failed || failed[i];
  }
  return foreign ? 5 : !all_ok ? 3 : any_failed ? 4 : 0;
}
