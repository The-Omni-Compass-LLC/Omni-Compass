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
#include "notice.hpp"
#include <csignal>
#include <ctime>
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
#include <tuple>
#include <unistd.h>

#include "omniagent/master.hpp"
#include "plan.hpp"
#include "jsonv28.hpp"
#include "brain.hpp"
#include "sha256.hpp"
#include "guard.hpp"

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

// the twenty-first stamp's joint wires (tools/govern_v28.py order_of, more_goes_up, joint_id: the same). A setting's value
// on one line, to read which way a ladder goes: a switch yes above no, else a plain finite number; false when no order.
bool order_of(const Val& v, double& x) {
  if (v.t == Val::INT) { x = static_cast<double>(v.i); return true; }
  if (v.t == Val::FLOAT) { x = v.f; return std::isfinite(x); }
  if (v.t != Val::STR) return false;
  const size_t a = v.s.find_first_not_of(" \t\r\n\f\v"), b = v.s.find_last_not_of(" \t\r\n\f\v");
  if (a == std::string::npos) return false;
  std::string t = v.s.substr(a, b - a + 1);
  for (auto& c : t) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  if (t == "yes" || t == "true") { x = 1.0; return true; }
  if (t == "no" || t == "false") { x = 0.0; return true; }
  if (t.find_first_of("x_") != std::string::npos) return false;      // no hexadecimal, no digit separators
  char* end = nullptr;
  x = std::strtod(t.c_str(), &end);
  return end != t.c_str() && *end == '\0' && std::isfinite(x);
}
// 1 when the ladder toward "more" raises the value, 0 when it lowers it, -1 when neither ladder says
int more_goes_up(const std::vector<Val>& more, const std::vector<Val>& less, const Val& original) {
  double o = 0, x = 0;
  if (!order_of(original, o)) return -1;
  if (!more.empty() && order_of(more[0], x) && x != o) return x > o ? 1 : 0;
  if (!less.empty() && order_of(less[0], x) && x != o) return x < o ? 1 : 0;
  return -1;
}
using Joint = std::vector<std::pair<std::string, int>>;   // a signed pair's wires, each with its way (+1 or -1), sorted
std::string joint_text(const std::vector<Joint>& joint) {
  std::vector<std::string> parts;
  for (auto& g : joint) {
    std::string t;
    for (auto& [m, d] : g) t += (t.empty() ? "" : ",") + m + (d > 0 ? "+" : "-");
    parts.push_back(t);
  }
  std::sort(parts.begin(), parts.end());
  std::string out;
  for (auto& t : parts) out += (out.empty() ? "" : ";") + t;
  return out;
}
std::string joint_id(const Joint& g) { return "J28-" + sha256_hex(joint_text({g})).substr(0, 10); }
// a signature's joint wires read (tools/selfwire_v28.py joint_problem, word for word): each a list of at least two distinct
// signed wires, each with 1 or -1, no wire in two; "" and the groups (each sorted), or why not
std::string parse_joint(const J* jj, const std::vector<std::string>& signed_list, std::vector<Joint>& jg) {
  jg.clear();
  if (!jj) return "";
  if (jj->t != J::ARR) return "the joint wires are not a list";
  std::set<std::string> seen, signed_set(signed_list.begin(), signed_list.end());
  for (auto& g : *jj->a) {
    Joint grp;
    bool ok = g.t == J::ARR && g.a->size() >= 2;
    if (ok) for (auto& x : *g.a) {
      if (x.t != J::ARR || x.a->size() != 2 || (*x.a)[0].t != J::STR || (*x.a)[1].t != J::INT ||
          ((*x.a)[1].i != 1 && (*x.a)[1].i != -1)) { ok = false; break; }
      grp.push_back({(*x.a)[0].s, static_cast<int>((*x.a)[1].i)});
    }
    if (!ok) { jg.clear(); return "a joint wire is malformed"; }
    std::set<std::string> ms;
    for (auto& md : grp) ms.insert(md.first);
    bool bad = ms.size() != grp.size();
    for (auto& m : ms) if (seen.count(m) || !signed_set.count(m)) bad = true;
    if (bad) { jg.clear(); return "a joint wire names a wire twice, or one not signed"; }
    seen.insert(ms.begin(), ms.end());
    std::sort(grp.begin(), grp.end());
    jg.push_back(grp);
  }
  return "";
}
// the text the arming key signs (tools/selfwire_v28.py sign_text): the first form while no joint wire is signed, the
// second (joint wires appended) otherwise
std::string sensed_text(const std::string& cluster, long long not_after, const std::string& sha, const std::string& joined,
                        const std::vector<Joint>& jg) {
  return (jg.empty() ? "omni-v28-sensed:v1:" : "omni-v28-sensed:v2:") + cluster + ":" + std::to_string(not_after) + ":" + sha +
         ":" + joined + (jg.empty() ? std::string() : ":" + joint_text(jg));
}
// the six-state organ's grant (the twenty-fourth stamp; tools/selfwire_v28.py ORGAN_HPA_TYPE, ORGAN_FIELDS, ORGAN_NAME,
// organs_problem, organs_text, word for word): the autoscalers the operator signed to the Kubernetes organ
const std::string ORGAN_HPA_TYPE = "sensed horizontalpodautoscalers.autoscaling";
bool organ_field(const std::string& f) { return f == "spec.minReplicas" || f == "spec.maxReplicas"; }
bool organ_part(const std::string& x) {
  if (x.empty()) return false;
  auto alnum = [](char c) { return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9'); };
  for (char c : x) if (!alnum(c) && c != '-' && c != '.') return false;
  return alnum(x.front()) && alnum(x.back());
}
bool organ_name(const std::string& x) {
  size_t k = x.find('/');
  return k != std::string::npos && x.find('/', k + 1) == std::string::npos && organ_part(x.substr(0, k)) &&
         organ_part(x.substr(k + 1));
}
std::string parse_organs(const J* og, bool covered, std::vector<std::string>& hpas) {
  hpas.clear();
  if (!og) return "";
  if (og->t != J::OBJ) return "the organ grant is malformed";
  for (auto& kv : *og->o) if (kv.first != "k8s") return "the organ grant is malformed";
  const J* k8s = og->get("k8s");
  if (!k8s) return "";
  if (k8s->t != J::ARR) return "the organ grant is malformed";
  std::set<std::string> seen;
  for (auto& x : *k8s->a) {
    if (x.t != J::STR || !organ_name(x.s) || seen.count(x.s)) { hpas.clear(); return "the organ grant is malformed"; }
    seen.insert(x.s);
    hpas.push_back(x.s);
  }
  if (!hpas.empty() && !covered) { hpas.clear(); return "an organ grant with no signed floor or ceiling of copies under it"; }
  std::sort(hpas.begin(), hpas.end());
  return "";
}
std::string organs_text(const std::vector<std::string>& hpas) {
  std::string t;
  for (auto& h : hpas) t += (t.empty() ? "k8s=" : ",") + h;
  return t;
}

// the joint wires made muscles (tools/govern_v28.py join, the same): each signed pair proven to help only together takes
// the place of its two in the order; one step moves every setting of both, each the way it moved in the trial that proved
// the pair (a ladder turned around where that way is its "less"); a pair with a wire not governed here (not in the order,
// or in a joint already), or whose ladders read no order, stays two single muscles
void join_joints(std::vector<std::string>& order, std::map<std::string, std::vector<size_t>>& entries_of,
                 std::vector<std::vector<Val>>& lad_more, std::vector<std::vector<Val>>& lad_less,
                 const std::vector<Val>& originals, const std::vector<Joint>& signed_joint,
                 std::map<std::string, Joint>& joint, std::map<size_t, bool>& swapped) {
  joint.clear(); swapped.clear();
  std::vector<Joint> groups = signed_joint;
  std::sort(groups.begin(), groups.end());
  std::set<std::string> used;
  for (auto& g : groups) {
    std::set<std::string> ms;
    bool ok = true;
    for (auto& md : g) { ms.insert(md.first); if (used.count(md.first) || !entries_of.count(md.first)) ok = false; }
    if (!ok || ms.size() != g.size()) continue;
    std::map<size_t, bool> turn;
    for (auto& [mid, d] : g) {
      for (size_t k : entries_of[mid]) {
        int up = more_goes_up(lad_more[k], lad_less[k], originals[k]);
        if (up < 0) { ok = false; break; }
        turn[k] = (d > 0) != (up == 1);
      }
      if (!ok) break;
    }
    if (!ok) continue;
    const std::string gid = joint_id(g);
    for (auto& [k, t] : turn) {
      if (t) std::swap(lad_more[k], lad_less[k]);
      swapped[k] = t;
    }
    size_t at = order.size();
    for (auto& md : g) at = std::min(at, static_cast<size_t>(std::find(order.begin(), order.end(), md.first) - order.begin()));
    std::vector<std::string> rest;
    for (auto& x : order) if (!ms.count(x)) rest.push_back(x);
    rest.insert(rest.begin() + static_cast<long>(at), gid);
    order = rest;
    std::vector<size_t> ks;
    for (auto& md : g) for (size_t k : entries_of[md.first]) ks.push_back(k);
    entries_of[gid] = ks;
    joint[gid] = g;
    used.insert(ms.begin(), ms.end());
  }
}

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
const std::string ORGANS = "organs";   // the organs' switch, a muscle of the brain (sixteenth stamp; tools/govern_v28.py ORGANS)
// kinds of wiring not built yet, none today (tools/wire_v28.py not_built, word for word): refused before any
// read and left native, never written by a path that does not fit them
std::string not_built(const std::map<std::string, std::string>& wh) {
  auto get = [&](const char* k) { auto it = wh.find(k); return it == wh.end() ? std::string() : it->second; };
  if (get("resource") == "host")
    return "its setting lives in the machine's own files, reached only through the node agent (omni-node); left native";
  const std::string e = get("embed");
  (void)e;                              // every kind the table names is built (tools/wire_v28.py NOT_BUILT_EMBEDS)
  return "";
}

// a setting its maker lets be set only beside another field (v28/wire_needs_v28.csv, beside the wires table): the
// companion's path, read on each object; the wire never creates it (tools/wire_v28.py needs_unmet, word for word)
std::map<std::string, std::vector<std::string>> NEEDS;
// CoreDNS's own value for each Corefile setting the file does not write (v28/corefile_defaults_v28.csv, beside the wires
// table; tools/wire_v28.py corefile_defaults)
CfDefaults CF_DEFAULTS;

const std::map<std::string, std::string>* where(const std::map<std::string, std::string>& w) {
  const std::map<std::string, std::string>* best = nullptr;
  auto get = [](const std::map<std::string, std::string>& m, const char* k) {
    auto it = m.find(k); return it == m.end() ? std::string() : it->second; };
  for (auto& r : OBJECT_ROWS)
    if (get(r, "object") == get(w, "object") && (get(r, "body").empty() || get(r, "body") == get(w, "body")))
      if (!best || (!get(r, "body").empty() && get(*best, "body").empty())) best = &r;
  return best;
}
// (resource, namespace, name, field) of every setting a wire names its object for: that wire's own, and a kind's general
// wire leaves that field of that object alone, so no setting is reached by two muscles (tools/wire_v28.py claimed)
std::set<std::string> CLAIMS;
// the autoscalers signed to the six-state organ, while the organs are on: their floor and ceiling of copies are the
// organ's, object by object, on the signed floor and ceiling wires only (tools/wire_v28.py organ_holds; twenty-fifth stamp)
std::set<std::string> ORGAN_HOLDS;
std::string claim_key(const std::string& res, const std::string& ns, const std::string& name, const std::string& field) {
  return res + "\t" + ns + "\t" + name + "\t" + field;
}
void build_claims(const std::vector<std::map<std::string, std::string>>& rows) {
  CLAIMS.clear();
  for (auto& w : rows) {
    const auto* wh = where(w);
    if (!wh) continue;
    const std::string nm = wh->at("name");
    if (!nm.empty() && nm[0] != '~' && wh->at("namespace") != "*")
      CLAIMS.insert(claim_key(wh->at("resource"), wh->at("namespace"), nm, w.at("field")));
  }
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
  // one object read fresh by its name: a write's own read, never the whole kind (thousands of objects at 100 copies);
  // nullptr when it is gone (tools/wire_v28.py Cluster.one)
  const J* one(const std::string& res, const std::string& ns, const std::string& name) {
    const std::string key = res + "#" + ns + "/" + name;
    int rc = 0;
    std::vector<std::string> c{kubectl, "get", res, name, "-o", "json"};
    if (!ns.empty()) { c.push_back("-n"); c.push_back(ns); }
    std::string out = run(c, rc);
    JArr a;
    if (rc == 0) a.push_back(parse(out));
    auto& v = cache[key] = a;
    return v.empty() ? nullptr : &v[0];
  }
  std::vector<std::string> patch_cmd(const std::string& res, const std::string& ns, const std::string& name,
                                     const std::string& type, const std::string& body) const {
    std::vector<std::string> c{kubectl, "patch", res, name, "--type", type, "-p", body};
    if (!ns.empty()) { c.push_back("-n"); c.push_back(ns); }
    return c;
  }
  // a server's own command run inside its pod (kubectl exec): the one command, nothing else, no shell
  std::vector<std::string> exec_cmd(const std::string& ns, const std::string& pod, const std::string& container,
                                    const std::vector<std::string>& argv) const {
    std::vector<std::string> c{kubectl, "exec", "-n", ns, pod, "-c", container, "--"};
    c.insert(c.end(), argv.begin(), argv.end());
    return c;
  }
};

// a server's own commands, by its command line tool: its GET and its SET (tools/wire_v28.py EXEC_DIALECTS; -e: a
// refusal exits non-zero)
// omni-node is the node agent (cpp/v28/node.cpp), its kind after the verb, and it can take a setting out again
const std::map<std::string, std::map<std::string, std::vector<std::string>>> EXEC_DIALECTS{
    {"valkey-cli", {{"get", {"-e", "CONFIG", "GET"}}, {"set", {"-e", "CONFIG", "SET"}}}},
    {"omni-node", {{"get", {"get"}}, {"set", {"set"}}, {"unset", {"unset"}}}}};

std::string meta(const J& o, const char* k) {
  const J* m = o.get("metadata");
  const J* v = m ? m->get(k) : nullptr;
  return v && v->t == J::STR ? v->s : "";
}

// the controller that builds and keeps the object (an ownerReference with controller: true), "Kind/name", or ""
std::string kept_by(const J& o) {
  const J* m = o.get("metadata");
  const J* refs = m ? m->get("ownerReferences") : nullptr;
  if (!refs || refs->t != J::ARR) return "";
  for (auto& r : *refs->a) {
    const J* c = r.get("controller");
    if (c && c->t == J::BOOL && c->b) {
      const J* k = r.get("kind"); const J* n = r.get("name");
      return (k && k->t == J::STR ? k->s : "") + "/" + (n && n->t == J::STR ? n->s : "");
    }
  }
  return "";
}

// ---------------------------------------------------------------------------------------------------------------
// step 2: read (the twin of omni_v28.wires.locate, field_path, guard_for, absent_from)
std::vector<std::pair<std::string, std::string>> segments(const std::string& field) {
  // the twin of omni_v28.wires._segments: a key in braces is one key whatever it holds ("{num.io.threads}"); a dot
  // splits only outside a list selector ("requirements[karpenter.sh/capacity-type]" is one selector)
  std::vector<std::pair<std::string, std::string>> out;
  auto one = [&](const std::string& p) {
    auto b = p.find('[');
    if (b == std::string::npos) out.emplace_back(p, "\x01");     // \x01: a plain key
    else {
      std::string sel = p.substr(b + 1);
      while (!sel.empty() && sel.back() == ']') sel.pop_back();
      out.emplace_back(p.substr(0, b), sel);
    }
  };
  std::string cur;
  size_t k = 0;
  while (k < field.size()) {
    char c = field[k];
    if (c == '{' && cur.empty()) {
      size_t end = field.find('}', k);
      out.emplace_back(field.substr(k + 1, end - k - 1), "\x01");
      k = end + 1;
      if (k < field.size() && field[k] == '.') ++k;
      continue;
    }
    bool inside = cur.find('[') != std::string::npos && cur.back() != ']';
    if (c == '.' && !inside) {
      if (!cur.empty()) one(cur);
      cur.clear(); ++k; continue;
    }
    cur += c; ++k;
  }
  if (!cur.empty()) one(cur);
  return out;
}

std::string join_segments(const std::vector<std::pair<std::string, std::string>>& segs, size_t a, size_t b) {
  std::string o;
  for (size_t k = a; k < b; ++k) {
    if (!o.empty()) o += ".";
    if (segs[k].second == "\x01") o += segs[k].first.find('.') != std::string::npos ? "{" + segs[k].first + "}" : segs[k].first;
    else o += segs[k].first + "[" + segs[k].second + "]";
  }
  return o;
}

bool item_matches(const J& item, const std::string& sel) {
  if (sel.empty()) return true;
  if (item.t != J::OBJ) return false;
  if (auto eq = sel.find('='); eq != std::string::npos) {   // "key=value": the key holds the value, or a list holding it
    const J* x = item.get(sel.substr(0, eq));
    const std::string v = sel.substr(eq + 1);
    if (x && x->t == J::STR) return x->s == v;
    if (x && x->t == J::ARR) for (auto& y : *x->a) if (y.t == J::STR && y.s == v) return true;
    return false;
  }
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
      if (!l.v) { if (plain) nxt.push_back({l.ptr + "/" + ptr_key(key), nullptr, l.in_list}); continue; }
      const J* v = l.v->get(key);
      if (!v || v->t == J::NUL) {
        if (plain && l.v->t == J::OBJ) nxt.push_back({l.ptr + "/" + ptr_key(key), nullptr, l.in_list});
        continue;
      }
      if (plain) nxt.push_back({l.ptr + "/" + ptr_key(key), v, l.in_list});
      else if (v->t == J::ARR)
        for (size_t k = 0; k < v->a->size(); ++k)
          if (item_matches((*v->a)[k], sel)) nxt.push_back({l.ptr + "/" + ptr_key(key) + "/" + std::to_string(k), &(*v->a)[k], true});
    }
    found = nxt;
  }
  return found;
}

