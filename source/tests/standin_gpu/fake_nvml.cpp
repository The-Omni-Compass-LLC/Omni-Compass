// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
// Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
// Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
// All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
//
// A stand-in for NVIDIA's driver library (libnvidia-ml.so.1) for the harness's own tests (no GPU on CI). Every call asks the
// stand-in nvidia-smi (tests/standin_gpu/nvidia-smi, its state in $STANDIN_SMI_STATE) and answers in NVML's own units
// (milliwatts, MHz, percent), so the C++ agent's NVML path and the Python governor's nvidia-smi path read and write one
// card the same way. Built by tests/test_cpp_gpu_agent.py:
//   g++ -std=c++20 -shared -fPIC tests/standin_gpu/fake_nvml.cpp -o DIR/libnvidia-ml.so.1
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

namespace {

std::string smi() {
  const char* e = std::getenv("FAKE_NVML_SMI");
  return e ? e : "nvidia-smi";
}

// run the stand-in, return its first line of output (empty on failure)
bool call(const std::string& args, std::string* out) {
  std::string cmd = smi() + " " + args + " 2>/dev/null";
  FILE* p = popen(cmd.c_str(), "r");
  if (!p) return false;
  std::string o;
  char buf[512];
  while (fgets(buf, sizeof(buf), p)) o += buf;
  int rc = pclose(p);
  if (out) *out = o;
  return rc == 0;
}

bool field(unsigned int g, const char* f, double* v) {
  std::string o;
  if (!call("-i " + std::to_string(g) + " --query-gpu=" + f + " --format=csv,noheader,nounits", &o)) return false;
  char* end = nullptr;
  double d = std::strtod(o.c_str(), &end);
  if (end == o.c_str()) return false;
  *v = d;
  return true;
}

int fail(bool ok) { return ok ? 0 : 999; }    // NVML_SUCCESS or NVML_ERROR_UNKNOWN
}  // namespace

extern "C" {
using nvmlDevice_t = void*;
struct nvmlUtilization_t { unsigned int gpu, memory; };

int nvmlInit_v2() { return 0; }
int nvmlShutdown() { return 0; }
const char* nvmlErrorString(int r) { return r == 0 ? "Success" : "Unknown Error"; }
int nvmlDeviceGetHandleByIndex_v2(unsigned int i, nvmlDevice_t* d) {
  *d = reinterpret_cast<nvmlDevice_t>(static_cast<uintptr_t>(i) + 1);
  return 0;
}
static unsigned int idx(nvmlDevice_t d) { return static_cast<unsigned int>(reinterpret_cast<uintptr_t>(d) - 1); }

#define MILLI(name, f)                                                         \
  int name(nvmlDevice_t d, unsigned int* v) {                                  \
    double x;                                                                  \
    if (!field(idx(d), f, &x)) return 999;                                     \
    *v = static_cast<unsigned int>(std::llround(x * 1000.0));                  \
    return 0;                                                                  \
  }
MILLI(nvmlDeviceGetPowerUsage, "power.draw")
MILLI(nvmlDeviceGetPowerManagementLimit, "power.limit")
MILLI(nvmlDeviceGetPowerManagementDefaultLimit, "power.default_limit")
MILLI(nvmlDeviceGetEnforcedPowerLimit, "enforced.power.limit")

int nvmlDeviceGetPowerManagementLimitConstraints(nvmlDevice_t d, unsigned int* mn, unsigned int* mx) {
  double a, b;
  if (!field(idx(d), "power.min_limit", &a) || !field(idx(d), "power.max_limit", &b)) return 999;
  *mn = static_cast<unsigned int>(std::llround(a * 1000.0));
  *mx = static_cast<unsigned int>(std::llround(b * 1000.0));
  return 0;
}
int nvmlDeviceGetTemperature(nvmlDevice_t d, int, unsigned int* t) {
  double x;
  if (!field(idx(d), "temperature.gpu", &x)) return 999;
  *t = static_cast<unsigned int>(std::llround(x));
  return 0;
}
int nvmlDeviceGetUtilizationRates(nvmlDevice_t d, nvmlUtilization_t* u) {
  double x;
  if (!field(idx(d), "utilization.gpu", &x)) return 999;
  u->gpu = static_cast<unsigned int>(std::llround(x));
  u->memory = 0;
  return 0;
}
int nvmlDeviceGetClockInfo(nvmlDevice_t d, int, unsigned int* c) {
  double x;
  if (!field(idx(d), "clocks.sm", &x)) return 999;
  *c = static_cast<unsigned int>(std::llround(x));
  return 0;
}
int nvmlDeviceGetMaxClockInfo(nvmlDevice_t d, int, unsigned int* c) {
  double x;
  if (!field(idx(d), "clocks.max.sm", &x)) return 999;
  *c = static_cast<unsigned int>(std::llround(x));
  return 0;
}
int nvmlDeviceGetSupportedMemoryClocks(nvmlDevice_t, unsigned int* n, unsigned int* c) {
  if (*n < 1) return 7;           // NVML_ERROR_INSUFFICIENT_SIZE
  *n = 1;
  c[0] = 5001;
  return 0;
}
int nvmlDeviceGetSupportedGraphicsClocks(nvmlDevice_t d, unsigned int, unsigned int* n, unsigned int* c) {
  std::string o;
  if (!call("-i " + std::to_string(idx(d)) + " --query-supported-clocks=graphics --format=csv,noheader,nounits", &o)) return 999;
  unsigned int k = 0;
  char* p = o.data();
  while (*p && k < *n) {
    char* end = nullptr;
    double v = std::strtod(p, &end);
    if (end == p) { ++p; continue; }
    c[k++] = static_cast<unsigned int>(v);
    p = end;
  }
  *n = k;
  return 0;
}
int nvmlDeviceGetCurrentClocksEventReasons(nvmlDevice_t d, unsigned long long* m) {
  std::string o;
  if (!call("-i " + std::to_string(idx(d)) + " --query-gpu=clocks_event_reasons.active --format=csv,noheader,nounits", &o)) return 999;
  *m = std::strtoull(o.c_str(), nullptr, 16);
  return 0;
}
int nvmlDeviceGetPowerManagementMode(nvmlDevice_t d, int* mode) {
  std::string o;
  if (!call("-i " + std::to_string(idx(d)) + " --query-gpu=power.management --format=csv,noheader,nounits", &o)) return 999;
  *mode = o.rfind("Enabled", 0) == 0 ? 1 : 0;
  return 0;
}
int nvmlDeviceGetPersistenceMode(nvmlDevice_t, int* mode) { *mode = 1; return 0; }
int nvmlDeviceSetPowerManagementLimit(nvmlDevice_t d, unsigned int mw) {
  return fail(call("-i " + std::to_string(idx(d)) + " -pl " + std::to_string(mw / 1000), nullptr));
}
int nvmlDeviceSetGpuLockedClocks(nvmlDevice_t d, unsigned int lo, unsigned int hi) {
  return fail(call("-i " + std::to_string(idx(d)) + " -lgc " + std::to_string(lo) + "," + std::to_string(hi), nullptr));
}
int nvmlDeviceResetGpuLockedClocks(nvmlDevice_t d) {
  return fail(call("-i " + std::to_string(idx(d)) + " -rgc", nullptr));
}
}
