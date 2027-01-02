# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest
from omni_v28.collective_organism import *
from omni_v28.work_identity import *
class Routes(unittest.TestCase):
    def test_disconnected_cycle_cannot_inflate_work(self):
        ns=tuple(Node(k,"o","l",digest(k),k) for k in ("entry","a","b"))
        t=Topology(ns,(Edge("ab","a","b"),Edge("ba","b","a")),(),digest("scope"))
        counts={"entry":FlowCount(1,1,0,0,0),"a":FlowCount(0,0,0,0,0),"b":FlowCount(0,0,0,0,0)}
        flows={"ab":(1,1),"ba":(1,1)}
        validate_flow(t,flows,counts)  # old count-only invariant accepts the loop
        f=Frame(t.fingerprint(),t.entitlement,digest("rep"),digest("start"),digest({}),0,.04,counts,flows)
        p=WorkProof({"entry":WorkIdentity(("id",),("id",),(),(),()),
                     "a":WorkIdentity((),(),(),(),()),"b":WorkIdentity((),(),(),(),())},
                    {"ab":(("id",),("id",)),"ba":(("id",),("id",))})
        with self.assertRaises(Refused):validate_work(t,f,p)
    def test_mismatched_edge_identities_even_equal_count(self):
        ns=tuple(Node(k,"o","l",digest(k),k) for k in ("a","b"))
        t=Topology(ns,(Edge("ab","a","b"),),(),digest("scope"))
        f=Frame(t.fingerprint(),t.entitlement,digest("rep"),digest("start"),digest({}),0,.04,
          {"a":FlowCount(1,0,0,0,0),"b":FlowCount(0,1,0,0,0)},{"ab":(1,1)})
        p=WorkProof({"a":WorkIdentity(("id",),(),(),(),()),"b":WorkIdentity((),("different",),(),(),())},
                    {"ab":(("id",),("different",))})
        with self.assertRaises(Refused):validate_work(t,f,p)
if __name__=="__main__":unittest.main()