std::string needs_unmet(const std::map<std::string, std::string>& w, const J& o) {
  auto it = NEEDS.find(w.at("muscle_id"));
  if (it == NEEDS.end()) return "";
  for (auto& need : it->second) {
    auto locs = locate(o, need);
    bool set = false;
    for (auto& l : locs) if (l.v) set = true;
    if (!set) return "it needs " + need + ", which the operator has not set; left native";
  }
  return "";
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
    else cur = cur->get(key_of(k));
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
    else if (cur->t == J::OBJ && cur->get(key_of(k))) cur = cur->get(key_of(k));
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
  // a list item that may not be there yet (list_kind "item"): the list's documented default, the item's template
  J list_default, item_template;
  bool has_default = false, has_template = false;
  std::string item_sel, item_field;
  // a setting in a manager's configuration file (list_kind "yaml"): the ConfigMap key, its text, the Deployment restarted
  std::string yaml_key, yaml_text, restart_ns, restart_name;
  std::string restart_resource = "deployments.apps";   // "@name" a Deployment, "@ds/name" a DaemonSet
  // a suggested priority level (embed "apf"): its keep-as-written annotation as the snapshot found it (tools/wire_v28.py
  // APF_ANN); every write carries "false", the hand-back puts this back (absent: removed)
  bool apf = false, apf_absent = true;
  std::string apf_orig;
  bool yaml_absent = false;
  // a server's live setting (list_kind "exec"): its command line tool and the container it runs in
  std::string exec_cli, exec_kind, exec_container;
};

// the tool's own command for a verb: the tool, the verb's words, its kind, the setting, then the value (tools/wire_v28.py
// exec_argv)
std::vector<std::string> exec_argv(const Entry& e, const std::string& verb, const std::vector<std::string>& rest = {}) {
  std::vector<std::string> a{e.exec_cli};
  for (auto& x : EXEC_DIALECTS.at(e.exec_cli).at(verb)) a.push_back(x);
  if (!e.exec_kind.empty()) a.push_back(e.exec_kind);
  a.push_back(e.field);
  for (auto& x : rest) a.push_back(x);
  return a;
}

std::string refusal_text(const std::string& err, const std::string& so);

// a setting read live from its server through its own command (tools/wire_v28.py exec_read): the value, or nullopt
// with why it could not be read ("" when the server does not know the setting)
std::optional<std::string> exec_read(const Cluster& cl, const Entry& e, std::string& why) {
  int rc = 0; std::string err;
  std::string out = run(cl.exec_cmd(e.ns, e.name, e.exec_container, exec_argv(e, "get")), rc, &err);
  why.clear();
  if (rc != 0) { why = refusal_text(err, out); return std::nullopt; }
  return exec_value(out, e.field);
}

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

// the restart of a manager on its new configuration file: an annotation on its Deployment's pod template named after the
// setting (null removes it, and the manager restarts on its own file) (omni_v28/wires.py restart_patch)
std::string restart_patch(const std::string& muscle_id, const std::string* value) {
  return "{\"spec\":{\"template\":{\"metadata\":{\"annotations\":{" + jstr("omni-compass.io/" + muscle_id) + ":" +
         (value ? jstr(*value) : std::string("null")) + "}}}}}";
}

const std::string APF_ANN = "apf.kubernetes.io/autoupdate-spec";
// a merge patch with the priority level's keep-as-written annotation added, in the same patch (tools/wire_v28.py with_apf)
std::string with_apf(const std::string& body, const std::string* value) {
  std::string add = ",\"metadata\":{\"annotations\":{" + jstr(APF_ANN) + ":" + (value ? jstr(*value) : std::string("null")) + "}}";
  auto last = body.find_last_of('}');
  return last == std::string::npos ? body : body.substr(0, last) + add + body.substr(last);
}

// the workload restarted on a setting read at start only (tools/wire_v28.py restart_of): "@name" a Deployment,
// "@ds/name" a DaemonSet, each restarted by an annotation on its pod template and that annotation removed on the hand-back
void set_restart(Entry& e, const std::string& key) {
  auto at = key.find('@');
  if (at == std::string::npos) return;
  std::string t = key.substr(at + 1);
  e.restart_ns = e.ns;
  if (t.rfind("ds/", 0) == 0) { e.restart_resource = "daemonsets.apps"; e.restart_name = t.substr(3); }
  else { e.restart_resource = "deployments.apps"; e.restart_name = t; }
}

// ---- a list item that may not be there yet (omni_v28/wires.py split_item_field, item_list, item_value, item_set)
std::vector<std::map<std::string, std::string>> DEFAULT_ROWS;   // v28/list_defaults_v28.csv

std::optional<std::tuple<std::string, std::string, std::string>> split_item_field(const std::string& field) {
  auto segs = segments(field);
  for (size_t i = 0; i < segs.size(); ++i) {
    if (segs[i].second == "\x01") continue;
    auto part = [&](size_t a, size_t b) { return join_segments(segs, a, b); };
    std::string lst = part(0, i);
    lst += (lst.empty() ? "" : ".") + segs[i].first;
    return std::make_tuple(lst, segs[i].second, part(i + 1, segs.size()));
  }
  return std::nullopt;
}

J copy_list(const J* items) {
  J out; out.t = J::ARR; out.a = std::make_shared<JArr>();
  if (items && items->t == J::ARR)
    for (const J& it : *items->a) { J c = it; if (it.t == J::OBJ) c.o = std::make_shared<JObj>(*it.o); out.a->push_back(c); }
  return out;
}

J item_list(const J* items, const std::string& sel, const J* tmpl) {
  J out = copy_list(items);
  bool any = false;
  for (auto& it : *out.a) if (item_matches(it, sel)) any = true;
  if (!sel.empty() && !any && tmpl) { J c = *tmpl; if (tmpl->t == J::OBJ) c.o = std::make_shared<JObj>(*tmpl->o); out.a->push_back(c); }
  return out;
}

const J* item_value(const J& items, const std::string& sel, const std::string& field) {
  for (auto& it : *items.a) if (it.t == J::OBJ && item_matches(it, sel)) return it.get(field);
  return nullptr;
}

J val_to_j(const Val& v) {
  J j;
  if (v.t == Val::INT) { j.t = J::INT; j.i = v.i; }
  else if (v.t == Val::FLOAT) { j.t = J::DBL; j.d = v.f; j.s = v.s; }
  else { j.t = J::STR; j.s = v.s; }
  return j;
}

