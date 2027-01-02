#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Port Microsoft's Autothrottle test (github.com/microsoft/autothrottle, commit d237d7f3d765) to one GitHub machine.

Their test runs on five Azure machines with Kubernetes 1.20 and the older Linux limit files (cgroup v1). A GitHub machine
has the newer ones (cgroup v2) and holds the four worker machines as a real Kubernetes in containers (kind). Only the
layer that touches the machine is changed; their controllers, their brain, their traffic and their scoring are not:

  worker-daemon.py   each service's processor limit is the same lever, written to its newer file (cpu.max, "quota
                     period") instead of cpu.cfs_quota_us and cpu.cfs_period_us; its meters are read from cpu.stat
                     (usage_usec, nr_periods, nr_throttled, throttled_usec) instead of cpuacct.usage and the old
                     cpu.stat, in the same units their code expects (seconds and counts). The pod's folder is found
                     under the worker's own cgroup root (AT_CGROUP_ROOT: on GitHub, the worker container's folder on the
                     host), and the daemon listens on AT_BIND (one loopback address a worker) instead of every address.
  1.json             each pod's machine name, autothrottle-2..5, becomes the kind worker that plays it.
  (their Omni column, when asked: an 'omni' controller type is added beside theirs; see tools/rivals/omni_scaler.py)

  python3 tools/rivals/autothrottle_port.py AUTOTHROTTLE_DIR [--omni]
"""
import argparse
import pathlib
import re
import sys

NODES = {"autothrottle-2": "autothrottle-worker", "autothrottle-3": "autothrottle-worker2",
         "autothrottle-4": "autothrottle-worker3", "autothrottle-5": "autothrottle-worker4"}

GET_POD_MAP = '''def get_pod_map(namespace, components):
    # (ported to cgroup v2 and to a worker's own cgroup root; see tools/rivals/autothrottle_port.py)
    import os
    name_to_uid = {}
    p = subprocess.run(['kubectl', 'get', 'pods', f'-n={namespace}',
        r'-o=jsonpath={range .items[*]}{.metadata.uid} {.metadata.name}{"\\n"}{end}'],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True, check=True)
    for i in p.stdout.splitlines():
        uid, name = i.split()
        name = name.rsplit('-', 2)[0]
        if name in components:
            assert name not in name_to_uid
            name_to_uid[name] = uid

    root = pathlib.Path(os.environ.get('AT_CGROUP_ROOT', '/sys/fs/cgroup'))
    base = root/'kubelet.slice'/'kubelet-kubepods.slice'
    uid_to_dir = {}
    for qos in ['burstable', 'besteffort']:
        prefix = f'kubelet-kubepods-{qos}-pod'
        for i in (base/f'kubelet-kubepods-{qos}.slice').glob(f'{prefix}*.slice'):
            uid_to_dir[i.name[len(prefix):-len('.slice')].replace('_', '-')] = i
    prefix = 'kubelet-kubepods-pod'
    for i in base.glob(f'{prefix}*.slice'):
        uid_to_dir[i.name[len(prefix):-len('.slice')].replace('_', '-')] = i

    pod_map = {}
    for name in components:
        uid = name_to_uid[name]
        if uid in uid_to_dir:
            pod_map[name] = uid_to_dir[uid]
    return pod_map


def stat_path(pod_map, name, stat):
    # cgroup v2: every reading comes from cpu.stat, the limit is cpu.max
    return pod_map[name]/('cpu.max' if stat.startswith('cpu.max') else 'cpu.stat')


def set_cpu_limit(pod_map, name, limit, period=0.1):
    period_us = round(period * 1e6)
    assert 1000 <= period_us <= 1000000
    if limit is None:
        value = f'max {period_us}'
    else:
        quota_us = round(limit * period_us)
        assert quota_us >= 1000
        value = f'{quota_us} {period_us}'
    stat_path(pod_map, name, 'cpu.max').write_text(value)
'''

READ_OLD = '''    files = {}
    for name in components:
        files[name, 'cpuacct.usage'] = stat_path(pod_map, name, 'cpuacct.usage').open()
        files[name, 'cpu.stat'] = stat_path(pod_map, name, 'cpu.stat').open()
'''
READ_NEW = '''    files = {}
    for name in components:
        files[name, 'cpu.stat'] = stat_path(pod_map, name, 'cpu.stat').open()
'''
LOOP_OLD = '''        for name in components:
            files[name, 'cpuacct.usage'].seek(0)
            stats[name]['cpu_usage'] = files[name, 'cpuacct.usage'].read()
            files[name, 'cpu.stat'].seek(0)
            for line in files[name, 'cpu.stat'].read().splitlines():
                k, v = line.split()
                stats[name][f'cpu_stat.{k}'] = v
'''
LOOP_NEW = '''        for name in components:
            files[name, 'cpu.stat'].seek(0)
            raw = dict(line.split() for line in files[name, 'cpu.stat'].read().splitlines())
            # cgroup v2 names and units, turned into the ones their code reads (nanoseconds as v1 gave them)
            stats[name]['cpu_usage'] = int(raw['usage_usec']) * 1000
            stats[name]['cpu_stat.nr_periods'] = raw.get('nr_periods', '0')
            stats[name]['cpu_stat.nr_throttled'] = raw.get('nr_throttled', '0')
            stats[name]['cpu_stat.throttled_time'] = int(raw.get('throttled_usec', '0')) * 1000
'''


def port(d: pathlib.Path, omni: bool):
    w = d/"worker-daemon.py"
    s = w.read_text()
    start = s.index("def get_pod_map(")
    end = s.index("class ConstScaler")
    s = s[:start] + GET_POD_MAP + "\n\n" + s[end:]
    assert READ_OLD in s and LOOP_OLD in s
    s = s.replace(READ_OLD, READ_NEW).replace(LOOP_OLD, LOOP_NEW)
    bind_old = "server_socket.bind(('0.0.0.0', 12198))"
    assert bind_old in s
    s = s.replace(bind_old, "server_socket.bind((__import__('os').environ.get('AT_BIND', '0.0.0.0'), 12198))")
    s = s.replace("server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)",
                  "server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\n"
                  "    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)")
    if omni:
        here = pathlib.Path(__file__).resolve().parent
        omni_src = (here/"omni_scaler.py").read_text()
        body = omni_src[omni_src.index("# --- begin omni scaler ---"):omni_src.index("# --- end omni scaler ---")]
        s = s.replace("def init_scaler(data):", body + "\n\ndef init_scaler(data):")
        s = s.replace("        'captain': CaptainScaler,\n", "        'captain': CaptainScaler,\n        'omni': OmniScaler,\n")
        assert "'omni': OmniScaler" in s
    w.write_text(s)
    j = d/"hotel-reservation"/"1.json"
    t = j.read_text()
    for old, new in NODES.items():
        t = t.replace(f'"{old}"', f'"{new}"')
    j.write_text(t)
    assert not re.search(r'"autothrottle-[2-5]"', t)
    print("ported:", w, j, "(omni column added)" if omni else "")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("dir", type=pathlib.Path)
    ap.add_argument("--omni", action="store_true")
    a = ap.parse_args(argv)
    port(a.dir, a.omni)
    return 0


if __name__ == "__main__":
    sys.exit(main())
