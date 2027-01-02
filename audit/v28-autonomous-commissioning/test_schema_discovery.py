# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
import unittest
from schema_discovery import discover
from commission import inventory
class Tests(unittest.TestCase):
    def test_structural_discovery_no_knob_names(self):
        leaf={"type":"integer","minimum":1,"maximum":10,"x-omni-probe-step":1,"x-omni-unit":"count","x-omni-owner":"rig","x-omni-reversible":True}
        schema={"properties":{"arbitrary":leaf,"readonly":dict(leaf,readOnly=True),"unbounded":{"type":"integer"},"nested":{"properties":{"a/b":leaf}},"composed":{"oneOf":[leaf]}}}
        live,cs,rows=discover({"arbitrary":5,"readonly":5,"unbounded":30,"nested":{"a/b":2},"composed":5,"unknown":8},schema,resource_identity="sandbox:1",schema_origin="fixture")
        self.assertEqual({c.identity for c in cs},{"sandbox:1/arbitrary","sandbox:1/nested/a~1b"})
        self.assertTrue(all(r["status"]!="eligible_for_isolated_probe" for r in inventory(live,cs,set())))
        self.assertEqual(next(r["status"] for r in rows if r["id"].endswith("readonly")),"read_only")
    def test_read_only_propagates(self):
        _,cs,_=discover({"a":{"b":1}},{"properties":{"a":{"readOnly":True,"properties":{"b":{"type":"integer","minimum":0,"maximum":2,"x-omni-probe-step":1,"x-omni-unit":"count","x-omni-owner":"rig","x-omni-reversible":True}}}}},resource_identity="r",schema_origin="fixture")
        self.assertEqual(cs,[])
if __name__=="__main__":unittest.main()