J item_set(const J& items, const std::string& sel, const std::string& field, const Val& nv) {
  J out = copy_list(&items);
  for (auto& it : *out.a)
    if (it.t == J::OBJ && item_matches(it, sel)) {
      bool done = false;
      for (auto& kv : *it.o) if (kv.first == field) { kv.second = val_to_j(nv); done = true; }
      if (!done) it.o->push_back({field, val_to_j(nv)});
    }
  return out;
}

const J* at_ptr(const J& o, const std::string& pointer) {
  const J* cur = &o;
  std::string k;
  for (char c : pointer + "/") {
    if (c != '/') { k += c; continue; }
    if (k.empty()) continue;
    if (cur->t == J::OBJ) cur = cur->get(key_of(k));
    else if (cur->t == J::ARR && digits(k) && std::stoul(k) < cur->a->size()) cur = &(*cur->a)[std::stoul(k)];
    else cur = nullptr;
    k.clear();
    if (!cur) return nullptr;
  }
  return cur;
}

// the documented default of a list, or one item's template (v28/list_defaults_v28.csv)
std::pair<std::string, J> list_default(const std::string& obj, const std::string& lst, const std::string& sel) {
  for (auto& r : DEFAULT_ROWS) if (r.at("object") == obj && r.at("list") == lst && r.at("item_or_list") == "list") return {"list", parse(r.at("json"))};
  for (auto& r : DEFAULT_ROWS)
    if (r.at("object") == obj && r.at("list") == lst && r.at("item_or_list") == "item" && r.at("selector") == sel) return {"item", parse(r.at("json"))};
  return {"", J{}};
}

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
  { std::string k; for (char ch : pointer + "/") { if (ch == '/') { if (!k.empty()) keys.push_back(key_of(k)); k.clear(); } else k += ch; } }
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
  if (!get("key").empty()) {   // "key#path": the setting sits under that path inside the document; "@deployment" restarted
    const std::string k = get("key").substr(0, get("key").find('@'));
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
    if (std::string why = not_built(wh); !why.empty()) { sn.refused.emplace_back(w.at("muscle_id"), why); continue; }
    std::vector<const J*> objs;
    int kept = 0;
    const bool anywhere = wh.at("namespace") == "*";
    for (auto& o : cl.items(res, anywhere ? "" : wh.at("namespace"), anywhere ? "" : wh.at("name"))) {
      if (anywhere) {             // a manager's own Deployment, in whatever namespace its install put it
        if (!name_matches(wh.at("name"), meta(o, "name"))) continue;
      } else if (!wh.at("name").empty() && (meta(o, "name") != wh.at("name") || meta(o, "namespace") != wh.at("namespace"))) {
        continue;
      } else if (wh.at("name").empty() && CLAIMS.count(claim_key(res, meta(o, "namespace"), meta(o, "name"), w.at("field")))) {
        continue;                 // that field of that object is another wire's own
      } else if (wh.at("name").empty() && w.at("group") == "sensed setting" && w.at("object") == ORGAN_HPA_TYPE &&
                 organ_field(w.at("field")) && ORGAN_HOLDS.count(meta(o, "namespace") + "/" + meta(o, "name"))) {
        continue;                 // the six-state organ's, by the operator's signed grant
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
      // an object a controller builds and keeps (KEDA's HPA from its ScaledObject) is left to its owner: one field, one
      // setter (tools/wire_v28.py kept_by)
      const bool live = wh.count("embed") && wh.at("embed") == "exec";   // written into the server, never its pod
      if (std::string owner = kept_by(o); !owner.empty() && !live) {
        sn.refused.emplace_back(w.at("muscle_id"), "kept by its owner (" + owner + "): one field, one setter; left to the owner");
        ++kept;
        continue;
      }
      if (std::string why = needs_unmet(w, o); !why.empty()) { sn.refused.emplace_back(w.at("muscle_id"), why); ++kept; continue; }
      objs.push_back(&o);
    }
    if (objs.empty()) { if (!kept) sn.refused.emplace_back(w.at("muscle_id"), "object absent"); continue; }
    const std::string emb = wh.count("embed") ? wh.at("embed") : "";
    if (emb == "yaml") {                 // a setting in a manager's configuration file, in a ConfigMap key
      const std::string kk = wh.count("key") ? wh.at("key") : "";
      const std::string key = kk.substr(0, kk.find('@'));
      for (auto* o : objs) {
        const J* d = o->get("data"); const J* tx = d ? d->get(key) : nullptr;
        std::string text = tx && tx->t == J::STR ? tx->s : "";
        auto places = yaml_locate(text, w.at("field"));   // one place, or each list item the field reaches
        if (places.empty()) {
          sn.refused.emplace_back(w.at("muscle_id"), "no list item in the file fits it (or the file cannot be read here); left native");
          continue;
        }
        for (auto& [field, g] : places) {
          const std::string nd = w.at("native_default");
          const std::string probe = g ? *g : nd.substr(0, nd.find(' '));
          if (!yaml_set_opt(text, yaml_keys(field), probe)) {
            sn.refused.emplace_back(w.at("muscle_id"), field + " cannot be written in the file without changing anything else; left native");
            continue;
          }
          Entry e;
          e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
          e.field = field; e.path = key + ":" + field; e.list_kind = "yaml";
          e.yaml_key = key; e.yaml_text = text; e.yaml_absent = !(tx && tx->t == J::STR);
          e.list_unit = duration_unit(w.at("field"), w.at("unit"));
          set_restart(e, kk);
          e.original.t = Val::STR; e.original.s = g ? *g : NOT_SET;
          sn.objects[res + "/" + e.ns + "/" + e.name] = d ? *d : J{};
          for (auto& dd : cl.items(e.restart_resource))       // the manager's workload, read again after the hand-back
            if (meta(dd, "name") == e.restart_name && meta(dd, "namespace") == e.ns) {
              const J* sp = dd.get("spec");
              sn.objects[e.restart_resource + "/" + e.ns + "/" + e.restart_name] = sp ? *sp : J{};
            }
          sn.entries.push_back(e);
        }
      }
      continue;
    }
    if (emb == "exec") {                 // a setting a server takes live by its own command, inside its pod
      const std::string kk = wh.count("key") ? wh.at("key") : "";   // "omni-node:kubelet": the node agent, its kind
      const std::string cli = kk.substr(0, kk.find(':')), kind = kk.find(':') == std::string::npos ? "" : kk.substr(kk.find(':') + 1);
      for (auto* o : objs) {
        if (!EXEC_DIALECTS.count(cli)) { sn.refused.emplace_back(w.at("muscle_id"), "no command dialect for '" + cli + "'; left native"); continue; }
        const J* st = o->get("status"); const J* ph = st ? st->get("phase") : nullptr;
        if (!ph || ph->t != J::STR || ph->s != "Running") { sn.refused.emplace_back(w.at("muscle_id"), "the pod is not running; left native"); continue; }
        Entry e;
        e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
        e.field = w.at("field"); e.path = "exec:" + w.at("field"); e.list_kind = "exec";
        e.exec_cli = cli; e.exec_kind = kind; e.exec_container = exec_container(*o, w.at("body"));
        e.list_unit = kind == "kubelet" ? duration_unit(w.at("field"), w.at("unit")) : "";   // the kubelet's durations
        std::string why;
        auto v = exec_read(cl, e, why);
        if (!v && why.empty() && EXEC_DIALECTS.at(cli).count("unset")) v = std::string(NOT_SET);   // not written, and
        if (!v) {                                                     // the tool can take it out again: written from native
          sn.refused.emplace_back(w.at("muscle_id"), why.empty() ? "its server does not know this setting; left native"
                                                                  : "its server did not answer: " + why + "; left native");
          continue;
        }
        e.original.t = Val::STR; e.original.s = *v;
        const J* sp = o->get("spec");
        sn.objects[res + "/" + e.ns + "/" + e.name] = sp ? *sp : J{};
        sn.entries.push_back(e);
      }
      continue;
    }
    if (emb == "corefile") {             // a setting inside CoreDNS's Corefile, in its ConfigMap key
      const std::string kk = wh.count("key") ? wh.at("key") : "";
      const std::string key = kk.substr(0, kk.find('@'));
      for (auto* o : objs) {
        const J* d = o->get("data"); const J* tx = d ? d->get(key) : nullptr;
        std::string text = tx && tx->t == J::STR ? tx->s : "";
        if (std::string why = corefile_why(text, w.at("field"), CF_DEFAULTS); !why.empty()) {
          sn.refused.emplace_back(w.at("muscle_id"), why);   // not readable, or not written and no one value: nothing added
          continue;
        }
        Entry e;
        e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
        e.field = w.at("field"); e.path = key + ":" + w.at("field"); e.list_kind = "corefile";
        e.yaml_key = key; e.yaml_text = text; e.yaml_absent = !(tx && tx->t == J::STR);
        e.original.t = Val::STR; e.original.s = *corefile_get(text, w.at("field"), CF_DEFAULTS);
        sn.objects[res + "/" + e.ns + "/" + e.name] = d ? *d : J{};
        sn.entries.push_back(e);
      }
      continue;
    }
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
        e.list_unit = duration_unit(w.at("field"), w.at("unit"));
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
      auto sp = ekey.empty() ? split_item_field(path) : std::nullopt;
      if (sp && (std::get<1>(*sp).find('=') != std::string::npos || locs.empty())) {
        // a list item, possibly not there yet: read by the object's list, else the list's documented default
        auto [lst, sel, rest] = *sp;
        std::string lptr;                // the list's pointer, each key as a pointer writes it (tools/wire_v28.py item_entry)
        { std::string part; for (char ch : lst + ".") { if (ch == '.') { lptr += "/" + ptr_key(part); part.clear(); } else part += ch; } }
        const J* items = at_ptr(*o, lptr);
        if (items && items->t != J::ARR) items = nullptr;
        auto [dkind, dflt] = list_default(w.at("object"), lst, sel);
        if (items || dkind == "list") {
          J base = items ? *items : dflt;
          J eff = item_list(&base, sel, dkind == "item" ? &dflt : nullptr);
          const J* v = item_value(eff, sel, rest);
          if (v) {
            Entry e;
            e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
            e.field = w.at("field"); e.path = path; e.list_kind = "item"; e.list_pointer = lptr;
            if (items) e.list_original = *items; else { e.list_absent = true; e.absent = absent_from(*o, lptr); }
            if (dkind == "list") { e.list_default = dflt; e.has_default = true; }
            if (dkind == "item") { e.item_template = dflt; e.has_template = true; }
            e.item_sel = sel; e.item_field = rest; e.original = to_val(v);
            const J* spec = o->get(content_of(res));
            sn.objects[res + "/" + e.ns + "/" + e.name] = spec ? *spec : J{};
            sn.entries.push_back(e);
            continue;
          }
        }
      }
      if (locs.empty()) { sn.refused.emplace_back(w.at("muscle_id"), "not set inside a list: no item to move it in; stays native"); continue; }
      Entry e;
      e.muscle_id = w.at("muscle_id"); e.resource = res; e.ns = meta(*o, "namespace"); e.name = meta(*o, "name");
      e.field = w.at("field"); e.path = path; e.pointer = locs[0].ptr; e.in_list = locs[0].in_list;
      e.original = to_val(locs[0].v);
      if (!locs[0].v && ekey.empty()) e.absent = absent_from(ov, e.pointer);
      if (wh.count("embed") && wh.at("embed") == "apf") {   // a suggested priority level: its annotation as it stands
        e.apf = true;
        const J* md = o->get("metadata"); const J* an = md ? md->get("annotations") : nullptr;
        const J* av = an ? an->get(APF_ANN) : nullptr;
        if (av && av->t == J::STR) { e.apf_absent = false; e.apf_orig = av->s; }
      }
      if (e.in_list && ekey.empty()) e.guard = guard_for(ov, e.pointer);
      if (!ekey.empty()) {
        e.embed_key = ekey;
        e.embed_pointer = e.pointer.substr(std::string("/data/" + ekey).size());
        const J* d = o->get("data");
        const J* tx = d ? d->get(ekey) : nullptr;
        if (tx && tx->t == J::STR) e.embed_text = tx->s; else e.embed_absent = true;
      }
      if (const std::string kk = wh.count("key") ? wh.at("key") : ""; kk.find('@') != std::string::npos) {
        set_restart(e, kk);                               // read at start only: its Deployment or DaemonSet restarted on it
        for (auto& dd : cl.items(e.restart_resource))
          if (meta(dd, "name") == e.restart_name && meta(dd, "namespace") == e.ns) {
            const J* sp = dd.get("spec");
            sn.objects[e.restart_resource + "/" + e.ns + "/" + e.restart_name] = sp ? *sp : J{};
          }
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
          ",\"list_container\":" + jstr(e.list_container) + ",\"list_unit\":" + jstr(e.list_unit) +
          (e.list_kind == "item" ? ",\"list_default\":" + (e.has_default ? dump(e.list_default) : std::string("null")) +
           ",\"item_template\":" + (e.has_template ? dump(e.item_template) : std::string("null")) +
           ",\"item_sel\":" + jstr(e.item_sel) + ",\"item_field\":" + jstr(e.item_field) : std::string()) +
          (e.list_kind == "yaml" || e.list_kind == "corefile" ? ",\"yaml_key\":" + jstr(e.yaml_key) + ",\"yaml_text\":" +
           (e.yaml_absent ? std::string("null") : jstr(e.yaml_text)) : std::string()) +
          (e.list_kind == "exec" ? ",\"exec_cli\":" + jstr(e.exec_cli) + ",\"exec_kind\":" + jstr(e.exec_kind) + ",\"exec_container\":" + jstr(e.exec_container)
                                 : std::string())) +
         (e.apf ? ",\"apf_annotation\":" + jstr(e.apf_absent ? NOT_SET : e.apf_orig) : std::string()) +
         (e.restart_name.empty() ? std::string() : ",\"restart\":{\"resource\":" + jstr(e.restart_resource) + ",\"namespace\":" +
          jstr(e.restart_ns) + ",\"name\":" + jstr(e.restart_name) + "}") + "}";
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
    e.list_unit = S("list_unit"); e.item_sel = S("item_sel"); e.item_field = S("item_field");
    e.yaml_key = S("yaml_key"); e.yaml_text = S("yaml_text");
    e.exec_cli = S("exec_cli"); e.exec_kind = S("exec_kind"); e.exec_container = S("exec_container");
    e.yaml_absent = (e.list_kind == "yaml" || e.list_kind == "corefile") && (!x.get("yaml_text") || x.get("yaml_text")->t != J::STR);
    if (const J* ap = x.get("apf_annotation"); ap && ap->t == J::STR) {
      e.apf = true;
      e.apf_absent = ap->s == NOT_SET;
      if (!e.apf_absent) e.apf_orig = ap->s;
    }
    if (const J* r = x.get("restart"); r && r->t == J::OBJ) {
      if (const J* rr = r->get("resource"); rr && rr->t == J::STR) e.restart_resource = rr->s;
      if (const J* rn = r->get("namespace")) e.restart_ns = rn->s;
      if (const J* rm = r->get("name")) e.restart_name = rm->s;
    }
    if (const J* d = x.get("list_default"); d && d->t == J::ARR) { e.list_default = *d; e.has_default = true; }
    if (const J* t = x.get("item_template"); t && t->t == J::OBJ) { e.item_template = *t; e.has_template = true; }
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
// the entry's object: fresh, read by its name; else from the kind's listing already read
const J* object_now(Cluster& cl, const Entry& e, bool fresh) {
  if (fresh) return cl.one(e.resource, e.ns, e.name);
  for (auto& o : cl.items(e.resource))
    if (meta(o, "name") == e.name && meta(o, "namespace") == e.ns) return &o;
  return nullptr;
}

std::pair<const J*, bool> list_now(Cluster& cl, const Entry& e, bool fresh = false) {
  const J* o = object_now(cl, e, fresh);
  if (!o) return {nullptr, false};
  auto [ci, c] = container_of(*o, e.list_container);
  if (!c) return {nullptr, false};
  return {c->get(e.list_pointer.substr(e.list_pointer.rfind('/') + 1)), true};
}

std::pair<const J*, bool> item_now(Cluster& cl, const Entry& e, bool fresh = false) {
  const J* o = object_now(cl, e, fresh);
  if (!o) return {nullptr, false};
  const J* items = at_ptr(*o, e.list_pointer);
  return {items && items->t == J::ARR ? items : nullptr, true};
}

std::vector<std::string> write_cmd(Cluster& cl, const Entry& e, bool cur_not_set, const Val& nv) {
  if (e.list_kind == "exec") {         // the server's own SET (a refusal exits non-zero and nothing changes)
    return cl.exec_cmd(e.ns, e.name, e.exec_container, exec_argv(e, "set", {list_text(nv, e.list_unit)}));
  }
  if (e.list_kind == "yaml") {         // the document read fresh, the one line set, written on condition it is unchanged
    cl.cache.erase(e.resource + "/" + e.ns + "/" + e.name);
    const auto& items = cl.items(e.resource, e.ns, e.name);
    std::string text, rv;
    if (!items.empty()) {
      const J* d = items[0].get("data"); const J* tx = d ? d->get(e.yaml_key) : nullptr;
      if (tx && tx->t == J::STR) text = tx->s;
      rv = meta(items[0], "resourceVersion");
    }
    auto nt = yaml_set_opt(text, yaml_keys(e.field), list_text(nv, e.list_unit));
    if (!nt)                           // changed since it was read so the setting no longer fits: a test that fails
      return cl.patch_cmd(e.resource, e.ns, e.name, "json", "[{\"op\":\"test\",\"path\":\"/metadata/resourceVersion\",\"value\":\"\"}]");
    std::string m = rv.empty() ? "" : "\"metadata\":{\"resourceVersion\":" + jstr(rv) + "},";
    return cl.patch_cmd(e.resource, e.ns, e.name, "merge", "{" + m + "\"data\":{" + jstr(e.yaml_key) + ":" + jstr(*nt) + "}}");
  }
  if (e.list_kind == "corefile") {     // the Corefile read fresh, the one word set, written on condition it is unchanged
    cl.cache.erase(e.resource + "/" + e.ns + "/" + e.name);
    const auto& items = cl.items(e.resource, e.ns, e.name);
    std::string text, rv;
    if (!items.empty()) {
      const J* d = items[0].get("data"); const J* tx = d ? d->get(e.yaml_key) : nullptr;
      if (tx && tx->t == J::STR) text = tx->s;
      rv = meta(items[0], "resourceVersion");
    }
    auto nt = corefile_set(text, e.field, list_text(nv, ""), CF_DEFAULTS);
    if (!nt)                           // changed since it was read so the setting no longer fits: a test that fails
      return cl.patch_cmd(e.resource, e.ns, e.name, "json", "[{\"op\":\"test\",\"path\":\"/metadata/resourceVersion\",\"value\":\"\"}]");
    std::string m = rv.empty() ? "" : "\"metadata\":{\"resourceVersion\":" + jstr(rv) + "},";
    return cl.patch_cmd(e.resource, e.ns, e.name, "merge", "{" + m + "\"data\":{" + jstr(e.yaml_key) + ":" + jstr(*nt) + "}}");
  }
  if (e.list_kind == "item") {         // the list read fresh (its default when absent), the one setting set
    auto [items, ok] = item_now(cl, e, true);      // the object read fresh by its name
    (void)ok;
    J base = items ? *items : e.list_default;
    J nl = item_set(item_list(&base, e.item_sel, e.has_template ? &e.item_template : nullptr), e.item_sel, e.item_field, nv);
    if (!items) return cl.patch_cmd(e.resource, e.ns, e.name, "merge", merge_doc(e.list_pointer, dump(nl)));
    return cl.patch_cmd(e.resource, e.ns, e.name, "json", list_patch(e.list_pointer, items, nl));
  }
  if (!e.list_kind.empty()) {          // the manager's list read fresh, the one item set, written on condition it is unchanged
    auto [items, ok] = list_now(cl, e, true);      // the object read fresh by its name
    (void)ok;
    J nl = list_set(list_kind_of(e.list_kind), items, e.field, list_text(nv, e.list_unit));
    return cl.patch_cmd(e.resource, e.ns, e.name, "json", list_patch(e.list_pointer, items, nl));
  }
  if (e.embed_key.empty()) {
    J arr = parse(patch_for(e.pointer, e.in_list, cur_not_set, nv, e.guard ? &e.guard->first : nullptr,
                            e.guard ? &e.guard->second : nullptr));
    const std::string f = "false";               // a priority level is never written without its keep-as-written annotation
    return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, e.apf ? with_apf((*arr.a)[1].s, &f) : (*arr.a)[1].s);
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
  if (e.list_kind == "exec") {         // the server's own SET at the snapshot's value
    return cl.exec_cmd(e.ns, e.name, e.exec_container, e.original.s == NOT_SET ? exec_argv(e, "unset") : exec_argv(e, "set", {e.original.s}));
  }
  if (e.list_kind == "yaml" || e.list_kind == "corefile")   // the configuration file or Corefile put back whole, as snapshotted
    return cl.patch_cmd(e.resource, e.ns, e.name, "merge", embed_handback(e.yaml_key, e.yaml_text, e.yaml_absent));
  if (e.list_kind == "item" && e.list_absent) {      // the list the write made, removed from its shallowest new part
    Val none; none.t = Val::NOTSET;
    J arr = parse(patch_for(e.absent.empty() ? e.list_pointer : e.absent, false, false, none, nullptr, nullptr));
    return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, (*arr.a)[1].s);
  }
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
  if (e.apf)                                           // the level's annotation back as it stood, in the same patch
    return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, with_apf((*arr.a)[1].s, e.apf_absent ? nullptr : &e.apf_orig));
  return cl.patch_cmd(e.resource, e.ns, e.name, (*arr.a)[0].s, (*arr.a)[1].s);
}

