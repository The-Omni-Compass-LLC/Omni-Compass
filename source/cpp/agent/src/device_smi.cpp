// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The card through the nvidia-smi program: every call here is the call omni_controller/gpu_governor.py and
// omni_controller/gpu_compass.py make (query, snapshot, throttle, query_top_clock, query_default_limit, query_min_clock,
// smi_run), with the same arguments and the same reading of the answer, so the C++ agent and the Python governor see one
// card the same way. Read the two side by side.
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <sys/wait.h>
#include <unistd.h>

#include <algorithm>
#include <cerrno>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <sstream>

#include "omniagent/device.hpp"
#include "omniagent/util.hpp"

namespace omniagent {

namespace {

const char* FIELDS = "index,power.draw,temperature.gpu,utilization.gpu,power.limit,power.min_limit,clocks.sm";
const char* ENFORCED = "enforced.power.limit";
const std::vector<std::string> REASONS = {"clocks_event_reasons.active", "clocks_throttle_reasons.active"};

struct Run {
  int rc{-1};
  std::string out, err;
  bool ran{false};      // false: the program could not be started or did not finish in time (Python: an exception)
};

// subprocess.run(argv, capture_output=True, text=True, timeout=...): stdout, stderr and the exit code
Run run(const std::vector<std::string>& argv, double timeout_s) {
  Run r;
  int po[2], pe[2], px[2];
  if (pipe(po) != 0) return r;
  if (pipe(pe) != 0) { close(po[0]); close(po[1]); return r; }
  if (pipe2(px, O_CLOEXEC) != 0) { close(po[0]); close(po[1]); close(pe[0]); close(pe[1]); return r; }
  pid_t pid = fork();
  if (pid < 0) { for (int f : {po[0], po[1], pe[0], pe[1], px[0], px[1]}) close(f); return r; }
  if (pid == 0) {
    dup2(po[1], 1); dup2(pe[1], 2);
    close(po[0]); close(po[1]); close(pe[0]); close(pe[1]); close(px[0]);
    std::vector<char*> a;
    for (const auto& s : argv) a.push_back(const_cast<char*>(s.c_str()));
    a.push_back(nullptr);
    execvp(a[0], a.data());
    int e = errno;
    ssize_t w = write(px[1], &e, sizeof(e));
    (void)w;
    _exit(127);
  }
  close(po[1]); close(pe[1]); close(px[1]);
  int exec_errno = 0;
  ssize_t got = read(px[0], &exec_errno, sizeof(exec_errno));
  close(px[0]);
  const auto deadline = std::chrono::steady_clock::now() + std::chrono::duration<double>(timeout_s);
  bool open_o = true, open_e = true, timed_out = false;
  char buf[4096];
  while (open_o || open_e) {
    const auto left = std::chrono::duration_cast<std::chrono::milliseconds>(deadline - std::chrono::steady_clock::now()).count();
    if (left <= 0) { timed_out = true; break; }
    pollfd fds[2];
    int n = 0;
    if (open_o) fds[n++] = {po[0], POLLIN, 0};
    if (open_e) fds[n++] = {pe[0], POLLIN, 0};
    int k = poll(fds, n, static_cast<int>(std::min<long long>(left, 1000)));
    if (k < 0) { if (errno == EINTR) continue; break; }
    for (int i = 0; i < n; ++i) {
      if (!(fds[i].revents & (POLLIN | POLLHUP | POLLERR))) continue;
      ssize_t m = read(fds[i].fd, buf, sizeof(buf));
      if (m <= 0) {
        if (fds[i].fd == po[0]) open_o = false; else open_e = false;
      } else {
        (fds[i].fd == po[0] ? r.out : r.err).append(buf, static_cast<size_t>(m));
      }
    }
  }
  close(po[0]); close(pe[0]);
  if (timed_out) {
    kill(pid, SIGKILL);
    waitpid(pid, nullptr, 0);
    r.err = "TimeoutExpired: command timed out after " + std::to_string(static_cast<int>(timeout_s)) + " seconds";
    return r;
  }
  int status = 0;
  while (waitpid(pid, &status, 0) < 0 && errno == EINTR) {}
  if (got == static_cast<ssize_t>(sizeof(exec_errno))) {
    r.err = std::string("FileNotFoundError: ") + std::strerror(exec_errno) + ": '" + argv[0] + "'";
    return r;
  }
  r.ran = true;
  r.rc = WIFEXITED(status) ? WEXITSTATUS(status) : -WTERMSIG(status);
  return r;
}

std::vector<std::string> split_ws(const std::string& s) {
  std::istringstream in(s);
  std::vector<std::string> v;
  std::string w;
  while (in >> w) v.push_back(w);
  return v;
}

// str.split(",") and str.split(",", 1)
std::vector<std::string> split_comma(const std::string& s, int maxsplit = -1) {
  std::vector<std::string> v;
  size_t a = 0;
  while (true) {
    size_t b = s.find(',', a);
    if (b == std::string::npos || (maxsplit >= 0 && static_cast<int>(v.size()) == maxsplit)) { v.push_back(s.substr(a)); break; }
    v.push_back(s.substr(a, b - a));
    a = b + 1;
  }
  return v;
}

class SmiDevice : public Device {
 public:
  explicit SmiDevice(std::string smi) : smi_(std::move(smi)), base_(split_ws(smi_)) {}
  std::string name() const override { return "nvidia-smi (" + smi_ + ")"; }
  int count() override {
    Run r = call({"--query-gpu=index", "--format=csv,noheader,nounits"}, 10);
    if (!r.ran || r.rc != 0) return 0;
    return static_cast<int>(py_splitlines(py_strip(r.out)).size());
  }

