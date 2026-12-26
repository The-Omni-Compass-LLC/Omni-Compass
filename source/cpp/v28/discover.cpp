// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_discover: self-wiring, step 1, in C++ (the twin of tools/discover_v28.py; docs/ORGANISM_V28.md).
//
//   omni_discover --realms DIR [--facts FILE | --kubectl PATH] [--record FILE] [--json FILE]
//
// Read only: it lists and gets through kubectl and never writes to the cluster. It reads the same data as the Python
// (v28/managers_v28.csv, wires_v28.csv, discovery_v28.csv, catalog_v28.csv) and writes the same report, byte for byte
// (tools/discover_v28_parity.py proves it on recorded and generated facts).
#include "notice.hpp"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <ctime>
#include <cstdio>
#include <algorithm>
#include <sstream>
#include <string>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace {

using Row = std::map<std::string, std::string>;

// --- CSV (RFC 4180: quoted fields, doubled quotes, commas and newlines inside quotes), header row gives the keys
std::vector<Row> read_csv(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  if (!in) {
    std::cerr << "omni_discover: cannot read " << path << "\n";
    std::exit(2);
  }
  std::stringstream ss;
  ss << in.rdbuf();
  const std::string s = ss.str();
  std::vector<std::vector<std::string>> recs;
  std::vector<std::string> rec;
  std::string field;
  bool quoted = false, any = false;
  for (size_t i = 0; i < s.size(); ++i) {
    char c = s[i];
    if (quoted) {
      if (c == '"') {
        if (i + 1 < s.size() && s[i + 1] == '"') {
          field += '"';
          ++i;
        } else {
          quoted = false;
        }
      } else {
        field += c;
      }
      continue;
    }
    if (c == '"') {
      quoted = true;
      any = true;
    } else if (c == ',') {
      rec.push_back(field);
      field.clear();
      any = true;
    } else if (c == '\n' || c == '\r') {
      if (c == '\r' && i + 1 < s.size() && s[i + 1] == '\n') ++i;
      if (any || !field.empty()) {
        rec.push_back(field);
        recs.push_back(rec);
      }
      rec.clear();
      field.clear();
      any = false;
    } else {
      field += c;
      any = true;
    }
  }
  if (any || !field.empty()) {
    rec.push_back(field);
    recs.push_back(rec);
  }
  std::vector<Row> rows;
  if (recs.empty()) return rows;
  const auto& head = recs[0];
  for (size_t r = 1; r < recs.size(); ++r) {
    Row row;
    for (size_t k = 0; k < head.size(); ++k) row[head[k]] = k < recs[r].size() ? recs[r][k] : "";
    rows.push_back(row);
  }
  return rows;
}

bool starts_with(const std::string& s, const std::string& p) { return s.compare(0, p.size(), p) == 0; }
bool ends_with(const std::string& s, const std::string& p) {
  return s.size() >= p.size() && s.compare(s.size() - p.size(), p.size(), p) == 0;
}
std::string strip(const std::string& s) {
  size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
  return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}
bool all_digits(const std::string& s) {
  return !s.empty() && std::all_of(s.begin(), s.end(), [](unsigned char c) { return c >= '0' && c <= '9'; });
}

// --- JSON as Python's json.dumps(separators=(",", ":"), ensure_ascii=True) writes it
std::string jstr(const std::string& s) {
  std::string o = "\"";
  for (unsigned char c : s) {
    switch (c) {
      case '"': o += "\\\""; break;
      case '\\': o += "\\\\"; break;
      case '\n': o += "\\n"; break;
      case '\r': o += "\\r"; break;
      case '\t': o += "\\t"; break;
      case '\b': o += "\\b"; break;
      case '\f': o += "\\f"; break;
      default:
        if (c < 0x20 || c >= 0x7f) {
          char b[8];
          std::snprintf(b, sizeof b, "\\u%04x", c);
          o += b;
        } else {
          o += static_cast<char>(c);
        }
    }
  }
  return o + "\"";
}
std::string jlist(const std::vector<std::string>& xs) {
  std::string o = "[";
  for (size_t i = 0; i < xs.size(); ++i) o += (i ? "," : "") + jstr(xs[i]);
  return o + "]";
}

