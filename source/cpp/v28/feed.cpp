// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_feed: the omni-v28 governor's gauges from a company's own Prometheus, in C++ (twin of tools/feed_prom_v28.py), so
// the product carries no Python. It finds the cluster's own Prometheus by itself (the Services, read only, whose name
// holds "prometheus" and that serve port 9090, the Operator's first; never an Alertmanager, exporter, operator, push
// gateway, adapter or blackbox), asks its HTTP API every tick (instant queries), and writes FEED_DIR/ticks.csv and
// apps.csv in the plant's own columns. A tick whose required readings (p95_ms, fail, nodes, pending) do not all come back
// is not written: a reading is never invented, and the governor's stale-feed guard hands everything back.
//
//   omni_feed --prometheus auto|http://HOST:PORT --out FEED_DIR [--queries FILE.json] [--tick-s 5] [--until-s S]
//             [--kubectl PATH]
#include "notice.hpp"
#include <arpa/inet.h>
#include <netdb.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <tuple>
#include <vector>

#include "jsonv28.hpp"

using namespace omniv28;

static const std::map<std::string, std::string> PLANT = {
    {"p95_ms", "omni_plant_p95_ms"}, {"fail", "omni_plant_fail_share"}, {"nodes", "omni_plant_nodes"},
    {"pending", "omni_plant_pending_pods"}, {"power_w", "omni_plant_power_watts"},
    {"app_served", "omni_plant_app_served_millicores"}, {"app_p95_ms", "omni_plant_app_p95_ms"},
    {"app_fail", "omni_plant_app_fail_share"}, {"app_label", "app"}};
static const char* REQUIRED[] = {"p95_ms", "fail", "nodes", "pending"};
static const char* PREFER[] = {"prometheus-operated", "kube-prometheus-stack-prometheus", "prometheus-server", "prometheus-k8s",
                               "prometheus"};
static const char* NOT_PROM[] = {"alertmanager", "exporter", "operator", "pushgateway", "adapter", "blackbox", "node-"};

static std::string run_out(const std::vector<std::string>& argv, int& rc) {
  std::string cmd;
  for (auto& a : argv) {
    std::string q = "'";
    for (char c : a) q += c == '\'' ? std::string("'\\''") : std::string(1, c);
    cmd += q + "' ";
  }
  cmd += "2>/dev/null";
  std::string out;
  FILE* p = popen(cmd.c_str(), "r");
  if (!p) { rc = -1; return out; }
  char buf[4096];
  size_t n;
  while ((n = fread(buf, 1, sizeof buf, p)) > 0) out.append(buf, n);
  rc = pclose(p);
  return out;
}

static std::vector<std::string> words(const std::string& s) {
  std::vector<std::string> out;
  std::istringstream is(s);
  std::string w;
  while (is >> w) out.push_back(w);
  return out;
}

// the cluster's own Prometheus, found by itself (read only), or "" when the cluster has none (tools/feed_prom_v28.py)
static std::string find_prometheus(const std::string& kubectl) {
  int rc = 0;
  std::string out = run_out({kubectl, "get", "services", "-A", "-o",
                             "jsonpath={range .items[*]}{.metadata.namespace} {.metadata.name} {range .spec.ports[*]}{.port},{end}{\"\\n\"}{end}"},
                            rc);
  struct F { size_t rank; std::string ns, name; };
  std::vector<F> found;
  std::istringstream is(rc == 0 ? out : "");
  std::string line;
  while (std::getline(is, line)) {
    auto p = words(line);
    if (p.size() < 3) continue;
    const std::string &ns = p[0], &name = p[1];
    bool has9090 = false;
    std::stringstream ps(p[2]);
    std::string port;
    while (std::getline(ps, port, ',')) if (port == "9090") has9090 = true;
    bool bad = name.find("prometheus") == std::string::npos || !has9090;
    for (auto w : NOT_PROM) if (name.find(w) != std::string::npos) bad = true;
    if (bad) continue;
    size_t rank = sizeof PREFER / sizeof *PREFER;
    for (size_t k = 0; k < sizeof PREFER / sizeof *PREFER; ++k) {
      std::string pre = PREFER[k];
      if (name == pre || (name.size() > pre.size() && name.compare(name.size() - pre.size() - 1, pre.size() + 1, "-" + pre) == 0)) {
        rank = k;
        break;
      }
    }
    found.push_back({rank, ns, name});
  }
  if (found.empty()) return "";
  std::sort(found.begin(), found.end(), [](const F& a, const F& b) {
    return std::tie(a.rank, a.ns, a.name) < std::tie(b.rank, b.ns, b.name);
  });
  const F& f = found.front();
  if (std::getenv("KUBERNETES_SERVICE_HOST")) return "http://" + f.name + "." + f.ns + ".svc:9090";
  out = run_out({kubectl, "get", "endpointslices", "-n", f.ns, "-l", "kubernetes.io/service-name=" + f.name, "-o",
                 "jsonpath={range .items[*]}{range .endpoints[*]}{.addresses[0]} {end}|{range .ports[*]}{.port} {end}{\"\\n\"}{end}"},
                rc);
  std::istringstream es(rc == 0 ? out : "");
  while (std::getline(es, line)) {
    auto bar = line.find('|');
    if (bar == std::string::npos) continue;
    auto addrs = words(line.substr(0, bar)), ports = words(line.substr(bar + 1));
    if (!addrs.empty() && !ports.empty()) return "http://" + addrs[0] + ":" + ports[0];
  }
  return "";
}

