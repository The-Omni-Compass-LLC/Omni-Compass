# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import qualify_wiring_directions_v28 as Q


def snap(a,b):
    return {'entries':[dict(resource='pods',namespace='data',name='app',muscle_id=k,pointer='/'+k,original=v)
                       for k,v in [('a',a),('b',b)]]}


class TestDirections(unittest.TestCase):
    def test_each_wire_must_move_both_ways_and_restore(self):
        r=Q.evaluate(dict(zip(Q.PHASES,[snap(2,10),snap(3,11),snap(2,10),snap(1,10),snap(2,12)])))
        self.assertEqual(r['both_commanded_changes_and_restored'],1)
        self.assertFalse(r['rows'][1]['after_less_restored_native'])
        self.assertFalse(r['rows'][1]['less_command_changed_setting'])

    def test_missing_readback_is_not_native_fallback(self):
        d={p:snap(2,3) for p in Q.PHASES};d['s4']['entries'].pop()
        r=Q.evaluate(d)
        self.assertFalse(r['rows'][1]['identity_and_readback_complete'])
        self.assertNotIn('after_less_restored_native',r['rows'][1])


if __name__=='__main__':
    unittest.main()
