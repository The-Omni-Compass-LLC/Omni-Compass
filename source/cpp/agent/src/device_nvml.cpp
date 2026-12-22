// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// The card through NVIDIA's own driver library, NVML (libnvidia-ml.so.1), the library nvidia-smi itself is built on. It is
// loaded when the agent starts, so the agent builds on any machine and needs nothing on the card's machine beyond the
// NVIDIA driver. Each call answers what the nvidia-smi field of the same name answers:
//   power.draw            nvmlDeviceGetPowerUsage (milliwatts)            temperature.gpu   nvmlDeviceGetTemperature
//   utilization.gpu       nvmlDeviceGetUtilizationRates                   power.limit       nvmlDeviceGetPowerManagementLimit
//   power.min_limit       nvmlDeviceGetPowerManagementLimitConstraints    clocks.sm         nvmlDeviceGetClockInfo (SM)
//   enforced.power.limit  nvmlDeviceGetEnforcedPowerLimit                 clocks.max.sm     nvmlDeviceGetMaxClockInfo (SM)
//   power.default_limit   nvmlDeviceGetPowerManagementDefaultLimit        the clock reasons nvmlDeviceGetCurrentClocksEventReasons
//   -lgc LO,HI            nvmlDeviceSetGpuLockedClocks                    -rgc              nvmlDeviceResetGpuLockedClocks
//   -pl W                 nvmlDeviceSetPowerManagementLimit (milliwatts)  supported clocks  nvmlDeviceGetSupportedGraphicsClocks
#include <dlfcn.h>

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "omniagent/device.hpp"

namespace omniagent {

namespace {

using nvmlReturn_t = int;
using nvmlDevice_t = void*;
struct nvmlUtilization_t { unsigned int gpu, memory; };
constexpr int NVML_SUCCESS = 0;
constexpr int NVML_TEMPERATURE_GPU = 0;
constexpr int NVML_CLOCK_SM = 1;

struct Api {
  void* lib = nullptr;
  nvmlReturn_t (*init)() = nullptr;
  nvmlReturn_t (*shutdown)() = nullptr;
  const char* (*error_string)(nvmlReturn_t) = nullptr;
  nvmlReturn_t (*handle)(unsigned int, nvmlDevice_t*) = nullptr;
  nvmlReturn_t (*device_count)(unsigned int*) = nullptr;
  nvmlReturn_t (*power_usage)(nvmlDevice_t, unsigned int*) = nullptr;
  nvmlReturn_t (*temperature)(nvmlDevice_t, int, unsigned int*) = nullptr;
  nvmlReturn_t (*utilization)(nvmlDevice_t, nvmlUtilization_t*) = nullptr;
  nvmlReturn_t (*limit)(nvmlDevice_t, unsigned int*) = nullptr;
  nvmlReturn_t (*constraints)(nvmlDevice_t, unsigned int*, unsigned int*) = nullptr;
  nvmlReturn_t (*default_limit)(nvmlDevice_t, unsigned int*) = nullptr;
  nvmlReturn_t (*enforced)(nvmlDevice_t, unsigned int*) = nullptr;
  nvmlReturn_t (*clock)(nvmlDevice_t, int, unsigned int*) = nullptr;
  nvmlReturn_t (*max_clock)(nvmlDevice_t, int, unsigned int*) = nullptr;
  nvmlReturn_t (*mem_clocks)(nvmlDevice_t, unsigned int*, unsigned int*) = nullptr;
  nvmlReturn_t (*gfx_clocks)(nvmlDevice_t, unsigned int, unsigned int*, unsigned int*) = nullptr;
  nvmlReturn_t (*reasons)(nvmlDevice_t, unsigned long long*) = nullptr;
  nvmlReturn_t (*mgmt_mode)(nvmlDevice_t, int*) = nullptr;
  nvmlReturn_t (*persistence)(nvmlDevice_t, int*) = nullptr;
  nvmlReturn_t (*set_limit)(nvmlDevice_t, unsigned int) = nullptr;
  nvmlReturn_t (*lock)(nvmlDevice_t, unsigned int, unsigned int) = nullptr;
  nvmlReturn_t (*reset)(nvmlDevice_t) = nullptr;
};

template <class F>
void bind(void* lib, F& f, const char* a, const char* b = nullptr) {
  void* p = dlsym(lib, a);
  if (!p && b) p = dlsym(lib, b);
  f = reinterpret_cast<F>(p);
}

std::string watts(unsigned int mw) {
  char b[32];
  std::snprintf(b, sizeof(b), "%.2f", mw / 1000.0);
  return b;
}

class NvmlDevice : public Device {
 public:
  explicit NvmlDevice(Api api) : a_(api) {}
  ~NvmlDevice() override {
    if (a_.shutdown) a_.shutdown();
    if (a_.lib) dlclose(a_.lib);
  }
  std::string name() const override { return "NVML (libnvidia-ml.so.1)"; }
  int count() override {
    unsigned int n = 0;
    return (a_.device_count && a_.device_count(&n) == NVML_SUCCESS) ? static_cast<int>(n) : 0;
  }

