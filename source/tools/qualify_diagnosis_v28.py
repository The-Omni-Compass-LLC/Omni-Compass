#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Read v28's existing wire snapshot, feed and optional native HPA inventory; never actuate.

An offline qualification report, usable before commissioning either engine twin.
It identifies observable conflicts and missing evidence, not predicted savings.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return n if math.isfinite(n) and n >= 0 else None


def target(e):
    """A resolved snapshot target. A shared write container alone is not a duplicate."""
    if not all(k in e for k in ('resource', 'namespace', 'name', 'muscle_id')):
        return None
    base = (e['resource'], e['namespace'], e['name'])
    if e.get('embed_key') and e.get('embed_pointer'):
        return base + ('embedded-json', e['embed_key'], e['embed_pointer'])
    if e.get('pointer'):
        return base + ('pointer', e['pointer'])
    kind = e.get('list_kind')
    if kind == 'exec' and all(e.get(k) for k in ('exec_cli', 'exec_container', 'field')):
        return base + ('exec', e['exec_cli'], e['exec_container'], e.get('exec_kind', ''), e['field'])
    if e.get('item_sel') and e.get('list_pointer') and e.get('item_field'):
        return base + ('item', e['list_pointer'], e['item_sel'], e['item_field'])
    if e.get('list_pointer') and e.get('field'):
        return base + ('list-field', e['list_pointer'], e['field'])
    if e.get('yaml_key') and e.get('field'):
        return base + ('embedded-text', e['yaml_key'], e['field'])
    return None


def wire_report(snapshot):
    by = defaultdict(list)
    unknown = []
    for e in snapshot['entries']:
        k = target(e)
        if k is None:
            unknown.append(e.get('muscle_id', 'unknown'))
        else:
            by[k].append(e['muscle_id'])
    conflicts = [{'target': list(k), 'muscles': sorted(v)} for k, v in sorted(by.items()) if len(v) > 1]
    # An ancestor JSON pointer and a descendant pointer can overwrite one another.
    pointers = sorted(k for k in by if k[3] == 'pointer')
    overlaps = []
    for i, k in enumerate(pointers):
        for other in pointers[i+1:]:
            if k[:4] != other[:4]:
                break
            if other[4].startswith(k[4] + '/'):
                overlaps.append({'targets': [list(k), list(other)], 'muscles': sorted(by[k] + by[other])})
    return {'entries': len(snapshot['entries']), 'distinct_resolved_targets': len(by),
            'duplicate_resolved_targets': conflicts, 'overlapping_json_pointers': overlaps,
            'unresolved_identity_muscles': sorted(unknown),
            'refused': [{'muscle_id': e.get('muscle_id'), 'reason': e.get('why', 'unspecified')}
                        for e in snapshot.get('refused', [])],
            'limitation': 'Exact resolved identities only. Different APIs or interacting controllers may still compete.'}


def hpa_report(inventory):
    if inventory is None:
        return {'status': 'not supplied', 'competing_targets': [], 'unresolved': []}
    by = defaultdict(set)
    owners = {}
    unresolved = []
    for h in inventory['items']:
        md, spec = h.get('metadata', {}), h.get('spec', {})
        ref = spec.get('scaleTargetRef', {})
        ns, name = md.get('namespace'), md.get('name')
        api, kind, target_name = (ref.get(k) for k in ('apiVersion', 'kind', 'name'))
        if not all((ns, name, api, kind, target_name)):
            unresolved.append(name or 'unnamed HPA')
            continue
        group = api.rsplit('/', 1)[0] if '/' in api else ''
        # Group (not API version) identifies the resource; KEDA-owned HPAs count as one writer each.
        key = (ns, group, kind, target_name)
        by[key].add(name)
        owners[(ns, name)] = sorted(o.get('kind', '') + '/' + o.get('name', '') for o in md.get('ownerReferences', []))
    return {'status': 'inspected HPA inventory only', 'targets': len(by), 'unresolved': unresolved,
            'competing_targets': [{'target': list(k), 'hpas': [{'name': n, 'owners': owners[(k[0], n)]}
                                for n in sorted(names)]} for k, names in sorted(by.items()) if len(names) > 1],
            'limitation': 'Potential multiple replica writers, not proof of actual competing writes or waste. Other controllers require their own inventory.'}


def csv_rows(data):
    # The live writer may be appending; a partial final record has no evidentiary value.
    complete = data[:data.rfind(b'\n') + 1]
    if not complete:
        return [], bool(data)
    return list(csv.DictReader(complete.decode().splitlines())), len(complete) != len(data)


def summarise(values):
    usable = [v for v in values if v is not None]
    return {'valid_samples': len(usable), 'missing_samples': len(values) - len(usable),
            'min': min(usable) if usable else None, 'max': max(usable) if usable else None}


