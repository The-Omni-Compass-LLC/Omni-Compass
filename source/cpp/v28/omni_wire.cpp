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
//   omni_wire --wires v28/wires_v28.csv --managers auto --mode govern|govern-watch --feed DIR [--rediscover-s 300]
//   --managers auto is self-wiring: omni_discover (beside this program) reads the cluster and decides; every
//   --rediscover-s seconds again, a change handing every written setting back first (the twin of tools/govern_v28.py)
//             --state DIR [--until-s S] [--params JSON] [--kubectl PATH]
//
// govern runs the omni-v28 brain (cpp/v28/brain.hpp, the twin of omni_v28/brain.py) on the feed's ticks and writes its
// decisions through these same wires, the twin of tools/govern_v28.py: the same decisions line for line on the same
// feed; govern-watch decides and logs, writing nothing. --mode-file is the live switch (AUTO, WATCH or RECOMMEND, read
// every second; AUTO to WATCH hands every setting back and keeps watching, WATCH to AUTO reads every setting again and
// governs, no restart); --stale-s hands everything back while the feed is silent; a change to the wires table while
// running hands everything back and stops (exit 3). It starts at the end of the feed (ticks already there are passed over,
// and the first new one if its applications' rows were being written then); --from-start replays the feed from its first
// row, an audit replay that never writes.
//
// The same five steps as the Python: read every setting of the chosen managers, keep the snapshot, plan each move inside
// its range (cpp/v28/plan.hpp, proved against omni_v28/wires.py), and in auto put each setting's hand-back command in the
// master switch's registry (the C++ chip agent's own registry code, the same records as omnicompass/master.py) before its
// first write; on the switch, SIGTERM, SIGINT or the end of the run it hands every written setting back and reads them
// again. If it dies, tools/omni_switch.py watchdog runs its registered commands. watch and recommend print the same lines
// as the Python.
#include <csignal>
#include <deque>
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
#include "jsonv28.hpp"
#include "brain.hpp"
#include "sha256.hpp"

using namespace omniv28;