  nvmlDevice_t dev(int g) {
    nvmlDevice_t d = nullptr;
    if (!a_.handle || a_.handle(static_cast<unsigned int>(g), &d) != NVML_SUCCESS) return nullptr;
    return d;
  }
  std::string err(nvmlReturn_t r) const {
    std::string s = a_.error_string ? a_.error_string(r) : ("NVML error " + std::to_string(r));
    return s.substr(0, 300);
  }

  std::optional<Reading> query(int g, bool enforced) override {
    nvmlDevice_t d = dev(g);
    if (!d) return std::nullopt;
    unsigned int pw, t, lim, mn, mx, clk, enf = 0;
    nvmlUtilization_t u{};
    if (!a_.power_usage || a_.power_usage(d, &pw) != NVML_SUCCESS) return std::nullopt;
    if (!a_.temperature || a_.temperature(d, NVML_TEMPERATURE_GPU, &t) != NVML_SUCCESS) return std::nullopt;
    if (!a_.utilization || a_.utilization(d, &u) != NVML_SUCCESS) return std::nullopt;
    if (!a_.limit || a_.limit(d, &lim) != NVML_SUCCESS) return std::nullopt;
    if (!a_.constraints || a_.constraints(d, &mn, &mx) != NVML_SUCCESS) return std::nullopt;
    if (!a_.clock || a_.clock(d, NVML_CLOCK_SM, &clk) != NVML_SUCCESS) return std::nullopt;
    if (enforced && (!a_.enforced || a_.enforced(d, &enf) != NVML_SUCCESS)) return std::nullopt;
    return Reading{pw / 1000.0, static_cast<double>(t), u.gpu / 100.0, lim / 1000.0, mn / 1000.0,
                   static_cast<double>(clk), enforced ? enf / 1000.0 : lim / 1000.0};
  }

  std::map<std::string, std::string> snapshot(int g) override {
    std::map<std::string, std::string> out;
    for (const auto& f : SNAPSHOT_FIELDS) out[f] = "unsupported";
    nvmlDevice_t d = dev(g);
    if (!d) return out;
    unsigned int v = 0, mn = 0, mx = 0;
    int mode = 0;
    if (a_.limit && a_.limit(d, &v) == NVML_SUCCESS) out["power.limit"] = watts(v);
    if (a_.enforced && a_.enforced(d, &v) == NVML_SUCCESS) out["enforced.power.limit"] = watts(v);
    if (a_.default_limit && a_.default_limit(d, &v) == NVML_SUCCESS) out["power.default_limit"] = watts(v);
    if (a_.constraints && a_.constraints(d, &mn, &mx) == NVML_SUCCESS) {
      out["power.min_limit"] = watts(mn);
      out["power.max_limit"] = watts(mx);
    }
    if (a_.persistence && a_.persistence(d, &mode) == NVML_SUCCESS) out["persistence_mode"] = mode ? "Enabled" : "Disabled";
    if (a_.mgmt_mode && a_.mgmt_mode(d, &mode) == NVML_SUCCESS) out["power.management"] = mode ? "Enabled" : "Disabled";
    return out;
  }

  std::optional<std::string> throttle(int g) override {
    nvmlDevice_t d = dev(g);
    unsigned long long m = 0;
    if (!d || !a_.reasons || a_.reasons(d, &m) != NVML_SUCCESS) return std::nullopt;
    char b[32];
    std::snprintf(b, sizeof(b), "0x%016llx", m);
    return std::string(b);
  }

  std::optional<double> top_clock(int g) override {
    nvmlDevice_t d = dev(g);
    unsigned int v = 0;
    if (!d || !a_.max_clock || a_.max_clock(d, NVML_CLOCK_SM, &v) != NVML_SUCCESS) return std::nullopt;
    return static_cast<double>(v);
  }
  std::optional<double> default_limit(int g) override {
    nvmlDevice_t d = dev(g);
    unsigned int v = 0;
    if (!d || !a_.default_limit || a_.default_limit(d, &v) != NVML_SUCCESS) return std::nullopt;
    return v / 1000.0;
  }
  int min_clock(int g) override {
    nvmlDevice_t d = dev(g);
    if (!d || !a_.mem_clocks || !a_.gfx_clocks) return 300;
    unsigned int nm = 64, mem[64];
    if (a_.mem_clocks(d, &nm, mem) != NVML_SUCCESS || nm == 0) return 300;
    unsigned int lo = 0;
    bool any = false;
    for (unsigned int i = 0; i < nm && i < 64; ++i) {
      unsigned int ng = 512, gfx[512];
      if (a_.gfx_clocks(d, mem[i], &ng, gfx) != NVML_SUCCESS) continue;
      for (unsigned int k = 0; k < ng && k < 512; ++k) {
        if (!any || gfx[k] < lo) lo = gfx[k];
        any = true;
      }
    }
    return any ? static_cast<int>(lo) : 300;
  }