static std::string urlencode(const std::string& s) {
  std::string out;
  char buf[4];
  for (unsigned char c : s) {
    if (std::isalnum(c) || c == '-' || c == '_' || c == '.' || c == '~') out += static_cast<char>(c);
    else if (c == ' ') out += '+';
    else { std::snprintf(buf, sizeof buf, "%%%02X", c); out += buf; }
  }
  return out;
}

// a plain HTTP/1.1 GET (Prometheus inside the cluster serves HTTP on 9090); the body, or "" on any failure
static std::string http_get(const std::string& base, const std::string& path, double timeout_s, bool& ok) {
  ok = false;
  std::string rest = base.rfind("http://", 0) == 0 ? base.substr(7) : base;
  while (!rest.empty() && rest.back() == '/') rest.pop_back();
  std::string prefix;                               // a Prometheus served under a path (http://HOST:PORT/prometheus)
  if (auto sl = rest.find('/'); sl != std::string::npos) { prefix = rest.substr(sl); rest = rest.substr(0, sl); }
  std::string host = rest, port = "80";
  if (auto c = rest.rfind(':'); c != std::string::npos) { host = rest.substr(0, c); port = rest.substr(c + 1); }
  addrinfo hints{}, *res = nullptr;
  hints.ai_socktype = SOCK_STREAM;
  if (getaddrinfo(host.c_str(), port.c_str(), &hints, &res) != 0 || !res) return "";
  // every address the name resolves to, in turn, until one answers (Python's socket.create_connection, which urllib uses)
  timeval tv{static_cast<long>(timeout_s), static_cast<long>((timeout_s - std::floor(timeout_s)) * 1e6)};
  int fd = -1;
  for (addrinfo* ai = res; ai; ai = ai->ai_next) {
    fd = socket(ai->ai_family, ai->ai_socktype, ai->ai_protocol);
    if (fd < 0) continue;
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof tv);
    if (connect(fd, ai->ai_addr, ai->ai_addrlen) == 0) break;
    close(fd);
    fd = -1;
  }
  freeaddrinfo(res);
  if (fd < 0) return "";
  std::string req = "GET " + prefix + path + " HTTP/1.1\r\nHost: " + host + ":" + port + "\r\nAccept: application/json\r\nConnection: close\r\n\r\n";
  if (send(fd, req.data(), req.size(), 0) != static_cast<ssize_t>(req.size())) { close(fd); return ""; }
  std::string raw;
  char buf[8192];
  ssize_t n;
  while ((n = recv(fd, buf, sizeof buf, 0)) > 0) raw.append(buf, static_cast<size_t>(n));
  close(fd);
  auto he = raw.find("\r\n\r\n");
  if (he == std::string::npos || (raw.compare(0, 12, "HTTP/1.1 200") != 0 && raw.compare(0, 12, "HTTP/1.0 200") != 0)) return "";
  std::string head = raw.substr(0, he), body = raw.substr(he + 4);
  std::string lower = head;
  for (auto& c : lower) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  if (lower.find("transfer-encoding: chunked") != std::string::npos) {       // the body in chunks: put them together
    std::string out;
    size_t i = 0;
    while (i < body.size()) {
      auto e = body.find("\r\n", i);
      if (e == std::string::npos) break;
      size_t len = std::strtoul(body.substr(i, e - i).c_str(), nullptr, 16);
      if (len == 0) break;
      out += body.substr(e + 2, len);
      i = e + 2 + len + 2;
    }
    body = out;
  }
  ok = true;
  return body;
}

