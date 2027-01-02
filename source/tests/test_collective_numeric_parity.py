# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest,random,subprocess,tempfile,math
from pathlib import Path
from omnicompass.core import State, Params,control_command
from omni_v28.group_realization import predict
class Parity(unittest.TestCase):
    def test_original_cpp_numerical_path(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            exe=Path(tmp)/"check"
            subprocess.run(["g++","-std=c++17","-O2","-ffp-contract=off","-I",str(root/"cpp/include"),str(root/"cpp/src/core.cpp"),str(root/"cpp/v28/collective_numeric_check.cpp"),"-o",str(exe)],check=True,capture_output=True)
            rng=random.Random(20270102);cases=[]
            for _ in range(1500):
                x=State(*(rng.uniform(-.8,.8) for _ in range(6)))
                t=rng.uniform(0,10);dt=rng.uniform(.001,.1);u=rng.uniform(-25,25)
                cases.append((x,t,dt,u))
            inp="".join(" ".join(str(v) for v in (*x.as_tuple(),t,dt,u))+"\n" for x,t,dt,u in cases)+"0 0 0 0 0 0 0 0 0\n"
            r=subprocess.run([str(exe)],input=inp,text=True,capture_output=True,check=True)
            lines=r.stdout.splitlines();self.assertEqual(len(lines),len(cases)+1);self.assertEqual(lines[-1],"REFUSED")
            for row,(x,t,dt,u) in zip(lines,cases):
                actual=list(map(float,row.split()))
                expect=[control_command(x,Params(),t,1)[0],*predict(x,Params(),t,dt,u).as_tuple(),0]
                self.assertEqual(len(actual),len(expect))
                for a,b in zip(actual,expect):self.assertTrue(math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12),(a,b))
if __name__=="__main__":unittest.main()
