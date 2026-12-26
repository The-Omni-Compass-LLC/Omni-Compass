// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// C++ twin of omnicompass/master.py (is_off, reason, register, heartbeat, refuse_if_off). Same files, same record.
#include "omniagent/master.hpp"

#include <sys/stat.h>
#include <unistd.h>

#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>

#include "omniagent/json.hpp"
#include "omniagent/util.hpp"

namespace omniagent::master {

namespace {
const char* DEFAULT_DIR = "/tmp/omni-compass";
struct Me { std::string path; std::string name; double started{}, lease{}, stale_s{}; std::vector<std::vector<std::string>> restore; };
Me me;
bool registered = false;

std::string dirname(const std::string& p) {
  auto i = p.find_last_of('/');
  return i == std::string::npos ? "" : (i == 0 ? "/" : p.substr(0, i));
}

void mkdirs(const std::string& d) {
  if (d.empty()) return;
  std::string cur;
  for (size_t i = 0; i < d.size(); ++i) {
    cur += d[i];
    if (d[i] == '/' || i + 1 == d.size()) mkdir(cur.c_str(), 0700);   // the governor's own, no other user's
  }
}

void write_record() {
  JsonArr rs;
  for (const auto& c : me.restore) rs.push_back(Json::strings(c));
  Json rec = Json::obj({{"pid", static_cast<long long>(getpid())}, {"name", me.name}, {"started", me.started},
                        {"lease", me.lease}, {"stale_s", me.stale_s}, {"restore", Json(rs)}});
  const std::string tmp = me.path + ".tmp";
  {
    std::ofstream f(tmp, std::ios::trunc);
    if (!f) return;
    f << rec.dump();
  }
  std::rename(tmp.c_str(), me.path.c_str());
}
}  // namespace

std::string switch_path() {
  const char* e = std::getenv("OMNI_MASTER_OFF");
  return e ? e : std::string(DEFAULT_DIR) + "/OFF";
}

std::string registry_dir() {
  const char* e = std::getenv("OMNI_REGISTRY");
  if (e) return e;
  std::string d = dirname(switch_path());
  return (d.empty() ? std::string(DEFAULT_DIR) : d) + "/running";
}

// why the switch's own directory cannot be trusted, or "": a directory another user owns (root aside), or one any user can
// write without the sticky bit, lets someone else take the switch away or put a false one in its place; in doubt, off
// (the twin of omnicompass/master.py untrusted_dir)
std::string untrusted_dir(const std::string& dir) {
  const std::string d = dir.empty() ? std::string(".") : dir;
  struct stat st {};
  if (stat(d.c_str(), &st) != 0) {
    if (errno == ENOENT) return "";
    return "the switch's directory " + dir + " cannot be read";
  }
  if (st.st_uid != geteuid() && st.st_uid != 0)
    return "the switch's directory " + dir + " belongs to another user (uid " + std::to_string(st.st_uid) + ")";
  if ((st.st_mode & S_IWOTH) && !(st.st_mode & S_ISVTX)) return "the switch's directory " + dir + " can be written by every user";
  return "";
}

bool is_off() {
  if (!untrusted_dir(dirname(switch_path())).empty()) return true;
  struct stat st {};
  if (stat(switch_path().c_str(), &st) == 0) return true;
  return errno != ENOENT && errno != ENOTDIR;    // cannot be read: in doubt, hand back
}

std::string reason() {
  if (std::string why = untrusted_dir(dirname(switch_path())); !why.empty()) return why;
  std::ifstream f(switch_path());
  if (!f) return "";
  std::stringstream ss;
  ss << f.rdbuf();
  const std::string s = ss.str();
  auto k = s.find("\"reason\"");
  if (k == std::string::npos) return "";
  auto q1 = s.find('"', s.find(':', k) + 1);
  if (q1 == std::string::npos) return "";
  auto q2 = s.find('"', q1 + 1);
  return q2 == std::string::npos ? "" : s.substr(q1 + 1, q2 - q1 - 1);
}

std::string refusal(const std::string& name) {
  if (!is_off()) return "";
  const std::string r = reason();
  return name + ": the Omni-Compass master switch is OFF (" + switch_path() + (r.empty() ? "" : ": " + r) +
         "); nothing started. Turn it on with: python3 tools/omni_switch.py on";
}

void register_running(const std::string& name, const std::vector<std::vector<std::string>>& restore, double stale_s) {
  const std::string d = registry_dir();
  mkdirs(d);
  me.path = d + "/" + std::to_string(getpid()) + ".json";
  me.name = name;
  me.started = me.lease = now_s();
  me.stale_s = stale_s;
  me.restore = restore;
  registered = true;
  write_record();
}

void heartbeat() {
  if (!registered) return;
  me.lease = now_s();
  write_record();
}

void unregister() {
  if (!registered) return;
  std::remove(me.path.c_str());
  registered = false;
}

}  // namespace omniagent::master
