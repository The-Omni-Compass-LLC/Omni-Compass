# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import json, unittest
from types import SimpleNamespace
from omni_v28.feedback_wiring import Capability
from omni_v28.kube_feedback import Binding,KubeNumericInterface

class Api:
    def __init__(self):self.version=1;self.value=2;self.calls=[]
    def __call__(self,cmd,**kw):
        if "patch" in cmd:
            patch=json.loads(cmd[cmd.index("-p")+1]);self.calls.append(patch)
            if patch[0]["value"]!=str(self.version) or patch[1]["value"]!=self.value:
                return SimpleNamespace(returncode=1,stdout="")
            self.value=patch[2]["value"];self.version+=1
        return SimpleNamespace(returncode=0,stdout=json.dumps({"metadata":{"resourceVersion":str(self.version)},"spec":{"count":self.value}}))
def setup(api):
    c=Capability("advertised","count",1,3,1,True,"approved schema","rig")
    return KubeNumericInterface([Binding(c,"example","test","sandbox","/spec/count")],
                                context="test",isolated_namespace="sandbox",run=api)
class Tests(unittest.TestCase):
    def test_atomic_test_and_write(self):
        api=Api();i=setup(api);i.capabilities()
        self.assertTrue(i.compare_and_set("advertised",2,1))
        self.assertEqual(i.read("advertised"),1)
        self.assertTrue(i.compare_and_set("advertised",1,2))
        self.assertEqual(api.value,2)
        self.assertEqual([x["op"] for x in api.calls[0]],["test","test","replace"])
    def test_concurrent_version_refuses_restoration(self):
        api=Api();i=setup(api);i.capabilities()
        self.assertTrue(i.compare_and_set("advertised",2,1))
        api.version+=1
        self.assertFalse(i.compare_and_set("advertised",1,2))
        self.assertEqual(api.value,1)
if __name__=="__main__":unittest.main()
