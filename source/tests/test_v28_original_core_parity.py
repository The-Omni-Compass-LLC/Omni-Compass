# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Verify the original frozen core's Python/C++ derivatives and RK4 on fixed fixtures."""
import dataclasses, pathlib, random, subprocess, tempfile, unittest
from omnicompass.core import State, Params, derivatives, rk4_step
ROOT=pathlib.Path(__file__).resolve().parents[1]

class Tests(unittest.TestCase):
    def test_original_core_python_cpp(self):
        fields=[f.name for f in dataclasses.fields(Params)]
        state=[f.name for f in dataclasses.fields(State)]
        code='#include "omnicompass/core.hpp"\n#include <iostream>\n#include <iomanip>\nusing namespace omnicompass;\nint main(){int n;std::cin>>n;std::cout<<std::setprecision(17);while(n--){State x;Parameters p;double t,h,u;std::cin'+''.join('>>x.'+k for k in state)+''.join('>>p.'+k for k in fields)+'>>t>>h>>u;auto d=derivatives(x,p,t,u);auto y=rk4_step(x,p,t,h,u);std::cout'+''.join('<<d.'+k+'<<" "' for k in state)+''.join('<<y.'+k+'<<" "' for k in state)+'<<"\\n";}}'
        rng=random.Random(20270101)
        cases=[];expected=[]
        for _ in range(128):
            x=State(rng.uniform(0,1),rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(0,2),rng.uniform(-1,1),rng.uniform(-1,1))
            p=Params(delta=rng.uniform(.1,1),mu=rng.uniform(2,6),omega_B=rng.uniform(.1,5),Q_B=rng.uniform(.5,10))
            t=rng.uniform(0,5); h=.01; u=rng.uniform(-3,3)
            cases.append(" ".join(map(str,(*x.as_tuple(),*(getattr(p,k) for k in fields),t,h,u))))
            expected.append((*derivatives(x,p,t,u).as_tuple(),*rk4_step(x,p,t,h,u).as_tuple()))
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d);(d/"parity.cpp").write_text(code)
            subprocess.run(["g++","-std=c++17","-O2","-ffp-contract=off","-I",str(ROOT/"cpp/include"),str(d/"parity.cpp"),str(ROOT/"cpp/src/core.cpp"),"-o",str(d/"parity")],check=True)
            result=subprocess.run([str(d/"parity")],input=str(len(cases))+"\n"+"\n".join(cases)+"\n",text=True,capture_output=True,check=True)
        rows=result.stdout.splitlines();self.assertEqual(len(rows),128)
        for i,(row,ref) in enumerate(zip(rows,expected)):
            actual=list(map(float,row.split()));self.assertEqual(len(actual),12)
            for a,b in zip(actual,ref):self.assertAlmostEqual(a,b,delta=1e-11*max(1,abs(b)),msg=f"fixture {i}")
if __name__=="__main__":unittest.main()