// an instant query: (labels, value) pairs, finite values only; ok false when the call failed (tools/feed_prom_v28.py query)
struct PromRow { std::map<std::string, std::string> labels; double v; };
static std::vector<PromRow> query(const std::string& prom, const std::string& q, bool& ok) {
  std::vector<PromRow> out;
  bool got = false;
  std::string body = http_get(prom, "/api/v1/query?query=" + urlencode(q), 5.0, got);
  ok = false;
  if (!got) return out;
  J doc;
  try { doc = parse(body); } catch (...) { return out; }
  const J* st = doc.get("status");
  if (!st || st->t != J::STR || st->s != "success") return out;
  ok = true;
  const J* data = doc.get("data");
  const J* res = data ? data->get("result") : nullptr;
  if (!res || res->t != J::ARR) return out;
  for (auto& item : *res->a) {
    const J* val = item.get("value");
    if (!val || val->t != J::ARR || val->a->size() < 2) continue;
    const J& x = (*val->a)[1];
    double v;
    if (x.t == J::INT) v = static_cast<double>(x.i);
    else if (x.t == J::DBL) v = x.d;
    else if (x.t == J::STR) {                      // Python's float(): the number's text, spaces around it allowed
      std::string t = x.s;
      while (!t.empty() && std::isspace(static_cast<unsigned char>(t.back()))) t.pop_back();
      size_t b = 0; while (b < t.size() && std::isspace(static_cast<unsigned char>(t[b]))) ++b;
      t = t.substr(b);
      char* end = nullptr;
      v = std::strtod(t.c_str(), &end);
      if (t.empty() || end != t.c_str() + t.size()) continue;
    } else continue;
    if (!std::isfinite(v)) continue;
    PromRow r;
    r.v = v;
    if (const J* m = item.get("metric"); m && m->t == J::OBJ)
      for (auto& [k, x] : *m->o) if (x.t == J::STR) r.labels[k] = x.s;
    out.push_back(r);
  }
  return out;
}

static bool scalar(const std::string& prom, const std::string& q, double& sum) {
  if (q.empty()) return false;
  bool ok = false;
  auto rows = query(prom, q, ok);
  if (!ok || rows.empty()) return false;
  sum = 0.0;
  for (auto& r : rows) sum += r.v;
  return true;
}

