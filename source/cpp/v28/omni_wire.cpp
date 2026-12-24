// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_wire: the v28 wires against a cluster in C++, the twin of tools/wire_v28.py (docs/ORGANISM_V28.md).
//
//   omni_wire --wires v28/wires_v28.csv --managers keda,kueue --mode watch|recommend|auto --state DIR
//             [--direction more|less] [--steps N] [--step 0.1] [--hold S] [--kubectl PATH]
//   omni_wire --wires v28/wires_v28.csv --handback DIR/snapshot.json [--kubectl PATH]
//
// The same five steps as the Python: read every setting of the chosen managers, keep the snapshot, plan each move inside
// its range (cpp/v28/plan.hpp, proved against omni_v28/wires.py), and in auto put each setting's hand-back command in the
// master switch's registry (the C++ chip agent's own registry code, the same records as omnicompass/master.py) before its
// first write; on the switch, SIGTERM, SIGINT or the end of the run it hands every written setting back and reads them
// again. If it dies, tools/omni_switch.py watchdog runs its registered commands. watch and recommend print the same lines
// as the Python.
#include <csignal>
#include <cstring>
#include <memory>
#include <sys/select.h>
#include <fcntl.h>
#include <iostream>
#include <set>
#include <sys/stat.h>
#include <sys/wait.h>
#include <thread>
#include <unistd.h>

#include "omniagent/master.hpp"
#include "plan.hpp"

using namespace omniv28;

