# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Dragonfly's own published benchmark, run native and with Omni-Compass on top, in Dragonfly's own columns.

Dragonfly shows itself with memtier_benchmark (its README, "Benchmarks"): `-c 20 -t 4 -d 256 --distinct-client-seed`,
run as SET (`--ratio 1:0`) and as GET (`--ratio 0:1`), judged on operations a second, P99 and P99.9, and memory. This
harness runs that same command against the same Dragonfly binary at Dragonfly's own default settings, once native and
once with the Omni-Compass brain on top, and writes the same columns for both, followed by the blanket metric set.

The brain's live wires are the same numbers: memtier's own per-second stream (memtier's StatsD output: operations a
second, P50 to P99.99 and the maximum for that second) and the server's CPU. The final columns are memtier's own totals
over every request of each run (its JSON file), so the receipt reads exactly as Dragonfly's table does.

Only live settings (CONFIG SET) are governed here. A start-up setting needs a restart, and a restart empties the store
the benchmark writes and reads; a fair restart needs a replica handover first, which this run does not do."""
import sys, os, re, json, time, math, pathlib, statistics, signal, subprocess, socket, threading, queue, platform
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from omni_v28.brain import Brain
import resp_sandbox_v28 as X
from resp_sandbox_v28 import Conn, BIN
import resp_selfwire_v28 as S
from omnicompass.student_t import t95

MT = str(pathlib.Path(os.environ['OMNI_MEMTIER']).resolve())
OUT = pathlib.Path(os.environ.get('OMNI_RECEIPT', 'vendor-receipt.json'))
OUT.parent.mkdir(parents=True, exist_ok=True)
# Dragonfly's README command (m5.large client); --test-time is the arm length below.
VENDOR = ['-c', '20', '-t', '4', '-d', '256', '--distinct-client-seed']
TESTS = {'SET': '1:0', 'GET': '0:1'}
PCT = '50,95,99,99.9,99.99,100'
PORT = 17379
SLO = 50.
REPS = int(os.environ.get('OMNI_VENDOR_PAIRS', '3'))
BASE_TICKS = int(os.environ.get('OMNI_VENDOR_TICKS', '120'))
assert REPS >= 2 and BASE_TICKS >= 100
WINDOWS = 2
# The brain's service line (its slo_ms). The brain places the body in its band from the tail it reads: at a line of 50 ms
# a Dragonfly answering in under 1 ms sat at the floor of the band, so the brain only ever gave resources back and never
# tried a harder setting. The line is set once, before any arm, from Dragonfly's own native P99 in the sham windows
# (nothing written), so native sits at the band's middle: line = native P99 / 0.55 (the brain's position reads
# (tail - line/10) / (line - line/10)). It is the same line for every Omni-Compass arm and is written in the receipt.
LINE = None
# Dragonfly's defaults: no thread cap, no memory cap. Loopback only; no snapshot file (nothing written to disk).
NATIVE = {'bind': '127.0.0.1', 'dbfilename': ''}
X.HARNESS = NATIVE
CPU_READER = set()
ENERGY = None
R = {'scope': 'isolated non-production evaluation on one machine; not a production authorization',
     'source': os.environ.get('GITHUB_SHA'), 'run': os.environ.get('GITHUB_RUN_ID'),
     'vendor_benchmark': {
         'source': "Dragonfly README, section 'Benchmarks' (github.com/dragonflydb/dragonfly)",
         'tool': 'memtier_benchmark', 'command': VENDOR, 'tests': {'SET': '--ratio 1:0', 'GET': '--ratio 0:1'},
         'vendor_columns': ['operations a second', 'P99 latency', 'P99.9 latency', 'memory in use'],
         'blanket_columns': ['mean, P50, P95, P99.99, maximum latency', 'KB a second', 'hits and misses a second',
                             'connection errors', 'server CPU seconds, CPU per operation, CPU-seconds a second',
                             'peak resident memory', 'operations per machine-second (work per dollar on one machine)',
                             'energy: not exposed (no meter on this machine)']},
     'native_settings': dict(NATIVE), 'deviations': [], 'host': {}, 'discovery': [], 'arms': {}, 'errors': []}


def save():
    tmp = OUT.with_suffix('.tmp'); tmp.write_text(json.dumps(R, indent=2, allow_nan=False)); tmp.replace(OUT)


def cpu(p):
    """Server CPU seconds: scheduler runtime in nanoseconds summed over every server thread (same reader both arms)."""
    total = 0
    for t in pathlib.Path(f'/proc/{p.pid}/task').iterdir():
        try: total += int((t / 'schedstat').read_text().split()[0])
        except (OSError, ValueError, IndexError): pass
    if total > 0:
        CPU_READER.add('schedstat ns, all server threads'); return total / 1e9
    CPU_READER.add('utime+stime clock ticks (schedstat unavailable)')
    a = pathlib.Path(f'/proc/{p.pid}/stat').read_text().split(') ')[1].split()
    return (int(a[11]) + int(a[12])) / os.sysconf('SC_CLK_TCK')


def info(c, section='STATS'):
    out = {}
    for row in c.cmd('INFO', section).splitlines():
        if ':' not in row: continue
        k, v = row.split(':', 1)
        try:
            n = float(v)
            if math.isfinite(n) and n >= 0: out[k] = n
        except ValueError: pass
    return out


def stop(p, log):
    p.terminate()
    try: p.wait(timeout=10)
    except subprocess.TimeoutExpired: p.kill(); p.wait()
    log.close()


def interrupt(signum, frame): raise KeyboardInterrupt('interrupted')
signal.signal(signal.SIGTERM, interrupt)


class Energy:
    """Electricity from the chip's own energy counters (RAPL: /sys/class/powercap/*/energy_uj, the package domains),
    read before and after each measured run. It counts the whole processor package (Dragonfly, memtier and everything
    else on the machine) in both arms alike. Each attempt and its outcome go into the receipt: when this machine has no
    such counter, or it cannot be read, the energy rows are marked GRAY with what was tried and why no reading came."""
    def __init__(self):
        self.domains = []; self.tried = []
        base = pathlib.Path('/sys/class/powercap')
        if not base.exists():
            self.tried.append('/sys/class/powercap: not present on this machine (no RAPL energy counter exposed)')
        else:
            for d in sorted(base.iterdir()):
                f = d / 'energy_uj'
                if not f.exists() or ':' not in d.name or d.name.count(':') != 1: continue   # package domains only
                try:
                    int(f.read_text()); top = int((d / 'max_energy_range_uj').read_text())
                    self.domains.append((f, top)); self.tried.append(f'{d.name}: readable')
                except (OSError, ValueError) as e:
                    self.tried.append(f'{d.name}: present but not readable ({e.__class__.__name__})')
            if not self.domains and not self.tried: self.tried.append('/sys/class/powercap: no package energy domain')
        self.available = bool(self.domains)

    def read(self):
        return [int(f.read_text()) for f, _ in self.domains] if self.available else None

    def joules(self, a, b):
        if a is None or b is None: return None
        return sum(((y - x) % top if y < x else y - x) for (x, y, (_, top)) in zip(a, b, self.domains)) / 1e6


class Server:
    def __init__(self, port):
        self.port = port
        try:
            self.p, self.log = X.start(port)
        except RuntimeError as e:
            # Some kernels refuse io_uring to an unprivileged runner; Dragonfly's own fallback is epoll. Used for every
            # arm alike once needed, and written in the receipt.
            if NATIVE.get('force_epoll') == 'true': raise
            NATIVE['force_epoll'] = 'true'; R['native_settings'] = dict(NATIVE)
            R['deviations'].append(f'io_uring start failed here ({e!r}); every server runs with --force_epoll=true')
            save(); self.p, self.log = X.start(port)
        self.c = Conn(port); self.last = 0.

    def cpu(self):
        try: self.last = cpu(self.p)
        except OSError: pass
        return self.last

    def memory(self):
        m = info(self.c, 'MEMORY'); st = {}
        for row in pathlib.Path(f'/proc/{self.p.pid}/status').read_text().splitlines():
            k, _, v = row.partition(':')
            if k in ('VmHWM', 'VmRSS'): st[k] = int(v.split()[0]) / 1024.
        return {'peak_rss_mb': st.get('VmHWM'), 'rss_mb': st.get('VmRSS'),
                'used_memory_mb': m.get('used_memory', 0) / 2**20, 'used_memory_peak_mb': m.get('used_memory_peak', 0) / 2**20}

    def close(self):
        try: self.c.close()
        except OSError: pass
        stop(self.p, self.log)


class Stream:
    """One memtier run with Dragonfly's command. memtier's own StatsD stream is read live, one record a second."""
    def __init__(self, srv, test, seconds, label):
        self.srv = srv
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); self.sock.bind(('127.0.0.1', 0))
        self.sock.settimeout(.5)
        self.json = pathlib.Path(f'memtier_{label}.json').resolve(); self.json.unlink(missing_ok=True)
        self.logf = open(f'memtier_{label}.log', 'w')
        self.cmd = [MT, '-s', '127.0.0.1', '-p', str(srv.port), *VENDOR, '--ratio', TESTS[test], '--test-time', str(seconds),
                    '--hide-histogram', '--print-percentiles', PCT, '--json-out-file', str(self.json),
                    '--statsd-host', '127.0.0.1', '--statsd-port', str(self.sock.getsockname()[1]), '--statsd-run-label', 'omni']
        self.q = queue.Queue(); self.cpu0 = srv.cpu(); self.last_cpu = self.cpu0; self.last_t = None; self.last_err = 0.
        self.p = subprocess.Popen(self.cmd, stdout=self.logf, stderr=subprocess.STDOUT)
        self.th = threading.Thread(target=self._read, daemon=True); self.th.start()

    def _close_tick(self, cur):
        # A record is one second of memtier's own counting; the server CPU is read when its first datagram arrives.
        if cur is None or 'connections' not in cur: return    # the zeros memtier sends after its last second
        cur['cpu_s'] = max(0., cur['cpu_total'] - self.last_cpu); self.last_cpu = cur['cpu_total']
        cur['dt'] = 1. if self.last_t is None else cur['arrived'] - self.last_t; self.last_t = cur['arrived']
        e = cur.get('connection_errors', self.last_err); cur['errors'] = max(0., e - self.last_err); self.last_err = e
        self.q.put(cur)

    def _read(self):
        cur = None
        while True:
            try: d, _ = self.sock.recvfrom(65536)
            except socket.timeout:
                if self.p.poll() is not None: break
                continue
            except OSError: break                        # the stream was closed by kill(): stop reading
            for line in d.decode(errors='replace').splitlines():
                m = re.match(r'memtier\.omni\.([a-z0-9_]+):([-0-9.eE]+)\|', line)
                if not m: continue
                k, v = m.group(1), float(m.group(2))
                if k == 'ops_sec':
                    self._close_tick(cur); cur = {'arrived': time.monotonic(), 'cpu_total': self.srv.cpu()}
                if cur is not None: cur[k] = v
        self._close_tick(cur); self.q.put(None)

    def tick(self, timeout=15.):
        try: return self.q.get(timeout=timeout)
        except queue.Empty: return None

    def kill(self):
        if self.p.poll() is None:
            self.p.terminate()
            try: self.p.wait(timeout=10)
            except subprocess.TimeoutExpired: self.p.kill(); self.p.wait()
        self.logf.close(); self.sock.close()

    def finish(self, wait_s):
        self.p.wait(timeout=wait_s); self.th.join(timeout=5); self.logf.close(); self.sock.close()
        if self.p.returncode != 0: raise RuntimeError(f'memtier exit {self.p.returncode}; see {self.logf.name}')
        return json.loads(self.json.read_text())


def tick_lat(t):
    """One second of memtier's own live percentiles. A second with no work is read as the deadline (no answer is never
    fast)."""
    if t.get('ops_sec', 0) <= 0:
        return {'mean': SLO, 'p50': SLO, 'p95': SLO, 'p99': SLO, 'p999': SLO, 'p9999': SLO, 'max': SLO}
    if 'latency_p99' not in t:
        # Work done but memtier sent no percentiles for that second (its last, partial second): the second's mean
        # stands in for every percentile rather than a false stall.
        m = t.get('latency_ms', SLO); return {k: m for k in ('mean', 'p50', 'p95', 'p99', 'p999', 'p9999', 'max')}
    return {'mean': t.get('latency_ms', SLO), 'p50': t['latency_p50'], 'p95': t['latency_p95'], 'p99': t['latency_p99'],
            'p999': t['latency_p99_9'], 'p9999': t['latency_p99_99'], 'max': t['latency_p100']}


def sample(ticks, counters=None):
    """The brain's and the screen's reading: Dragonfly's own columns, live. The brain's latency input is the vendor's
    P99 for the window (Dragonfly's first tail column); the work is memtier's operations; the cost is server CPU."""
    ops = sum(t.get('ops_sec', 0.) for t in ticks); errs = sum(t['errors'] for t in ticks)
    lat = [tick_lat(t) for t in ticks]; c = sum(t['cpu_s'] for t in ticks); el = sum(t['dt'] for t in ticks)
    p99 = statistics.mean(x['p99'] for x in lat)
    fail = 1. if ops <= 0 else errs / (ops + errs)
    return {'offered': int(ops + errs), 'work': int(ops), 'verified': int(ops), 'errors': int(errs), 'fail': fail,
            'p95': p99, 'brain_latency_input': 'vendor P99 (memtier live, per second)',
            'latency_ms': {k: statistics.mean(x[k] for x in lat) for k in lat[0]},
            'pending': 0, 'pods': 1, 'nodes': 1, 'power_w': 0, 'cpu_s': c, 'elapsed_s': el,
            'signals': {'p95_ms': p99, 'cpu_per_verified': c / max(1., ops), 'useful_fraction': 1. - fail, 'work_rate': ops / max(1e-9, el),
                        'pending_fraction': 0., **(counters or {})}}


def counters_per_op(pre, after, ops):
    return {k: (after[k] - pre[k]) / max(1., ops) for k in set(pre) & set(after)
            if after[k] >= pre[k] and re.search(r'total|count|calls|commands|bytes|usec', k, re.I)
            and re.search(r'queue|batch|pipeline|squash|yield|throttl|schedule|memory|defrag|garbage|preempt', k, re.I)}


def discover():
    """The same response screen as the self-wiring harness, with Dragonfly's own SET command as the load and memtier's
    own live numbers as the readings. Sham probes (nothing written) must pass silent first."""
    global WINDOWS
    docs, manual = S.manual(BIN); pathlib.Path('vendor-manual.txt').write_text(manual)
    srv = Server(PORT); st = Stream(srv, 'SET', 7200, 'discovery'); c = Conn(PORT)
    try:
        def measure():
            st.tick()                                    # the second in which the setting changed is not scored
            pre = info(c); ticks = [st.tick() for _ in range(WINDOWS)]; after = info(c)
            if any(t is None for t in ticks): raise RuntimeError('memtier stream ended during the screen')
            return sample(ticks, counters_per_op(pre, after, sum(t.get('ops_sec', 0.) for t in ticks)))
        for _ in range(5): st.tick()                     # warm-up seconds
        # Calibrate the screen on this machine: the smallest response floor (2%, 4%, then the default 8%) and the shortest
        # phase (2, 4, 8 seconds) at which sham probes, nothing written, stay silent and safe. A fixed 8% floor hid every
        # change of a few percent (run 53060064029); the floor used is the one the shams earn, written in the receipt.
        R['noise_floor'] = []; clean = False
        for floor in (.02, .04, .08):
            S.REL_FLOOR = floor
            for w in (2, 4, 8):
                WINDOWS = w; trials = S.sham(measure)
                clean = all(t['safe'] and not t['response'] for t in trials)
                R['noise_floor'].append({'floor': floor, 'windows': w, 'clean': clean, 'trials': trials}); save()
                print('NOISE', json.dumps({'floor': floor, 'windows': w, 'clean': clean, 'flags': [(sorted(t['response']), t['safe']) for t in trials]}), flush=True)
                if clean: break
            if clean: break
        if not clean:
            R['stop_reason'] = 'sham probes not silent at an 8% floor and 8 seconds a phase: the screen cannot separate a setting from noise here'
            save(); return {}
        R['screen'] = {'response_floor': S.REL_FLOOR, 'seconds_per_phase': WINDOWS}
        global LINE
        native_p99 = statistics.median(x for row in R['noise_floor'] for t in row['trials'] for x in t['p95'])
        LINE = native_p99 / 0.55
        R['service_line'] = {'native_p99_ms': native_p99, 'line_ms': LINE,
                             'rule': 'native P99 over every sham window, divided by 0.55: native at the middle of the band'}
        def checkpoint(records): R['discovery'] = records; save()
        records, active = S.commission(c, docs, measure, checkpoint)
        R['qualified_fields'] = active; R['config_count'] = len(records); save()
        for r in records:
            if 'probes' not in r: continue
            tried = [(side, e.get('target'), e.get('verdict') or e.get('error')) for side, es in r['probes'].items() for e in es]
            print('SETTING', json.dumps({'field': r['field'], 'native': r.get('native'), 'status': r['status'],
                  'direction': r.get('empirical_direction', r.get('direction_hypothesis')), 'tried': tried,
                  'kept_values': r.get('depth_values')}), flush=True)
        print('COMMISSION', json.dumps({'discovered': len(records), 'states': {x: sum(r['status'] == x for r in records)
              for x in sorted({r['status'] for r in records})}, 'active': active}), flush=True)
        return active
    finally:
        st.kill(); c.close(); srv.close()


def prefill(srv, label):
    """GET reads stored data: before each GET run (both arms alike) the vendor's command writes the whole default key
    range once, in order (memtier's own fill: --key-pattern P:P -n allkeys)."""
    t = time.monotonic()
    with open(f'memtier_{label}_fill.log', 'w') as log:
        rc = subprocess.run([MT, '-s', '127.0.0.1', '-p', str(srv.port), *VENDOR, '--ratio', '1:0', '--key-pattern', 'P:P',
                             '-n', 'allkeys', '--hide-histogram'], stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
    if rc != 0: raise RuntimeError(f'prefill memtier exit {rc}')
    return {'seconds': time.monotonic() - t, 'keys': srv.c.cmd('DBSIZE')}


def totals(j, test):
    a = j['ALL STATS']; t = a['Totals']; pl = t.get('Percentile Latencies', {})
    return {'ops_per_s': t['Ops/sec'], 'p99_ms': pl.get('p99.00'), 'p999_ms': pl.get('p99.90'),
            'mean_ms': t['Average Latency'], 'p50_ms': pl.get('p50.00'), 'p95_ms': pl.get('p95.00'),
            'p9999_ms': pl.get('p99.99'), 'max_ms': t['Max Latency'], 'kb_per_s': t['KB/sec'],
            'hits_per_s': t.get('Hits/sec'), 'misses_per_s': t.get('Misses/sec'),
            'connection_errors': t.get('Connection Errors', 0), 'operations': t['Count'],
            'duration_s': a['Runtime']['Total duration'] / 1000.}


def run_arm(test, pair, mode, active, ticks):
    key = f'{test}:{pair + 1}:{mode}'; port = PORT + 1 + 2 * pair + (mode == 'omni') + (10 if test == 'GET' else 0)
    srv = Server(port); arm = {'test': test, 'mode': mode, 'samples': [], 'writes': [], 'events': [], 'handback': {}}
    R['arms'][key] = arm; save()
    live = active if mode == 'omni' else {}
    st = None
    try:
        if test == 'GET': arm['prefill'] = prefill(srv, key.replace(':', '_'))
        native = S.live(srv.c)
        for k, steps in live.items():
            if k not in native or not S.same(native[k], steps[0]): raise RuntimeError('configuration drift ' + k)
        brain = None
        if live:
            ms = [{'id': k, 'part': 'body', 'silo': 'resp', 'max_more': int(1 in v), 'max_less': int(-1 in v)} for k, v in live.items()]
            brain = Brain(ms, {'tick_s': 1., 'settle_s': 2., 'settle_floor_s': 2., 'settle_cap_s': 10., 'batch_ticks': 2,
                               'batches': 4, 'slo_ms': LINE or SLO, 'recheck_s': 1800.})
        e0 = ENERGY.read()
        st = Stream(srv, test, ticks, key.replace(':', '_')); clock = time.monotonic(); prior_ctl = 0.; n = 0
        while True:
            t = st.tick()
            if t is None: break
            n += 1; s = sample([t]); s['t'] = time.monotonic() - clock
            arm['samples'].append({'t': round(s['t'], 3), 'ops': s['work'], 'errors': s['errors'], 'cpu_s': round(s['cpu_s'], 6),
                                   **{k: round(v, 4) for k, v in s['latency_ms'].items()}})
            if brain is not None:
                if n == ticks - 36:
                    for m in brain.ms: m['max_more'] = m['max_less'] = 0    # last 36 seconds: everything handed back
                s['resource_costs'] = {'cpu_seconds': s['cpu_s'] + prior_ctl}
                t0 = time.process_time(); dec = brain.tick(s)
                for k, d in dec['writes']:
                    S.apply(srv.c, k, live[k][d]); arm['writes'].append({'t': n, 'field': k, 'depth': d, 'readback': S.get(srv.c, k)})
                prior_ctl = time.process_time() - t0; arm['samples'][-1]['controller_cpu_s'] = round(prior_ctl, 6)
                for e in dec['events']: arm['events'].append({'t': n, **e})
                if dec['events']: print(key, n, dec['events'], flush=True)
            if n % 20 == 0: print(key, n, 'ops', s['work'], 'P99', round(s['latency_ms']['p99'], 3), 'CPU', round(s['cpu_s'], 3), flush=True)
        j = st.finish(120); cpu_s = srv.cpu() - st.cpu0; joules = ENERGY.joules(e0, ENERGY.read())
        arm['unfinished'] = brain is not None and brain.trial is not None
        v = totals(j, test)
        v.update({'server_cpu_s': cpu_s, 'cpu_us_per_op': 1e6 * cpu_s / max(1, v['operations']),
                  'server_cpu_s_per_s': cpu_s / max(1e-9, v['duration_s']),
                  'ops_per_machine_s': v['operations'] / max(1e-9, v['duration_s']),
                  'governor_cpu_s': sum(x.get('controller_cpu_s', 0) for x in arm['samples']),
                  'governor_writes': len(arm['writes']), 'energy_j': joules,
                  'energy_uj_per_op': None if joules is None else 1e6 * joules / max(1, v['operations']), **srv.memory()})
        # Omni-Compass's own CPU is charged: total CPU per operation counts the server and the governor together.
        v['total_cpu_us_per_op'] = 1e6 * (cpu_s + v['governor_cpu_s']) / max(1, v['operations'])
        arm['vendor'] = v; arm['memtier_cpu'] = j['ALL STATS'].get('CPU Stats')
        print(key, json.dumps(v), flush=True)
    finally:
        try:
            for k, steps in live.items():
                S.apply(srv.c, k, steps[0]); arm['handback'][k] = S.get(srv.c, k)
        except Exception as e: R['errors'].append(f'handback {key}: {e!r}')
        if st is not None and st.p.poll() is None: st.kill()
        srv.close(); save()


ROWS = [('ops_per_s', 'Operations a second (Dragonfly column)', +1), ('p99_ms', 'P99 latency, ms (Dragonfly column)', -1),
        ('p999_ms', 'P99.9 latency, ms (Dragonfly column)', -1), ('peak_rss_mb', 'Peak memory in use, MB (Dragonfly column)', -1),
        ('mean_ms', 'Mean latency, ms', -1), ('p50_ms', 'P50 latency, ms', -1), ('p95_ms', 'P95 latency, ms', -1),
        ('p9999_ms', 'P99.99 latency, ms', -1), ('max_ms', 'Maximum latency, ms', -1), ('kb_per_s', 'KB a second', +1),
        ('hits_per_s', 'Hits a second', +1), ('misses_per_s', 'Misses a second', -1), ('connection_errors', 'Connection errors', -1),
        ('server_cpu_s', 'Server CPU seconds', -1), ('cpu_us_per_op', 'Server CPU per operation, microseconds', -1),
        ('total_cpu_us_per_op', 'Total CPU per operation incl. Omni-Compass itself, microseconds', -1),
        ('server_cpu_s_per_s', 'Server CPU-seconds a second', -1), ('used_memory_peak_mb', 'Dragonfly used_memory_peak, MB', -1),
        ('ops_per_machine_s', 'Operations per machine-second (work per dollar, same machine)', +1),
        ('energy_j', 'Electricity, joules (processor package)', -1), ('energy_uj_per_op', 'Electricity per operation, microjoules', -1)]


def verdict(pairs, better, noise, writes, why_missing=None):
    """Two readings per row, never averaged away.
    Mark (the founder's order of 1 January 2027: every change shows its direction, however small):
      GAIN - the Omni-Compass mean is better than the native mean by any amount;
      LOSS - worse by any amount;
      EVEN - exactly equal;
      GRAY - not measured (what was tried and why no reading came is written).
    Beyond the noise: whether the change stands clear of this machine's run-to-run noise - the 95% interval of the
    paired change (Student t over the pairs) clear of zero and the mean past the spread between the native runs
    themselves (at least 0.5%). When Omni-Compass changed nothing, the change is noise by construction and says so."""
    vals = [(q['native'], q['omni']) for q in pairs]
    if any(n is None or o is None for n, o in vals):
        return 'GRAY', 'not measured: ' + (why_missing or 'the run produced no reading for it')
    nm = statistics.mean(n for n, _ in vals); om = statistics.mean(o for _, o in vals)
    if om == nm: mark = 'EVEN'
    elif better == 0: mark = 'GRAY'
    else: mark = 'GAIN' if better * (om - nm) > 0 else 'LOSS'
    if mark == 'GRAY': return mark, 'measured; this column has no better direction'
    if writes == 0:
        return mark, 'not beyond the noise: Omni-Compass changed nothing (no setting passed the screen), both arms ran the same settings'
    if mark == 'EVEN': return mark, 'identical'
    if any(n == 0 for n, _ in vals): return mark, 'native value zero: no interval'
    g = [better * 100. * (o - n) / abs(n) for n, o in vals]          # positive = better
    tol = max(0.5, noise or 0.)
    m = statistics.mean(g); h = t95(len(g) - 1) * statistics.stdev(g) / math.sqrt(len(g)) if len(g) > 1 else float('inf')
    lo, hi = m - h, m + h
    clear = (lo > 0 or hi < 0) and abs(m) > tol
    return mark, (f"{'beyond the noise' if clear else 'not beyond the noise'}: 95% interval {lo:+.2f}% to {hi:+.2f}% "
                  f"(positive = better), native spread {tol:.2f}%")


def table():
    out = {}
    for test in TESTS:
        rows = []
        writes = sum(len(R['arms'].get(f'{test}:{i}:omni', {}).get('writes', [])) for i in range(1, REPS + 1))
        for f, name, better in ROWS:
            pairs = []
            for i in range(1, REPS + 1):
                n = R['arms'].get(f'{test}:{i}:native', {}).get('vendor', {}).get(f)
                o = R['arms'].get(f'{test}:{i}:omni', {}).get('vendor', {}).get(f)
                ch = None if n in (None, 0) or o is None else 100. * (o - n) / abs(n)
                pairs.append({'native': n, 'omni': o, 'change_pct': ch})
            # Run-to-run noise on this machine: the spread between the native runs themselves (nothing governed).
            nat = [p['native'] for p in pairs if p['native'] is not None]
            noise = (100. * (max(nat) - min(nat)) / abs(statistics.mean(nat))) if len(nat) > 1 and statistics.mean(nat) else None
            miss = ('tried the chip energy counter: ' + '; '.join(ENERGY.tried)) if f.startswith('energy') else None
            mark, why = verdict(pairs, better, noise, writes, miss)
            nm = statistics.mean(nat) if nat else None
            om = [p['omni'] for p in pairs if p['omni'] is not None]
            om = statistics.mean(om) if om else None
            rows.append({'field': f, 'name': name, 'pairs': pairs, 'native_mean': nm, 'omni_mean': om,
                         'change_pct': None if not nm or om is None else 100. * (om - nm) / abs(nm),
                         'native_spread_pct': noise, 'verdict': mark, 'reading': why})
        out[test] = rows
        out[test + ' tally'] = tally(rows)
        out[test + ' Omni-Compass own cost'] = {
            'changes_made': writes,
            'governor_cpu_s': sum(R['arms'].get(f'{test}:{i}:omni', {}).get('vendor', {}).get('governor_cpu_s') or 0 for i in range(1, REPS + 1)),
            'charged_in': 'Total CPU per operation incl. Omni-Compass itself'}
    # One final number across the tests: the geometric mean of each test's number, both readings.
    ts = [out[t + ' tally'] for t in TESTS if out.get(t + ' tally', {}).get('rows_index_pct') is not None]
    if ts:
        out['combined'] = {k: 100. * (math.exp(statistics.mean(math.log(1 + x[k] / 100.) for x in ts)) - 1)
                           for k in ('rows_index_pct', 'omni_index_pct')}
    return out


# Rows in a test's tally and one number: each distinct measurement once (KB a second, hits, the server's own memory count,
# server-only CPU and CPU-seconds repeat these; total CPU includes Omni-Compass's own), electricity counted once measured.
INDEX_ROWS = ('ops_per_s', 'p99_ms', 'p999_ms', 'peak_rss_mb', 'mean_ms', 'p50_ms', 'p95_ms', 'p9999_ms', 'max_ms',
              'total_cpu_us_per_op', 'ops_per_machine_s', 'connection_errors', 'energy_uj_per_op')


def tally(rows):
    """A test's tally of marks and its one number. Every counted row becomes a ratio above 1 when Omni-Compass is better
    (more work: Omni/native; less latency, memory, CPU, errors or energy: native/Omni; equal: 1); the test's number is the
    geometric mean of those ratios, minus one, in percent, so no row weighs more than another. Beside it, the house Omni
    index (tools/omni_index.py's measures: work, P95 speed, machines, energy; raw means, machines equal on one machine)."""
    counted = [r for r in rows if r['field'] in INDEX_ROWS]
    marks = {m: sum(r['verdict'] == m for r in counted) for m in ('GAIN', 'LOSS', 'EVEN', 'GRAY')}
    better = {f: b for f, _, b in ROWS}; ratios = []
    for r in counted:
        n, o = r['native_mean'], r['omni_mean']
        if r['verdict'] == 'GRAY' or n is None or o is None: continue
        if n == o: ratios.append(1.); continue
        if n <= 0 or o <= 0: continue
        ratios.append(o / n if better[r['field']] > 0 else n / o)
    by = {r['field']: r for r in rows}
    def ratio(f, up):
        r = by.get(f)
        if not r or r['native_mean'] in (None, 0) or r['omni_mean'] in (None, 0): return None
        return r['omni_mean'] / r['native_mean'] if up else r['native_mean'] / r['omni_mean']
    house = [x for x in (ratio('ops_per_s', True), ratio('p95_ms', False), 1.0, ratio('energy_j', False)) if x is not None]
    gm = lambda xs: 100. * (math.exp(statistics.mean(math.log(x) for x in xs)) - 1) if xs else None
    return {**marks, 'rows_counted': len(ratios), 'rows_index_pct': gm(ratios), 'omni_index_pct': gm(house),
            'omni_index_measures': 'work, P95 speed, machines (equal, one machine)' + (', energy' if len(house) == 4 else '')}


def main():
    global ENERGY
    ENERGY = Energy(); R['energy_reader'] = {'available': ENERGY.available, 'tried': ENERGY.tried,
                                             'scope': 'whole processor package, both arms alike'}
    R['host'] = {'machine': platform.machine(), 'kernel': platform.release(), 'cpus': os.cpu_count(),
                 'memtotal_mb': int(re.search(r'MemTotal:\s+(\d+)', pathlib.Path('/proc/meminfo').read_text()).group(1)) // 1024,
                 'memtier': subprocess.run([MT, '--version'], capture_output=True, text=True).stdout.splitlines()[0],
                 'dragonfly': re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run([BIN, '--version'], capture_output=True, text=True).stdout).strip().splitlines()[0]}
    R['deviations'] += ['memtier and Dragonfly share one machine here; Dragonfly ran its client on a separate instance',
                        'no snapshot file is written (--dbfilename empty), so the vendor memory-during-snapshot test is not run',
                        'memtier also streams its per-second numbers to the governor over loopback UDP (StatsD), in both arms',
                        f'each run lasts {BASE_TICKS} s or more instead of 100 s, so the brain has time to try each setting',
                        'GET runs read the vendor key range after one ordered fill (the README does not say how it filled)',
                        'start-up settings are not changed during these runs: a restart empties the store being measured']
    save()
    global REPS
    active = discover()
    # Three pairs cannot call a change of a few percent (the 95% interval over three pairs is several percent wide on
    # this machine). When a setting passed the screen, run eight pairs so a real change of that size can be marked.
    if active: REPS = max(REPS, int(os.environ.get('OMNI_VENDOR_PAIRS_ACTIVE', '8')))
    R['pairs'] = REPS
    ticks = max(BASE_TICKS, 36 + 60 * len(active)); R['seconds_per_run'] = ticks; save()
    for test in TESTS:
        for pair in range(REPS):
            for mode in (('native', 'omni') if pair % 2 == 0 else ('omni', 'native')):
                run_arm(test, pair, mode, active, ticks)
            R['table'] = table(); save()
    R['table'] = table(); R['cpu_reader'] = sorted(CPU_READER)
    R['handback_clean'] = all(S.same(a['handback'].get(k), v[0]) for a in R['arms'].values() if a['mode'] == 'omni'
                              for k, v in active.items())
    save()
    for test, rows in R['table'].items():
        if not isinstance(rows, list): print(test, json.dumps(rows), flush=True); continue
        print(f'== Dragonfly {test}: native vs Omni-Compass on top ==', flush=True)
        for r in rows:
            cells = []
            for p in r['pairs']:
                ch = 'n/a' if p['change_pct'] is None else f"{p['change_pct']:+.2f}%"
                cells.append(f"{p['native']} vs {p['omni']} ({ch})")
            print(r['name'], ' | '.join(cells), '=>', r['verdict'], '-', r['reading'], flush=True)
    return 1 if R['errors'] or not R['handback_clean'] else 0


if __name__ == '__main__':
    sys.exit(main())