// a configuration-file setting's restart (value) or the restart's removal (nullptr); empty for any other setting
std::vector<std::string> restart_cmd(const Cluster& cl, const Entry& e, const std::string* value) {
  if (e.restart_name.empty()) return {};
  return cl.patch_cmd(e.restart_resource, e.restart_ns, e.restart_name, "merge", restart_patch(e.muscle_id, value));
}

// commissioning, before any write on a live system (tools/wire_v28.py commission): for each muscle, its first object's
// exact planned write (one step toward more capacity, else toward less) is sent to the API server as a server-side
// dry-run; the object, the field, the permission, the schema and the cluster's admission webhooks judge it and nothing
// is changed. A muscle passes only if every command of its write is accepted.
// the brain's ladder: the distinct values one wire takes from native outward, a tenth of its safe range a rung, ten rungs
// (tools/wire_v28.py ladder)
std::vector<Val> ladder_of(const Row& w, const Val& original, long long copies, const std::string& dir) {
  std::vector<Val> out;
  Val base;
  if (plan_move(w, original, copies, dir, 0.0, base).rfind("{\"value\":", 0) != 0) return out;
  // a step is the engine's own move (omni_controller/controller.py COMPASS_UP, COMPASS_DOWN): toward more capacity a tenth
  // of the safe range, toward less a fiftieth, each way out to the whole range (tools/wire_v28.py STEP, RUNGS)
  const bool more = dir == "more";
  const int rungs = more ? 10 : 50;
  const double stp = more ? 0.10 : 0.02;
  for (int r = 1; r <= rungs; ++r) {
    Val v;
    if (plan_move(w, original, copies, dir, r * stp, v).rfind("{\"value\":", 0) != 0) break;
    if (same_val(v, original) || same_val(v, base) || (!out.empty() && same_val(v, out.back()))) continue;
    out.push_back(v);
  }
  return out;
}

struct Tried { std::string dir, result, why; Val to; };
struct Commission { std::string id, obj, field, result, why; Val from; std::vector<Tried> tried; std::vector<std::string> barred; };

std::string refusal_text(const std::string& err, const std::string& so) {
  std::string t = !err.empty() ? err : so;
  size_t b0 = t.find_first_not_of(" \t\r\n"), b1 = t.find_last_not_of(" \t\r\n");
  t = b0 == std::string::npos ? "" : t.substr(b0, b1 - b0 + 1);
  if (t.empty()) return "refused";
  size_t nl = t.rfind('\n');
  return (nl == std::string::npos ? t : t.substr(nl + 1)).substr(0, 300);
}