namespace {

volatile std::sig_atomic_t g_signal = 0;
void on_signal(int s) { g_signal = s; }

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

// the wired object kinds (v28/wire_objects_v28.csv, beside the wires table): each one's API resource, and for a named
// object its namespace and name; the Python twin reads the same table (tools/wire_v28.py where)
std::vector<std::map<std::string, std::string>> OBJECT_ROWS;
const std::string HPA = "horizontalpodautoscalers.autoscaling";
const std::map<std::string, std::string>* where(const std::map<std::string, std::string>& w) {
  const std::map<std::string, std::string>* best = nullptr;
  auto get = [](const std::map<std::string, std::string>& m, const char* k) {
    auto it = m.find(k); return it == m.end() ? std::string() : it->second; };
  for (auto& r : OBJECT_ROWS)
    if (get(r, "object") == get(w, "object") && (get(r, "body").empty() || get(r, "body") == get(w, "body")))
      if (!best || (!get(r, "body").empty() && get(*best, "body").empty())) best = &r;
  return best;
}
// what the referee compares on a touched object: a ConfigMap's data, any other object's spec
const char* content_of(const std::string& res) { return res == "configmaps" ? "data" : "spec"; }

struct Cluster {
  std::string kubectl;
  std::map<std::string, JArr> cache;
  // every object of the resource in every namespace; a ConfigMap only by its name, never listed
  const JArr& items(const std::string& res, const std::string& ns = "", const std::string& name = "") {
    const std::string key = res == "configmaps" ? res + "/" + ns + "/" + name : res;
    auto it = cache.find(key);
    if (it != cache.end()) return it->second;
    int rc = 0;
    JArr items;
    if (res == "configmaps") {
      if (!name.empty()) {
        std::string out = run({kubectl, "get", res, name, "-n", ns, "-o", "json"}, rc);
        if (rc == 0) items.push_back(parse(out));
      }
    } else {
      std::string out = run({kubectl, "get", res, "-A", "-o", "json"}, rc);
      if (rc == 0) { J doc = parse(out); const J* x = doc.get("items"); if (x && x->t == J::ARR) items = *x->a; }
    }
    return cache[key] = items;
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
  std::string embed_key, embed_pointer, embed_text;    // a setting inside a JSON document in a ConfigMap key
  bool embed_absent = false;
  bool in_list = false;
  Val original;
  std::optional<std::pair<std::string, std::string>> guard;
  // a setting in a manager's own start-up (tools/wire_v28.py list_entry): its container's arguments or environment
  std::string list_kind, list_pointer, list_container;   // list_kind "args" | "env" | "" (any other setting)
  std::string list_unit;                                 // "s" or "h": a duration, written with its unit
  J list_original;                                       // the list as snapshotted
  bool list_absent = false;                              // the container had no such list
};

// a wire object's name in the table against an object's: the same, or "~part": the part is in the name (installs name a
// manager's Deployment differently)
bool name_matches(const std::string& want, const std::string& got) {
  return got == want || (want.size() > 1 && want[0] == '~' && got.find(want.substr(1)) != std::string::npos);
}

// the manager's own container in its Deployment: the one named key, else the first; {-1, nullptr} when there is none
std::pair<int, const J*> container_of(const J& o, const std::string& key) {
  const J* sp = o.get("spec"); const J* tp = sp ? sp->get("template") : nullptr;
  const J* ps = tp ? tp->get("spec") : nullptr; const J* cs = ps ? ps->get("containers") : nullptr;
  if (!cs || cs->t != J::ARR) return {-1, nullptr};
  for (size_t i = 0; i < cs->a->size(); ++i) {
    const J& c = (*cs->a)[i];
    const J* n = c.get("name");
    if (key.empty() || (n && n->t == J::STR && n->s == key)) return {static_cast<int>(i), &c};
  }
  return {-1, nullptr};
}

ListKind list_kind_of(const std::string& k) { return k == "env" ? ListKind::ENV : ListKind::ARGS; }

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

// ---------------------------------------------------------------------------------------------------------------
// a setting inside a JSON document held in a ConfigMap key: the twin of omni_v28/wires.py embed_set, embed_patch and
// embed_handback. The document is written back byte for byte but the one field (a number keeps its own text); a new
// value is written as the patches write it; missing parents made, as a merge makes them.
std::string embed_set(const std::string& text, const std::string& pointer, const Val& nv) {
  auto obj = []() { J v; v.t = J::OBJ; v.o = std::make_shared<JObj>(); return v; };
  J doc = strip(text).empty() ? obj() : parse(text);
  std::vector<std::string> keys;
  { std::string k; for (char ch : pointer + "/") { if (ch == '/') { if (!k.empty()) keys.push_back(k); k.clear(); } else k += ch; } }
  J* cur = &doc;
  for (size_t n = 0; n + 1 < keys.size(); ++n) {
    if (cur->t == J::ARR) { cur = &(*cur->a)[std::stoul(keys[n])]; continue; }
    J* next = nullptr;
    for (auto& [kk, vv] : *cur->o) if (kk == keys[n]) next = &vv;
    if (!next) { cur->o->emplace_back(keys[n], obj()); next = &cur->o->back().second; }
    else if (next->t != J::OBJ && next->t != J::ARR) *next = obj();
    cur = next;
  }
  const std::string& last = keys.back();
  bool not_set = nv.t == Val::STR && nv.s == NOT_SET;
  if (not_set) {
    if (cur->t == J::OBJ)
      for (auto it = cur->o->begin(); it != cur->o->end(); ++it) if (it->first == last) { cur->o->erase(it); break; }
  } else {
    J val = parse(json(nv));
    if (cur->t == J::ARR) (*cur->a)[std::stoul(last)] = val;
    else {
      bool done = false;
      for (auto& [kk, vv] : *cur->o) if (kk == last) { vv = val; done = true; }
      if (!done) cur->o->emplace_back(last, val);
    }
  }
  return dump(doc);
}

std::string embed_patch(const std::string& key, const std::string& text, const std::string& pointer, const Val& nv,
                        const std::string& rv) {
  std::string meta = rv.empty() ? "" : "\"metadata\":{\"resourceVersion\":" + jstr(rv) + "},";
  return "{" + meta + "\"data\":{" + jstr(key) + ":" + jstr(embed_set(text, pointer, nv)) + "}}";
}

std::string embed_handback(const std::string& key, const std::string& original, bool absent) {
  return "{\"data\":{" + jstr(key) + ":" + (absent ? std::string("null") : jstr(original)) + "}}";
}

// one write: a setting inside a document is read fresh, the field set, the document written back on condition the
// ConfigMap has not changed since (its resourceVersion); any other setting: patch_for
std::vector<std::string> write_cmd(Cluster& cl, const Entry& e, bool cur_not_set, const Val& nv);

// the object with the document in data[key] read as JSON (the cached object itself untouched)
J view_of(const J& o, const std::string& key) {
  J v = o;
  v.o = std::make_shared<JObj>(*o.o);
  J* data = nullptr;
  for (auto& [k, x] : *v.o) if (k == "data") data = &x;
  if (!data) { J d; d.t = J::OBJ; d.o = std::make_shared<JObj>(); v.o->emplace_back("data", d); data = &v.o->back().second; }
  else { J d = *data; d.o = std::make_shared<JObj>(data->t == J::OBJ ? *data->o : JObj{}); d.t = J::OBJ; *data = d; }
  std::string text;
  for (auto& [k, x] : *data->o) if (k == key && x.t == J::STR) text = x.s;
  J doc;
  if (strip(text).empty()) { doc.t = J::OBJ; doc.o = std::make_shared<JObj>(); } else doc = parse(text);
  bool set = false;
  for (auto& [k, x] : *data->o) if (k == key) { x = doc; set = true; }
  if (!set) data->o->emplace_back(key, doc);
  return v;
}

// (key, field inside the document) when the wire's object row says its setting sits in a JSON document; else empty key
std::pair<std::string, std::string> embed_of(const std::map<std::string, std::string>& wh, const std::string& field) {
  auto get = [&](const char* k) { auto it = wh.find(k); return it == wh.end() ? std::string() : it->second; };
  if (get("embed") != "json") return {"", ""};
  if (!get("key").empty()) {   // "key#path": the setting sits under that path inside the document
    const std::string k = get("key");
    auto h = k.find('#');
    if (h == std::string::npos) return {k, field};
    return {k.substr(0, h), k.substr(h + 1) + "." + field};
  }
  auto d = field.find('.');
  return {field.substr(0, d), d == std::string::npos ? "" : field.substr(d + 1)};
}

Snapshot take(Cluster& cl, const std::vector<Row>& wires) {
  Snapshot sn;
  std::set<std::string> suffixes;
  for (auto& o : cl.items(HPA)) {
    std::string ns = meta(o, "namespace");
    auto d = ns.rfind('-');
    std::string suf = d == std::string::npos ? ns : ns.substr(d + 1);
    if (digits(suf)) suffixes.insert(suf);
  }
  sn.copies = suffixes.empty() ? 1 : static_cast<long long>(suffixes.size());
  for (auto& w : wires) {
    const auto& wh = *where(w);
    const std::string res = wh.at("resource");
    std::vector<const J*> objs;
    const bool anywhere = wh.at("namespace") == "*";
    for (auto& o : cl.items(res, anywhere ? "" : wh.at("namespace"), anywhere ? "" : wh.at("name"))) {
      if (anywhere) {             // a manager's own Deployment, in whatever namespace its install put it
        if (!name_matches(wh.at("name"), meta(o, "name"))) continue;
      } else if (!wh.at("name").empty() && (meta(o, "name") != wh.at("name") || meta(o, "namespace") != wh.at("namespace"))) {
        continue;
      }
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
    const std::string emb = wh.count("embed") ? wh.at("embed") : "";
    if (emb == "args" || emb == "env") {
      for (auto* o : objs) {
        auto [ci, c] = container_of(*o, wh.count("key") ? wh.at("key") : "");
        if (!c) { sn.refused.emplace_back(w.at("muscle_id"), "the manager's container is not in its Deployment; stays native"); continue; }
        std::string part = "args";
        if (emb == "env") part = "env";
        else if (!c->get("args")) {
          const J* cmd = c->get("command");
          if (cmd && cmd->t == J::ARR)
            for (auto& x : *cmd->a) if (x.t == J::STR && x.s.rfind("--", 0) == 0) { part = "command"; break; }
        }
        const J* items = c->get(part);
        std::string v;
        int found = list_value(list_kind_of(emb), items, w.at("field"), v);
        if (found == 2) { sn.refused.emplace_back(w.at("muscle_id"), "read from a secret or a field, not a value; stays native"); continue; }
        Entry e;
        e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
        e.field = w.at("field"); e.path = part + ":" + w.at("field");
        e.list_kind = emb; e.list_pointer = "/spec/template/spec/containers/" + std::to_string(ci) + "/" + part;
        const J* cn = c->get("name"); e.list_container = cn && cn->t == J::STR ? cn->s : "";
        e.list_unit = (w.at("unit") == "s" || w.at("unit") == "h") ? w.at("unit") : "";
        if (items) e.list_original = *items; else e.list_absent = true;
        e.original.t = Val::STR; e.original.s = found == 1 ? v : NOT_SET;
        const J* spec = o->get("spec");
        sn.objects[res + "/" + e.ns + "/" + e.name] = spec ? *spec : J{};
        sn.entries.push_back(e);
      }
      continue;
    }
    for (auto* o : objs) {
      auto [ekey, einner] = embed_of(wh, w.at("field"));
      std::string path = wh.at("prefix") + (ekey.empty() ? field_path(w.at("object"), w.at("field")) : ekey + "." + einner);
      J ov = ekey.empty() ? *o : view_of(*o, ekey);   // the document read as JSON; the referee keeps the raw text
      auto locs = locate(ov, path);
      if (locs.empty()) { sn.refused.emplace_back(w.at("muscle_id"), "not set inside a list: no item to move it in; stays native"); continue; }
      Entry e;
      e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
      e.field = w.at("field"); e.path = path; e.pointer = locs[0].ptr; e.in_list = locs[0].in_list;
      e.original = to_val(locs[0].v);
      if (!locs[0].v && ekey.empty()) e.absent = absent_from(ov, e.pointer);
      if (e.in_list && ekey.empty()) e.guard = guard_for(ov, e.pointer);
      if (!ekey.empty()) {
        e.embed_key = ekey;
        e.embed_pointer = e.pointer.substr(std::string("/data/" + ekey).size());
        const J* d = o->get("data");
        const J* tx = d ? d->get(ekey) : nullptr;
        if (tx && tx->t == J::STR) e.embed_text = tx->s; else e.embed_absent = true;
      }
      const J* spec = o->get(content_of(res));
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
         ",\"guard\":" + (e.guard ? "[" + jstr(e.guard->first) + "," + jstr(e.guard->second) + "]" : "null") +
         (e.embed_key.empty() ? std::string() : ",\"embed_key\":" + jstr(e.embed_key) + ",\"embed_pointer\":" +
          jstr(e.embed_pointer) + ",\"embed_text\":" + (e.embed_absent ? std::string("null") : jstr(e.embed_text))) +
         (e.list_kind.empty() ? std::string() : ",\"list_kind\":" + jstr(e.list_kind) + ",\"list_pointer\":" +
          jstr(e.list_pointer) + ",\"list_original\":" + (e.list_absent ? std::string("null") : dump(e.list_original)) +
          ",\"list_container\":" + jstr(e.list_container) + ",\"list_unit\":" + jstr(e.list_unit)) + "}";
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
    e.embed_key = S("embed_key"); e.embed_pointer = S("embed_pointer"); e.embed_text = S("embed_text");
    e.embed_absent = !e.embed_key.empty() && (!x.get("embed_text") || x.get("embed_text")->t != J::STR);
    e.in_list = x.get("in_list") && x.get("in_list")->b;
    e.list_kind = S("list_kind"); e.list_pointer = S("list_pointer"); e.list_container = S("list_container");
    e.list_unit = S("list_unit");
    if (!e.list_kind.empty()) {
      const J* lo = x.get("list_original");
      if (lo && lo->t == J::ARR) e.list_original = *lo; else e.list_absent = true;
    }
    e.original = to_val(x.get("original"));
    const J* g = x.get("guard");
    if (g && g->t == J::ARR && g->a->size() == 2) e.guard = std::make_pair((*g->a)[0].s, (*g->a)[1].s);
    sn.entries.push_back(e);
  }
  if (const J* objs = doc.get("objects"); objs && objs->t == J::OBJ)
    for (auto& [k, v] : *objs->o) sn.objects[k] = v;
  return sn;
}

// a list entry's list as it stands now in the cluster ({nullptr, false} when the object or its container is gone)
std::pair<const J*, bool> list_now(Cluster& cl, const Entry& e) {
  for (auto& o : cl.items(e.resource))
    if (meta(o, "name") == e.name && meta(o, "namespace") == e.ns) {
      auto [ci, c] = container_of(o, e.list_container);
      if (!c) return {nullptr, false};
      return {c->get(e.list_pointer.substr(e.list_pointer.rfind('/') + 1)), true};
    }
  return {nullptr, false};
}

std::vector<std::string> write_cmd(Cluster& cl, const Entry& e, bool cur_not_set, const Val& nv) {
  if (!e.list_kind.empty()) {          // the manager's list read fresh, the one item set, written on condition it is unchanged
    cl.cache.erase(e.resource);
    auto [items, ok] = list_now(cl, e);
    (void)ok;
    J nl = list_set(list_kind_of(e.list_kind), items, e.field, list_text(nv, e.list_unit));
    return cl.patch_cmd(e.resource, e.ns, e.name, "json", list_patch(e.list_pointer, items, nl));
  }
  if (e.embed_key.empty()) {
    J arr = parse(patch_for(e.pointer, e.in_list, cur_not_set, nv, e.guard ? &e.guard->first : nullptr,
                            e.guard ? &e.guard->second : nullptr));
    return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, (*arr.a)[1].s);
  }
  cl.cache.erase(e.resource + "/" + e.ns + "/" + e.name);
  const auto& items = cl.items(e.resource, e.ns, e.name);
  std::string text, rv;
  if (!items.empty()) {
    const J* d = items[0].get("data");
    const J* tx = d ? d->get(e.embed_key) : nullptr;
    if (tx && tx->t == J::STR) text = tx->s;
    rv = meta(items[0], "resourceVersion");
  }
  return cl.patch_cmd(e.resource, e.ns, e.name, "merge", embed_patch(e.embed_key, text, e.embed_pointer, nv, rv));
}

std::vector<std::string> handback_cmd(const Cluster& cl, const Entry& e) {
  if (!e.list_kind.empty())             // the manager's start-up list as snapshotted, or removed if it had none
    return cl.patch_cmd(e.resource, e.ns, e.name, "json", list_handback(e.list_pointer, e.list_absent ? nullptr : &e.list_original));
  if (!e.embed_key.empty())   // a setting inside a document: the document whole, as snapshotted
    return cl.patch_cmd(e.resource, e.ns, e.name, "merge", embed_handback(e.embed_key, e.embed_text, e.embed_absent));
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
    for (auto& o : cl.items(e.resource, e.ns, e.name))
      if (meta(o, "name") == e.name && meta(o, "namespace") == e.ns) obj = &o;
    Val now; now.t = Val::STR; now.s = NOT_SET;
    if (!e.list_kind.empty()) {
      auto [items, ok] = list_now(cl, e);
      std::string v;
      if (ok && list_value(list_kind_of(e.list_kind), items, e.field, v) == 1) now.s = v;
      if (!same_val(now, e.original)) ++settings;
      continue;
    }
    if (obj) {
      J ov = e.embed_key.empty() ? *obj : view_of(*obj, e.embed_key);
      auto locs = locate(ov, e.path);
      if (!locs.empty()) now = to_val(locs[0].v);
    }
    if (!same_val(now, e.original)) ++settings;
  }
  for (auto& [key, spec] : sn.objects) {
    auto a = key.find('/'), b = key.find('/', a + 1);
    std::string res = key.substr(0, a), ns = key.substr(a + 1, b - a - 1), name = key.substr(b + 1);
    const J* obj = nullptr;
    for (auto& o : cl.items(res, ns, name))
      if (meta(o, "name") == name && meta(o, "namespace") == ns) obj = &o;
    const J* now = obj ? obj->get(content_of(res)) : nullptr;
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

// ---------------------------------------------------------------------------------------------------------------
// the governor's feed: the plant's ticks.csv and apps.csv read as they grow; a tick is handed on once the next tick's
// row exists, so its applications' rows are complete (the twin of tools/govern_v28.py Feed)
using CsvRow = std::map<std::string, std::string>;
std::vector<std::string> split_commas(const std::string& line) {
  std::vector<std::string> out;
  std::string f;
  for (char c : line) { if (c == ',') { out.push_back(f); f.clear(); } else if (c != '\r') f += c; }
  out.push_back(f);
  return out;
}
struct Feed {
  std::string ticks, apps;
  long off_t = 0, off_a = 0;
  std::vector<std::string> head_t, head_a;
  std::deque<CsvRow> rows;
  std::map<std::string, std::vector<CsvRow>> app_rows;
  std::string skip_t;          // the first new tick, when its applications' rows were being written at the start
  bool have_skip = false;
  // start at the end: the offset after the last complete row, the header, and the last row's t (the Python twin's _end)
  static void end_of(const std::string& path, long& off, std::vector<std::string>& head, std::string& last, bool& has) {
    std::ifstream in(path, std::ios::binary);
    if (!in) return;
    std::stringstream ss;
    ss << in.rdbuf();
    std::string data = ss.str();
    size_t cut = data.rfind('\n');
    if (cut == std::string::npos) return;
    off = static_cast<long>(cut + 1);
    std::stringstream ls(data.substr(0, cut + 1));
    std::string line, prev;
    int n = 0;
    while (std::getline(ls, line)) {
      if (n++ == 0) head = split_commas(line);
      else if (!strip(line).empty()) prev = line;
    }
    if (!prev.empty()) {
      auto f = split_commas(prev);
      if (!f.empty()) { last = f[0]; has = true; }
    }
  }
  void start_at_end() {
    std::string ignored;
    bool ig = false;
    end_of(apps, off_a, head_a, skip_t, have_skip);
    end_of(ticks, off_t, head_t, ignored, ig);
  }
  std::vector<CsvRow> read(const std::string& path, long& off, std::vector<std::string>& head) {
    std::vector<CsvRow> out;
    std::ifstream in(path, std::ios::binary);
    if (!in) return out;
    in.seekg(off);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string data = ss.str();
    size_t cut = data.rfind('\n');
    if (cut == std::string::npos) return out;
    off += static_cast<long>(cut + 1);
    std::stringstream ls(data.substr(0, cut + 1));
    std::string line;
    while (std::getline(ls, line)) {
      if (head.empty()) { head = split_commas(line); continue; }
      if (line.empty()) continue;
      auto f = split_commas(line);
      CsvRow r;
      for (size_t k = 0; k < head.size() && k < f.size(); ++k) r[head[k]] = f[k];
      out.push_back(r);
    }
    return out;
  }
  std::vector<J> poll() {
    for (auto& r : read(apps, off_a, head_a)) app_rows[r["t"]].push_back(r);
    for (auto& r : read(ticks, off_t, head_t))
      if (!(have_skip && r["t"] == skip_t)) rows.push_back(r);
    std::vector<J> out;
    auto num_j = [](double x) { J v; v.t = J::DBL; v.d = x; return v; };
    auto int_j = [](long long x) { J v; v.t = J::INT; v.i = x; return v; };
    auto obj_j = []() { J v; v.t = J::OBJ; v.o = std::make_shared<JObj>(); return v; };
    while (rows.size() >= 2) {
      CsvRow r = rows.front();
      rows.pop_front();
      std::vector<CsvRow> as;
      if (auto it = app_rows.find(r["t"]); it != app_rows.end()) { as = it->second; app_rows.erase(it); }
      double work = 0.0;
      std::map<std::string, std::pair<double, double>> parts;
      for (auto& a : as) {
        work += std::stod(a["served_m"]);
        if (std::stod(a["p95_ms"]) > 0.0) parts[a["app"]] = {std::stod(a["p95_ms"]), std::stod(a["fail"])};
      }
      J s = obj_j();
      s.o->emplace_back("t", num_j(std::stod(r["t"])));
      s.o->emplace_back("p95", num_j(std::stod(r["p95_ms"])));
      s.o->emplace_back("fail", num_j(std::stod(r["fail"])));
      s.o->emplace_back("nodes", int_j(std::stoll(r["nodes"])));
      s.o->emplace_back("power_w", num_j(std::stod(r["power_w"])));
      s.o->emplace_back("pending", int_j(std::stoll(r["pending"])));
      s.o->emplace_back("work", num_j(work));
      J ps = obj_j();
      for (auto& [name, v] : parts) {
        J q = obj_j();
        q.o->emplace_back("p95", num_j(v.first));
        q.o->emplace_back("fail", num_j(v.second));
        ps.o->emplace_back(name, q);
      }
      s.o->emplace_back("parts", ps);
      out.push_back(s);
    }
    return out;
  }
};


}  // namespace

int main(int argc, char** argv) {
  std::string wires_path = "v28/wires_v28.csv", managers = "keda,kueue", mode = "watch", direction = "more",
              state = std::string(std::getenv("HOME") ? std::getenv("HOME") : "/tmp") + "/.omni-v28-cpp",
              kubectl = "kubectl", handback_path, feed_dir, params_json = "{}", mode_file;
  double until_s = INFINITY, stale_s = 60.0, rediscover_s = 300.0;
  bool from_start = false;
  std::string embed_test;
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
    else if (a == "--feed") feed_dir = next(); else if (a == "--until-s") until_s = std::stod(next());
    else if (a == "--params") params_json = next();
    else if (a == "--mode-file") mode_file = next(); else if (a == "--stale-s") stale_s = std::stod(next());
    else if (a == "--from-start") from_start = true;
    else if (a == "--rediscover-s") rediscover_s = std::stod(next());
    else if (a == "--embed-test") embed_test = next();
    else { std::cerr << "omni_wire: unknown argument " << a << "\n"; return 2; }
  }
  if (from_start && mode == "govern") {
    std::cerr << "omni_wire: --from-start replays readings already taken: govern-watch only\n";
    return 2;
  }
  if (!embed_test.empty()) {   // the twins' test of the embedded-document patches (tools/wire_v28_embedtest.py)
    std::ifstream in(embed_test); std::stringstream ss; ss << in.rdbuf();
    J cases = parse(ss.str());
    for (auto& cs : *cases.a) {
      auto S = [&](const char* k) { const J* v = cs.get(k); return v && v->t == J::STR ? v->s : std::string(); };
      std::cout << embed_patch(S("key"), S("text"), S("pointer"), to_val(cs.get("new")), S("rv")) << "\n";
    }
    return 0;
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
  for (size_t at = 1; at <= state.size(); ++at)          // the state directory and every missing parent (mkdir -p)
    if (at == state.size() || state[at] == '/') mkdir(state.substr(0, at).c_str(), 0755);
  // self-wiring (--managers auto): omni_discover, beside this program, reads the cluster (read only) and decides; the
  // twin of tools/govern_v28.py selfwire. Its report is STATE/discovery.json; each reading is a line of selfwire.jsonl
  const bool auto_wire = managers == "auto";
  auto selfwire = [&]() -> std::set<std::string> {
    char self[4096];
    ssize_t n = readlink("/proc/self/exe", self, sizeof self - 1);
    std::string dir = n > 0 ? std::string(self, static_cast<size_t>(n)) : std::string(argv[0]);
    dir = dir.substr(0, dir.find_last_of('/') + 1);
    std::string realms = wires_path.find('/') == std::string::npos ? "." : wires_path.substr(0, wires_path.find_last_of('/'));
    int rc = 0;
    std::string err;
    run({dir + "omni_discover", "--realms", realms, "--kubectl", kubectl, "--json", state + "/discovery.json"}, rc, &err);
    std::set<std::string> out;
    if (rc != 0) { std::cerr << "omni_wire: discovery failed: " << err.substr(0, 300) << "\n"; return out; }
    std::ifstream in(state + "/discovery.json");
    std::stringstream ss;
    ss << in.rdbuf();
    J doc = parse(ss.str());
    const J* sw = doc.get("selfwire");
    const J* wl = sw ? sw->get("wire") : nullptr;
    if (wl && wl->t == J::ARR)
      for (auto& m : *wl->a) if (m.t == J::STR) out.insert(m.s);
    std::ofstream(state + "/selfwire.jsonl", std::ios::app)
        << "{\"time\":" << std::fixed << std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count()
        << std::defaultfloat << "," << (sw ? dump(*sw).substr(1) : std::string("\"wire\":[]}")) << "\n";
    return out;
  };
  std::set<std::string> want;
  if (auto_wire) {
    want = selfwire();
    std::string list;
    for (auto& m : want) list += (list.empty() ? "" : ", ") + m;
    std::cout << "self-wire (C++): wiring " << (list.empty() ? "nothing yet" : list) << std::endl;
  } else {
    std::stringstream ss(managers); std::string m; while (std::getline(ss, m, ',')) want.insert(m);
  }
  std::vector<Row> wires;
  // the 251 added muscles' wires, then the kept settings beyond the count (wires_more_v28.csv beside it, when present)
  std::string more_path = wires_path.substr(0, wires_path.find_last_of('/') + 1) + "wires_more_v28.csv";
  if (wires_path.find('/') == std::string::npos) more_path = "wires_more_v28.csv";
  std::vector<Row> all_rows = read_csv(wires_path);
  if (std::ifstream(more_path).good()) { auto more = read_csv(more_path); all_rows.insert(all_rows.end(), more.begin(), more.end()); }
  std::string objects_path = more_path.substr(0, more_path.size() - std::string("wires_more_v28.csv").size()) + "wire_objects_v28.csv";
  for (auto& r : read_csv(objects_path)) OBJECT_ROWS.push_back(r);
  if (OBJECT_ROWS.empty()) { std::cerr << "omni_wire: no object table at " << objects_path << "\n"; return 2; }
  auto wires_for = [&](const std::set<std::string>& ms) {
    std::vector<Row> out;
    for (auto& w : all_rows) {
      std::string key = w["group"] == "manager setting" ? w["body"] : (w["object"] == "HorizontalPodAutoscaler" ? "hpa" : "keda");
      if (ms.count(key) && where(w)) out.push_back(w);
    }
    return out;
  };
  wires = wires_for(want);
  if (struct stat sd {}; stat(state.c_str(), &sd) != 0 || !S_ISDIR(sd.st_mode)) {
    std::cerr << "omni_wire: cannot make the state directory " << state << "\n";
    return 2;
  }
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

  // auto, and the governor
  const bool governing = mode == "govern" || mode == "govern-watch";
  const bool writing = mode == "auto" || mode == "govern";
  if (!governing && mode != "auto") { std::cerr << "omni_wire: unknown mode " << mode << "\n"; return 2; }
  const std::string me = governing ? "omni-v28 governor (C++)" : "omni-v28 wire (C++)";
  std::vector<std::vector<std::string>> restore;
  std::set<size_t> touched;
  double stale = governing ? 60.0 : std::max(60.0, 3 * hold);
  if (writing) {
    std::string refusal = omniagent::master::refusal(me);
    if (!refusal.empty()) { std::cerr << refusal << "\n"; return 1; }
    omniagent::master::register_running(me, restore, stale);
  }
  std::signal(SIGTERM, on_signal);
  std::signal(SIGINT, on_signal);
  bool handed = false;
  auto handback = [&](const std::string& why) {
    if (handed) return;
    handed = true;
    int bad = writing ? run_cmds(restore) : 0;
    auto [nset, nspec] = reread(cl, sn);
    std::ofstream(state + "/handback.json") << "{\"why\":" << jstr(why) << ",\"settings\":" << sn.entries.size()
        << ",\"written\":" << touched.size() << ",\"hand-back commands\":" << restore.size() << ",\"failed_writes\":" << bad
        << ",\"settings_not_back\":" << nset << ",\"specs_not_back\":" << nspec << "}\n";
    std::cout << "handback (" << why << "): " << sn.entries.size() << " settings, " << touched.size() << " written, "
              << bad << " failed writes, " << nset + nspec << " not back" << std::endl;
    if (writing) omniagent::master::unregister();
  };
  auto record = [&](size_t i) -> bool {
    if (touched.count(i)) return true;
    auto c = handback_cmd(cl, sn.entries[i]);
    if (std::find(restore.begin(), restore.end(), c) == restore.end()) restore.push_back(c);
    omniagent::master::register_running(me, restore, stale);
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

  if (governing) {
    // the live switch: AUTO writes, WATCH or RECOMMEND only decide and log; no file keeps the command line's mode
    auto read_mode = [&](bool dflt) -> bool {
      if (from_start) return false;   // an audit replay of readings already taken never writes
      if (mode_file.empty()) return dflt;
      std::ifstream in(mode_file);
      std::string m;
      if (!(in >> m)) return dflt;
      for (auto& c : m) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
      if (m == "AUTO" || m == "ON") return true;
      if (m == "WATCH" || m == "RECOMMEND" || m == "OFF") return false;
      return dflt;
    };
    auto tables_sha = [&]() {   // the wires tables' and the object table's fingerprint, in order, as the Python twin takes it
      std::string bytes;
      for (const std::string& q : {wires_path, more_path, objects_path}) {
        std::ifstream in(q, std::ios::binary);
        if (!in) continue;
        std::stringstream ss;
        ss << in.rdbuf();
        bytes += ss.str();
      }
      return sha256_hex(bytes);
    };
    const std::string sealed = tables_sha();   // any change to the wires tables while running stops the governor
    std::map<std::string, size_t> rank;
    for (size_t k = 0; k < wires.size(); ++k) rank[wires[k]["muscle_id"]] = k;
    std::vector<std::string> order;
    std::map<std::string, std::vector<size_t>> entries_of;
    std::vector<std::vector<Val>> lad_more, lad_less;
    std::vector<brain::Muscle> muscles;
    J pj = parse(params_json);
    std::unique_ptr<brain::Brain> b;
    std::map<std::string, long> counts;
    auto ladder = [&](size_t k, const std::string& dir) {
      std::vector<Val> out;
      const Entry& e = sn.entries[k];
      const Row& w = wmap[e.muscle_id];
      Val base;
      if (plan_move(w, e.original, sn.copies, dir, 0.0, base).rfind("{\"value\":", 0) != 0) return out;
      for (int r = 1; r <= 10; ++r) {
        Val v;
        if (plan_move(w, e.original, sn.copies, dir, r * 0.1, v).rfind("{\"value\":", 0) != 0) break;
        if (same_val(v, e.original) || same_val(v, base) || (!out.empty() && same_val(v, out.back()))) continue;
        out.push_back(v);
      }
      return out;
    };
    // a fresh snapshot, the muscles and their ladders, a new brain: at the start and each time governing resumes
    auto fresh = [&](bool retake) {
      if (retake) {
        cl.cache.clear();
        sn = take(cl, wires);
        write_snapshot(sn, state + "/snapshot.json");
      }
      order.clear(); entries_of.clear(); lad_more.clear(); lad_less.clear(); muscles.clear();
      for (size_t k = 0; k < sn.entries.size(); ++k) {
        const std::string& id = sn.entries[k].muscle_id;
        if (!entries_of.count(id)) order.push_back(id);
        entries_of[id].push_back(k);
      }
      std::stable_sort(order.begin(), order.end(), [&](const std::string& x, const std::string& y) { return rank[x] < rank[y]; });
      for (size_t k = 0; k < sn.entries.size(); ++k) { lad_more.push_back(ladder(k, "more")); lad_less.push_back(ladder(k, "less")); }
      std::string mj = "[";
      for (auto& id : order) {
        const Row& w = wmap[id];
        brain::Muscle m;
        m.id = id;
        m.part = w.at("group") == "scaled service" ? w.at("body").substr(0, w.at("body").find("-NNN/")) : brain::BODY;
        for (size_t k : entries_of[id]) {
          m.max_more = std::max(m.max_more, static_cast<int>(lad_more[k].size()));
          m.max_less = std::max(m.max_less, static_cast<int>(lad_less[k].size()));
        }
        mj += std::string(muscles.empty() ? "" : ",") + "{\"id\":" + jstr(m.id) + ",\"part\":" + jstr(m.part) +
              ",\"max_more\":" + std::to_string(m.max_more) + ",\"max_less\":" + std::to_string(m.max_less) + "}";
        muscles.push_back(m);
      }
      std::ofstream(state + "/muscles.json") << mj << "]\n";
      current.clear();
      for (auto& e : sn.entries) current.push_back(e.original);
      b = std::make_unique<brain::Brain>(muscles, brain::params_from(&pj));
    };
    fresh(false);
    int movable = 0;
    for (auto& m : muscles) movable += (m.max_more || m.max_less) ? 1 : 0;
    std::cout << "govern " << (writing ? "auto" : "watch") << " (C++): " << wires.size() << " wires, " << sn.entries.size()
              << " settings in " << sn.copies << " copies, " << muscles.size() << " muscles for the brain (" << movable
              << " can move), wires table sha256 " << sealed.substr(0, 16) << std::endl;
    std::ofstream decisions(state + "/decisions.jsonl"), wlog(state + "/writes.jsonl");
    if (!decisions || !wlog) {
      std::cerr << "omni_wire: cannot write the decision and write logs in " << state << "\n";
      return 2;
    }
    bool registered = writing;
    auto reg = [&]() {
      if (registered) return true;
      std::string refusal = omniagent::master::refusal(me);
      if (!refusal.empty()) { std::cerr << refusal << "\n"; return false; }
      omniagent::master::register_running(me, restore, stale);
      registered = true;
      return true;
    };
    auto target = [&](size_t k, int depth) -> Val {
      if (depth == 0) return sn.entries[k].original;
      const auto& lad = depth > 0 ? lad_more[k] : lad_less[k];
      if (lad.empty()) return sn.entries[k].original;
      size_t n = std::min(static_cast<size_t>(std::abs(depth)), lad.size());
      return lad[n - 1];
    };
    auto apply = [&](double t, const std::string& id, int depth) {
      for (size_t k : entries_of[id]) {
        const Entry& e = sn.entries[k];
        Val nv = target(k, depth);
        if (same_val(nv, current[k])) continue;
        const Val before = current[k];
        bool ok = false;
        std::string err = "hand-back not recorded on disk; not written";
        if (record(k)) {
          std::vector<std::string> cmd;
          if (depth == 0) {
            cmd = handback_cmd(cl, e);
          } else {
            bool cur_not_set = current[k].t == Val::STR && current[k].s == NOT_SET;
            cmd = write_cmd(cl, e, cur_not_set, nv);
          }
          int rc = 0;
          err.clear();
          run(cmd, rc, &err);
          ok = rc == 0;
          if (ok) current[k] = nv;
        }
        counts[ok ? "writes_ok" : "writes_failed"] += 1;
        wlog << "{\"t\":" << brain::fnum(t) << ",\"muscle_id\":" << jstr(id) << ",\"depth\":" << depth << ",\"object\":"
             << jstr(e.ns + "/" + e.name) << ",\"from\":" << val_json(before) << ",\"to\":" << val_json(nv)
             << ",\"ok\":" << (ok ? "true" : "false") << ",\"error\":" << jstr(ok ? "" : err.substr(0, 200)) << "}\n";
        wlog.flush();
      }
    };
    // every written setting back to its snapshot, read again to prove it; the brain starts over
    auto gov_handback = [&](const std::string& why, bool writing_now) {
      int bad = writing_now ? run_cmds(restore) : 0;
      cl.cache.clear();
      auto [nset, nspec] = reread(cl, sn);
      std::string rec = "{\"why\":" + jstr(why) + ",\"settings\":" + std::to_string(sn.entries.size()) + ",\"written\":" +
                        std::to_string(touched.size()) + ",\"hand-back commands\":" + std::to_string(restore.size()) +
                        ",\"failed_writes\":" + std::to_string(bad) + ",\"settings_not_back\":" + std::to_string(nset) +
                        ",\"specs_not_back\":" + std::to_string(nspec) + "}";
      std::ofstream(state + "/handback.json") << rec << "\n";
      std::ofstream(state + "/handbacks.jsonl", std::ios::app) << rec << "\n";
      counts["handbacks"] += 1;
      std::cout << "handback (" << why << "): " << sn.entries.size() << " settings, " << touched.size() << " written, "
                << bad << " failed writes, " << nset + nspec << " not back" << std::endl;
      restore.clear();
      touched.clear();
      if (registered) omniagent::master::register_running(me, restore, stale);
      current.clear();
      for (auto& e : sn.entries) current.push_back(e.original);
      b = std::make_unique<brain::Brain>(muscles, brain::params_from(&pj));
    };
    bool live = read_mode(writing), stalled = false;
    if (live && !reg()) return 1;
    auto last_tick = std::chrono::steady_clock::now();
    auto finish = [&](const std::string& why, int code) {
      gov_handback(why, live && !stalled);
      std::string o = "{\"mode\":" + jstr(live ? "auto" : "watch") + ",\"muscles\":" + std::to_string(muscles.size()) +
                      ",\"settings\":" + std::to_string(sn.entries.size()) + ",\"events\":{";
      size_t n = 0;
      for (auto& [k, v] : counts) o += (n++ ? "," : "") + jstr(k) + ":" + std::to_string(v);
      std::ofstream(state + "/summary.json") << o << "}}\n";
      if (registered) omniagent::master::unregister();
      return code;
    };
    Feed feed;
    feed.ticks = feed_dir + "/ticks.csv";
    feed.apps = feed_dir + "/apps.csv";
    if (!from_start) feed.start_at_end();   // nothing read before the governor began
    auto last_disc = std::chrono::steady_clock::now();
    while (true) {
      if (auto_wire && rediscover_s > 0 &&
          std::chrono::duration<double>(std::chrono::steady_clock::now() - last_disc).count() >= rediscover_s) {
        last_disc = std::chrono::steady_clock::now();
        std::set<std::string> now_want = selfwire();
        if (now_want != want) {
          std::string add, gone;
          for (auto& m : now_want) if (!want.count(m)) add += (add.empty() ? "" : ", ") + m;
          for (auto& m : want) if (!now_want.count(m)) gone += (gone.empty() ? "" : ", ") + m;
          std::string why = "re-wired: + " + (add.empty() ? std::string("none") : add) + ", - " +
                            (gone.empty() ? std::string("none") : gone);
          if (live && !stalled) gov_handback(why, true);
          want = now_want;
          wires = wires_for(want);
          wmap.clear();
          for (auto& wr : wires) wmap[wr["muscle_id"]] = wr;
          rank.clear();
          for (size_t q = 0; q < wires.size(); ++q) rank[wires[q]["muscle_id"]] = q;
          fresh(true);
          counts["rewired"] += 1;
          std::cout << "self-wire (C++): " << why << "; " << wires.size() << " wires, " << sn.entries.size() << " settings"
                    << std::endl;
        }
      }
      bool w = live && !stalled;
      if (g_signal) return finish("signal " + std::to_string(g_signal), 0);
      if (w && omniagent::master::is_off()) return finish("master switch OFF", 0);
      if (tables_sha() != sealed) { counts["tamper"] += 1; return finish("the wires table changed while running", 3); }
      bool want = read_mode(writing);
      if (want != live) {
        if (live && !stalled) gov_handback("switched to watch", true);
        if (want) {
          if (!reg()) return finish("refused by the master switch", 1);
          fresh(true);
        }
        counts[want ? "switched to auto" : "switched to watch"] += 1;
        std::cout << "switch: " << (live ? "auto" : "watch") << " -> " << (want ? "auto" : "watch") << std::endl;
        live = want;
        w = live && !stalled;
      }
      std::vector<J> ticks = feed.poll();
      if (!ticks.empty()) {
        last_tick = std::chrono::steady_clock::now();
        if (stalled) {
          stalled = false;
          counts["feed back"] += 1;
          if (live) fresh(true);
        }
        w = live;
      } else if (w && std::chrono::duration<double>(std::chrono::steady_clock::now() - last_tick).count() > stale_s) {
        char buf[64];
        std::snprintf(buf, sizeof buf, "feed stale for %.0f s", stale_s);
        gov_handback(buf, true);
        stalled = true;
        counts["feed stale"] += 1;
        w = false;
      }
      for (const J& s : ticks) {
        std::string line = b->tick(s);
        decisions << line << "\n";
        decisions.flush();
        J d = parse(line);
        if (const J* evs = d.get("events"); evs && evs->t == J::ARR)
          for (auto& e : *evs->a) counts[e.get("kind")->s] += 1;
        if (w)
          for (auto& wr : b->last_writes) {
            if (g_signal) return finish("signal " + std::to_string(g_signal), 0);
            if (omniagent::master::is_off()) return finish("master switch OFF", 0);
            apply(brain::num(s.get("t")), muscles[wr.muscle].id, wr.depth);
          }
        if (brain::num(s.get("t")) >= until_s) return finish("end of run", 0);
      }
      if (w) omniagent::master::heartbeat();
      std::this_thread::sleep_for(std::chrono::seconds(1));
    }
  }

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
        int rc = 0; err.clear();
        run(write_cmd(cl, e, cur_not_set, nv), rc, &err);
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