  CmdResult lock_clocks(int g, int lo, int hi) override {
    nvmlDevice_t d = dev(g);
    if (!d || !a_.lock) return {-1, "NVML: no device or no clock-lock call"};
    nvmlReturn_t r = a_.lock(d, static_cast<unsigned int>(lo), static_cast<unsigned int>(hi));
    return {r == NVML_SUCCESS ? 0 : r, r == NVML_SUCCESS ? "" : err(r)};
  }
  CmdResult reset_clocks(int g) override {
    nvmlDevice_t d = dev(g);
    if (!d || !a_.reset) return {-1, "NVML: no device or no clock-reset call"};
    nvmlReturn_t r = a_.reset(d);
    return {r == NVML_SUCCESS ? 0 : r, r == NVML_SUCCESS ? "" : err(r)};
  }
  CmdResult set_limit(int g, int w) override {
    nvmlDevice_t d = dev(g);
    if (!d || !a_.set_limit) return {-1, "NVML: no device or no power-limit call"};
    nvmlReturn_t r = a_.set_limit(d, static_cast<unsigned int>(w) * 1000U);
    return {r == NVML_SUCCESS ? 0 : r, r == NVML_SUCCESS ? "" : err(r)};
  }
  std::vector<std::vector<std::string>> restore_commands(int g, double start) override {
    return {{"nvidia-smi", "-i", std::to_string(g), "-rgc"},
            {"nvidia-smi", "-i", std::to_string(g), "-pl", std::to_string(static_cast<long long>(std::nearbyint(start)))}};
  }

 private:
  Api a_;
};

}  // namespace

std::unique_ptr<Device> make_nvml_device(std::string* why) {
  Api a;
  a.lib = dlopen("libnvidia-ml.so.1", RTLD_NOW | RTLD_LOCAL);
  if (!a.lib) a.lib = dlopen("libnvidia-ml.so", RTLD_NOW | RTLD_LOCAL);
  if (!a.lib) {
    if (why) *why = std::string("the NVIDIA driver library is not on this machine: ") + (dlerror() ? dlerror() : "");
    return nullptr;
  }
  bind(a.lib, a.init, "nvmlInit_v2", "nvmlInit");
  bind(a.lib, a.shutdown, "nvmlShutdown");
  bind(a.lib, a.error_string, "nvmlErrorString");
  bind(a.lib, a.handle, "nvmlDeviceGetHandleByIndex_v2", "nvmlDeviceGetHandleByIndex");
  bind(a.lib, a.device_count, "nvmlDeviceGetCount_v2", "nvmlDeviceGetCount");
  bind(a.lib, a.power_usage, "nvmlDeviceGetPowerUsage");
  bind(a.lib, a.temperature, "nvmlDeviceGetTemperature");
  bind(a.lib, a.utilization, "nvmlDeviceGetUtilizationRates");
  bind(a.lib, a.limit, "nvmlDeviceGetPowerManagementLimit");
  bind(a.lib, a.constraints, "nvmlDeviceGetPowerManagementLimitConstraints");
  bind(a.lib, a.default_limit, "nvmlDeviceGetPowerManagementDefaultLimit");
  bind(a.lib, a.enforced, "nvmlDeviceGetEnforcedPowerLimit");
  bind(a.lib, a.clock, "nvmlDeviceGetClockInfo");
  bind(a.lib, a.max_clock, "nvmlDeviceGetMaxClockInfo");
  bind(a.lib, a.mem_clocks, "nvmlDeviceGetSupportedMemoryClocks");
  bind(a.lib, a.gfx_clocks, "nvmlDeviceGetSupportedGraphicsClocks");
  bind(a.lib, a.reasons, "nvmlDeviceGetCurrentClocksEventReasons", "nvmlDeviceGetCurrentClocksThrottleReasons");
  bind(a.lib, a.mgmt_mode, "nvmlDeviceGetPowerManagementMode");
  bind(a.lib, a.persistence, "nvmlDeviceGetPersistenceMode");
  bind(a.lib, a.set_limit, "nvmlDeviceSetPowerManagementLimit");
  bind(a.lib, a.lock, "nvmlDeviceSetGpuLockedClocks");
  bind(a.lib, a.reset, "nvmlDeviceResetGpuLockedClocks");
  if (!a.init || a.init() != NVML_SUCCESS) {
    if (why) *why = "nvmlInit failed: the driver library is there but the driver did not start";
    dlclose(a.lib);
    return nullptr;
  }
  return std::make_unique<NvmlDevice>(a);
}

}  // namespace omniagent