  Run call(const std::vector<std::string>& args, double timeout) {
    std::vector<std::string> argv = base_;
    argv.insert(argv.end(), args.begin(), args.end());
    return run(argv, timeout);
  }

  std::optional<Reading> query(int g, bool enforced) override {
    std::string fields = std::string(FIELDS) + (enforced ? std::string(",") + ENFORCED : "");
    Run r = call({"--query-gpu=" + fields, "--format=csv,noheader,nounits"}, 10);
    if (!r.ran || r.rc != 0) return std::nullopt;
    std::map<long long, Reading> rows;
    for (const auto& line : py_splitlines(py_strip(r.out))) {
      auto raw = split_comma(line);
      std::vector<std::string> v;
      for (auto& x : raw) v.push_back(py_strip(x));
      const size_t need = enforced ? 8 : 7;
      if (v.size() < need) return std::nullopt;            // IndexError
      auto idx = py_int(v[0]);
      std::optional<double> f[7];
      for (int i = 1; i <= 6; ++i) f[i - 1] = py_float(v[i]);
      f[6] = enforced ? py_float(v[7]) : f[3];
      if (!idx) return std::nullopt;                       // ValueError
      for (auto& x : f) if (!x) return std::nullopt;
      rows[*idx] = Reading{*f[0], *f[1], *f[2] / 100.0, *f[3], *f[4], *f[5], *f[6]};
    }
    auto it = rows.find(g);
    if (it == rows.end()) return std::nullopt;
    return it->second;
  }

  std::map<std::string, std::string> snapshot(int g) override {
    std::map<std::string, std::string> out;
    for (const auto& f : SNAPSHOT_FIELDS) {
      std::map<long long, std::string> vals;
      Run r = call({"--query-gpu=index," + f, "--format=csv,noheader,nounits"}, 10);
      bool bad = !r.ran || r.rc != 0;
      if (!bad) {
        for (const auto& x : py_splitlines(py_strip(r.out))) {
          auto parts = split_comma(x, 1);
          auto idx = py_int(parts[0]);
          if (!idx || parts.size() < 2) { bad = true; break; }
          vals[*idx] = py_strip(parts[1]);
        }
      }
      if (bad) vals.clear();
      auto it = vals.find(g);
      out[f] = it == vals.end() ? "unsupported" : it->second;
    }
    return out;
  }

  std::optional<std::string> throttle(int g) override {
    for (const auto& f : REASONS) {
      Run r = call({"--query-gpu=index," + f, "--format=csv,noheader,nounits"}, 10);
      if (!r.ran || r.rc != 0) continue;
      std::map<long long, std::string> vals;
      bool bad = false;
      for (const auto& x : py_splitlines(py_strip(r.out))) {
        auto parts = split_comma(x);
        auto idx = py_int(parts[0]);
        if (!idx || parts.size() < 2) { bad = true; break; }
        vals[*idx] = py_strip(parts[1]);
      }
      if (bad) continue;
      auto it = vals.find(g);
      if (it == vals.end()) return std::nullopt;
      return it->second;
    }
    return std::nullopt;
  }

  std::optional<double> first_float(int g, const std::string& field) {
    Run r = call({"-i", std::to_string(g), "--query-gpu=" + field, "--format=csv,noheader,nounits"}, 10);
    if (!r.ran || r.rc != 0) return std::nullopt;
    auto lines = py_splitlines(py_strip(r.out));
    if (lines.empty()) return std::nullopt;
    return py_float(lines[0]);
  }
  std::optional<double> top_clock(int g) override { return first_float(g, "clocks.max.sm"); }
  std::optional<double> default_limit(int g) override { return first_float(g, "power.default_limit"); }

  int min_clock(int g) override {
    Run r = call({"-i", std::to_string(g), "--query-supported-clocks=graphics", "--format=csv,noheader,nounits"}, 10);
    if (!r.ran || r.rc != 0) return 300;
    std::optional<double> lo;
    for (const auto& x : split_ws(r.out)) {
      auto v = py_float(x);
      if (!v) return 300;
      lo = lo ? std::min(*lo, *v) : *v;
    }
    if (!lo) return 300;
    return static_cast<int>(std::trunc(*lo));
  }

  CmdResult smi_run(const std::vector<std::string>& args) {
    Run r = call(args, 20);
    if (!r.ran) return {-1, r.err.substr(0, 300)};
    return {r.rc, py_strip(r.err).substr(0, 300)};
  }
  CmdResult lock_clocks(int g, int lo, int hi) override {
    return smi_run({"-i", std::to_string(g), "-lgc", std::to_string(lo) + "," + std::to_string(hi)});
  }
  CmdResult reset_clocks(int g) override { return smi_run({"-i", std::to_string(g), "-rgc"}); }
  CmdResult set_limit(int g, int w) override { return smi_run({"-i", std::to_string(g), "-pl", std::to_string(w)}); }

  std::vector<std::vector<std::string>> restore_commands(int g, double start) override {
    return {{smi_, "-i", std::to_string(g), "-rgc"},
            {smi_, "-i", std::to_string(g), "-pl", std::to_string(static_cast<long long>(std::nearbyint(start)))}};
  }

 private:
  std::string smi_;
  std::vector<std::string> base_;
};

}  // namespace

bool slowed(const std::optional<std::string>& reason) {
  if (!reason) return false;
  std::string s = py_strip(*reason);
  if (s.size() > 2 && s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) s = s.substr(2);
  if (s.empty()) return false;
  for (char c : s) if (!std::isxdigit(static_cast<unsigned char>(c))) return false;
  return (std::strtoull(s.c_str(), nullptr, 16) & HEAT_BITS) != 0;
}

std::unique_ptr<Device> make_smi_device(const std::string& smi) { return std::make_unique<SmiDevice>(smi); }

}  // namespace omniagent
