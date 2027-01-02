// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
// Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
#pragma once
#include "omnicompass/core.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <stdexcept>
namespace omni_collective {
using omnicompass::State;
using omnicompass::Parameters;
inline std::array<double,6> vector(const State& x) {return {x.E,x.U,x.I_U,x.S,x.B,x.B_dot};}
inline bool finite(const State& x) {auto v=vector(x);return std::all_of(v.begin(),v.end(),[](double y){return std::isfinite(y);});}
inline State predict(State x,const Parameters& p,double t,double dt,double u) {
    if(!finite(x)||!std::isfinite(t)||!std::isfinite(dt)||dt<=0||dt>.1||!std::isfinite(u)||std::abs(u)>omnicompass::U_AUTHORITY)throw std::invalid_argument("invalid prediction contract");
    const auto n=std::max(1,static_cast<int>(std::ceil(dt/.01)));const auto h=dt/n;
    for(int i=0;i<n;++i)x=omnicompass::rk4_step(x,p,t+i*h,h,u);
    if(!finite(x))throw std::invalid_argument("nonfinite prediction");
    return x;
}
inline double command(const State& x,const Parameters& p,double t) {
    if(!finite(x)||!std::isfinite(t))throw std::invalid_argument("invalid command input");
    const auto raw=-omnicompass::derivatives(x,p,t,0).U+omnicompass::KP*(1-x.U);
    if(!std::isfinite(raw))throw std::invalid_argument("nonfinite command");
    return std::clamp(raw,-omnicompass::U_AUTHORITY,omnicompass::U_AUTHORITY);
}
inline double residual(const State& predicted,const State& observed,const std::array<double,6>& scale) {
    auto a=vector(predicted),b=vector(observed);double r=0;
    if(!finite(predicted)||!finite(observed))throw std::invalid_argument("nonfinite states");
    for(std::size_t i=0;i<6;++i){
        if(!std::isfinite(scale[i])||scale[i]<=0)throw std::invalid_argument("invalid scale");
        r=std::max(r,std::abs(a[i]-b[i])/scale[i]);
    }
    if(!std::isfinite(r))throw std::invalid_argument("nonfinite residual");
    return r;
}
// Exact checked integer flow accounting. Overflow refuses instead of wrapping.
inline bool conserved(const std::array<std::uint64_t,3>& lhs,const std::array<std::uint64_t,4>& rhs) {
    auto total=[](const auto& xs){std::uint64_t a=0;for(auto x:xs){if(x>std::numeric_limits<std::uint64_t>::max()-a)throw std::overflow_error("work counter overflow");a+=x;}return a;};
    return total(lhs)==total(rhs);
}
}
