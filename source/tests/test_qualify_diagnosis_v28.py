# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import qualify_diagnosis_v28 as Q


class DiagnosticQualification(unittest.TestCase):
    def test_resolved_identity_not_catalog_count(self):
        base = {'resource': 'deployments.apps', 'namespace': 'default', 'name': 'api'}
        def entry(mid, ptr):
            return dict(base, muscle_id=mid, pointer=ptr)
        entries = [entry('a', '/spec/replicas'), entry('b', '/spec/replicas'),
                   entry('c', '/spec/template'), entry('d', '/spec/template/spec'),
                   dict(entry('e', '/spec/replicas'), name='other'),
                   dict(base, muscle_id='f', list_pointer='/args', field='--min'),
                   dict(base, muscle_id='g', list_pointer='/args', field='--max'),
                   dict(base, muscle_id='h', field='unknown')]
        report = Q.wire_report({'entries': entries, 'refused': [{'muscle_id': 'i', 'why': 'native'}]})
        self.assertEqual([x['muscles'] for x in report['duplicate_resolved_targets']], [['a', 'b']])
        self.assertEqual([x['muscles'] for x in report['overlapping_json_pointers']], [['c', 'd']])
        self.assertEqual(report['unresolved_identity_muscles'], ['h'])
        self.assertEqual(report['refused'], [{'muscle_id': 'i', 'reason': 'native'}])

    def test_keda_ownership_is_not_an_extra_writer(self):
        def hpa(name, version='apps/v1', target='api', owners=()):
            return {'metadata': {'namespace': 'test', 'name': name, 'ownerReferences': list(owners)},
                    'spec': {'scaleTargetRef': {'apiVersion': version, 'kind': 'Deployment', 'name': target}}}
        one = hpa('generated', owners=[{'kind': 'ScaledObject', 'name': 'keda'}])
        self.assertEqual(Q.hpa_report({'items': [one]})['competing_targets'], [])
        report = Q.hpa_report({'items': [one, hpa('manual', 'apps/v1beta1'), hpa('independent', target='other')]})
        self.assertEqual(len(report['competing_targets']), 1)
        self.assertEqual([h['name'] for h in report['competing_targets'][0]['hpas']], ['generated', 'manual'])

    def test_missing_and_ambiguous_telemetry_never_claim_gain(self):
        ticks = [{'t': str(t), 'p95_ms': '100', 'fail': '0', 'nodes': '2', 'pending': '0', 'power_w': '0', 'pods': '0'} for t in (0, 1, 2, 2)]
        apps = [{'t': '0', 'app': 'api', 'served_m': '5', 'p95_ms': '100', 'fail': '0'},
                {'t': '3', 'app': 'api', 'served_m': '99'}]
        report = Q.feed_report(ticks, apps, 'prometheus', ['api', 'missing'], 50, 0.01)
        self.assertEqual(report['duplicate_tick_times'], [2])
        self.assertEqual(report['app_times_without_body_tick'], [3])
        self.assertEqual(report['body']['power_w']['valid_samples'], 0)
        self.assertEqual(report['body']['fail']['min'], 0)
        self.assertEqual(report['applications'][0]['gauges']['fail']['valid_samples'], 0)
        self.assertEqual(report['applications'][0]['p95_over_slo_samples'], 1)
        self.assertEqual(report['applications'][1]['missing_rows_on_body_ticks'], 2)
        self.assertIsNone(report['capacity_ceiling'])
        self.assertIsNone(report['net_benefit'])

    def test_cli_keeps_exact_input_hash_and_ignores_partial_line(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            snap = root / 'snapshot.json'
            snap.write_text('{"entries": [], "refused": []}')
            (root / 'ticks.csv').write_bytes(b't,p95_ms,fail,nodes,pending\n0,10,0,2,0\n1,')
            (root / 'apps.csv').write_bytes(b't,app,served_m,p95_ms,fail\n0,api,0,10,0\n')
            out = root / 'qualification.json'
            self.assertEqual(Q.main(['--snapshot', str(snap), '--feed', str(root), '--feed-origin', 'plant', '--out', str(out)]), 0)
            r = json.loads(out.read_text())
            self.assertEqual(r['inputs_sha256']['ticks'], Q.sha((root / 'ticks.csv').read_bytes()))
            self.assertTrue(r['feed']['partial_final_records_ignored']['ticks'])
            self.assertEqual(r['feed']['applications'][0]['gauges']['served_m']['min'], 0)
            self.assertEqual(r['notice'], r['notice_end'])


if __name__ == '__main__':
    unittest.main()
