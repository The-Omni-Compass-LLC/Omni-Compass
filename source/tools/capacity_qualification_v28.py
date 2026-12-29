#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Qualify sustained capacity from a preregistered ascending offered-load ladder.

Read only; no control requests, no extrapolation to a physical maximum, no invented zero measurements.
An adapter must provide the actual measured observations and source identities; this judges their contract.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re


HASH = re.compile(r'^[a-f0-9]{64}$')
ARMS = ('native', 'omni')


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def identity(v):
    return isinstance(v, str) and bool(HASH.fullmatch(v))


def contract(c):
    rates = c['rates']
    if not rates or any(not number(r) or r == 0 for r in rates) or rates != sorted(set(rates)):
        raise ValueError('rates must be positive, unique and ascending')
    if (not number(c['duration_s']) or c['duration_s'] == 0 or
            not number(c['interval_s']) or c['interval_s'] == 0 or c['duration_s'] % c['interval_s']):
        raise ValueError('duration must contain whole positive intervals')
    if not isinstance(c['min_reps'], int) or isinstance(c['min_reps'], bool) or c['min_reps'] < 1:
        raise ValueError('min_reps must be positive')
    for k in ('p95_limit_ms', 'max_errors', 'max_misses', 'max_backlog', 'max_correctness_failures'):
        if not number(c[k]):
            raise ValueError(f'invalid guard {k}')
    if c['evidence_class'] not in ('P', 'L', 'S'):
        raise ValueError('evidence class required')
    if not all(identity(c[k]) for k in ('workload_sha256', 'budget_sha256')) or not c['work_unit']:
        raise ValueError('workload/budget identity and unit required')


def judge(c, x):
    required = ('rate', 'duration_s', 'interval_count', 'max_interval_p95_ms', 'errors', 'misses',
                'correctness_failures', 'final_backlog', 'work_completed')
    reasons = [f'missing or invalid {k}' for k in required if not number(x.get(k))]
    if x.get('arm') not in ARMS or not isinstance(x.get('pair_id'), str) or not x.get('pair_id'):
        reasons.append('missing arm/pair identity')
    if any(not identity(x.get(k)) for k in ('demand_sha256', 'receipt_sha256')):
        reasons.append('missing raw receipt or demand identity')
    for k in ('workload_sha256', 'budget_sha256', 'work_unit', 'evidence_class', 'duration_s'):
        if x.get(k) != c[k]:
            reasons.append(f'contract mismatch: {k}')
    if x.get('rate') not in c['rates'] or x.get('interval_count') != c['duration_s'] / c['interval_s']:
        reasons.append('rate or interval coverage mismatch')
    for k in ('target_rate_met', 'client_saturated', 'receipt_complete'):
        if type(x.get(k)) is not bool:
            reasons.append(f'missing boolean {k}')
    if x.get('receipt_complete') is not True:
        reasons.append('incomplete measurement')
    if reasons:
        return 'invalid', reasons
    failures = []
    for gauge, limit in (('max_interval_p95_ms', 'p95_limit_ms'), ('errors', 'max_errors'),
                         ('misses', 'max_misses'), ('correctness_failures', 'max_correctness_failures'),
                         ('final_backlog', 'max_backlog')):
        if x[gauge] > c[limit]:
            failures.append(f'{gauge} above {limit}')
    if not x['target_rate_met']:
        failures.append('offered demand not sustained')
    if x['client_saturated']:
        # A load-generator bottleneck cannot establish the target system's capacity.
        return 'invalid', ['client saturated', *failures]
    return ('failed', failures) if failures else ('passed', [])


def evaluate(c, samples):
    contract(c)
    groups = defaultdict(list)
    rows = []
    for x in samples:
        status, reasons = judge(c, x)
        row = {'measurement': x, 'status': status, 'reasons': reasons}
        rows.append(row)
        if x.get('arm') in ARMS and number(x.get('rate')) and x['rate'] in c['rates']:
            groups[(x['arm'], x['rate'])].append(row)
    ladders = {}
    for arm in ARMS:
        results = []
        still_contiguous = True
        floor, first_stop = None, None
        for rate in c['rates']:
            rr = groups[(arm, rate)]
            ids = [r['measurement'].get('pair_id') for r in rr]
            unique = all(isinstance(i, str) for i in ids) and len(set(ids)) == len(ids)
            if not rr:
                status = 'missing'
            elif not unique or any(r['status'] == 'invalid' for r in rr):
                status = 'invalid'
            elif any(r['status'] == 'failed' for r in rr):
                status = 'failed'
            elif len(rr) < c['min_reps']:
                status = 'insufficient repetitions'
            else:
                status = 'passed'
            if still_contiguous and status == 'passed':
                floor = rate
            elif still_contiguous:
                still_contiguous = False
                first_stop = {'rate': rate, 'status': status}
            results.append({'rate': rate, 'status': status, 'receipts': len(rr)})
        ladders[arm] = {'highest_contiguous_passing_offered_rate': floor, 'first_nonpassing_rung': first_stop,
                        'rungs': results}
    # All planned rungs must have paired measurement identities, including adverse outcomes.
    matched = True
    for rate in c['rates']:
        pair_maps = []
        for arm in ARMS:
            rr = groups[(arm, rate)]
            pair_maps.append({r['measurement'].get('pair_id'): r['measurement'].get('demand_sha256')
                              for r in rr if r['status'] != 'invalid' and isinstance(r['measurement'].get('pair_id'), str)})
            if len(pair_maps[-1]) != len(rr) or len(rr) < c['min_reps']:
                matched = False
        if pair_maps[0] != pair_maps[1]:
            matched = False
    n, o = (ladders[a]['highest_contiguous_passing_offered_rate'] for a in ARMS)
    delta = None if not matched or n is None or o is None else o - n
    return {'contract': c, 'measurements': rows, 'ladders': ladders, 'all_planned_rungs_matched': matched,
            'observed_difference_in_passing_offered_rate': delta,
            'observed_difference_pct': None if delta is None else 100 * delta / n,
            'physical_ceiling': None, 'recoverable_capacity_beyond_tested_grid': None,
            'interpretation': 'Passing-rate bounds on this measured grid only; not a continuous maximum, causal attribution, a total bill saving or a guarantee. Active governing, restoration and service constraints must be qualified separately.'}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--input', type=Path, required=True)
    a.add_argument('--out', type=Path, required=True)
    args = a.parse_args(argv)
    from legal import TOP
    raw = args.input.read_bytes()
    d = json.loads(raw)
    report = {'notice': TOP, 'input_sha256': hashlib.sha256(raw).hexdigest(),
              **evaluate(d['contract'], d['measurements']), 'notice_end': TOP}
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
