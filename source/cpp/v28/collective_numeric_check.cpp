// SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
#include "collective_numeric.hpp"
#include <iostream>
#include <iomanip>
int main(){
    using namespace omni_collective;
    const Parameters p{4.2,0,0,1.7,.38,.5,1.35,1,0,1,.5,1,2,1,2.5,.12,.10,4,4.2,4.2,1,.1};
    State x;double t,dt,u;
    std::cout<<std::setprecision(17);
    while(std::cin>>x.E>>x.U>>x.I_U>>x.S>>x.B>>x.B_dot>>t>>dt>>u){
        try{
            auto y=predict(x,p,t,dt,u);
            std::cout<<command(x,p,t);
            for(auto v:vector(y))std::cout<<' '<<v;
            std::cout<<' '<<residual(y,y,{1,1,1,1,1,1})<<'\n';
        }catch(const std::exception&){std::cout<<"REFUSED\n";}
    }
    if(!conserved({0,100,0},{0,100,0,0})||conserved({0,100,0},{0,99,0,0}))return 2;
    try{conserved({std::numeric_limits<std::uint64_t>::max(),1,0},{0,0,0,0});return 3;}catch(const std::overflow_error&){}
}
