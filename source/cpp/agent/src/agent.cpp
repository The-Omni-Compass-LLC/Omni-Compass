// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// C++ form of omni_controller/gpu_compass.py (class GpuCompass). Read the two side by side: every line here has its Python
// line, in the same order, and rounds as Python rounds (round(): halves to even; int(): toward zero).
#include "omniagent/agent.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>

#include "omniagent/latency.hpp"
#include "omniagent/util.hpp"

namespace omniagent {

using omnicompass::cover_clip;
using omnicompass::py_round;
using omnicompass::py_sum;

Mode parse_mode(const std::string& s) {
  if (s == "off") return Mode::off;
  if (s == "watch") return Mode::watch;
  if (s == "recommend") return Mode::recommend;
  if (s == "auto" || s == "cap") return Mode::autopilot;
  throw std::invalid_argument("mode must be off, watch, recommend or auto (cap)");
}

const char* mode_word(Mode m) { return m == Mode::autopilot ? "cap" : "watch"; }

namespace {
std::string lower(std::string s) {
  for (auto& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  return s;
}
Json event_json(const omnicompass::VerdictEvent& e) {
  JsonObj o{{"verdict", e.verdict}, {"step", e.step}};
  if (e.cost_native) o.emplace_back("cost_native", *e.cost_native);
  if (e.cost_step) o.emplace_back("cost_step", *e.cost_step);
  if (!e.reading.empty()) {
    o.emplace_back("reading", e.reading);
    JsonArr iv;
    for (const auto& [lo, hi] : e.intervals) iv.push_back(Json::arr({lo, hi}));
    o.emplace_back("interval_ln", Json(iv));
  }
  return Json(o);
}
}  // namespace

GpuAgent::GpuAgent(const Args& a, std::shared_ptr<Device> dev)
    : a_(a), dev_(std::move(dev)), g_(a.gpu),
      verdict_(a.allow, a.verdict_samples, a.verdict_every, a.verdict_recheck),
      brain_(omnicompass::Band{0.0, 1.0, 0.4, 0.05}, a.interval, 2.0 * a.interval, 1.0, std::nullopt, 1.0, 0.3),
      edge_(2.0) {
  log_.open(a.audit, std::ios::app);
  enforced_ok_ = dev_->query(g_, true).has_value();
  auto s = dev_->query(g_, enforced_ok_);
  if (!s) throw Refused("nvidia-smi unreadable at start: no snapshot, so I take no authority");
  auto snap = dev_->snapshot(g_);
  start_ = s->limit;
  // an operator's cap underneath: the start limit under the card's factory limit (unknown: treated as no cap)
  auto dflt = dev_->default_limit(g_);
  capped_ = dflt.has_value() && start_ < *dflt - 1.0;
  expect_ = start_;
  auto top = dev_->top_clock(g_);
  top_ = (top && *top != 0.0) ? *top : s->clock_mhz;
  floor_w_ = std::max(a.floor_w, s->min);
  c_floor_ = dev_->min_clock(g_);
  // the clock ceiling's cover: the card's own lowest supported clock, read live (nothing fixed)
  c_lo_ = std::max(static_cast<double>(c_floor_), a.clock_min_share * top_);
  ceiling_ = top_;
  written_ceiling_ = top_;
  prof_down_ = a.down_gain ? *a.down_gain : 0.0125;
  brain_.kd *= 3.0;
  JsonObj card{{"limit_w", start_}, {"min_limit_w", s->min}, {"enforced_w", enforced_ok_ ? Json(s->enforced) : Json()},
               {"clock_top_mhz", top_}};
  for (const auto& f : SNAPSHOT_FIELDS) card.emplace_back(f, snap[f]);
  audit({{"snapshot", Json::obj({{std::to_string(g_), Json(card)}})},
         {"engine", "compass, two wires"},
         {"agent", "C++ (cpp/agent), the same decisions as omni_controller/gpu_compass.py"},
         {"backend", dev_->name()},
         {"mode", mode_word(a.mode)},
         {"law", Json::obj({{"down", prof_down_}, {"center", prof_center_}, {"floor", prof_floor_}})},
         {"verdict", Json::obj({{"allow", a.allow}, {"samples", a.verdict_samples}, {"every", a.verdict_every},
                                {"recheck", a.verdict_recheck}})},
         {"covers", Json::obj({{"clock_mhz", Json::arr({static_cast<long long>(py_round0(c_lo_)),
                                                        static_cast<long long>(py_round0(top_))})},
                               {"power_w", Json::arr({floor_w_, start_})}})}});
  if (a.mode == Mode::autopilot && lower(snap["power.management"]) != "enabled") {
    audit({{"refused", "power management not Enabled: a written limit would not bind"}});
    throw Refused("power management not Enabled: cap mode refused, no authority taken");
  }
}

void GpuAgent::audit(const JsonObj& rec) {
  JsonObj o{{"time", now_s()}};
  o.insert(o.end(), rec.begin(), rec.end());
  log_ << Json(o).dump() << "\n";
  log_.flush();
}

std::pair<std::optional<double>, std::optional<Sense>> GpuAgent::position(double) {
  std::optional<Sense> ls;
  if (!a_.latency_file.empty() && a_.slo_ms != 0.0) ls = latency_sense(a_.latency_file, a_.latency_window_s);
  if (ls && ls->blind) return {std::nullopt, ls};
  double resp = 0.0;
  if (ls) {
    // the position is the mean response time of the window between the bare service time and the line; the 95th
    // percentile at or past the line, or any failed request, is past the wall
    const double bare = a_.slo_ms / 10.0;
    const auto w = latency_window(a_.latency_file, a_.latency_window_s).ms;
    const double mean = w.empty() ? ls->p95 : py_sum(w) / static_cast<double>(w.size());
    resp = (mean - bare) / (a_.slo_ms - bare);
    if (ls->fail || ls->p95 >= a_.slo_ms) resp = std::max(resp, 1.0);
  }
  return {resp, ls};
}

std::vector<double> GpuAgent::service_costs() {
  // the card's own time (ms) on each request finished since the last decision (the workload's service_ms)
  auto rows = a_.latency_file.empty() ? std::nullopt : read_csv(a_.latency_file);
  if (!rows) return {};
  std::vector<double> out;
  const auto last = svc_t_;
  for (const auto& row : *rows) {
    auto ti = row.find("elapsed_seconds"), si = row.find("service_ms"), oi = row.find("ok");
    if (oi == row.end() || oi->second != "1" || ti == row.end() || ti->second.empty() || si == row.end() || si->second.empty())
      continue;
    auto t = py_float(ti->second);
    if (!t) throw std::runtime_error("ValueError: could not convert string to float: '" + ti->second + "'");
    if (!last || *t > *last) {
      auto svc = py_float(si->second);
      if (!svc) throw std::runtime_error("ValueError: could not convert string to float: '" + si->second + "'");
      out.push_back(*svc);
      svc_t_ = svc_t_ ? std::max(*svc_t_, *t) : *t;
    }
  }
  if (!last) return {};          // the first read only finds where the file stands
  return out;
}

void GpuAgent::learn(const std::optional<Reading>& r) {
  // the card on its own: while the ceiling is at the top and the card is busy, its clock and draw are native's
  if (r && written_ceiling_ >= top_ && r->limit >= start_ - 1.0 && r->util >= 0.9) {
    busy_clk_.push_back(r->clock_mhz);
    busy_draw_.push_back(r->draw);
    if (busy_clk_.size() > 200) busy_clk_.erase(busy_clk_.begin(), busy_clk_.end() - 200);
    if (busy_draw_.size() > 200) busy_draw_.erase(busy_draw_.begin(), busy_draw_.end() - 200);
  }
}

std::pair<std::optional<double>, std::optional<double>> GpuAgent::native() const {
  if (static_cast<long>(busy_clk_.size()) < a_.learn_samples) return {std::nullopt, std::nullopt};
  auto c = busy_clk_, d = busy_draw_;
  std::sort(c.begin(), c.end());
  std::sort(d.begin(), d.end());
  return {c[c.size() / 2], d[static_cast<size_t>(0.9 * static_cast<double>(d.size() - 1))]};
}

void GpuAgent::write_clock(double mhz_in, const std::string& why) {
  const long long mhz = static_cast<long long>(py_round0(mhz_in));
  const std::vector<std::string> cmd{"-i", std::to_string(g_), "-lgc", std::to_string(c_floor_) + "," + std::to_string(mhz)};
  if (a_.mode != Mode::autopilot || foreign_) {
    audit({{"would_clock_write", Json::strings(cmd)}, {"why", why}});
    ++would_writes_;
    return;
  }
  CmdResult res = dev_->lock_clocks(g_, c_floor_, static_cast<int>(mhz));
  audit({{"clock_write", Json::strings(cmd)}, {"why", why}, {"rc", res.rc}, {"stderr", res.err}});
  if (res.rc != 0)
    throw WriteFailed("nvidia-smi -lgc " + std::to_string(c_floor_) + "," + std::to_string(mhz) + " returned " +
                      std::to_string(res.rc) + ": " + res.err);
  clock_set_ = true;
  ++writes_;
}

void GpuAgent::write_limit(double w_in, const std::string& why) {
  const long long w = static_cast<long long>(std::trunc(w_in));
  const std::vector<std::string> cmd{"nvidia-smi", "-i", std::to_string(g_), "-pl", std::to_string(w)};
  if (a_.mode != Mode::autopilot || foreign_) {
    audit({{"would_write", Json::strings(cmd)}, {"why", why}});
    ++would_writes_;
    return;
  }
  audit({{"write", Json::strings(cmd)}, {"why", why}});
  const double t0 = now_s();
  CmdResult res = dev_->set_limit(g_, static_cast<int>(w));
  JsonObj act{{"gpu", g_}, {"requested_w", w}, {"t_requested", t0}, {"rc", res.rc}, {"stderr", res.err}};
  if (res.rc != 0) {
    audit({{"actuator", Json(act)}, {"write_failed", Json::strings(cmd)}});
    throw WriteFailed("nvidia-smi -pl " + std::to_string(w) + " returned " + std::to_string(res.rc) + ": " + res.err);
  }
  ++writes_;
  auto s = dev_->query(g_, enforced_ok_);
  if (s) {
    const double t_rb = now_s();
    const bool realized = std::abs(s->limit - static_cast<double>(w)) < 1.0;
    act.emplace_back("readback_w", s->limit);
    act.emplace_back("enforced_w", s->enforced);
    act.emplace_back("t_readback", t_rb);
    act.emplace_back("realized", realized);
    act.emplace_back("override", s->enforced < s->limit - 1.0);
    if (realized) {
      act.emplace_back("delay_s", py_round(t_rb - t0, 3));
      expect_ = static_cast<double>(w);
    }
  }
  audit({{"actuator", Json(act)}});
}

void GpuAgent::step() {
  const double mc = a_.min_change_mhz;
  auto s = dev_->query(g_, enforced_ok_);
  std::optional<double> p;
  std::optional<Sense> ls;
  std::optional<Reading> r;
  if (s) {
    r = s;
    if (std::abs(r->limit - expect_) >= 1.0 && !foreign_) {
      foreign_ = true;
      audit({{"foreign_writer", Json::obj({{"gpu", g_}, {"reads_w", r->limit}, {"expected_w", expect_}})},
             {"action", "observe only from now on; both wires left to the other writer"}});
    }
    std::tie(p, ls) = position(r->util);
  }
  learn(r);
  const auto [n_clk, n_draw] = native();
  std::optional<std::string> thr;
  if (r) thr = dev_->throttle(g_);
  const bool heat = slowed(thr);
  const bool saturated = r && r->util >= a_.race_util;
  // the verdict: the card's own time on the requests since the last decision, at the step the ceiling stood at
  verdict_.observe(service_costs());
  if (p) {
    // the v5 edge: past the line while the ceiling was held under the top teaches the cushion a floor
    if (*p >= 1.0 && written_ceiling_ < top_) edge_.learn_fall(0.1);
    const double center = edge_.update(*p);
    const double base = edge_.floor_() <= 0.0 ? prof_center_ : 0.0;
    brain_.band.center = std::min(0.995, std::max(0.0, std::max(base, center)));
    brain_.band.cushion = std::min(0.05, std::max(0.005, edge_.react_part()));
  }
  const bool calm = p && *p < brain_.band.wall_high() && !saturated;
  const auto tk = verdict_.tick(calm);
  long deepest = tk.step;
  bool trial = tk.is_trial;
  if (a_.dial == "max") { deepest = 0; trial = false; }
  if (tk.event)
    audit({{"verdict", event_json(*tk.event)}, {"state", verdict_.state()}, {"deepest_step", verdict_.allowed}});
  const bool at_limit = r && r->draw >= 0.97 * r->limit;
  double ceiling, lid;
  std::string who;
  if (p && saturated && at_limit && n_clk && capped_) {
    // saturated against the card's own limit: hold the ceiling at the card's own busy clock under that limit
    brain_.force(*p);
    ceiling = cover_clip(py_round0(*n_clk / mc) * mc, c_lo_, top_);
    lid = start_;
    who = "steady_under_limit";
  } else if (!p || *p >= brain_.band.wall_high() || saturated) {
    // fail up past the wall or blind; and race while work waits
    if (p) brain_.force(*p);
    ceiling = top_;
    lid = start_;
    who = !p ? "blind_fail_up" : (*p >= brain_.band.wall_high() ? "fail_up" : "race");
  } else if (trial) {
    brain_.force(*p);
    ceiling = top_ - static_cast<double>(deepest) * mc;
    lid = start_;
    who = "verdict_trial";
  } else {
    const double F = brain_.force(*p);
    // the speed floor: never under the clock the card reaches on its own while busy (until that is learned, the top)
    double c_floor = !n_clk ? top_ : std::max(c_lo_, std::min(top_, *n_clk * prof_floor_));
    // and never past the deepest step the verdict has allowed
    c_floor = std::max(c_floor, top_ - static_cast<double>(deepest) * mc);
    double stepv = (F > 0 ? a_.up_gain : prof_down_) * F * top_;
    stepv = py_round0(stepv / mc) * mc;
    ceiling = cover_clip(ceiling_ + stepv, c_floor, top_);
    if (heat && ceiling < ceiling_) {
      ceiling = ceiling_;
      who = "thermal_hold";
    } else {
      who = "compass";
    }
    // the lid: never under what the card draws on its own while busy, plus headroom; the start limit until learned
    lid = !n_draw ? start_ : cover_clip(std::ceil(*n_draw * (1.0 + a_.lid_headroom)), floor_w_, start_);
  }
  Json telemetry;
  if (r)
    telemetry = Json::obj({{"util", r->util}, {"draw_w", r->draw}, {"temp_c", r->temp}, {"limit_w", r->limit},
                           {"enforced_w", r->enforced}, {"clock_mhz", r->clock_mhz}, {"throttle", thr ? Json(*thr) : Json()}});
  audit({{"decision", Json::obj({{std::to_string(g_), Json::obj({
              {"telemetry", telemetry},
              {"position", p ? Json(py_round(*p, 4)) : Json()},
              {"velocity", py_round(brain_.v, 4)},
              {"center", py_round(brain_.band.center, 4)},
              {"wall", py_round(brain_.band.wall_high(), 4)},
              {"latency_p95_ms", ls ? Json(ls->p95) : Json()},
              {"ceiling_mhz", static_cast<long long>(py_round0(ceiling))},
              {"want_w", static_cast<long long>(std::trunc(lid))},
              {"decided_by", who},
              {"native_busy_clock_mhz", Json::opt(n_clk)},
              {"native_busy_draw_w", Json::opt(n_draw)},
              {"verdict_state", verdict_.state()},
              {"verdict_deepest_step", verdict_.allowed}})}})}});
  ceiling_ = ceiling;
  last_ceiling_ = ceiling;
  last_lid_ = lid;
  if (std::abs(ceiling - written_ceiling_) >= mc || (ceiling >= top_ && written_ceiling_ < top_)) {
    if (ceiling >= top_ && clock_set_ && a_.mode == Mode::autopilot && !foreign_) {
      CmdResult res = dev_->reset_clocks(g_);
      audit({{"clock_write", Json::strings({"-i", std::to_string(g_), "-rgc"})}, {"why", who}, {"rc", res.rc},
             {"stderr", res.err}});
      if (res.rc != 0) throw WriteFailed("nvidia-smi -rgc returned " + std::to_string(res.rc) + ": " + res.err);
      clock_set_ = false;
    } else if (ceiling < top_) {
      write_clock(ceiling, who);
    }
    written_ceiling_ = ceiling;
  }
  const double cur = r ? r->limit : expect_;
  if (std::abs(lid - cur) >= a_.min_change_w || (lid == start_ && cur != lid)) write_limit(lid, who);
  metrics(r, p, ceiling, lid, who);
}

bool GpuAgent::restore() {
  std::vector<std::string> failed;
  if (a_.mode == Mode::autopilot && !foreign_) {
    CmdResult res = dev_->reset_clocks(g_);
    audit({{"clock_write", Json::strings({"-i", std::to_string(g_), "-rgc"})}, {"why", "restore"}, {"rc", res.rc},
           {"stderr", res.err}});
    if (res.rc != 0) failed.push_back("-rgc returned " + std::to_string(res.rc) + ": " + res.err);
    auto s = dev_->query(g_, enforced_ok_);
    if (!s || std::abs(s->limit - start_) >= 1.0) {
      try {
        write_limit(start_, "reset: the limit read at start");
      } catch (const WriteFailed& e) {
        failed.push_back(e.what());
      }
    }
  }
  auto s = dev_->query(g_, enforced_ok_);
  std::optional<double> back;
  if (s) back = s->limit;
  const bool ok = foreign_ || (failed.empty() && back && std::abs(*back - start_) < 1.0);
  audit({{"restored", Json::obj({{std::to_string(g_), Json::opt(back)}})},
         {"start", Json::obj({{std::to_string(g_), start_}})}, {"ok", ok}, {"writes", writes_},
         {"foreign_writer", foreign_}, {"restore_write_failed", Json::strings(failed)}});
  return ok;
}

void GpuAgent::recommendation() {
  audit({{"recommendation", Json::obj({{"gpu", g_}, {"ceiling_mhz", static_cast<long long>(py_round0(last_ceiling_))},
                                       {"power_limit_w", static_cast<long long>(std::trunc(last_lid_))},
                                       {"settings_it_would_have_written", would_writes_},
                                       {"note", "recommend mode: nothing was written to the card"}})}});
}

void GpuAgent::metrics(const std::optional<Reading>& r, std::optional<double> p, double ceiling, double lid,
                       const std::string& who) {
  if (a_.metrics_file.empty()) return;
  const std::string gl = "{gpu=\"" + std::to_string(g_) + "\"}";
  std::string o;
  auto line = [&](const std::string& name, const std::string& help, double v) {
    o += "# HELP " + name + " " + help + "\n# TYPE " + name + " gauge\n" + name + gl + " " + json_number(v) + "\n";
  };
  line("omni_gpu_mode", "0 off, 1 watch, 2 recommend, 3 auto", a_.mode == Mode::autopilot ? 3 : a_.mode == Mode::recommend ? 2 : 1);
  line("omni_gpu_position", "the service's place in its compass, 0 calm to 1 the line (NaN: blind)", p ? *p : NAN);
  line("omni_gpu_clock_ceiling_mhz", "the clock ceiling the agent holds", ceiling);
  line("omni_gpu_power_limit_watts", "the power limit the agent holds", lid);
  line("omni_gpu_start_power_limit_watts", "the power limit read at start, restored on exit", start_);
  if (r) {
    line("omni_gpu_power_draw_watts", "the card's own power meter", r->draw);
    line("omni_gpu_utilization", "the card's utilization, 0 to 1", r->util);
    line("omni_gpu_clock_mhz", "the card's SM clock", r->clock_mhz);
  }
  line("omni_gpu_writes", "settings written to the card since start", static_cast<double>(writes_));
  line("omni_gpu_foreign_writer", "1 when another writer holds the card: observe only", foreign_ ? 1 : 0);
  o += "# HELP omni_gpu_decided_by the rule that made the last decision\n# TYPE omni_gpu_decided_by gauge\n";
  o += "omni_gpu_decided_by{gpu=\"" + std::to_string(g_) + "\",rule=\"" + who + "\"} 1\n";
  const std::string tmp = a_.metrics_file + ".tmp";
  {
    std::ofstream f(tmp, std::ios::trunc);
    if (!f) return;
    f << o;
  }
  std::rename(tmp.c_str(), a_.metrics_file.c_str());
}

}  // namespace omniagent
