// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_node: the node agent. It runs on each machine (the installer's DaemonSet, opt in) and is reached only through its
// own command, run by the governor inside its pod (kubectl exec, as Valkey's CONFIG GET and SET are): it reads and writes
// a machine's own settings, and only the ones its table names (v28/node_fields_v28.csv: kind, field); anything else is
// refused. No network port, no shell.
//
//   omni_node get <kind> <field>          prints "<field>" and its value on the next line; nothing when it is not written
//   omni_node set <kind> <field> <value>  writes it; a refusal exits non-zero and nothing is changed
//   omni_node unset kubelet <field>       takes the key out of the kubelet's file again (the hand-back of a key it lacked)
//
// kinds: sysctl  /proc/sys/<field with dots as slashes> (OMNI_NODE_PROC, default /proc)
//        file    an absolute file under /sys the table names (sysfs, debugfs); a choice file ("always [madvise] never")
//                reads as the bracketed choice
//        kubelet a key in the kubelet's configuration file (OMNI_NODE_KUBELET_CONFIG, default /var/lib/kubelet/config.yaml),
//                rewritten in place (jsonv28.hpp yaml_*), the kubelet restarted on it (OMNI_NODE_KUBELET_RESTART, default
//                nsenter -t 1 -m -u -i -n -p -- systemctl restart kubelet); a restart that fails puts the file back
#include "notice.hpp"
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

#include "jsonv28.hpp"

using namespace omniv28;

