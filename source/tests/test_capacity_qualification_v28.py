# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import capacity_qualification_v28 as Q


C = dict(rates=[100, 200, 300], duration_s=1100, interval_s=5, min_reps=1, p95_limit_ms=50,
         max_errors=0, max_misses=0, max_backlog=0, max_correctness_failures=0,
         evidence_class='L', workload_sha256='a'*64, budget_sha256='b'*64, work_unit='operations')


def row(arm, rate, p95=20, **updates):
    x = dict(arm=arm, rate=rate, pair_id='1', demand_sha256='c'*64, receipt_sha256='d'*64,
             duration_s=1100, interval_count=220, max_interval_p95_ms=p95, errors=0, misses=0,
             correctness_failures=0, final_backlog=0, work_completed=rate*1100, target_rate_met=True,
             client_saturated=False, receipt_complete=True, **{k:C[k] for k in ('workload_sha256','budget_sha256','work_unit','evidence_class')})
    x.update(updates)
    return x


class CapacityQualification(unittest.TestCase):
    def test_short_burst_cannot_qualify_sustained_capacity(self):
        r = Q.evaluate(C, [row('native',100),row('native',200,duration_s=45,interval_count=9),row('native',300)])
        self.assertEqual(r['ladders']['native']['highest_contiguous_passing_offered_rate'],100)
        self.assertEqual(r['ladders']['native']['first_nonpassing_rung']['status'],'invalid')
        self.assertIsNone(r['observed_difference_pct'])

    def test_matched_ladder_reports_only_observed_grid_difference(self):
        r = Q.evaluate(C, [row('native',100),row('native',200,51),row('native',300,60),
                           row('omni',100),row('omni',200),row('omni',300,60)])
        self.assertEqual(r['observed_difference_in_passing_offered_rate'],100)
        self.assertTrue(r['all_planned_rungs_matched'])
        self.assertIsNone(r['physical_ceiling'])
        self.assertEqual(len(r['measurements']), 6)

    def test_unmatched_demand_and_missing_or_duplicate_receipts_no_comparison(self):
        rows = [row(a,v) for a in Q.ARMS for v in C['rates']]
        rows[-1]['demand_sha256']='e'*64
        self.assertIsNone(Q.evaluate(C,rows)['observed_difference_pct'])
        rows[-1]['demand_sha256']='c'*64
        self.assertIsNone(Q.evaluate(C,rows+[rows[-1]])['observed_difference_pct'])
        self.assertIsNone(Q.evaluate(C,rows[:-1])['observed_difference_pct'])

    def test_client_saturation_and_missing_metric_invalid_not_even(self):
        self.assertEqual(Q.judge(C,row('native',100,client_saturated=True))[0],'invalid')
        self.assertEqual(Q.judge(C,row('native',100,errors=None))[0],'invalid')
        self.assertEqual(Q.judge(C,row('native',100,errors=1))[0],'failed')


if __name__ == '__main__':
    unittest.main()