// commissioning, before any write on a live system (tools/wire_v28.py commission): for each muscle and each direction,
// its first object's first write (the brain's first rung that way) as a server-side dry-run; a refused direction is
// barred, a muscle refused both ways left native, nothing changed
std::vector<Commission> commission(Cluster& cl, const Snapshot& sn, const std::vector<Row>& wires, double step) {
  (void)step;
  std::map<std::string, Row> wmap;
  for (auto& w : wires) wmap[w.at("muscle_id")] = w;
  std::set<std::string> seen;
  std::vector<Commission> out;
  for (auto& e : sn.entries) {
    if (seen.count(e.muscle_id)) continue;
    seen.insert(e.muscle_id);
    Commission c;
    c.id = e.muscle_id; c.obj = e.ns + "/" + e.name; c.field = e.field; c.from = e.original;
    for (const char* d : {"more", "less"}) {
      auto rungs = ladder_of(wmap[e.muscle_id], e.original, sn.copies, d);
      if (rungs.empty()) continue;
      Tried t; t.dir = d; t.to = rungs[0];
      const bool cur_not_set = e.original.t == Val::STR && e.original.s == NOT_SET;
      std::vector<std::vector<std::string>> cmds;
      if (e.list_kind == "exec") {      // a live command has no dry-run: the channel and the setting read through it
        exec_read(cl, e, t.why);        // (permission, pod, server); the value is inside the maker's limits
      } else {
        cmds.push_back(write_cmd(cl, e, cur_not_set, t.to));
        const std::string vt = list_text(t.to, e.list_unit);
        if (auto r = restart_cmd(cl, e, &vt); !r.empty()) cmds.push_back(r);
      }
      for (auto cmd : cmds) {
        cmd.push_back("--dry-run=server");
        int rc = 0;
        std::string err;
        std::string so = run(cmd, rc, &err);
        if (rc != 0) { t.why = refusal_text(err, so); break; }
      }
      t.result = t.why.empty() ? "passed" : "refused";
      c.tried.push_back(t);
    }
    std::vector<std::string> ok, bad;
    std::string first_why;
    for (auto& t : c.tried) {
      if (t.result == "passed") ok.push_back(t.dir);
      else { if (bad.empty()) first_why = t.why; bad.push_back(t.dir); }
    }
    if (c.tried.empty()) { c.result = "read only"; c.why = "no rung either way"; }
    else if (ok.empty()) { c.result = "refused"; c.why = first_why; }
    else if (!bad.empty()) { c.result = "passed"; c.barred = bad; c.why = "toward " + bad[0] + " refused: " + first_why; }
    else c.result = "passed";
    out.push_back(c);
  }
  return out;
}

// a commissioning's refused muscles taken out of the snapshot, each entry left native with the server's own words
int apply_commission(Snapshot& sn, const std::vector<Commission>& recs) {
  std::map<std::string, std::string> refused;
  for (auto& c : recs) if (c.result == "refused") refused[c.id] = c.why;
  std::vector<Entry> keep;
  for (auto& e : sn.entries) {
    auto it = refused.find(e.muscle_id);
    if (it == refused.end()) keep.push_back(e);
    else sn.refused.emplace_back(e.muscle_id, "commissioning: the API server refused its write (" + it->second + ")");
  }
  sn.entries = keep;
  return static_cast<int>(refused.size());
}