def feed_report(ticks, apps, origin, expected, slo_ms, fail_line):
    body = defaultdict(list)
    rows = defaultdict(list)
    invalid_clock = 0
    for r in ticks:
        t = number(r.get('t'))
        if t is None:
            invalid_clock += 1
        else:
            body[t].append(r)
    for r in apps:
        t = number(r.get('t'))
        if t is None:
            invalid_clock += 1
        else:
            rows[t].append(r)
    # Both twins consume the same time-keyed files. Duplicate ticks or labels are ambiguous.
    ambiguous = sorted(t for t, rr in body.items() if len(rr) != 1)
    paired_times = sorted(t for t in body if len(body[t]) == 1 and t in rows)
    labels = sorted(set(expected) | {r['app'] for r in apps if r.get('app')})
    per = []
    for label in labels:
        vals = defaultdict(list)
        missing = duplicate = 0
        for t in sorted(set(body) - set(ambiguous)):
            rr = [r for r in rows[t] if r.get('app') == label]
            if len(rr) != 1:
                missing += len(rr) == 0
                duplicate += len(rr) > 1
                continue
            r = rr[0]
            for k in ('served_m', 'p95_ms', 'fail'):
                n = number(r.get(k))
                # Prometheus v28 serializes unavailable per-app readings as zero. Keep zero ambiguous.
                if origin == 'prometheus' and n == 0:
                    n = None
                if k == 'fail' and n is not None and n > 1:
                    n = None
                vals[k].append(n)
        per.append({'app': label, 'missing_rows_on_body_ticks': missing, 'duplicate_rows': duplicate,
                    'gauges': {k: summarise(vals[k]) for k in ('served_m', 'p95_ms', 'fail')},
                    'p95_over_slo_samples': (sum(v > slo_ms for v in vals['p95_ms'] if v is not None) if slo_ms is not None else None),
                    'failure_at_or_over_line_samples': (sum(v >= fail_line for v in vals['fail'] if v is not None) if fail_line is not None else None)})
    gauges = {}
    for k in ('p95_ms', 'fail', 'nodes', 'pending', 'power_w', 'pods', 'alloc_m', 'use_m'):
        v = []
        for t, rr in body.items():
            if len(rr) != 1:
                continue
            n = number(rr[0].get(k))
            if k == 'fail' and n is not None and n > 1:
                n = None
            if origin == 'prometheus' and (k in ('pods', 'alloc_m', 'use_m') or (k == 'power_w' and n == 0)):
                n = None
            v.append(n)
        gauges[k] = summarise(v)
    return {'origin': origin, 'ticks': len(ticks), 'app_rows': len(apps), 'invalid_clock_rows': invalid_clock,
            'duplicate_tick_times': ambiguous, 'ticks_without_app_rows': sorted(set(body) - set(rows)),
            'app_times_without_body_tick': sorted(set(rows) - set(body)), 'joined_ticks': len(paired_times),
            'expected_app_inventory_supplied': bool(expected), 'body': gauges, 'applications': per,
            'capacity_ceiling': None, 'recoverable_waste': None, 'net_benefit': None,
            'limitation': 'Observed gauge ranges only. A supplied plant feed may be a model. The Prometheus feed uses zero placeholders and rounds served rates; no physical ceiling, causal gain, or energy saving can be inferred.'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot', type=Path, required=True)
    p.add_argument('--feed', type=Path)
    p.add_argument('--feed-origin', choices=('plant', 'prometheus'))
    p.add_argument('--hpas', type=Path)
    p.add_argument('--expected-app', action='append', default=[])
    p.add_argument('--slo-ms', type=float)
    p.add_argument('--fail-line', type=float)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args(argv)
    if bool(a.feed) != bool(a.feed_origin):
        p.error('--feed and --feed-origin are required together')
    if a.slo_ms is not None and (number(a.slo_ms) is None or a.slo_ms == 0):
        p.error('--slo-ms must be positive and finite')
    if a.fail_line is not None and (number(a.fail_line) is None or a.fail_line > 1):
        p.error('--fail-line must be a share between zero and one')
    from legal import TOP
    snap_bytes = a.snapshot.read_bytes()
    hpa_bytes = a.hpas.read_bytes() if a.hpas else None
    snap = json.loads(snap_bytes)
    report = {'notice': TOP, 'purpose': 'read-only qualification; no settings changed; no benchmark result',
              'inputs_sha256': {'snapshot': sha(snap_bytes)}, 'wiring': wire_report(snap),
              'native_hpa': hpa_report(json.loads(hpa_bytes) if hpa_bytes is not None else None), 'feed': None}
    if a.hpas:
        report['inputs_sha256']['hpas'] = sha(hpa_bytes)
    if a.feed:
        tp, ap = a.feed / 'ticks.csv', a.feed / 'apps.csv'
        tick_bytes, app_bytes = tp.read_bytes(), ap.read_bytes()
        ticks, partial_t = csv_rows(tick_bytes)
        apps, partial_a = csv_rows(app_bytes)
        report['inputs_sha256'].update({'ticks': sha(tick_bytes), 'apps': sha(app_bytes)})
        report['feed'] = feed_report(ticks, apps, a.feed_origin, a.expected_app, a.slo_ms, a.fail_line)
        report['feed']['partial_final_records_ignored'] = {'ticks': partial_t, 'apps': partial_a}
    report['decision_authority'] = 'None. The existing Omni brain and operator commissioning remain the only actuation authority.'
    report['notice_end'] = TOP
    a.out.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