namespace {

std::string env_or(const char* k, const std::string& d) { const char* v = std::getenv(k); return v && *v ? v : d; }

int refuse(const std::string& why) { std::cerr << "omni_node: " << why << "\n"; return 2; }

bool read_file(const std::string& p, std::string& out) {
  std::ifstream in(p, std::ios::binary);
  if (!in) return false;
  std::stringstream ss; ss << in.rdbuf(); out = ss.str();
  return true;
}

// the table of what this agent may touch: kind,field per line (the header first)
std::set<std::pair<std::string, std::string>> allowed() {
  std::set<std::pair<std::string, std::string>> out;
  std::string t;
  if (!read_file(env_or("OMNI_NODE_FIELDS", "/opt/omni/v28/node_fields_v28.csv"), t)) return out;
  std::istringstream is(t); std::string line; bool head = true;
  while (std::getline(is, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    if (head) { head = false; continue; }
    size_t c = line.find(',');
    if (c == std::string::npos) continue;
    std::string kind = line.substr(0, c), rest = line.substr(c + 1);
    size_t c2 = rest.find(',');
    out.insert({kind, c2 == std::string::npos ? rest : rest.substr(0, c2)});
  }
  return out;
}

std::string sysctl_path(const std::string& field) {
  std::string p = field;
  for (auto& ch : p) if (ch == '.') ch = '/';
  return env_or("OMNI_NODE_PROC", "/proc") + "/sys/" + p;
}

// a file's value: its text without the line end; a choice file ("always [madvise] never") its bracketed choice
std::string file_value(const std::string& raw) {
  std::string v = raw;
  while (!v.empty() && (v.back() == '\n' || v.back() == '\r' || v.back() == ' ' || v.back() == '\t')) v.pop_back();
  size_t a = v.find('['), b = v.find(']');
  if (a != std::string::npos && b != std::string::npos && b > a) return v.substr(a + 1, b - a - 1);
  return v;
}

bool write_file(const std::string& p, const std::string& v) {
  FILE* f = std::fopen(p.c_str(), "w");
  if (!f) return false;
  bool ok = std::fputs(v.c_str(), f) >= 0;
  ok = (std::fclose(f) == 0) && ok;
  return ok;
}

// the file written whole beside itself and moved over it, so a reader never sees half of it
bool replace_file(const std::string& p, const std::string& text) {
  const std::string tmp = p + ".omni-tmp";
  if (!write_file(tmp, text)) { std::remove(tmp.c_str()); return false; }
  if (std::rename(tmp.c_str(), p.c_str()) != 0) { std::remove(tmp.c_str()); return false; }
  return true;
}

int run_restart() {
  const std::string cmd = env_or("OMNI_NODE_KUBELET_RESTART", "nsenter -t 1 -m -u -i -n -p -- systemctl restart kubelet");
  std::vector<std::string> argv;
  std::istringstream is(cmd); std::string a;
  while (is >> a) argv.push_back(a);
  if (argv.empty()) return 1;
  pid_t pid = fork();
  if (pid == 0) {
    std::vector<char*> av;
    for (auto& x : argv) av.push_back(const_cast<char*>(x.c_str()));
    av.push_back(nullptr);
    execvp(av[0], av.data());
    _exit(127);
  }
  int st = 0;
  if (waitpid(pid, &st, 0) < 0) return 1;
  return WIFEXITED(st) ? WEXITSTATUS(st) : 1;
}

// a value fit to write: one line of letters, digits and . _ - (a number, a choice, a quantity such as 512Mi or 0.5)
bool plain_value(const std::string& v) {
  if (v.empty() || v.size() > 64) return false;
  for (char c : v) if (!(std::isalnum(static_cast<unsigned char>(c)) || c == '.' || c == '_' || c == '-')) return false;
  return true;
}

}  // namespace

int main(int argc, char** argv) {
  // the owners' notice on asking (never on a reading: get prints the value alone, which the governor reads)
  if (omninotice::wanted(argc, argv) || (argc == 2 && std::string(argv[1]) == "notice")) return omninotice::print();
  if (argc < 4) return refuse("usage: omni_node get|set|unset <kind> <field> [value] | omni_node notice");
  const std::string verb = argv[1], kind = argv[2], field = argv[3];
  if (!allowed().count({kind, field})) return refuse("not a setting this agent's table names: " + kind + " " + field);
  if (verb == "set" && (argc != 5 || !plain_value(argv[4]))) return refuse("set takes one plain value");
  if (kind == "sysctl" || kind == "file") {
    const std::string p = kind == "sysctl" ? sysctl_path(field) : field;
    if (kind == "file" && p.rfind("/sys/", 0) != 0) return refuse("a file setting lives under /sys");
    if (verb == "get") {
      std::string raw;
      if (!read_file(p, raw)) return refuse("cannot read " + p + ": " + std::strerror(errno));
      std::cout << field << "\n" << file_value(raw) << "\n";
      return 0;
    }
    if (verb == "set") {
      std::string before;
      if (!read_file(p, before)) return refuse("cannot read " + p + ": " + std::strerror(errno));
      if (!write_file(p, std::string(argv[4]) + "\n")) return refuse("the kernel refused " + p + " = " + argv[4] + ": " + std::strerror(errno));
      std::string after;
      if (!read_file(p, after) || file_value(after) != argv[4])   // the kernel took another value: put it back
        { write_file(p, file_value(before) + "\n"); return refuse("the kernel did not keep " + std::string(argv[4]) + " in " + p); }
      return 0;
    }
    return refuse("a " + kind + " setting is read or set, never unset");
  }
  if (kind == "kubelet") {
    const std::string p = env_or("OMNI_NODE_KUBELET_CONFIG", "/var/lib/kubelet/config.yaml");
    std::string text;
    if (!read_file(p, text)) return refuse("cannot read the kubelet's file " + p);
    const auto keys = yaml_keys(field);
    if (verb == "get") {                          // a key the file does not write: nothing printed (not set)
      auto v = yaml_get(text, keys);
      if (v) std::cout << field << "\n" << *v << "\n";
      return 0;
    }
    std::string next;
    if (verb == "set") {
      auto t = yaml_set_opt(text, keys, argv[4]);
      if (!t) return refuse("the kubelet's file cannot take " + field + " here");
      next = *t;
    } else if (verb == "unset") {
      // the key's own line taken out (a leaf the agent put in), then each map above it left with nothing under it (the
      // parents a set made), so the file reads as it did before the key went in; a key with lines under it never removed
      auto lines = split_lines(text);
      long at = -1;
      for (auto& y : yaml_scan(lines)) if (y.path == keys && y.has_val) { at = static_cast<long>(y.i); break; }
      if (at < 0) return 0;                       // not there: nothing to take out
      lines.erase(lines.begin() + at);
      for (size_t n = keys.size() - 1; n >= 1; --n) {
        std::vector<std::string> pre(keys.begin(), keys.begin() + static_cast<long>(n));
        auto scan = yaml_scan(lines);
        long pl = -1; bool kids = false;
        for (auto& y : scan) if (y.path == pre && !y.has_val) { pl = static_cast<long>(y.i); break; }
        if (pl < 0) break;
        for (auto& y : scan) if (y.path.size() > n && std::equal(pre.begin(), pre.end(), y.path.begin())) kids = true;
        if (kids) break;
        size_t e = static_cast<size_t>(pl) + 1;   // a parent with list items or other lines under it is kept
        while (e < lines.size() && strip_ws(lines[e]).empty()) ++e;
        size_t pind = lines[static_cast<size_t>(pl)].find_first_not_of(' ');
        if (e < lines.size() && lines[e].find_first_not_of(' ') > pind && !strip_ws(lines[e]).empty()) break;
        lines.erase(lines.begin() + pl);
        if (n == 1) break;
      }
      next = join_lines(lines);
    } else {
      return refuse("unknown verb " + verb);
    }
    if (next == text) return 0;
    if (!replace_file(p, next)) return refuse("cannot write the kubelet's file " + p);
    if (run_restart() != 0) {                     // the kubelet did not restart on it: the file put back as it was
      replace_file(p, text);
      run_restart();
      return refuse("the kubelet did not restart on the new file; the file is back as it was");
    }
    return 0;
  }
  return refuse("unknown kind " + kind);
}