void write_commission(const std::vector<Commission>& recs, const std::string& path) {
  std::string o = "[";
  for (size_t k = 0; k < recs.size(); ++k) {
    auto& c = recs[k];
    std::string dirs = "{";
    for (size_t i = 0; i < c.tried.size(); ++i) {
      auto& t = c.tried[i];
      dirs += std::string(i ? "," : "") + jstr(t.dir) + ":{\"to\":" + json(t.to) + ",\"result\":" + jstr(t.result) +
              (t.why.empty() ? std::string() : ",\"why\":" + jstr(t.why)) + "}";
    }
    o += std::string(k ? "," : "") + "\n {\"muscle_id\":" + jstr(c.id) + ",\"object\":" + jstr(c.obj) + ",\"field\":" +
         jstr(c.field) + ",\"from\":" + json(c.from) + ",\"directions\":" + dirs + "},\"result\":" + jstr(c.result) +
         (c.why.empty() ? std::string() : ",\"why\":" + jstr(c.why)) + "}";
  }
  std::ofstream(path) << o << "\n]\n";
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
    if (e.list_kind == "yaml") {
      cl.cache.erase(e.resource + "/" + e.ns + "/" + e.name);
      const auto& its = cl.items(e.resource, e.ns, e.name);
      std::string text;
      if (!its.empty()) { const J* d = its[0].get("data"); const J* tx = d ? d->get(e.yaml_key) : nullptr; if (tx && tx->t == J::STR) text = tx->s; }
      if (auto g = yaml_get(text, yaml_keys(e.field))) now.s = *g;
      if (!same_val(now, e.original)) ++settings;
      continue;
    }
    if (e.list_kind == "exec") {
      std::string why;
      if (auto v = exec_read(cl, e, why)) now.s = *v;
      if (!same_val(now, e.original)) ++settings;
      continue;
    }
    if (e.list_kind == "corefile") {
      cl.cache.erase(e.resource + "/" + e.ns + "/" + e.name);
      const auto& its = cl.items(e.resource, e.ns, e.name);
      std::string text;
      if (!its.empty()) { const J* d = its[0].get("data"); const J* tx = d ? d->get(e.yaml_key) : nullptr; if (tx && tx->t == J::STR) text = tx->s; }
      if (auto g = corefile_get(text, e.field, CF_DEFAULTS)) now.s = *g;
      if (!same_val(now, e.original)) ++settings;
      continue;
    }
    if (e.list_kind == "item") {
      auto [items, ok] = item_now(cl, e);
      if (ok) {
        J base = items ? *items : e.list_default;
        J eff = item_list(&base, e.item_sel, e.has_template ? &e.item_template : nullptr);
        if (const J* v = item_value(eff, e.item_sel, e.item_field)) now = to_val(v);
      }
      if (!same_val(now, e.original)) ++settings;
      continue;
    }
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

// the hand-back proved: read again at once and, while anything differs, every 5 s for up to 30 s (a native manager may
// still be answering the hand-back itself: Kueue suspends and re-admits a RayCluster whose groups changed size);
// {settings, specs} not back at the first read, then once settled (tools/wire_v28.py settled)
struct Settled { int first_set = 0, first_spec = 0, set = 0, spec = 0; };
Settled settled(Cluster& cl, const Snapshot& sn) {
  Settled r;
  std::tie(r.first_set, r.first_spec) = reread(cl, sn);
  r.set = r.first_set; r.spec = r.first_spec;
  auto end = std::chrono::steady_clock::now() + std::chrono::seconds(30);
  while (r.set + r.spec > 0 && std::chrono::steady_clock::now() < end) {
    std::this_thread::sleep_for(std::chrono::seconds(5));
    std::tie(r.set, r.spec) = reread(cl, sn);
  }
  return r;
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
      s.o->emplace_back("pods", int_j(r["pods"].empty() ? 0 : static_cast<long long>(std::stod(r["pods"]))));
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
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  std::string wires_path = "v28/wires_v28.csv", managers = "keda,kueue", mode = "watch", direction = "more",
              state = std::string(std::getenv("HOME") ? std::getenv("HOME") : "/tmp") + "/.omni-v28-cpp",
              kubectl = "kubectl", handback_path, feed_dir, params_json = "{}", mode_file;
  double until_s = INFINITY, stale_s = 60.0, rediscover_s = 300.0;
  bool from_start = false;
  std::string embed_test, joint_test, holds_test, organs = "on", guard_on = "on", arm_key, arm_token_file, cluster_name = "omni", sensed_dir;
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
    else if (a == "--joint-test") joint_test = next();
    else if (a == "--holds-test") holds_test = next();
    else if (a == "--organs") organs = next();
    else if (a == "--guard") guard_on = next(); else if (a == "--arm-key") arm_key = next();
    else if (a == "--arm-token-file") arm_token_file = next(); else if (a == "--cluster") cluster_name = next();
    else if (a == "--sensed") sensed_dir = next();     // the wires self-wiring sensed on this body (tools/selfwire_v28.py)
    else { std::cerr << "omni_wire: unknown argument " << a << "\n"; return 2; }
  }
  if (from_start && mode == "govern") {
    std::cerr << "omni_wire: --from-start replays readings already taken: govern-watch only\n";
    return 2;
  }
  if (!holds_test.empty()) {   // the twins' test of the organ's grant, object by object (tests/test_stamp25_v28.py)
    std::ifstream in(holds_test); std::stringstream ss; ss << in.rdbuf();
    J cases = parse(ss.str());
    auto rows_of = [](const J* a) {
      std::vector<Row> out;
      if (a && a->t == J::ARR)
        for (auto& r : *a->a) {
          Row m;
          for (auto& [k, v] : *r.o) m[k] = v.t == J::STR ? v.s : dump(v);
          out.push_back(m);
        }
      return out;
    };
    for (auto& cs : *cases.a) {
      OBJECT_ROWS = rows_of(cs.get("objects_rows"));
      std::vector<Row> rows = rows_of(cs.get("rows"));
      build_claims(rows);
      ORGAN_HOLDS.clear();
      const J* on = cs.get("organs");
      if (on && on->t == J::STR && on->s == "on")
        if (const J* g = cs.get("grant"); g && g->t == J::ARR)
          for (auto& x : *g->a) ORGAN_HOLDS.insert(x.s);
      Cluster cl{"/bin/false", {}};
      if (const J* it = cs.get("items"); it && it->t == J::OBJ)
        for (auto& [res, arr] : *it->o) cl.cache[res] = *arr.a;
      Snapshot sn = take(cl, rows);
      std::string o = "{\"entries\":[";
      for (size_t k = 0; k < sn.entries.size(); ++k) {
        const Entry& e = sn.entries[k];
        o += (k ? "," : "") + std::string("[") + jstr(e.muscle_id) + "," + jstr(e.ns) + "," + jstr(e.name) + "," +
             jstr(e.field) + "]";
      }
      o += "],\"refused\":[";
      for (size_t k = 0; k < sn.refused.size(); ++k)
        o += (k ? "," : "") + std::string("[") + jstr(sn.refused[k].first) + "," + jstr(sn.refused[k].second) + "]";
      std::cout << o << "]}\n";
    }
    return 0;
  }
  if (!joint_test.empty()) {   // the twins' test of the joint wires (tests/test_stamp21_v28.py): one case a line out
    std::ifstream in(joint_test); std::stringstream ss; ss << in.rdbuf();
    J cases = parse(ss.str());
    for (auto& cs : *cases.a) {
      auto S = [&](const char* k) { const J* v = cs.get(k); return v && v->t == J::STR ? v->s : std::string(); };
      std::vector<std::string> signed_list;
      if (const J* ms = cs.get("muscles"); ms && ms->t == J::ARR) for (auto& x : *ms->a) if (x.t == J::STR) signed_list.push_back(x.s);
      std::sort(signed_list.begin(), signed_list.end());
      std::string joined;
      for (auto& m : signed_list) joined += (joined.empty() ? "" : ",") + m;
      std::vector<Joint> jg;
      const std::string problem = parse_joint(cs.get("joint"), signed_list, jg);
      const J* na = cs.get("not_after");
      const J* cv = cs.get("covered");
      std::vector<std::string> og;
      const std::string oproblem = parse_organs(cs.get("organs"), cv && cv->t == J::BOOL && cv->b, og);
      const std::string text = sensed_text(S("cluster"), na ? na->i : 0, S("sha"), joined, jg) +
                               (og.empty() ? std::string() : ":organs:" + organs_text(og));
      std::vector<std::string> order;
      std::map<std::string, std::vector<size_t>> eo;
      std::vector<std::vector<Val>> more, less;
      std::vector<Val> originals;
      const J* es = cs.get("entries");
      for (size_t k = 0; es && k < es->a->size(); ++k) {
        const J& e = (*es->a)[k];
        const std::string id = e.get("muscle_id")->s;
        if (!eo.count(id)) order.push_back(id);
        eo[id].push_back(k);
        originals.push_back(to_val(e.get("original")));
        std::vector<Val> lm, ll;
        for (auto& x : *e.get("more")->a) lm.push_back(to_val(&x));
        for (auto& x : *e.get("less")->a) ll.push_back(to_val(&x));
        more.push_back(lm); less.push_back(ll);
      }
      std::map<std::string, Joint> joint;
      std::map<size_t, bool> swapped;
      if (problem.empty()) join_joints(order, eo, more, less, originals, jg, joint, swapped);
      std::string o = "{\"problem\":" + jstr(problem) + ",\"organ_problem\":" + jstr(oproblem) + ",\"text\":" + jstr(text) + ",\"order\":[";
      for (size_t i = 0; i < order.size(); ++i) o += (i ? "," : "") + jstr(order[i]);
      o += "],\"joint\":{";
      bool first = true;
      for (auto& [gid, g] : joint) {
        o += std::string(first ? "" : ",") + jstr(gid) + ":[";
        for (size_t i = 0; i < g.size(); ++i) o += (i ? "," : "") + std::string("[") + jstr(g[i].first) + "," + std::to_string(g[i].second) + "]";
        o += "]";
        first = false;
      }
      o += "},\"more\":[";
      for (size_t k = 0; k < more.size(); ++k) {
        o += std::string(k ? "," : "") + "[";
        for (size_t i = 0; i < more[k].size(); ++i) o += (i ? "," : "") + jstr(py_str(more[k][i]));
        o += "]";
      }
      o += "],\"less\":[";
      for (size_t k = 0; k < less.size(); ++k) {
        o += std::string(k ? "," : "") + "[";
        for (size_t i = 0; i < less[k].size(); ++i) o += (i ? "," : "") + jstr(py_str(less[k][i]));
        o += "]";
      }
      std::cout << o << "]}\n";
    }
    return 0;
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
    for (auto& e : sn.entries) {
      auto c = handback_cmd(cl, e); if (std::find(cmds.begin(), cmds.end(), c) == cmds.end()) cmds.push_back(c);
      auto r = restart_cmd(cl, e, nullptr); if (!r.empty() && std::find(cmds.begin(), cmds.end(), r) == cmds.end()) cmds.push_back(r);
    }
    int bad = run_cmds(cmds);
    auto [ns, nspec] = reread(cl, sn);
    std::cout << "handback: " << sn.entries.size() << " settings, " << bad << " writes refused (a removal of a field never "
              << "written is refused and is already back), " << ns + nspec << " not back\n";
    return ns + nspec ? 1 : 0;
  }
  for (size_t at = 1; at <= state.size(); ++at)          // the state directory and every missing parent (mkdir -p)
    if (at == state.size() || state[at] == '/') mkdir(state.substr(0, at).c_str(), 0755);
  omninotice::announce("omni_wire", state);               // the owners' notice on the log and in STATE/NOTICE.txt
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
    if (!sensed_dir.empty()) want.insert("sensed");      // and the wires self-wiring sensed on this body, if signed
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
  for (auto& r : read_csv(objects_path.substr(0, objects_path.size() - std::string("wire_objects_v28.csv").size()) + "wire_needs_v28.csv"))
    NEEDS[r.at("muscle_id")].push_back(r.at("needs"));
  for (auto& r : read_csv(objects_path.substr(0, objects_path.size() - std::string("wire_objects_v28.csv").size()) + "corefile_defaults_v28.csv"))
    CF_DEFAULTS[r.at("field")] = r.at("default");
  for (auto& r : read_csv(objects_path.substr(0, objects_path.size() - std::string("wire_objects_v28.csv").size()) + "list_defaults_v28.csv"))
    DEFAULT_ROWS.push_back(r);
  if (OBJECT_ROWS.empty()) { std::cerr << "omni_wire: no object table at " << objects_path << "\n"; return 2; }
  if (!sensed_dir.empty()) {                // the wires and objects self-wiring sensed, beside the release's sealed tables
    for (auto& r : read_csv(sensed_dir + "/SENSED_OBJECTS.csv")) OBJECT_ROWS.push_back(r);
    auto sensed_rows = read_csv(sensed_dir + "/SENSED_WIRES.csv");
    all_rows.insert(all_rows.end(), sensed_rows.begin(), sensed_rows.end());
  }
  // a knob the wires table gives to one of the engine's proven governors (its column engine_wire_today, "yes (omni-v27
  // replicas wire)" or "yes (omni-v27 chip wire)") is that governor's, run unchanged as an organ (omni_v28/organs.py, the
  // same code as the Python governor's), never this brain's
  auto organ_of = [&](Row& w) {
    const std::string& t = w["engine_wire_today"];
    return organs == "on" && (t.rfind("yes (omni-v27 replicas wire)", 0) == 0 || t.rfind("yes (omni-v27 chip wire)", 0) == 0);
  };
  // a sensed wire is governed only where the operator signed it (tools/selfwire_v28.py signed_muscles, word for word): the
  // signature checked with the arming key, the sensed tables byte for byte as signed, this cluster, in date. In a mode
  // that can write, now or after the live switch turns it to AUTO (auto, govern, govern-watch), an unsigned one never
  // enters the governed set, at the start or at any re-wiring; watch, recommend and commission read them all
  const bool may_write = mode == "auto" || mode == "govern" || mode == "govern-watch";
  std::set<std::string> sensed_ok;
  std::vector<Joint> sensed_joint;         // the pairs among them proven to help only together: each moved as one muscle
  std::vector<std::string> sensed_organs;  // the autoscalers signed to the six-state organ (the twenty-fourth stamp)
  std::string sensed_why;
  size_t sensed_all = 0;
  for (auto& w : all_rows) if (w["group"] == "sensed setting") ++sensed_all;
  if (may_write && sensed_all) {
    auto slurp = [](const std::string& path) { std::ifstream f(path, std::ios::binary); std::stringstream ss; ss << f.rdbuf(); return ss.str(); };
    if (arm_key.empty()) {
      sensed_why = "no arming key given: the sensed wires are watched, never written";
    } else if (!std::ifstream(sensed_dir + "/SENSED_SIGNED.json").good()) {
      sensed_why = "no signature: the sensed wires are watched, never written";
    } else {
      std::string key = guard::strip(slurp(arm_key));
      J sg = parse(slurp(sensed_dir + "/SENSED_SIGNED.json"));
      const J* c = sg.get("cluster"); const J* na = sg.get("not_after"); const J* sh = sg.get("tables_sha256");
      const J* ms = sg.get("muscles"); const J* mc = sg.get("mac");
      long long not_after = na ? (na->t == J::INT ? na->i : static_cast<long long>(na->d)) : 0;
      std::string tables = std::string("SENSED_WIRES.csv") + '\0' + slurp(sensed_dir + "/SENSED_WIRES.csv") + '\0' +
                           "SENSED_OBJECTS.csv" + '\0' + slurp(sensed_dir + "/SENSED_OBJECTS.csv") + '\0';
      std::vector<std::string> signed_list;
      if (ms && ms->t == J::ARR) for (auto& x : *ms->a) if (x.t == J::STR) signed_list.push_back(x.s);
      std::sort(signed_list.begin(), signed_list.end());
      std::string joined;
      for (auto& m : signed_list) joined += (joined.empty() ? "" : ",") + m;
      std::vector<Joint> jg;
      const std::string jproblem = parse_joint(sg.get("joint"), signed_list, jg);
      bool covered = false;                  // a signed floor or ceiling of copies the organ would take over
      {
        std::set<std::string> sl(signed_list.begin(), signed_list.end());
        for (auto& w : all_rows)
          if (w["group"] == "sensed setting" && sl.count(w["muscle_id"]) && w["object"] == ORGAN_HPA_TYPE && organ_field(w["field"]))
            covered = true;
      }
      std::vector<std::string> og;
      const std::string oproblem = parse_organs(sg.get("organs"), covered, og);
      const std::string stext = sensed_text(cluster_name, not_after, sh && sh->t == J::STR ? sh->s : std::string(), joined, jg) +
                                (og.empty() ? std::string() : ":organs:" + organs_text(og));
      if (!c || c->t != J::STR || c->s != cluster_name) sensed_why = "signed for another cluster (" + (c && c->t == J::STR ? c->s : std::string()) + ")";
      else if (static_cast<double>(std::time(nullptr)) > static_cast<double>(not_after)) sensed_why = "the signature has expired";
      else if (!sh || sh->t != J::STR || sh->s != sha256_hex(tables)) sensed_why = "the sensed tables differ from what was signed";
      else if (!jproblem.empty()) sensed_why = jproblem;
      else if (!oproblem.empty()) sensed_why = oproblem;
      else if (!mc || mc->t != J::STR || key.size() < 32 || !guard::same_digest(guard::hmac_hex(key, stext), mc->s))
        sensed_why = "the signature does not verify with the arming key";
      else { sensed_ok.insert(signed_list.begin(), signed_list.end()); sensed_joint = jg; sensed_organs = og; }
    }
    size_t n_ok = 0;
    for (auto& w : all_rows) if (w["group"] == "sensed setting" && sensed_ok.count(w["muscle_id"])) ++n_ok;
    if (n_ok < sensed_all)
      std::cout << "sensed wires: " << n_ok << " signed and written, " << sensed_all - n_ok << " watched only"
                << (sensed_why.empty() ? std::string(" (not among those signed)") : " (" + sensed_why + ")") << std::endl;
  }
  build_claims(all_rows);
  // an autoscaler signed to the six-state organ (omni_v28/organs.py, tools/wire_v28.py organ_holds): with the organs on,
  // the signed floor and ceiling of copies are the organ's on that autoscaler, object by object, claimed as a wire that
  // names its object claims it; the same wire stays the ladder brain's on every autoscaler outside the grant (the
  // twenty-fifth stamp: the twenty-fourth took it from the brain on all of them, and those were left unwired)
  const bool organ_granted = organs == "on" && !sensed_organs.empty();
  ORGAN_HOLDS.clear();
  if (organ_granted) ORGAN_HOLDS.insert(sensed_organs.begin(), sensed_organs.end());
  auto chosen = [&](Row& w, const std::set<std::string>& ms) {
    if (w["group"] == "sensed setting")
      return ms.count("sensed") && where(w) && (!may_write || sensed_ok.count(w["muscle_id"]));
    std::string key = w["group"] == "manager setting" ? w["body"] : (w["object"] == "HorizontalPodAutoscaler" ? "hpa" : "keda");
    if (w["object"].rfind("HorizontalPodAutoscaler", 0) == 0) key = "hpa";   // every wire on the HPA objects: the pod scaler's
    return ms.count(key) > 0 && where(w);
  };
  auto wires_for = [&](const std::set<std::string>& ms) {
    std::vector<Row> out;
    for (auto& w : all_rows)
      if (!organ_of(w) && chosen(w, ms)) out.push_back(w);
    return out;
  };
  // the organs have knobs among the managers wired (the Python: omni_v28/organs.py split of the same wires)
  auto organs_wired = [&](const std::set<std::string>& ms) {
    if (organ_granted && ms.count("sensed")) return true;
    for (auto& w : all_rows)
      if (organ_of(w) && w["group"] != "sensed setting" && chosen(w, ms)) return true;
    return false;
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
  if (mode == "commission") {
    auto recs = commission(cl, sn, wires, step);
    write_commission(recs, state + "/commission.json");
    int np = 0, nr = 0, no = 0;
    for (auto& c : recs) {
      std::cout << "  " << c.id << " " << c.obj << " " << c.field << ": " << c.result << (c.why.empty() ? "" : " (" + c.why + ")")
                << "\n";
      if (c.result == "passed") ++np; else if (c.result == "refused") ++nr; else ++no;
    }
    std::cout << "commission: " << recs.size() << " muscles, " << np << " passed, " << nr << " refused, " << no
              << " read only; nothing written\n";
    return 0;
  }

  std::map<std::string, Row> wmap;
  for (auto& w : wires) wmap[w["muscle_id"]] = w;
  std::vector<Val> current;
  for (auto& e : sn.entries) current.push_back(e.original);
  std::string lo_json, hi_json;
  auto plan = [&](size_t i, Val& nv, std::string& lo, std::string& hi) -> bool {
    std::string out = plan_move(wmap[sn.entries[i].muscle_id], current[i], sn.copies, direction, step, nv);
    if (out.rfind("{\"value\":", 0) != 0) return false;
    // at the end of its range: the step is the present number written again ("0.0" as "0"), which would restart a
    // server that reads it at launch for nothing (the governor's ladders drop it the same way)
    Val b0;
    if (plan_move(wmap[sn.entries[i].muscle_id], current[i], sn.copies, direction, 0.0, b0).rfind("{\"value\":", 0) == 0 &&
        same_val(nv, b0))
      return false;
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
    Settled st = settled(cl, sn);
    const int nset = st.set, nspec = st.spec;
    std::ofstream(state + "/handback.json") << "{\"why\":" << jstr(why) << ",\"settings\":" << sn.entries.size()
        << ",\"written\":" << touched.size() << ",\"hand-back commands\":" << restore.size() << ",\"failed_writes\":" << bad
        << ",\"settings_not_back\":" << nset << ",\"specs_not_back\":" << nspec
        << ",\"at_first_read\":{\"settings_not_back\":" << st.first_set << ",\"specs_not_back\":" << st.first_spec << "}}\n";
    std::cout << "handback (" << why << "): " << sn.entries.size() << " settings, " << touched.size() << " written, "
              << bad << " failed writes, " << nset + nspec << " not back" << std::endl;
    if (writing) omniagent::master::unregister();
  };
  auto record = [&](size_t i) -> bool {
    if (touched.count(i)) return true;
    auto c = handback_cmd(cl, sn.entries[i]);
    if (std::find(restore.begin(), restore.end(), c) == restore.end()) restore.push_back(c);
    if (auto r = restart_cmd(cl, sn.entries[i], nullptr); !r.empty()) {   // the restart's removal recorded too, last
      if (std::find(restore.begin(), restore.end(), r) == restore.end()) restore.push_back(r);
      c = r;
    }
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
    std::map<std::string, Joint> joint;      // a joint muscle and its wires (the twenty-first stamp)
    std::map<size_t, bool> swapped;          // a setting whose ladders a joint turned around
    std::vector<brain::Muscle> muscles;
    bool organ_gate = false;                  // the organs write only while the brain keeps their switch on
    J pj = parse(params_json);
    try {
      brain::params_from(&pj);             // a locked number of the rule set to another value: refused before any write
    } catch (const std::exception& e) {
      std::cerr << e.what() << std::endl;
      return 2;
    }
    std::unique_ptr<brain::Brain> b;
    std::map<std::string, long> counts;
    std::map<std::string, std::set<std::string>> barred;    // a direction the API server refused: never stepped
    auto ladder = [&](size_t k, const std::string& dir) {
      const Entry& e = sn.entries[k];
      auto it = barred.find(e.muscle_id);
      if (it != barred.end() && it->second.count(dir)) return std::vector<Val>{};
      return ladder_of(wmap[e.muscle_id], e.original, sn.copies, dir);
    };
    // a fresh snapshot, the muscles and their ladders, a new brain: at the start and each time governing resumes
    // commissioning before any write (tools/govern_v28.py fresh): refused muscles left native, never written
    std::set<std::string> commissioned;
    struct GuardState { guard::Limits limits; guard::Chain chain; double armed_until; };
    std::unique_ptr<GuardState> gd;
    std::map<std::string, int> depth_now;
    auto now_s = []() { return std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count(); };
    auto commission_now = [&]() {
      auto recs = commission(cl, sn, wires, step);
      barred.clear();
      for (auto& c : recs) for (auto& d : c.barred) barred[c.id].insert(d);
      commissioned.clear();
      for (auto& c : recs) if (c.result == "passed") commissioned.insert(c.id);
      write_commission(recs, state + "/commission.json");
      int np = 0;
      for (auto& c : recs) if (c.result == "passed") ++np;
      int nr = apply_commission(sn, recs);
      std::cout << "commission: " << recs.size() << " muscles, " << np << " passed, " << nr << " refused and left native"
                << std::endl;
    };
    auto fresh = [&](bool retake) {
      if (retake) {
        cl.cache.clear();
        sn = take(cl, wires);
        commission_now();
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
      // the joint wires (tools/govern_v28.py join, the same): each signed pair proven to help only together becomes one
      // muscle in the place of its two; one step moves every setting of both, each the way it moved in the trial that
      // proved the pair (a ladder turned around where that way is its "less"); a pair with a wire not governed here, or
      // whose ladders read no order, stays two single muscles
      {
        std::vector<Val> originals;
        for (auto& e : sn.entries) originals.push_back(e.original);
        join_joints(order, entries_of, lad_more, lad_less, originals, sensed_joint, joint, swapped);
      }
      std::string mj = "[";
      for (auto& id : order) {
        brain::Muscle m;
        m.id = id;
        std::string jj;
        if (auto jt = joint.find(id); jt != joint.end()) {
          std::set<std::string> parts;
          for (auto& md : jt->second) {
            const Row& w = wmap[md.first];
            parts.insert(w.at("group") == "scaled service" ? w.at("body").substr(0, w.at("body").find("-NNN/")) : brain::BODY);
            jj += std::string(jj.empty() ? "" : ",") + "[" + jstr(md.first) + "," + std::to_string(md.second) + "]";
          }
          m.part = parts.size() == 1 ? *parts.begin() : brain::BODY;
          const Row& w0 = wmap[jt->second.front().first];
          if (auto sw = w0.find("software"); sw != w0.end()) m.silo = sw->second;
          bool first = true;
          for (size_t k : entries_of[id]) {             // every step moves every setting: the shortest ladder bounds it
            m.max_more = first ? static_cast<int>(lad_more[k].size()) : std::min(m.max_more, static_cast<int>(lad_more[k].size()));
            m.max_less = first ? static_cast<int>(lad_less[k].size()) : std::min(m.max_less, static_cast<int>(lad_less[k].size()));
            first = false;
          }
        } else {
          const Row& w = wmap[id];
          m.part = w.at("group") == "scaled service" ? w.at("body").substr(0, w.at("body").find("-NNN/")) : brain::BODY;
          if (auto sw = w.find("software"); sw != w.end()) m.silo = sw->second;   // the silo: the software the wire belongs to (eleventh stamp, the two layers)
          for (size_t k : entries_of[id]) {
            m.max_more = std::max(m.max_more, static_cast<int>(lad_more[k].size()));
            m.max_less = std::max(m.max_less, static_cast<int>(lad_less[k].size()));
          }
        }
        mj += std::string(muscles.empty() ? "" : ",") + "{\"id\":" + jstr(m.id) + ",\"part\":" + jstr(m.part) + ",\"silo\":" + jstr(m.silo) +
              (jj.empty() ? std::string() : ",\"joint\":[" + jj + "]") +
              ",\"max_more\":" + std::to_string(m.max_more) + ",\"max_less\":" + std::to_string(m.max_less) + "}";
        muscles.push_back(m);
      }
      // the organs' switch (sixteenth stamp): the engine's proven governors write only while the brain keeps this muscle
      // at one step toward more, tried A/B/A and judged on the body's cost like any wire (tools/govern_v28.py ORGANS)
      if (organs_wired(want)) {
        brain::Muscle m;
        m.id = ORGANS; m.part = brain::BODY; m.silo = ORGANS; m.max_more = 1; m.max_less = 0;
        mj += std::string(muscles.empty() ? "" : ",") + "{\"id\":" + jstr(m.id) + ",\"part\":" + jstr(m.part) + ",\"silo\":" +
              jstr(m.silo) + ",\"max_more\":1,\"max_less\":0}";
        muscles.push_back(m);
      }
      organ_gate = false;
      std::ofstream(state + "/muscles.json") << mj << "]\n";
      current.clear();
      for (auto& e : sn.entries) current.push_back(e.original);
      b = std::make_unique<brain::Brain>(muscles, brain::params_from(&pj));
    };
    commission_now();
    write_snapshot(sn, state + "/snapshot.json");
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
      if (id == ORGANS) {                     // the organs' switch: no setting of its own; the loop turns the organs to it
        wlog << "{\"t\":" << brain::fnum(t) << ",\"muscle_id\":" << jstr(id) << ",\"depth\":" << depth
             << ",\"object\":\"the organs\",\"from\":" << (organ_gate ? "true" : "false") << ",\"to\":"
             << (depth > 0 ? "true" : "false") << ",\"ok\":true,\"error\":\"\"}\n";
        wlog.flush();
        organ_gate = depth > 0;
        depth_now[id] = depth;
        counts[depth > 0 ? "organs on" : "organs off"] += 1;
        return;
      }
      // the guard (cpp/v28/guard.hpp): a move away from native is checked again on its own, apart from the brain, before
      // anything is sent; a move toward native, the safe direction, never waits on it
      // a joint muscle: each of its wires checked as its own (its value, range, commissioning and bars; each write counted
      // toward the writes a minute), the joint one muscle away from native; every one must pass or nothing is sent
      std::vector<std::string> members;
      if (auto jt = joint.find(id); jt != joint.end()) for (auto& md : jt->second) members.push_back(md.first);
      else members.push_back(id);
      if (gd) {
        if (std::abs(depth) > std::abs(depth_now[id])) {
          const auto times0 = gd->limits.times;
          const auto off0 = gd->limits.off;
          for (auto& mid : members) {
            const size_t k0 = entries_of[mid][0];
            Val tv = target(k0, depth);
            std::string vt = tv.t == Val::STR ? tv.s : json(tv);
            std::set<std::string> bars = barred.count(mid) ? barred[mid] : std::set<std::string>{};
            if (swapped.count(k0) && swapped[k0]) {   // its ladders turned around in the joint: so are their bars
              std::set<std::string> turned;
              for (auto& x : bars) turned.insert(x == "more" ? "less" : "more");
              bars = turned;
            }
            std::string why = gd->limits.check(now_s(), id, depth, vt, wmap[mid]["low"], wmap[mid]["high"],
                                               commissioned.count(mid) > 0, bars);
            if (!why.empty()) {
              gd->limits.times = times0;           // a wire of the joint passed before this one: its count undone
              gd->limits.off = off0;
              counts["guard refused"] += 1;
              gd->chain.append("\"t\":" + brain::fnum(t) + ",\"refused\":" + jstr(id) + ",\"depth\":" + std::to_string(depth) +
                               ",\"why\":" + jstr(why) + (mid != id ? ",\"wire\":" + jstr(mid) : std::string()));
              return;
            }
          }
        } else if (depth == 0) {
          gd->limits.off.erase(id);
        }
      }
      depth_now[id] = depth;
      int n_ok = 0, n_all = 0;
      for (size_t k : entries_of[id]) {
        const Entry& e = sn.entries[k];
        Val nv = target(k, depth);
        if (same_val(nv, current[k])) continue;
        const Val before = current[k];
        bool ok = false;
        std::string err = "hand-back not recorded on disk; not written";
        if (record(k)) {
          std::vector<std::string> cmd, rcmd;
          if (depth == 0) {
            cmd = handback_cmd(cl, e);
            rcmd = restart_cmd(cl, e, nullptr);
          } else {
            bool cur_not_set = current[k].t == Val::STR && current[k].s == NOT_SET;
            cmd = write_cmd(cl, e, cur_not_set, nv);
            const std::string vt = list_text(nv, e.list_unit);
            rcmd = restart_cmd(cl, e, &vt);
          }
          int rc = 0;
          err.clear();
          run(cmd, rc, &err);
          if (rc == 0 && !rcmd.empty()) run(rcmd, rc, &err);   // the manager restarted on its new file
          ok = rc == 0;
          if (ok) current[k] = nv;
          else if (depth != 0) {          // the server itself refused this step (its own limit; nothing changed): the
            auto& lad = depth > 0 ? lad_more[k] : lad_less[k];   // steps from it on are taken away (tools/govern_v28.py)
            lad.resize(std::min(lad.size(), static_cast<size_t>(std::abs(depth) - 1)));
          }
        }
        counts[ok ? "writes_ok" : "writes_failed"] += 1;
        n_all += 1;
        n_ok += ok ? 1 : 0;
        wlog << "{\"t\":" << brain::fnum(t) << ",\"muscle_id\":" << jstr(e.muscle_id) << ",\"depth\":" << depth << ",\"object\":"
             << jstr(e.ns + "/" + e.name) << ",\"from\":" << val_json(before) << ",\"to\":" << val_json(nv)
             << ",\"ok\":" << (ok ? "true" : "false") << ",\"error\":" << jstr(ok ? "" : err.substr(0, 200))
             << (joint.count(id) ? ",\"joint\":" + jstr(id) : std::string()) << "}\n";
        wlog.flush();
      }
      if (gd && n_all > 0)
        gd->chain.append("\"t\":" + brain::fnum(t) + ",\"write\":" + jstr(id) + ",\"depth\":" + std::to_string(depth) +
                         ",\"settings\":" + std::to_string(n_all) + ",\"ok\":" + std::to_string(n_ok));
    };
    // the organs: one supervisor child (python3 -m omni_v28.organs run) starts the proven governors in one mode and, on
    // SIGTERM, stops every one and proves it back; stopped at every hand-back, started again when governing resumes
    std::string root_dir = wires_path.find('/') == std::string::npos ? std::string("..")
                                                                      : wires_path.substr(0, wires_path.find_last_of('/')) + "/..";
    pid_t organ_pid = -1;
    std::string organ_mode;
    auto organs_to = [&](const std::string& m, const std::string& why) {
      if (organs != "on" || m == organ_mode) return;
      if (organ_pid > 0) {
        kill(organ_pid, SIGTERM);
        int st = 0;
        for (int q = 0; q < 1800 && waitpid(organ_pid, &st, WNOHANG) == 0; ++q) usleep(500000);
        if (waitpid(organ_pid, &st, WNOHANG) == 0) { kill(organ_pid, SIGKILL); waitpid(organ_pid, &st, 0); }
        int code = WIFEXITED(st) ? WEXITSTATUS(st) : -1;
        std::cout << "organs stopped (" << why << "): exit " << code << std::endl;
        counts[code == 0 ? "organs back" : "organs not proved back"] += 1;
        organ_pid = -1;
      }
      organ_mode = m;
      if (m.empty()) return;
      std::string ms;
      for (auto& x : want) ms += (ms.empty() ? "" : ",") + x;
      const char* py = std::getenv("OMNI_PYTHON") ? std::getenv("OMNI_PYTHON") : "python3";
      std::vector<std::string> av = {py, "-m", "omni_v28.organs", "run", "--state", state, "--kubectl", kubectl, "--feed",
                                     feed_dir, "--managers", ms, "--mode", m};
      if (organ_granted) {                   // the signed organ grant, verified again by the supervisor itself
        av.insert(av.end(), {"--sensed", sensed_dir, "--arm-key", arm_key, "--cluster", cluster_name});
      }
      pid_t pid = fork();
      if (pid == 0) {
        if (chdir(root_dir.c_str()) != 0) _exit(2);
        int fd = open((state + "/organs.log").c_str(), O_WRONLY | O_CREAT | O_APPEND, 0644);
        if (fd >= 0) { dup2(fd, 1); dup2(fd, 2); close(fd); }
        std::vector<char*> cv;
        for (auto& x : av) cv.push_back(const_cast<char*>(x.c_str()));
        cv.push_back(nullptr);
        execvp(cv[0], cv.data());
        _exit(127);
      }
      organ_pid = pid;
      counts["organs " + m] += 1;
      std::cout << "organs: " << m << " (pid " << pid << ")" << std::endl;
    };
    // every written setting back to its snapshot, read again to prove it; the brain starts over
    auto gov_handback = [&](const std::string& why, bool writing_now) {
      organs_to("", why);
      int bad = writing_now ? run_cmds(restore) : 0;
      cl.cache.clear();
      Settled st = settled(cl, sn);
      const int nset = st.set, nspec = st.spec;
      std::string rec = "{\"why\":" + jstr(why) + ",\"settings\":" + std::to_string(sn.entries.size()) + ",\"written\":" +
                        std::to_string(touched.size()) + ",\"hand-back commands\":" + std::to_string(restore.size()) +
                        ",\"failed_writes\":" + std::to_string(bad) + ",\"settings_not_back\":" + std::to_string(nset) +
                        ",\"specs_not_back\":" + std::to_string(nspec) + ",\"at_first_read\":{\"settings_not_back\":" +
                        std::to_string(st.first_set) + ",\"specs_not_back\":" + std::to_string(st.first_spec) + "}}";
      std::ofstream(state + "/handback.json") << rec << "\n";
      std::ofstream(state + "/handbacks.jsonl", std::ios::app) << rec << "\n";
      counts["handbacks"] += 1;
      depth_now.clear();
      if (gd) {
        gd->limits.off.clear();
        gd->chain.append("\"handback\":" + jstr(why) + ",\"written\":" + std::to_string(touched.size()) +
                         ",\"failed_writes\":" + std::to_string(bad) + ",\"not_back\":" + std::to_string(nset + nspec));
      }
      std::cout << "handback (" << why << "): " << sn.entries.size() << " settings, " << touched.size() << " written, "
                << bad << " failed writes, " << nset + nspec << " not back" << std::endl;
      restore.clear();
      touched.clear();
      if (registered) omniagent::master::register_running(me, restore, stale);
      current.clear();
      for (auto& e : sn.entries) current.push_back(e.original);
      b = std::make_unique<brain::Brain>(muscles, brain::params_from(&pj));
    };
    // the guard: the seal of the tables, then the operator's arming; either missing keeps the governor watching
    if (guard_on == "on") {
      std::string root = wires_path.find('/') == std::string::npos ? std::string("..")
                                                                   : wires_path.substr(0, wires_path.find_last_of('/')) + "/..";
      std::string key, why_not;
      if (!arm_key.empty()) {
        struct stat ks {};
        if (stat(arm_key.c_str(), &ks) != 0) { std::cerr << "omni_wire: the arming key " << arm_key << " cannot be read\n"; return 2; }
        if (ks.st_mode & (S_IWGRP | S_IWOTH | S_IROTH)) {
          std::cerr << "omni_wire: the arming key " << arm_key << " can be read or written by other users\n";
          return 2;
        }
        std::ifstream kf(arm_key);
        std::stringstream kss;
        kss << kf.rdbuf();
        key = guard::strip(kss.str());
        if (key.size() < 32) { std::cerr << "omni_wire: the arming key is shorter than 32 bytes\n"; return 2; }
      }
      auto broken = guard::seal_check(root, root + "/OMNI_V28.json");
      double armed_until = 0;
      if (!broken.empty()) {
        why_not = "the seal is broken:";
        for (auto& [bp, bw] : broken) why_not += " " + bp + " " + bw + ";";
      } else if (key.empty() || arm_token_file.empty()) {
        why_not = "no arming key or token: watching only";
      } else {
        std::set<std::string> used;
        std::ifstream nf(state + "/nonces.txt");
        for (std::string nn; nf >> nn;) used.insert(nn);
        std::ifstream tf(arm_token_file);
        std::stringstream tss;
        tss << tf.rdbuf();
        const std::string token = guard::strip(tss.str());
        auto vr = guard::verify(token, key, cluster_name, now_s(), used);
        if (vr.first) {
          std::ofstream(state + "/nonces.txt", std::ios::app) << vr.second << "\n";
          armed_until = std::stod(guard::split(token, ':')[4]);
        } else {
          why_not = "the arming token is refused: " + vr.second;
        }
      }
      gd.reset(new GuardState{guard::Limits(muscles.size()), guard::Chain(state + "/audit_chain.jsonl", key), armed_until});
      gd->chain.append("\"start\":" + jstr(writing ? "auto" : "watch") + ",\"cluster\":" + jstr(cluster_name) + ",\"sealed\":" +
                       (broken.empty() ? "true" : "false") + ",\"armed_until\":" + std::to_string(static_cast<long long>(armed_until)) +
                       ",\"why_not\":" + jstr(why_not));
      std::cout << "guard: " << (armed_until > 0 ? std::string("armed") : why_not) << std::endl;
    }
    auto armed = [&](bool m) { return m && (!gd || now_s() < gd->armed_until); };
    bool live = armed(read_mode(writing)), stalled = false;
    if (live && !reg()) return 1;
    auto last_tick = std::chrono::steady_clock::now();
    auto finish = [&](const std::string& why, int code) {
      gov_handback(why, live && !stalled);
      std::string o = "{\"mode\":" + jstr(live ? "auto" : "watch") + ",\"muscles\":" + std::to_string(muscles.size()) +
                      ",\"settings\":" + std::to_string(sn.entries.size()) + ",\"events\":{";
      size_t n = 0;
      for (auto& [k, v] : counts) o += (n++ ? "," : "") + jstr(k) + ":" + std::to_string(v);
      std::ofstream(state + "/summary.json") << o << "}}\n";
      if (gd) gd->chain.append("\"stop\":" + jstr(why) + ",\"exit\":" + std::to_string(code));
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
        if (!sensed_dir.empty()) now_want.insert("sensed");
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
      bool want = armed(read_mode(writing));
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
      if (gd) {
        std::vector<J> kept;
        // the guard's check of one reading: its own numbers, then each part's, in the parts' order (tools/govern_v28.py
        // guard_view); the brain names the response time p95, the guard p95_ms
        auto view = [](const J& o, bool top) {
          std::vector<std::pair<std::string, std::string>> kv;
          if (o.t == J::OBJ)
            for (auto& [k, x] : *o.o) {
              if (top && k == "parts") continue;
              kv.emplace_back(k == "p95" ? std::string("p95_ms") : k,
                              x.t == J::DBL ? brain::fnum(x.d) : x.t == J::INT ? std::to_string(x.i) : x.t == J::STR ? x.s : std::string("?"));
            }
          return kv;
        };
        for (const J& s : ticks) {
          std::string why = guard::sane_tick(view(s, true));
          if (why.empty())
            if (const J* parts = s.get("parts"); parts && parts->t == J::OBJ)
              for (auto& [name, part] : *parts->o) {
                std::string w = guard::sane_tick(view(part, false));
                if (!w.empty()) { why = "part " + name + ": " + w; break; }
              }
          if (why.empty()) {
            kept.push_back(s);
          } else {
            counts["readings refused"] += 1;
            gd->chain.append("\"reading refused\":" + jstr(why));
          }
        }
        ticks.swap(kept);
      }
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
            if (gd && gd->limits.tripped())
              return finish("the guard tripped after " + std::to_string(gd->limits.refusals) + " refused writes", 4);
          }
        if (brain::num(s.get("t")) >= until_s) return finish("end of run", 0);
      }
      organs_to(w && organ_gate ? "write" : "watch", w && organ_gate ? "govern" : (w ? "the brain keeps them native" : "watch"));
      if (w) omniagent::master::heartbeat();
      std::this_thread::sleep_for(std::chrono::seconds(1));
    }
  }

  std::string log = "[";
  int nlog = 0;
  auto save = [&]() { std::ofstream(state + "/writes.json") << log << "]\n"; };   // the writes so far, before any hand-back
  std::set<size_t> stopped;           // settings whose server refused a step: they stay at the last value it took
  for (int s = 1; s <= steps; ++s) {
    int writes = 0;
    for (size_t i = 0; i < sn.entries.size(); ++i) {
      if (g_signal) { save(); handback("signal " + std::to_string(g_signal)); return 0; }
      if (omniagent::master::is_off()) { save(); handback("master switch OFF"); return 0; }
      Val nv; std::string lo, hi;
      if (!plan(i, nv, lo, hi) || same_val(nv, current[i]) || stopped.count(i)) continue;
      auto& e = sn.entries[i];
      const Val before = current[i];
      bool ok = false; std::string err = "hand-back not recorded on disk; not written";
      if (record(i)) {
        bool cur_not_set = current[i].t == Val::STR && current[i].s == NOT_SET;
        int rc = 0; err.clear();
        run(write_cmd(cl, e, cur_not_set, nv), rc, &err);
        const std::string vt = list_text(nv, e.list_unit);
        if (rc == 0) if (auto rcmd = restart_cmd(cl, e, &vt); !rcmd.empty()) run(rcmd, rc, &err);
        ok = rc == 0;
        if (ok) { current[i] = nv; ++writes; }
        else stopped.insert(i);         // refused by the server itself (its own limit; nothing changed)
      }
      log += std::string(nlog++ ? "," : "") + "{\"step\":" + std::to_string(s) + ",\"muscle_id\":" + jstr(e.muscle_id) +
             ",\"object\":" + jstr(e.ns + "/" + e.name) + ",\"from\":" + val_json(before) + ",\"to\":" + val_json(nv) +
             ",\"range\":[" + lo_json + "," + hi_json + "],\"ok\":" + (ok ? "true" : "false") +
             ",\"error\":" + jstr(ok ? "" : err.substr(0, 200)) + "}";
    }
    omniagent::master::heartbeat();
    save();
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
