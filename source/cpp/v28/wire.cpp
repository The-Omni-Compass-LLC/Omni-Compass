// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// omni_wire_plan: the v28 wire's planning in C++, the twin of omni_v28/wires.py (plan_move, patch_for, plan_handback).
//
//   omni_wire_plan --wires v28/wires_v28.csv < cases.tsv > results.jsonl
//
// Each case line: muscle_id <TAB> value as JSON (an integer, a number with at most four decimals, a string, or the string
// "not set") <TAB> copies <TAB> direction (more|less) <TAB> step. Each result line: the JSON array
// [move, merge patch, JSON patch, merge hand-back, JSON hand-back], written as Python's json.dumps writes it, so
// tools/wire_v28_parity.py can compare the bytes.
#include "notice.hpp"
#include <iostream>
#include <sstream>

#include "jsonv28.hpp"

using namespace omniv28;

namespace {

Val parse_value(const std::string& j) {
  Val v;
  if (!j.empty() && j[0] == '"') {
    std::string s;
    for (size_t i = 1; i + 1 < j.size(); ++i) {
      if (j[i] == '\\' && i + 2 < j.size()) { s += j[++i]; } else s += j[i];
    }
    v.t = Val::STR; v.s = s;
  } else if (j.find_first_of(".eE") != std::string::npos) {
    v.t = Val::FLOAT; v.f = std::stod(j); v.s = j;
  } else {
    v.t = Val::INT; v.i = std::stoll(j);
  }
  return v;
}

}  // namespace

// --lists: the start-up list wire (jsonv28.hpp list_*) against omni_v28/wires.py, one case a line:
// kind \t items (JSON, or null) \t name \t new value (JSON) \t unit; out: [value, new list, patch, hand-back, hand-back if none]
int lists_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    std::vector<std::string> f; size_t a = 0, b;
    while ((b = line.find('\t', a)) != std::string::npos) { f.push_back(line.substr(a, b - a)); a = b + 1; }
    f.push_back(line.substr(a));
    ListKind k = f[0] == "env" ? ListKind::ENV : ListKind::ARGS;
    J items = parse(f[1]);
    const J* ip = items.t == J::NUL ? nullptr : &items;
    std::string v; int found = list_value(k, ip, f[2], v);
    std::string val = found == 1 ? jstr(v) : found == 2 ? "null" : jstr(NOT_SET);
    J nl = list_set(k, ip, f[2], list_text(parse_value(f[3]), f[4]));
    std::cout << "[" << val << "," << dump(nl) << "," << list_patch("/spec/template/spec/containers/0/" + f[0], ip, nl) << ","
              << list_handback("/x", ip) << "," << list_handback("/x", nullptr) << "]\n";
  }
  return 0;
}

// --yaml: the configuration-file wire (jsonv28.hpp yaml_*) against omni_v28/wires.py: one case a line, JSON
// [document, field, new value]; out: [value or null, the document with the setting at the new value]
int yaml_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    J c = parse(line);
    const std::string& doc = (*c.a)[0].s; const std::string& field = (*c.a)[1].s; const std::string& nv = (*c.a)[2].s;
    auto keys = yaml_keys(field);
    auto g = yaml_get(doc, keys);
    std::cout << "[" << (g ? jstr(*g) : "null") << "," << jstr(yaml_set(doc, keys, nv)) << "]\n";
  }
  return 0;
}

// --corefile: the Corefile wire (jsonv28.hpp corefile_*) against omni_v28/wires.py: one case a line, JSON [Corefile,
// field, new value, {defaults}]; out: [value or null, the Corefile with the setting at the new value or null, why]
int corefile_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    J c = parse(line);
    const std::string& doc = (*c.a)[0].s; const std::string& field = (*c.a)[1].s; const std::string& nv = (*c.a)[2].s;
    CfDefaults d;
    if ((*c.a)[3].t == J::OBJ) for (auto& [k, v] : *(*c.a)[3].o) d[k] = v.s;
    auto g = corefile_get(doc, field, d);
    auto t = corefile_set(doc, field, nv, d);
    std::cout << "[" << (g ? jstr(*g) : "null") << "," << (t ? jstr(*t) : "null") << "," << jstr(corefile_why(doc, field, d)) << "]\n";
  }
  return 0;
}

