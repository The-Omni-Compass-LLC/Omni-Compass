#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Inspect each resolved target in existing live wire test before/mid/after snapshots.

No writes. Commanded direction is not autonomous control, or proof of useful capacity.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from qualify_diagnosis_v28 import target


PHASES = ('s0', 'mid1', 's3', 'mid2', 's4')


def index(snapshot):
    by = defaultdict(list)
    unresolved = []
    for e in snapshot['entries']:
        k = target(e)
        if k is None:
            unresolved.append(e.get('muscle_id'))
        else:
            by[k].append(e)
    return by, unresolved


def evaluate(snapshots):
    indexes = {p: index(snapshots[p]) for p in PHASES}
    targets = sorted(set().union(*(set(v[0]) for v in indexes.values())))
    rows = []
    for key in targets:
        entries = {p: indexes[p][0].get(key, []) for p in PHASES}
        unique = all(len(v) == 1 and 'original' in v[0] for v in entries.values())
        row = {'target': list(key), 'muscles': sorted({e['muscle_id'] for v in entries.values() for e in v}),
               'identity_and_readback_complete': unique}
        if not unique:
            row['status'] = 'unverified: missing or ambiguous readback'
        else:
            v = {p: entries[p][0]['original'] for p in PHASES}
            row['readbacks'] = v
            row['more_command_changed_setting'] = v['mid1'] != v['s0']
            row['less_command_changed_setting'] = v['mid2'] != v['s0']
            row['after_more_restored_native'] = v['s3'] == v['s0']
            row['after_less_restored_native'] = v['s4'] == v['s0']
            row['distinct_non_native_readbacks'] = row['more_command_changed_setting'] and row['less_command_changed_setting'] and v['mid1'] != v['mid2']
            row['status'] = ('both commanded changes and restoration observed' if row['distinct_non_native_readbacks'] and row['after_more_restored_native'] and row['after_less_restored_native'] else 'not fully exercised or not restored')
        rows.append(row)
    return {'resolved_targets': len(rows), 'rows': rows,
            'both_commanded_changes_and_restored': sum(r['status'] == 'both commanded changes and restoration observed' for r in rows),
            'unresolved_muscles_by_phase': {p: v[1] for p,v in indexes.items()},
            'source_refusals_by_phase': {p: snapshots[p].get('refused',[]) for p in PHASES},
            'limitation':'Readbacks show changed settings and restoration, not the benefit, direction of useful capacity, or who caused a change. Use the original signed/actuation logs for attribution; missing directions or settings remain unqualified.'}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--receipt', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a=p.parse_args(argv)
    from legal import TOP
    raw={phase:(a.receipt/phase/'snapshot.json').read_bytes() for phase in PHASES}
    report={'notice':TOP, 'inputs_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},
            **evaluate({k:json.loads(v) for k,v in raw.items()}), 'notice_end':TOP}
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