// --- reading the cluster: kubectl with list and get only, argv passed straight to exec (no shell)
std::string run_capture(const std::vector<std::string>& argv, int& rc) {
  int fd[2];
  if (pipe(fd) != 0) {
    rc = -1;
    return "";
  }
  pid_t pid = fork();
  if (pid == 0) {
    dup2(fd[1], 1);
    int devnull = ::open("/dev/null", O_WRONLY);
    if (devnull >= 0) dup2(devnull, 2);
    close(fd[0]);
    close(fd[1]);
    std::vector<char*> a;
    for (const auto& x : argv) a.push_back(const_cast<char*>(x.c_str()));
    a.push_back(nullptr);
    execvp(a[0], a.data());
    _exit(127);
  }
  close(fd[1]);
  std::string out;
  char buf[4096];
  ssize_t n;
  while ((n = read(fd[0], buf, sizeof buf)) > 0) out.append(buf, static_cast<size_t>(n));
  close(fd[0]);
  int status = 0;
  waitpid(pid, &status, 0);
  rc = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
  return out;
}

// a Deployment or a StatefulSet is a running sign only with a ready replica; a lease only while its holder renews it
// (renewed within twice its duration, at least 60 s): a crashed controller leaves its lease and its Deployment behind
// (the twin of live_fact)
std::string live_fact(const std::string& line, long long now) {
  std::vector<std::string> p;
  { std::istringstream is(line); std::string w; while (is >> w) p.push_back(w); }
  if (p.empty()) return "";
  auto digits = [](const std::string& x) { return !x.empty() && std::all_of(x.begin(), x.end(), ::isdigit); };
  if (p[0] == "deploy" || p[0] == "sts") {
    return p.size() > 2 && digits(p[2]) && std::stoll(p[2]) >= 1 ? p[0] + " " + p[1] : "";
  }
  if (p[0] == "lease") {
    if (p.size() < 3) return "";
    long long dur = p.size() > 3 && digits(p[3]) ? std::stoll(p[3]) : 15;
    struct tm tm {};
    int Y, M, D, h, m, sec;
    if (std::sscanf(p[2].c_str(), "%d-%d-%dT%d:%d:%d", &Y, &M, &D, &h, &m, &sec) != 6) return "";
    tm.tm_year = Y - 1900; tm.tm_mon = M - 1; tm.tm_mday = D; tm.tm_hour = h; tm.tm_min = m; tm.tm_sec = sec;
    long long t = static_cast<long long>(timegm(&tm));
    return now - t <= std::max(2 * dur, 60LL) ? "lease " + p[1] : "";
  }
  return line;
}

std::set<std::string> collect(const std::string& kubectl, const std::string& realms) {
  const std::string nl = "{\"\\n\"}{end}";
  const std::vector<std::pair<std::string, std::vector<std::string>>> queries = {
      {"crd", {"get", "crd", "-o", "jsonpath={range .items[*]}crd {.metadata.name}" + nl}},
      {"apiservice", {"get", "apiservices", "-o",
                      "jsonpath={range .items[*]}apiservice {.metadata.name} "
                      "{.status.conditions[?(@.type==\"Available\")].status}" + nl}},
      {"deploy", {"get", "deployments", "-A", "-o",
                  "jsonpath={range .items[*]}deploy {.metadata.namespace}/{.metadata.name} {.status.readyReplicas}" + nl}},
      {"sts", {"get", "statefulsets", "-A", "-o",
               "jsonpath={range .items[*]}sts {.metadata.namespace}/{.metadata.name} {.status.readyReplicas}" + nl}},
      {"ds", {"get", "daemonsets", "-A", "-o", "jsonpath={range .items[*]}ds {.metadata.namespace}/{.metadata.name}" + nl}},
      {"lease", {"get", "leases", "-A", "-o",
                 "jsonpath={range .items[*]}lease {.metadata.namespace}/{.metadata.name} {.spec.renewTime} "
                 "{.spec.leaseDurationSeconds}" + nl}},
      {"pod", {"get", "pods", "-n", "kube-system", "-o",
               "jsonpath={range .items[*]}pod {.metadata.namespace}/{.metadata.name}" + nl}},
      {"hpa", {"get", "hpa", "-A", "-o",
               "jsonpath={range .items[*]}hpa {.metadata.namespace}/{.spec.scaleTargetRef.name}" + nl}},
      {"scaledobject", {"get", "scaledobjects.keda.sh", "-A", "-o",
                        "jsonpath={range .items[*]}scaledobject {.metadata.namespace}/{.spec.scaleTargetRef.name}" + nl}},
  };
  std::set<std::string> facts, crds;
  for (const auto& [kind, args] : queries) {
    if (kind == "scaledobject" && !crds.count("scaledobjects.keda.sh")) continue;
    std::vector<std::string> argv{kubectl};
    argv.insert(argv.end(), args.begin(), args.end());
    int rc = 0;
    std::string out = run_capture(argv, rc);
    if (rc != 0) continue;
    std::istringstream is(out);
    std::string line;
    const long long now = static_cast<long long>(std::time(nullptr));
    while (std::getline(is, line)) {
      line = strip(line);
      if (!line.empty() && (kind == "deploy" || kind == "sts" || kind == "lease")) line = live_fact(line, now);
      if (line.empty()) continue;
      facts.insert(line);
      if (kind == "crd") crds.insert(line.substr(line.find(' ') + 1));
    }
  }
  // a configmap is read by its name from the signal table, never listed: listing configmaps would read every one's data,
  // and the safe installer grants get on these names only (tools/install_v28.py)
  for (auto& row : read_csv(realms + "/discovery_v28.csv")) {
    const std::string pat = row["pattern"];
    size_t sl = pat.find('/');
    if (row["signal"] != "configmap" || sl == std::string::npos) continue;
    int crc = 0;
    std::string got = strip(run_capture({kubectl, "get", "configmap", pat.substr(sl + 1), "-n", pat.substr(0, sl), "-o",
                                         "jsonpath=configmap {.metadata.namespace}/{.metadata.name}"}, crc));
    if (crc == 0 && !got.empty()) facts.insert(got);
  }
  int rc = 0;
  std::string smi = run_capture({"nvidia-smi", "--query-gpu=uuid", "--format=csv,noheader"}, rc);
  if (rc == 0) {
    int cards = 0;
    std::istringstream is(smi);
    std::string line;
    while (std::getline(is, line))
      if (!strip(line).empty()) ++cards;
    if (cards) facts.insert("nvml " + std::to_string(cards));
  }
  struct stat st {};
  if (stat("/sys/devices/system/cpu/cpu0/cpufreq", &st) == 0) facts.insert("host cpufreq");
  return facts;
}