// --exec: a server's answer read (jsonv28.hpp exec_value, exec_container) against omni_v28/wires.py: one case a line, JSON
// [answer, field, pod, body]; out: [value or null, container]
int exec_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    J c = parse(line);
    auto v = exec_value((*c.a)[0].s, (*c.a)[1].s);
    std::cout << "[" << (v ? jstr(*v) : "null") << "," << jstr(exec_container((*c.a)[2], (*c.a)[3].s)) << "]\n";
  }
  return 0;
}

// --ptr: a key as a JSON pointer writes it and back (plan.hpp ptr_key, key_of, merge_doc) against omni_v28/wires.py: one
// key a line (JSON); out: [the pointer part, the key back, the merge document of /metadata/annotations/<key> = "7"]
int ptr_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    J c = parse(line);
    std::string p = ptr_key(c.s);
    std::cout << "[" << jstr(p) << "," << jstr(key_of(p)) << "," << jstr(merge_doc("/metadata/annotations/" + p, "\"7\"")) << "]\n";
  }
  return 0;
}

// --ytree: a setting through a YAML file's lists (jsonv28.hpp yaml_locate, yaml_get, yaml_set_opt) against omni_v28/
// wires.py: one case a line, JSON [document, field, new value]; out: [[concrete field, value or null, the document with
// it at the new value or null], ...]
int ytree_mode() {
  std::string line;
  while (std::getline(std::cin, line)) {
    J c = parse(line);
    const std::string& doc = (*c.a)[0].s; const std::string& field = (*c.a)[1].s; const std::string& nv = (*c.a)[2].s;
    std::string o = "[";
    size_t k = 0;
    for (auto& [cf, v] : yaml_locate(doc, field)) {
      auto t = yaml_set_opt(doc, yaml_keys(cf), nv);
      o += std::string(k++ ? "," : "") + "[" + jstr(cf) + "," + (v ? jstr(*v) : "null") + "," + (t ? jstr(*t) : "null") + "]";
    }
    std::cout << o << "]\n";
  }
  return 0;
}

int main(int argc, char** argv) {
  if (omninotice::wanted(argc, argv)) return omninotice::print();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--ytree") return ytree_mode();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--ptr") return ptr_mode();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--exec") return exec_mode();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--corefile") return corefile_mode();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--lists") return lists_mode();
  for (int i = 1; i < argc; ++i) if (std::string(argv[i]) == "--yaml") return yaml_mode();
  std::string wires_path = "v28/wires_v28.csv";
  for (int i = 1; i + 1 < argc; ++i)
    if (std::string(argv[i]) == "--wires") wires_path = argv[++i];
  std::map<std::string, Row> wires;
  for (auto& r : read_csv(wires_path)) wires[r["muscle_id"]] = r;
  const std::string a_ptr = "/spec/a/b", absent = "/spec/a", l_ptr = "/spec/l/0/v", gp = "/spec/l/0/name", gv = "cpu";
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty()) continue;
    std::vector<std::string> f;
    std::string cell;
    std::istringstream is(line);
    while (std::getline(is, cell, '\t')) f.push_back(cell);
    if (f.size() < 5 || !wires.count(f[0])) { std::cout << "null\n"; continue; }
    Val value = parse_value(f[1]);
    long long copies = std::stoll(f[2]);
    double step = std::stod(f[4]);
    Val nv;
    std::string move = plan_move(wires[f[0]], value, copies, f[3], step, nv);
    bool moved = move.rfind("{\"value\":", 0) == 0;
    bool not_set = value.t == Val::STR && value.s == NOT_SET;
    std::string pm = moved ? patch_for(a_ptr, false, not_set, nv, nullptr, nullptr) : "null";
    std::string pj = moved ? patch_for(l_ptr, true, not_set, nv, &gp, &gv) : "null";
    std::string hm = plan_handback(value, false, a_ptr, not_set ? absent : "", nullptr, nullptr);
    std::string hj = plan_handback(value, true, l_ptr, "", &gp, &gv);
    std::cout << "[" << move << "," << pm << "," << pj << "," << hm << "," << hj << "]\n";
  }
  return 0;
}