static std::string fmt(double x, int d) { char b[64]; std::snprintf(b, sizeof b, "%.*f", d, x); return b; }
static long long round_even(double x) { return static_cast<long long>(std::nearbyint(x)); }   // Python's round()

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  omninotice::announce("omni_feed");
  std::string prom = "auto", kubectl = "kubectl", out_dir, queries;
  double tick_s = 5.0, until_s = INFINITY;
  for (int i = 1; i < argc; ++i) {
    std::string a = argv[i];
    auto next = [&]() { return i + 1 < argc ? std::string(argv[++i]) : std::string(); };
    if (a == "--prometheus") prom = next();
    else if (a == "--kubectl") kubectl = next();
    else if (a == "--out") out_dir = next();
    else if (a == "--queries") queries = next();
    else if (a == "--tick-s") tick_s = std::stod(next());
    else if (a == "--until-s") until_s = std::stod(next());
    else { std::cerr << "omni_feed: unknown argument " << a << "\n"; return 2; }
  }
  if (out_dir.empty()) { std::cerr << "omni_feed: --out is required\n"; return 2; }
  if (prom == "auto") {
    while (true) {                                  // a cluster whose Prometheus is not up yet: wait, never guess
      std::string f = find_prometheus(kubectl);
      if (!f.empty()) { prom = f; break; }
      std::cout << "feed: no Prometheus found yet; looking again in 30 s" << std::endl;
      std::this_thread::sleep_for(std::chrono::seconds(30));
    }
    std::cout << "feed: found the cluster's Prometheus: " << prom << std::endl;
  }
  std::map<std::string, std::string> Q = PLANT;
  if (!queries.empty()) {
    std::ifstream f(queries);
    std::stringstream ss; ss << f.rdbuf();
    J doc = parse(ss.str());
    if (doc.t == J::OBJ) for (auto& [k, v] : *doc.o) if (!k.empty() && k[0] != '_' && v.t == J::STR) Q[k] = v.s;
  }
  std::error_code mk;
  std::filesystem::create_directories(out_dir, mk);
  const std::string tp = out_dir + "/ticks.csv", ap = out_dir + "/apps.csv", sp = out_dir + "/feed_start.json";
  std::ofstream ticks(tp, std::ios::app), apps(ap, std::ios::app);
  bool new_ticks = ticks.tellp() == 0, new_apps = apps.tellp() == 0;   // an empty file gets its header (Python's tell())
  if (new_ticks) ticks << "t,step,p95_ms,fail,nodes,schedulable,alloc_m,use_m,power_w,pending,pods,writes,jobs\n";
  if (new_apps) apps << "t,step,app,demand_m,served_m,ready_pods,req_m,worst_rho,p95_ms,fail\n";
  auto unix_now = []() { return std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count(); };
  double t0;
  if (std::ifstream sf(sp); sf.good()) {             // a restarted reader keeps the feed's clock: time never runs back
    std::stringstream ss; ss << sf.rdbuf();
    J st = parse(ss.str());
    const J* u = st.get("unix_time");
    t0 = !u ? unix_now() : u->t == J::INT ? static_cast<double>(u->i) : u->d;
    std::ofstream(out_dir + "/feed_restarts.jsonl", std::ios::app)
        << "{\"unix_time\": " << fmt(unix_now(), 6) << ", \"t\": " << fmt(unix_now() - t0, 6) << "}\n";
  } else {
    t0 = unix_now();
    std::string qs;                                 // the queries the feed reads, kept beside its clock
    for (auto& [k, v] : Q) qs += (qs.empty() ? "" : ", ") + jstr(k) + ": " + jstr(v);
    std::ofstream(sp) << "{\"unix_time\": " << fmt(t0, 6) << ", \"prometheus\": " << jstr(prom) << ", \"queries\": {" << qs << "}}\n";
  }
  long long written = 0, skipped = 0, no_work = 0;
  const std::string label = Q.count("app_label") ? Q["app_label"] : "app";
  while (true) {
    double now = unix_now(), t = now - t0;
    if (t > until_s) break;
    std::map<std::string, double> body;
    bool blind = false;
    for (auto k : REQUIRED) { double v; if (scalar(prom, Q[k], v)) body[k] = v; else blind = true; }
    double power = 0.0;
    bool has_power = Q.count("power_w") && scalar(prom, Q["power_w"], power);
    if (blind) {
      ++skipped;                                     // never invent a reading: no tick at all
    } else {
      std::map<std::string, std::map<std::string, double>> per;
      for (const char* key : {"app_served", "app_p95_ms", "app_fail"}) {
        if (!Q.count(key) || Q[key].empty()) continue;
        bool ok = false;
        for (auto& r : query(prom, Q[key], ok)) {
          auto it = r.labels.find(label);
          if (it != r.labels.end() && !it->second.empty()) per[it->second][key] = r.v;
        }
      }
      bool any_work = false;
      for (auto& [n, d] : per) if (d.count("app_served")) any_work = true;
      if (!any_work) ++no_work;
      const std::string ts = fmt(t, 1);
      for (auto& [name, d] : per) {
        auto g = [&](const char* k) { return d.count(k) ? d.at(k) : 0.0; };
        apps << ts << ",0," << name << ",0," << fmt(g("app_served"), 0) << ",0,0,0," << fmt(g("app_p95_ms"), 1) << ","
             << fmt(g("app_fail"), 5) << "\n";
      }
      apps.flush();
      ticks << ts << ",0," << fmt(body["p95_ms"], 1) << "," << fmt(body["fail"], 5) << "," << round_even(body["nodes"])
            << ",0,0,0," << fmt(has_power ? power : 0.0, 0) << "," << round_even(body["pending"]) << ",0,0,0\n";
      ticks.flush();
      ++written;
    }
    double spent = unix_now() - now;
    if (tick_s > spent) std::this_thread::sleep_for(std::chrono::duration<double>(tick_s - spent));
  }
  std::cout << "{\"ticks_written\": " << written << ", \"ticks_skipped_blind\": " << skipped
            << ", \"ticks_without_work\": " << no_work << "}" << std::endl;
  return 0;
}