bool matches(const std::string& signal, const std::string& pattern,
             const std::map<std::string, std::vector<std::string>>& by_kind) {
  auto it = by_kind.find(signal);
  if (it == by_kind.end()) return false;
  const auto& vals = it->second;
  if (signal == "crd" || signal == "host") return std::find(vals.begin(), vals.end(), pattern) != vals.end();
  if (signal == "apiservice") {
    for (const auto& v : vals)
      if (v.substr(0, v.find(' ')) == pattern && ends_with(v, " True")) return true;
    return false;
  }
  if (signal == "nvml") {
    for (const auto& v : vals)
      if (all_digits(v) && std::stoll(v) > 0) return true;
    return false;
  }
  for (const auto& v : vals) {
    size_t sl = v.find('/');
    std::string ns = sl == std::string::npos ? v : v.substr(0, sl);
    std::string name = sl == std::string::npos ? "" : v.substr(sl + 1);
    size_t ps = pattern.find('/');
    if (ps != std::string::npos) {
      if (ns == pattern.substr(0, ps) && name.find(pattern.substr(ps + 1)) != std::string::npos) return true;
    } else if (name.find(pattern) != std::string::npos) {
      return true;
    }
  }
  return false;
}

std::string report(const std::set<std::string>& facts, const std::string& realms) {
  std::map<std::string, std::vector<std::string>> by_kind;
  for (const auto& f : facts) {
    size_t sp = f.find(' ');
    std::string k = sp == std::string::npos ? f : f.substr(0, sp);
    std::string v = sp == std::string::npos ? "" : f.substr(sp + 1);
    by_kind[k].push_back(v);
  }
  auto managers = read_csv(realms + "/managers_v28.csv");
  auto wires = read_csv(realms + "/wires_v28.csv");
  std::vector<Row> more;   // the kept settings beyond the count, when the table is there
  if (std::ifstream(realms + "/wires_more_v28.csv").good()) more = read_csv(realms + "/wires_more_v28.csv");
  auto signals = read_csv(realms + "/discovery_v28.csv");
  auto cat = read_csv(realms + "/catalog_v28.csv");
  // (object kind, manager) pairs whose v28 wire is built and live-tested (v28/wire_tests_v28.csv): the kind alone is not
  // enough, Volcano's and KAI's queues are both a Queue and only Volcano's was tested
  std::set<std::pair<std::string, std::string>> tested;
  if (std::ifstream(realms + "/wire_tests_v28.csv").good())
    for (auto& r : read_csv(realms + "/wire_tests_v28.csv")) tested.insert({r["object"], r["manager"]});
  struct Stat { std::string status; int mine, today, live; };
  std::map<std::string, Stat> stat;

  std::string out_m = "[";
  int found = 0, running = 0, installed = 0, muscles_found = 0, wired_found = 0, live_found = 0;
  for (size_t mi = 0; mi < managers.size(); ++mi) {
    const std::string key = managers[mi]["manager"];
    std::vector<std::string> seen_run, seen_inst;
    for (auto& s : signals)
      if (s["manager"] == key && s["means"] == "running" && matches(s["signal"], s["pattern"], by_kind))
        seen_run.push_back(s["signal"] + " " + s["pattern"]);
    for (auto& s : signals)
      if (s["manager"] == key && s["means"] == "installed" && matches(s["signal"], s["pattern"], by_kind))
        seen_inst.push_back(s["signal"] + " " + s["pattern"]);
    std::string status = !seen_run.empty() ? "running" : !seen_inst.empty() ? "installed" : "absent";
    int mine = 0, today = 0, live = 0;
    for (auto& w : wires)
      if (w["body"] == key) {
        ++mine;
        if (starts_with(w["engine_wire_today"], "yes")) ++today;
        else if (tested.count({w["object"], key})) ++live;
      }
    std::string verdict;
    if (status == "absent")
      verdict = "not on this cluster";
    else if (mine == 0) {
      int beyond = 0;
      for (auto& w : more) if (w["body"] == key) ++beyond;
      verdict = beyond ? "no muscle in the 1,358; " + std::to_string(beyond) +
                             " settings wired beyond the count (v28/wires_more_v28.csv)"
                       : "no muscle in the organism (out by the rule)";
    }
    else if (today == mine)
      verdict = "wired today";
    else {
      verdict.clear();
      if (today) verdict += std::to_string(today) + " of " + std::to_string(mine) + " wired today; ";
      if (live) verdict += std::to_string(live) + " of " + std::to_string(mine) + " with a v28 wire built and live-tested; ";
      verdict += "native until its v28 wire passes native against Omni on top, three runs";
    }
    if (status != "absent") {
      ++found;
      running += status == "running";
      installed += status == "installed";
      muscles_found += mine;
      wired_found += today;
      live_found += live;
    }
    stat[key] = Stat{status, mine, today, live};
    std::vector<std::string> seen = seen_run;
    seen.insert(seen.end(), seen_inst.begin(), seen_inst.end());
    out_m += std::string(mi ? "," : "") + "{\"manager\":" + jstr(key) + ",\"software\":" + jstr(managers[mi]["software"]) +
             ",\"status\":" + jstr(status) + ",\"seen\":" + jlist(seen) + ",\"muscles\":" + std::to_string(mine) +
             ",\"wired_today\":" + std::to_string(today) + ",\"v28_wire_live_tested\":" + std::to_string(live) +
             ",\"verdict\":" + jstr(verdict) + "}";
  }
  out_m += "]";

  // the scaled services
  std::map<std::pair<std::string, std::string>, std::set<std::string>> have_hpa, have_keda;
  for (const auto& [kind, scaler_map] :
       std::vector<std::pair<std::string, std::map<std::pair<std::string, std::string>, std::set<std::string>>*>>{
           {"hpa", &have_hpa}, {"scaledobject", &have_keda}}) {
    auto it = by_kind.find(kind);
    if (it == by_kind.end()) continue;
    for (const auto& v : it->second) {
      size_t sl = v.find('/');
      std::string ns = sl == std::string::npos ? v : v.substr(0, sl);
      std::string target = sl == std::string::npos ? "" : v.substr(sl + 1);
      size_t dash = ns.rfind('-');
      if (dash == std::string::npos || dash == 0) continue;
      std::string app = ns.substr(0, dash), copy = ns.substr(dash + 1);
      if (!all_digits(copy)) continue;
      (*scaler_map)[{app, target}].insert(copy);
    }
  }
  std::vector<std::string> missing;
  std::set<std::pair<std::string, std::string>> copies;
  int svc_total = 0;
  bool svc_hpa = false, svc_keda = false;
  for (auto& r : cat) {
    if (!starts_with(r["family"], "Standard stack")) continue;
    ++svc_total;
    const std::string& mus = r["muscle"];
    size_t sl = mus.find('/');
    std::string app = mus.substr(0, sl), rest = mus.substr(sl + 1);
    size_t dot = rest.rfind('.');
    std::string svc = dot == std::string::npos ? "" : rest.substr(0, dot);
    std::string knob = dot == std::string::npos ? rest : rest.substr(dot + 1);
    auto& have = knob == "hpa_cpu_target" ? have_hpa : have_keda;
    auto it = have.find({app, svc});
    if (it != have.end() && !it->second.empty()) {
      (knob == "hpa_cpu_target" ? svc_hpa : svc_keda) = true;
      for (const auto& c : it->second) copies.insert({app, c});
    } else {
      missing.push_back(mus);
    }
  }
  std::map<std::string, int> per_app;
  for (const auto& [a, c] : copies) per_app[a] += 1;
  int n_copies = 0;
  for (const auto& [a, n] : per_app) n_copies = std::max(n_copies, n);
  int svc_found = svc_total - static_cast<int>(missing.size());
  std::string summary = "Found " + std::to_string(found) + " of " + std::to_string(managers.size()) + " managers (" +
                        std::to_string(running) + " running, " + std::to_string(installed) + " installed only); " +
                        std::to_string(muscles_found) + " of their muscles are in the organism, " +
                        std::to_string(wired_found) + " wired today, " + std::to_string(live_found) +
                        " with a v28 wire built and live-tested, " + std::to_string(muscles_found - wired_found) +
                        " native until their v28 wire passes native against Omni on top; scaled services found " +
                        std::to_string(svc_found) +
                        " of " + std::to_string(svc_total) + " in " + std::to_string(n_copies) +
                        " copies; the tower's 1,107 modelled muscles are not on a cluster";
  // self-wiring, step 2: what the governor wires by itself (--managers auto), and why everything else stays native
  std::vector<std::string> wire;
  std::string native = "[";
  if (stat.count("hpa-controller") && stat["hpa-controller"].status == "running" && svc_hpa) wire.push_back("hpa");
  for (size_t mi = 0; mi < managers.size(); ++mi) {
    const std::string key = managers[mi]["manager"];
    const Stat& st = stat[key];
    if (st.status == "absent") continue;
    if (st.status == "running" && (st.live || (key == "keda" && svc_keda))) { wire.push_back(key); continue; }
    std::string why = st.status != "running" ? "installed; its controller is not seen running"
                      : !st.mine ? "no muscle in the organism"
                      : st.today == st.mine ? "driven by the chip agent (cpp/agent), not by this governor"
                      : "no v28 wire built and live-tested yet; stays native";
    native += std::string(native.size() > 1 ? "," : "") + "{\"manager\":" + jstr(key) + ",\"why\":" + jstr(why) + "}";
  }
  native += "]";
  std::string selfwire = "{\"wire\":" + jlist(wire) + ",\"native\":" + native + ",\"rule\":" +
      jstr("wired by itself: a manager running on this cluster with a v28 wire built and live-tested, and the scaled "
           "services under a running scaler; everything else stays native") + "}";
  return "{\"tool\":" + jstr("omni-v28 discovery (read only)") + ",\"facts\":" + std::to_string(facts.size()) +
         ",\"managers\":" + out_m + ",\"services\":{\"in_organism\":" + std::to_string(svc_total) +
         ",\"found\":" + std::to_string(svc_found) + ",\"copies\":" + std::to_string(n_copies) +
         ",\"missing\":" + jlist(missing) + "},\"selfwire\":" + selfwire + ",\"summary\":" + jstr(summary) + "}\n";
}

}  // namespace

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  omninotice::announce("omni_discover");
  std::string realms = "v28", facts_path, record, json_out, kubectl = "kubectl";
  for (int i = 1; i < argc; ++i) {
    std::string a = argv[i];
    auto next = [&]() -> std::string {
      if (i + 1 >= argc) {
        std::cerr << "omni_discover: " << a << " needs a value\n";
        std::exit(2);
      }
      return argv[++i];
    };
    if (a == "--realms") realms = next();
    else if (a == "--facts") facts_path = next();
    else if (a == "--record") record = next();
    else if (a == "--json") json_out = next();
    else if (a == "--kubectl") kubectl = next();
    else {
      std::cerr << "usage: omni_discover --realms DIR [--facts FILE | --kubectl PATH] [--record FILE] [--json FILE]\n";
      return 2;
    }
  }
  std::set<std::string> facts;
  if (!facts_path.empty()) {
    std::ifstream in(facts_path);
    std::string line;
    while (std::getline(in, line)) {
      line = strip(line);
      if (!line.empty()) facts.insert(line);
    }
  } else {
    facts = collect(kubectl, realms);
    if (!record.empty()) {
      std::ofstream o(record);
      for (const auto& f : facts) o << f << "\n";
    }
  }
  std::string doc = report(facts, realms);
  if (!json_out.empty()) {
    std::ofstream o(json_out, std::ios::binary);
    o << doc;
  }
  std::cout << doc;
  return 0;
}