namespace {

volatile std::sig_atomic_t g_signal = 0;
void on_signal(int s) { g_signal = s; }

// ---------------------------------------------------------------------------------------------------------------
// JSON (enough to read what kubectl writes and the snapshot this tool writes)
struct J;
using JObj = std::vector<std::pair<std::string, J>>;
using JArr = std::vector<J>;
struct J {
  enum T { NUL, BOOL, INT, DBL, STR, ARR, OBJ } t = NUL;
  bool b = false;
  long long i = 0;
  double d = 0;
  std::string s;                       // a string, or a number's own text
  std::shared_ptr<JArr> a;
  std::shared_ptr<JObj> o;
  const J* get(const std::string& k) const {
    if (t != OBJ) return nullptr;
    for (auto& [key, v] : *o)
      if (key == k) return &v;
    return nullptr;
  }
};

struct Parser {
  const std::string& s;
  size_t p = 0;
  explicit Parser(const std::string& x) : s(x) {}
  void ws() { while (p < s.size() && std::isspace(static_cast<unsigned char>(s[p]))) ++p; }
  std::string str() {
    std::string out;
    ++p;
    while (p < s.size() && s[p] != '"') {
      char c = s[p++];
      if (c != '\\') { out += c; continue; }
      char e = s[p++];
      switch (e) {
        case 'n': out += '\n'; break;
        case 't': out += '\t'; break;
        case 'r': out += '\r'; break;
        case 'b': out += '\b'; break;
        case 'f': out += '\f'; break;
        case 'u': {
          unsigned cp = std::stoul(s.substr(p, 4), nullptr, 16);
          p += 4;
          if (cp >= 0xD800 && cp <= 0xDBFF && s.compare(p, 2, "\\u") == 0) {
            unsigned lo = std::stoul(s.substr(p + 2, 4), nullptr, 16);
            p += 6;
            cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
          }
          if (cp < 0x80) out += static_cast<char>(cp);
          else if (cp < 0x800) { out += static_cast<char>(0xC0 | (cp >> 6)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          else if (cp < 0x10000) { out += static_cast<char>(0xE0 | (cp >> 12)); out += static_cast<char>(0x80 | ((cp >> 6) & 0x3F)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          else { out += static_cast<char>(0xF0 | (cp >> 18)); out += static_cast<char>(0x80 | ((cp >> 12) & 0x3F)); out += static_cast<char>(0x80 | ((cp >> 6) & 0x3F)); out += static_cast<char>(0x80 | (cp & 0x3F)); }
          break;
        }
        default: out += e;
      }
    }
    ++p;
    return out;
  }
  J val() {
    ws();
    J v;
    if (p >= s.size()) return v;
    char c = s[p];
    if (c == '{') {
      v.t = J::OBJ; v.o = std::make_shared<JObj>(); ++p; ws();
      if (s[p] == '}') { ++p; return v; }
      while (true) {
        ws(); std::string k = str(); ws(); ++p;   // ':'
        v.o->emplace_back(k, val()); ws();
        if (s[p] == ',') { ++p; continue; }
        ++p; break;
      }
    } else if (c == '[') {
      v.t = J::ARR; v.a = std::make_shared<JArr>(); ++p; ws();
      if (s[p] == ']') { ++p; return v; }
      while (true) {
        v.a->push_back(val()); ws();
        if (s[p] == ',') { ++p; continue; }
        ++p; break;
      }
    } else if (c == '"') {
      v.t = J::STR; v.s = str();
    } else if (s.compare(p, 4, "true") == 0) { v.t = J::BOOL; v.b = true; p += 4; }
    else if (s.compare(p, 5, "false") == 0) { v.t = J::BOOL; p += 5; }
    else if (s.compare(p, 4, "null") == 0) { p += 4; }
    else {
      size_t q = p;
      while (q < s.size() && (std::isdigit(static_cast<unsigned char>(s[q])) || std::strchr("+-.eE", s[q]))) ++q;
      v.s = s.substr(p, q - p);
      if (v.s.find_first_of(".eE") == std::string::npos) { v.t = J::INT; v.i = std::stoll(v.s); }
      else { v.t = J::DBL; v.d = std::stod(v.s); }
      p = q;
    }
    return v;
  }
};

J parse(const std::string& s) { Parser ps(s); return ps.val(); }

std::string dump(const J& v) {
  switch (v.t) {
    case J::NUL: return "null";
    case J::BOOL: return v.b ? "true" : "false";
    case J::INT: return std::to_string(v.i);
    case J::DBL: return v.s;
    case J::STR: return jstr(v.s);
    case J::ARR: {
      std::string o = "[";
      for (size_t k = 0; k < v.a->size(); ++k) o += (k ? "," : "") + dump((*v.a)[k]);
      return o + "]";
    }
    default: {
      std::string o = "{";
      for (size_t k = 0; k < v.o->size(); ++k) o += (k ? "," : "") + jstr((*v.o)[k].first) + ":" + dump((*v.o)[k].second);
      return o + "}";
    }
  }
}

bool equal(const J& x, const J& y) {     // object keys in any order, as json.dumps(sort_keys=True) compares them
  if (x.t != y.t) {
    if ((x.t == J::INT || x.t == J::DBL) && (y.t == J::INT || y.t == J::DBL))
      return (x.t == J::INT ? static_cast<double>(x.i) : x.d) == (y.t == J::INT ? static_cast<double>(y.i) : y.d);
    return false;
  }
  switch (x.t) {
    case J::NUL: return true;
    case J::BOOL: return x.b == y.b;
    case J::INT: return x.i == y.i;
    case J::DBL: return x.d == y.d;
    case J::STR: return x.s == y.s;
    case J::ARR:
      if (x.a->size() != y.a->size()) return false;
      for (size_t k = 0; k < x.a->size(); ++k) if (!equal((*x.a)[k], (*y.a)[k])) return false;
      return true;
    default:
      if (x.o->size() != y.o->size()) return false;
      for (auto& [k, v] : *x.o) { const J* w = y.get(k); if (!w || !equal(v, *w)) return false; }
      return true;
  }
}

// a cluster value as the planner's Val, and as Python's str() prints it
Val to_val(const J* v) {
  Val o;
  if (!v) { o.t = Val::STR; o.s = NOT_SET; return o; }
  if (v->t == J::INT) { o.t = Val::INT; o.i = v->i; }
  else if (v->t == J::DBL) { o.t = Val::FLOAT; o.f = v->d; o.s = float_repr(fmt_number(v->d)); }
  else if (v->t == J::STR) { o.t = Val::STR; o.s = v->s; }
  else { o.t = Val::STR; o.s = dump(*v); }
  return o;
}
std::string py_str(const Val& v) {
  if (v.t == Val::INT) return std::to_string(v.i);
  if (v.t == Val::FLOAT) return v.s;
  return v.s;
}
bool same_val(const Val& a, const Val& b) { return json(a) == json(b); }

// ---------------------------------------------------------------------------------------------------------------
// the cluster
std::string run(const std::vector<std::string>& argv, int& rc, std::string* err = nullptr) {
  int out[2], er[2];
  if (pipe(out) || pipe(er)) { rc = -1; return ""; }
  pid_t pid = fork();
  if (pid == 0) {
    dup2(out[1], 1); dup2(er[1], 2);
    close(out[0]); close(out[1]); close(er[0]); close(er[1]);
    std::vector<char*> a;
    for (auto& x : argv) a.push_back(const_cast<char*>(x.c_str()));
    a.push_back(nullptr);
    execvp(a[0], a.data());
    _exit(127);
  }
  close(out[1]); close(er[1]);
  std::string o, e;
  char buf[65536];
  fd_set fs;
  bool oo = true, eo = true;
  while (oo || eo) {
    FD_ZERO(&fs);
    if (oo) FD_SET(out[0], &fs);
    if (eo) FD_SET(er[0], &fs);
    if (select(std::max(out[0], er[0]) + 1, &fs, nullptr, nullptr, nullptr) < 0) { if (errno == EINTR) continue; break; }
    if (oo && FD_ISSET(out[0], &fs)) { ssize_t n = read(out[0], buf, sizeof buf); if (n <= 0) oo = false; else o.append(buf, n); }
    if (eo && FD_ISSET(er[0], &fs)) { ssize_t n = read(er[0], buf, sizeof buf); if (n <= 0) eo = false; else e.append(buf, n); }
  }
  close(out[0]); close(er[0]);
  int st = 0;
  while (waitpid(pid, &st, 0) < 0 && errno == EINTR) {}
  rc = WIFEXITED(st) ? WEXITSTATUS(st) : -1;
  if (err) *err = e;
  return o;
}

const std::map<std::string, std::string> RESOURCE = {
    {"HorizontalPodAutoscaler", "horizontalpodautoscalers.autoscaling"}, {"ScaledObject", "scaledobjects.keda.sh"},
    {"ClusterQueue", "clusterqueues.kueue.x-k8s.io"}, {"NodePool", "nodepools.karpenter.sh"},
    {"RayCluster", "rayclusters.ray.io"}};

struct Cluster {
  std::string kubectl;
  std::map<std::string, JArr> cache;
  const JArr& items(const std::string& res) {
    auto it = cache.find(res);
    if (it != cache.end()) return it->second;
    int rc = 0;
    std::string out = run({kubectl, "get", res, "-A", "-o", "json"}, rc);
    JArr items;
    if (rc == 0) { J doc = parse(out); const J* x = doc.get("items"); if (x && x->t == J::ARR) items = *x->a; }
    return cache[res] = items;
  }
  std::vector<std::string> patch_cmd(const std::string& res, const std::string& ns, const std::string& name,
                                     const std::string& type, const std::string& body) const {
    std::vector<std::string> c{kubectl, "patch", res, name, "--type", type, "-p", body};
    if (!ns.empty()) { c.push_back("-n"); c.push_back(ns); }
    return c;
  }
};

std::string meta(const J& o, const char* k) {
  const J* m = o.get("metadata");
  const J* v = m ? m->get(k) : nullptr;
  return v && v->t == J::STR ? v->s : "";
}

// ---------------------------------------------------------------------------------------------------------------
// step 2: read (the twin of omni_v28.wires.locate, field_path, guard_for, absent_from)
std::vector<std::pair<std::string, std::string>> segments(const std::string& field) {
  std::string f = field, cur;
  std::vector<std::string> parts;
  for (size_t k = 0; k < f.size(); ++k) {
    if (f[k] == '.' && (k == 0 || f[k - 1] != ']')) { parts.push_back(cur); cur.clear(); continue; }
    if (f[k] == '.') continue;          // "]." : the part already ended at "]"
    cur += f[k];
    if (f[k] == ']') { parts.push_back(cur); cur.clear(); }
  }
  if (!cur.empty()) parts.push_back(cur);
  std::vector<std::pair<std::string, std::string>> out;
  for (auto& p : parts) {
    if (p.empty()) continue;
    auto b = p.find('[');
    if (b == std::string::npos) out.emplace_back(p, "\x01");     // \x01: a plain key
    else out.emplace_back(p.substr(0, b), p.substr(b + 1, p.size() - b - 2));
  }
  return out;
}

bool item_matches(const J& item, const std::string& sel) {
  if (sel.empty()) return true;
  if (item.t != J::OBJ) return false;
  const J* n = item.get("name"); if (n && n->t == J::STR && n->s == sel) return true;
  const J* t = item.get("type"); if (t && t->t == J::STR && t->s == sel) return true;
  const J* r = item.get("resource");
  if (r) { const J* rn = r->get("name"); if (rn && rn->t == J::STR && rn->s == sel) return true; }
  return false;
}

struct Loc { std::string ptr; const J* v; bool in_list; };

std::vector<Loc> locate(const J& obj, const std::string& field) {
  std::vector<Loc> found{{"", &obj, false}};
  for (auto& [key, sel] : segments(field)) {
    std::vector<Loc> nxt;
    bool plain = sel == "\x01";
    for (auto& l : found) {
      if (!l.v) { if (plain) nxt.push_back({l.ptr + "/" + key, nullptr, l.in_list}); continue; }
      const J* v = l.v->get(key);
      if (!v || v->t == J::NUL) {
        if (plain && l.v->t == J::OBJ) nxt.push_back({l.ptr + "/" + key, nullptr, l.in_list});
        continue;
      }
      if (plain) nxt.push_back({l.ptr + "/" + key, v, l.in_list});
      else if (v->t == J::ARR)
        for (size_t k = 0; k < v->a->size(); ++k)
          if (item_matches((*v->a)[k], sel)) nxt.push_back({l.ptr + "/" + key + "/" + std::to_string(k), &(*v->a)[k], true});
    }
    found = nxt;
  }
  return found;
}

std::string field_path(const std::string& kind, const std::string& field) {
  if (kind == "HorizontalPodAutoscaler" && field == "spec.metrics[cpu].target.averageUtilization")
    return "spec.metrics[cpu].resource.target.averageUtilization";
  return field;
}

std::vector<std::string> split_ptr(const std::string& p) {
  std::vector<std::string> out; std::string cur;
  for (char c : p + "/") { if (c == '/') { if (!cur.empty()) out.push_back(cur); cur.clear(); } else cur += c; }
  return out;
}
bool digits(const std::string& s) { return !s.empty() && std::all_of(s.begin(), s.end(), ::isdigit); }

const J* at(const J& obj, const std::string& ptr) {
  const J* cur = &obj;
  for (auto& k : split_ptr(ptr)) {
    if (!cur) return nullptr;
    if (cur->t == J::ARR && digits(k)) { size_t i = std::stoul(k); cur = i < cur->a->size() ? &(*cur->a)[i] : nullptr; }
    else cur = cur->get(k);
  }
  return cur;
}

std::optional<std::pair<std::string, std::string>> guard_for(const J& obj, const std::string& ptr) {
  auto parts = split_ptr(ptr);
  for (int i = static_cast<int>(parts.size()) - 1; i >= 0; --i) {
    if (!digits(parts[i])) continue;
    std::string item_ptr;
    for (int k = 0; k <= i; ++k) item_ptr += "/" + parts[k];
    const J* cur = at(obj, item_ptr);
    if (cur && cur->t == J::OBJ) {
      const J* n = cur->get("name"); if (n && n->t == J::STR) return std::make_pair(item_ptr + "/name", n->s);
      const J* r = cur->get("resource");
      if (r) { const J* rn = r->get("name"); if (rn && rn->t == J::STR) return std::make_pair(item_ptr + "/resource/name", rn->s); }
      const J* t = cur->get("type"); if (t && t->t == J::STR) return std::make_pair(item_ptr + "/type", t->s);
    }
    return std::nullopt;
  }
  return std::nullopt;
}

std::string absent_from(const J& obj, const std::string& ptr) {
  const J* cur = &obj; std::string path;
  for (auto& k : split_ptr(ptr)) {
    path += "/" + k;
    if (cur->t == J::ARR && digits(k) && std::stoul(k) < cur->a->size()) cur = &(*cur->a)[std::stoul(k)];
    else if (cur->t == J::OBJ && cur->get(k)) cur = cur->get(k);
    else return path;
  }
  return ptr;
}

// ---------------------------------------------------------------------------------------------------------------
struct Entry {
  std::string muscle_id, resource, ns, name, field, path, pointer, absent;
  bool in_list = false;
  Val original;
  std::optional<std::pair<std::string, std::string>> guard;
};

struct Snapshot {
  long long copies = 1;
  std::vector<Entry> entries;
  std::vector<std::pair<std::string, std::string>> refused;     // muscle_id, why
  std::map<std::string, J> objects;                             // resource/ns/name -> spec
};

std::string py_list_repr(const std::set<std::string>& xs) {
  std::string o = "[";
  bool first = true;
  for (auto& x : xs) { o += (first ? "'" : ", '") + x + "'"; first = false; }
  return o + "]";
}

Snapshot take(Cluster& cl, const std::vector<Row>& wires) {
  Snapshot sn;
  std::set<std::string> suffixes;
  for (auto& o : cl.items(RESOURCE.at("HorizontalPodAutoscaler"))) {
    std::string ns = meta(o, "namespace");
    auto d = ns.rfind('-');
    std::string suf = d == std::string::npos ? ns : ns.substr(d + 1);
    if (digits(suf)) suffixes.insert(suf);
  }
  sn.copies = suffixes.empty() ? 1 : static_cast<long long>(suffixes.size());
  for (auto& w : wires) {
    const std::string res = RESOURCE.at(w.at("object"));
    std::vector<const J*> objs;
    for (auto& o : cl.items(res)) {
      if (w.at("group") == "scaled service") {
        const std::string body = w.at("body");
        auto cut = body.find("-NNN/");
        std::string app = body.substr(0, cut), svc = body.substr(cut + 5);
        const J* spec = o.get("spec"); const J* ref = spec ? spec->get("scaleTargetRef") : nullptr;
        const J* rn = ref ? ref->get("name") : nullptr;
        std::string ns = meta(o, "namespace");
        bool copy_ns = ns.size() > app.size() + 1 && ns.compare(0, app.size() + 1, app + "-") == 0 && digits(ns.substr(app.size() + 1));
        if (!rn || rn->t != J::STR || rn->s != svc || !copy_ns) continue;
      }
      objs.push_back(&o);
    }
    if (objs.empty()) { sn.refused.emplace_back(w.at("muscle_id"), "object absent"); continue; }
    for (auto* o : objs) {
      std::string path = field_path(w.at("object"), w.at("field"));
      auto locs = locate(*o, path);
      if (locs.empty()) { sn.refused.emplace_back(w.at("muscle_id"), "not set inside a list: no item to move it in; stays native"); continue; }
      Entry e;
      e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
      e.field = w.at("field"); e.path = path; e.pointer = locs[0].ptr; e.in_list = locs[0].in_list;
      e.original = to_val(locs[0].v);
      if (!locs[0].v) e.absent = absent_from(*o, e.pointer);
      if (e.in_list) e.guard = guard_for(*o, e.pointer);
      const J* spec = o->get("spec");
      sn.objects[res + "/" + e.ns + "/" + e.name] = spec ? *spec : J{};
      sn.entries.push_back(e);
    }
  }
  return sn;
}

std::string val_json(const Val& v) { return json(v); }

void write_snapshot(const Snapshot& sn, const std::string& path) {
  std::string o = "{\"copies\":" + std::to_string(sn.copies) + ",\"entries\":[";
  for (size_t k = 0; k < sn.entries.size(); ++k) {
    auto& e = sn.entries[k];
    o += std::string(k ? "," : "") + "{\"muscle_id\":" + jstr(e.muscle_id) + ",\"resource\":" + jstr(e.resource) +
         ",\"namespace\":" + jstr(e.ns) + ",\"name\":" + jstr(e.name) + ",\"field\":" + jstr(e.field) +
         ",\"path\":" + jstr(e.path) + ",\"pointer\":" + jstr(e.pointer) + ",\"in_list\":" + (e.in_list ? "true" : "false") +
         ",\"original\":" + val_json(e.original) + ",\"absent_from\":" + (e.absent.empty() ? "null" : jstr(e.absent)) +
         ",\"guard\":" + (e.guard ? "[" + jstr(e.guard->first) + "," + jstr(e.guard->second) + "]" : "null") + "}";
  }
  o += "],\"refused\":[";
  for (size_t k = 0; k < sn.refused.size(); ++k)
    o += std::string(k ? "," : "") + "{\"muscle_id\":" + jstr(sn.refused[k].first) + ",\"why\":" + jstr(sn.refused[k].second) + "}";
  o += "],\"objects\":{";
  size_t k = 0;
  for (auto& [key, spec] : sn.objects) o += std::string(k++ ? "," : "") + jstr(key) + ":" + dump(spec);
  o += "}}\n";
  std::ofstream(path) << o;
}

Snapshot read_snapshot(const std::string& path) {
  std::ifstream in(path); std::stringstream ss; ss << in.rdbuf();
  J doc = parse(ss.str());
  Snapshot sn;
  sn.copies = doc.get("copies") ? doc.get("copies")->i : 1;
  for (auto& x : *doc.get("entries")->a) {
    Entry e;
    auto S = [&](const char* k) { const J* v = x.get(k); return v && v->t == J::STR ? v->s : std::string(); };
    e.muscle_id = S("muscle_id"); e.resource = S("resource"); e.ns = S("namespace"); e.name = S("name");
    e.field = S("field"); e.path = S("path"); e.pointer = S("pointer"); e.absent = S("absent_from");
    e.in_list = x.get("in_list") && x.get("in_list")->b;
    e.original = to_val(x.get("original"));
    const J* g = x.get("guard");
    if (g && g->t == J::ARR && g->a->size() == 2) e.guard = std::make_pair((*g->a)[0].s, (*g->a)[1].s);
    sn.entries.push_back(e);
  }
  if (const J* objs = doc.get("objects"); objs && objs->t == J::OBJ)
    for (auto& [k, v] : *objs->o) sn.objects[k] = v;
  return sn;
}

std::vector<std::string> handback_cmd(const Cluster& cl, const Entry& e) {
  bool not_set = e.original.t == Val::STR && e.original.s == NOT_SET;
  std::string pr;
  if (not_set && !e.in_list) {
    Val none; none.t = Val::NOTSET;
    pr = patch_for(e.absent.empty() ? e.pointer : e.absent, false, false, none, nullptr, nullptr);
  } else {
    pr = patch_for(e.pointer, e.in_list, not_set, e.original, e.guard ? &e.guard->first : nullptr,
                   e.guard ? &e.guard->second : nullptr);
  }
  J arr = parse(pr);                                   // ["merge"|"json", body]
  return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, (*arr.a)[1].s);
}

// every entry read again: count of settings not back, and of touched objects whose spec changed
std::pair<int, int> reread(Cluster& cl, const Snapshot& sn) {
  cl.cache.clear();
  int settings = 0, specs = 0;
  for (auto& e : sn.entries) {
    const J* obj = nullptr;
    for (auto& o : cl.items(e.resource))
      if (meta(o, "name") == e.name && meta(o, "namespace") == e.ns) obj = &o;
    Val now; now.t = Val::STR; now.s = NOT_SET;
    if (obj) { auto locs = locate(*obj, e.path); if (!locs.empty()) now = to_val(locs[0].v); }
    if (!same_val(now, e.original)) ++settings;
  }
  for (auto& [key, spec] : sn.objects) {
    auto a = key.find('/'), b = key.find('/', a + 1);
    std::string res = key.substr(0, a), ns = key.substr(a + 1, b - a - 1), name = key.substr(b + 1);
    const J* obj = nullptr;
    for (auto& o : cl.items(res))
      if (meta(o, "name") == name && meta(o, "namespace") == ns) obj = &o;
    const J* now = obj ? obj->get("spec") : nullptr;
    J empty;
    if (!equal(now ? *now : empty, spec)) ++specs;
  }
  return {settings, specs};
}

int run_cmds(const std::vector<std::vector<std::string>>& cmds) {
  int bad = 0;
  for (auto& c : cmds) {
    int rc = 0; std::string err;
    run(c, rc, &err);
    if (rc != 0) { ++bad; std::cout << "  failed: " << c[1] << " " << c[2] << " " << c[3] << ": " << err.substr(0, 200) << "\n"; }
  }
  return bad;
}

}  // namespace

int main(int argc, char** argv) {
  std::string wires_path = "v28/wires_v28.csv", managers = "keda,kueue", mode = "watch", direction = "more",
              state = std::string(std::getenv("HOME") ? std::getenv("HOME") : "/tmp") + "/.omni-v28-cpp",
              kubectl = "kubectl", handback_path;
  int steps = 1;
  double step = 0.1, hold = 10.0;
  for (int k = 1; k < argc; ++k) {
    std::string a = argv[k];
    auto next = [&]() { if (k + 1 >= argc) { std::cerr << a << " needs a value\n"; std::exit(2); } return std::string(argv[++k]); };
    if (a == "--wires") wires_path = next(); else if (a == "--managers") managers = next();
    else if (a == "--mode") mode = next(); else if (a == "--direction") direction = next();
    else if (a == "--steps") steps = std::stoi(next()); else if (a == "--step") step = std::stod(next());
    else if (a == "--hold") hold = std::stod(next()); else if (a == "--state") state = next();
    else if (a == "--kubectl") kubectl = next(); else if (a == "--handback") handback_path = next();
    else { std::cerr << "omni_wire: unknown argument " << a << "\n"; return 2; }
  }
  Cluster cl{kubectl, {}};
  if (!handback_path.empty()) {
    Snapshot sn = read_snapshot(handback_path);
    std::vector<std::vector<std::string>> cmds;
    for (auto& e : sn.entries) { auto c = handback_cmd(cl, e); if (std::find(cmds.begin(), cmds.end(), c) == cmds.end()) cmds.push_back(c); }
    int bad = run_cmds(cmds);
    auto [ns, nspec] = reread(cl, sn);
    std::cout << "handback: " << sn.entries.size() << " settings, " << bad << " writes refused (a removal of a field never "
              << "written is refused and is already back), " << ns + nspec << " not back\n";
    return ns + nspec ? 1 : 0;
  }
  std::set<std::string> want;
  { std::stringstream ss(managers); std::string m; while (std::getline(ss, m, ',')) want.insert(m); }
  std::vector<Row> wires;
  for (auto& w : read_csv(wires_path)) {
    std::string key = w["group"] == "manager setting" ? w["body"] : (w["object"] == "HorizontalPodAutoscaler" ? "hpa" : "keda");
    if (want.count(key) && RESOURCE.count(w["object"])) wires.push_back(w);
  }
  mkdir(state.c_str(), 0755);
  Snapshot sn = take(cl, wires);
  write_snapshot(sn, state + "/snapshot.json");
  std::set<std::string> whys;
  for (auto& r : sn.refused) whys.insert(r.second);
  std::cout << mode << ": " << wires.size() << " wires, " << sn.entries.size() << " settings read in " << sn.copies
            << " copies, " << sn.refused.size() << " left native (" << py_list_repr(whys) << ")\n";
  if (mode == "watch") return 0;

  std::map<std::string, Row> wmap;
  for (auto& w : wires) wmap[w["muscle_id"]] = w;
  std::vector<Val> current;
  for (auto& e : sn.entries) current.push_back(e.original);
  std::string lo_json, hi_json;
  auto plan = [&](size_t i, Val& nv, std::string& lo, std::string& hi) -> bool {
    std::string out = plan_move(wmap[sn.entries[i].muscle_id], current[i], sn.copies, direction, step, nv);
    if (out.rfind("{\"value\":", 0) != 0) return false;
    J doc = parse(out);
    lo = py_str(to_val(doc.get("low"))); hi = py_str(to_val(doc.get("high")));
    lo_json = dump(*doc.get("low")); hi_json = dump(*doc.get("high"));
    return true;
  };
  if (mode == "recommend") {
    int moved = 0;
    for (size_t i = 0; i < sn.entries.size(); ++i) {
      Val nv; std::string lo, hi;
      if (plan(i, nv, lo, hi) && !same_val(nv, current[i])) {
        ++moved;
        auto& e = sn.entries[i];
        std::cout << "  " << e.muscle_id << " " << e.ns << "/" << e.name << " " << e.field << ": " << py_str(current[i])
                  << " -> " << py_str(nv) << " (range " << lo << ".." << hi << ")\n";
      }
    }
    std::cout << "recommend: " << moved << " moves planned, nothing written\n";
    return 0;
  }

  // auto
  std::string refusal = omniagent::master::refusal("omni-v28 wire (C++)");
  if (!refusal.empty()) { std::cerr << refusal << "\n"; return 1; }
  std::vector<std::vector<std::string>> restore;
  std::set<size_t> touched;
  double stale = std::max(60.0, 3 * hold);
  omniagent::master::register_running("omni-v28 wire (C++)", restore, stale);
  std::signal(SIGTERM, on_signal);
  std::signal(SIGINT, on_signal);
  bool handed = false;
  auto handback = [&](const std::string& why) {
    if (handed) return;
    handed = true;
    int bad = run_cmds(restore);
    auto [nset, nspec] = reread(cl, sn);
    std::ofstream(state + "/handback.json") << "{\"why\":" << jstr(why) << ",\"settings\":" << sn.entries.size()
        << ",\"written\":" << touched.size() << ",\"hand-back commands\":" << restore.size() << ",\"failed_writes\":" << bad
        << ",\"settings_not_back\":" << nset << ",\"specs_not_back\":" << nspec << "}\n";
    std::cout << "handback (" << why << "): " << sn.entries.size() << " settings, " << bad << " failed writes, "
              << nset + nspec << " not back\n";
    omniagent::master::unregister();
  };
  auto record = [&](size_t i) -> bool {
    if (touched.count(i)) return true;
    auto c = handback_cmd(cl, sn.entries[i]);
    if (std::find(restore.begin(), restore.end(), c) == restore.end()) restore.push_back(c);
    omniagent::master::register_running("omni-v28 wire (C++)", restore, stale);
    std::ifstream in(omniagent::master::registry_dir() + "/" + std::to_string(getpid()) + ".json");
    std::stringstream ss; ss << in.rdbuf();
    J rec = parse(ss.str());
    const J* rs = rec.get("restore");
    bool ok = false;
    if (rs && rs->t == J::ARR)
      for (auto& r : *rs->a) {
        if (r.t != J::ARR || r.a->size() != c.size()) continue;
        bool eq = true;
        for (size_t k = 0; k < c.size(); ++k) if ((*r.a)[k].s != c[k]) { eq = false; break; }
        if (eq) { ok = true; break; }
      }
    if (ok) touched.insert(i);
    return ok;
  };
  std::string log = "[";
  int nlog = 0;
  for (int s = 1; s <= steps; ++s) {
    int writes = 0;
    for (size_t i = 0; i < sn.entries.size(); ++i) {
      if (g_signal) { handback("signal " + std::to_string(g_signal)); return 0; }
      if (omniagent::master::is_off()) { handback("master switch OFF"); return 0; }
      Val nv; std::string lo, hi;
      if (!plan(i, nv, lo, hi) || same_val(nv, current[i])) continue;
      auto& e = sn.entries[i];
      const Val before = current[i];
      bool ok = false; std::string err = "hand-back not recorded on disk; not written";
      if (record(i)) {
        bool cur_not_set = current[i].t == Val::STR && current[i].s == NOT_SET;
        J arr = parse(patch_for(e.pointer, e.in_list, cur_not_set, nv, e.guard ? &e.guard->first : nullptr,
                                e.guard ? &e.guard->second : nullptr));
        int rc = 0; err.clear();
        run(cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, (*arr.a)[1].s), rc, &err);
        ok = rc == 0;
        if (ok) { current[i] = nv; ++writes; }
      }
      log += std::string(nlog++ ? "," : "") + "{\"step\":" + std::to_string(s) + ",\"muscle_id\":" + jstr(e.muscle_id) +
             ",\"object\":" + jstr(e.ns + "/" + e.name) + ",\"from\":" + val_json(before) + ",\"to\":" + val_json(nv) +
             ",\"range\":[" + lo_json + "," + hi_json + "],\"ok\":" + (ok ? "true" : "false") +
             ",\"error\":" + jstr(ok ? "" : err.substr(0, 200)) + "}";
    }
    omniagent::master::heartbeat();
    std::ofstream(state + "/writes.json") << log << "]\n";
    std::cout << "auto step " << s << ": " << writes << " writes" << std::endl;
    for (double t = 0; t < hold; t += 1.0) {
      if (g_signal) { handback("signal " + std::to_string(g_signal)); return 0; }
      if (omniagent::master::is_off()) { handback("master switch OFF"); return 0; }
      omniagent::master::heartbeat();
      std::this_thread::sleep_for(std::chrono::seconds(1));
    }
  }
  handback("end of run");
  return 0;
}
