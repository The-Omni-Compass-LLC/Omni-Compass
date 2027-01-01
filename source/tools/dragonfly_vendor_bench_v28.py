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

Live settings are written with CONFIG SET. A start-up setting (the thread count, for one) is changed by a replica
handover that keeps the data: see Server.handover. Part-load tests ('SET@35') hold Dragonfly's command at a share of its
own full-speed rate, where real servers spend most of their hours; they are labelled as Omni-Compass's addition."""
import sys, os, re, json, time, math, pathlib, statistics, signal, subprocess, socket, threading, queue, platform, random, hashlib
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
# Tests for this run (OMNI_VENDOR_TESTS, comma-separated). 'SET' and 'GET' are Dragonfly's own commands at full speed,
# exactly as its README runs them. 'SET@35' is the same command held at 35% of plain Dragonfly's full-speed rate on this
# machine (memtier's own --rate-limiting, per connection): part load, where real servers spend most of their hours. The
# part-load tests are Omni-Compass's addition to the vendor's test and are labelled so.
TEST_LIST = [t.strip() for t in os.environ.get('OMNI_VENDOR_TESTS', 'SET').split(',') if t.strip()]
def spec(test):
    """'SET', 'GET', 'SETp30' (Dragonfly's own pipeline mode, --pipeline=30), each optionally '@35' (held at 35% of plain
    Dragonfly's full-speed rate). Returns (command, share of full speed or None)."""
    name, _, pct = test.partition('@'); return re.sub(r'p\d+$', '', name), (float(pct) / 100. if pct else None)
def pipeline(test):
    m = re.search(r'p(\d+)', test.partition('@')[0]); return int(m.group(1)) if m else 1
TESTS = {t: {'SET': '1:0', 'GET': '0:1'}[spec(t)[0]] for t in TEST_LIST}
RATE = {}                          # per-connection requests a second for the part-load tests, from the calibration
CONNS = 80                         # -c 20 x -t 4
# Commission under the same operation, pipeline and load as the actual comparison.
# The workflow gives each job exactly one test. Reject mixed regimes rather than reuse an
# identification result from a different workload.
if len(TEST_LIST)!=1:
    raise ValueError('one workload regime per autonomous qualification job')
SCREEN_TEST = TEST_LIST[0]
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
# (nothing written): a typical native second sits at or below the band's middle and native's 1-in-100 worst second below
# the wall (the brain's position reads (tail - line/10) / (line - line/10); the wall is 0.95). It is the same line for
# every Omni-Compass arm and is written in the receipt.
LINE = None
BATCH_TICKS = int(os.environ.get('OMNI_BATCH_TICKS', '4'))
# A process that has just taken over is still warming up: its CPU an operation fell from about 20 to 14 microseconds over
# its first 20 to 25 seconds (smoke run, 2 threads, part load). Those seconds are in the arm's totals (charged), but the
# brain is not fed them as if they were the new setting's steady effect.
WARMUP_S = int(os.environ.get('OMNI_WARMUP_S', '25'))
# Keep the old process as a standby during a trial (instant undo) or not (undo by a fresh copy). A standby makes every write
# also stream to it: on write-heavy load that roughly doubles the CPU a write costs for as long as the trial lasts.
STANDBY = os.environ.get('OMNI_HANDOVER_STANDBY', '0') == '1'
CALIBRATING = [False]; NATIVE_SECONDS = []
# Dragonfly's defaults: no thread cap, no memory cap. Loopback only; no snapshot file (nothing written to disk).
NATIVE = {'bind': '127.0.0.1', 'dbfilename': ''}
X.HARNESS = NATIVE
CPU_READER = set()
ENERGY = None
R = {'scope': 'isolated non-production evaluation on one machine; not a production authorization',
     'work_verification_scope':'memtier reports completed operations; not an independent per-operation correctness oracle',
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


FRONT_ADDR = '127.0.0.2'               # the clients' address for Dragonfly; redirected to the serving process's port


def _nat(op, front, to):
    subprocess.run((['sudo', '-n'] if os.geteuid() else []) + ['iptables', '-t', 'nat', op, 'OUTPUT', '-p', 'tcp', '-d', FRONT_ADDR,
                   '--dport', str(front), '-j', 'REDIRECT', '--to-ports', str(to)], check=True, capture_output=True)


def _rss_mb(pid):
    try:
        for row in pathlib.Path(f'/proc/{pid}/status').read_text().splitlines():
            if row.startswith('VmRSS:'): return int(row.split()[1]) / 1024.
    except OSError: pass
    return 0.


def _rep(c):
    return dict(l.split(':', 1) for l in c.cmd('INFO', 'REPLICATION').splitlines() if ':' in l)


class Server:
    """One Dragonfly the clients reach at a fixed front address (127.0.0.2:front), which the kernel redirects to the
    serving process's own port, in every arm alike (measured: the redirect changes neither CPU per operation nor the tail).

    A start-up setting (a restart wire) is changed by a handover that keeps the data. A new process starts with the new
    value as a live replica of the serving one and copies the whole store while the old one keeps serving; then writes
    pause on the old one (CLIENT PAUSE WRITE) until the replica has everything, the replica is promoted (REPLICAOF NO ONE),
    the front is pointed at it, the old one's client connections are closed (the clients reconnect through the front and
    resend what was in flight: memtier's --reconnect-on-error --retry-on-error, in every arm), and the old process stays
    on as a standby replica of the new one, so a trial the brain refuses is undone in milliseconds by promoting it back.
    When the brain keeps a setting the standby is stopped. Nothing is free: the copy, the standby's CPU and memory, the
    pause and the clients' reconnect gap all land in the run's own numbers."""
    def __init__(self, port, over=None):
        self.port = port; self.front = port + 7000; self.over = dict(over or {}); self.dead_cpu = 0.; self.handovers = []
        self.pair_peak_mb = 0.; self.standby = None                 # (process, log, port, over)
        try:
            self.p, self.log = X.start(port, self.over)
        except RuntimeError as e:
            # Some kernels refuse io_uring to an unprivileged runner; Dragonfly's own fallback is epoll. Used for every
            # arm alike once needed, and written in the receipt.
            if NATIVE.get('force_epoll') == 'true': raise
            NATIVE['force_epoll'] = 'true'; R['native_settings'] = dict(NATIVE)
            R['deviations'].append(f'io_uring start failed here ({e!r}); every server runs with --force_epoll=true')
            save(); self.p, self.log = X.start(port, self.over)
        self.c = Conn(port); self.last = 0.
        _nat('-I', self.front, port); self.routed = port

    def cpu(self):
        try:
            self.last = self.dead_cpu + cpu(self.p) + (cpu(self.standby[0]) if self.standby else 0.)
        except OSError: pass
        return self.last

    def _route(self, to):
        _nat('-I', self.front, to); _nat('-D', self.front, self.routed); self.routed = to

    def _pause_until_caught_up(self,rport):
        """Disposable string-workload handover: bounded consistency check under a write pause.
        Equal key counts alone cannot establish data integrity. Sampling is not a full-store proof."""
        if self.c.cmd('CLIENT','PAUSE','10000','WRITE')!='OK':raise RuntimeError('write pause refused')
        rc=None;success=False;deadline=time.monotonic()+5.;want=None
        try:
            rc=Conn(rport)
            while time.monotonic()<deadline:
                want=self.c.cmd('DBSIZE')
                if 'lag=0' in _rep(self.c).get('slave0','') and rc.cmd('DBSIZE')==want:
                    # Only string keys in this benchmark. SCAN is bounded in time, MGET checks
                    # the same key/value sample on both sides. No complete data-integrity claim.
                    cursor='0';keys=[]
                    while len(keys)<32 and time.monotonic()<deadline:
                        cursor,batch=self.c.cmd('SCAN',cursor,'COUNT','32')
                        keys.extend(k for k in batch if k not in keys)
                        if str(cursor)=='0':break
                    keys=keys[:32]
                    if want and not keys:raise RuntimeError('no key sample obtained')
                    left=self.c.cmd('MGET',*keys) if keys else []
                    right=rc.cmd('MGET',*keys) if keys else []
                    if left!=right or any(v is None for v in left) or time.monotonic()>=deadline:
                        raise RuntimeError('replica sample mismatch or verification timeout')
                    self.last_integrity={'keys':want,'sampled_keys':len(keys),'matched':True,
                        'sample_sha256':hashlib.sha256(json.dumps(list(zip(keys,left)),ensure_ascii=True).encode()).hexdigest(),
                        'scope':'bounded decoded string sample, not exhaustive or binary-safe verification'}
                    success=True;return want
                time.sleep(.01)
            raise RuntimeError('replica not verified before pause budget elapsed')
        finally:
            if rc is not None:rc.close()
            if not success:self.c.cmd('CLIENT','UNPAUSE')

    def _retire_current_to(self, np_, nlog, nport, nover, keep_standby):
        """Promote the caught-up replica, route the front to it, close the old one's clients, keep it as the standby."""
        c_new = Conn(nport)
        if c_new.cmd('REPLICAOF', 'NO', 'ONE') != 'OK': raise RuntimeError('replica promotion refused')
        self.pair_peak_mb = max(self.pair_peak_mb, _rss_mb(self.p.pid) + _rss_mb(np_.pid))
        self._route(nport)
        self.stagger_reconnect(self.c)                              # its writes are paused; the clients move over
        old = (self.p, self.log, self.port, self.over)
        self.p, self.log, self.port, self.over, self.c = np_, nlog, nport, dict(nover), c_new
        if keep_standby:
            cs = Conn(old[2]); cs.cmd('REPLICAOF', '127.0.0.1', str(nport)); cs.close(); self.standby = old
        else:
            self.dead_cpu += cpu(old[0]); old[0].kill(); old[0].wait(); old[1].close()

    def stagger_reconnect(self, c=None, spread_s=1.5):
        """Close every client connection of a process one at a time, in random order, spread over spread_s seconds; the
        clients reconnect through the front (memtier waits 1 s before reconnecting). Closing them all at once left
        memtier's rate-held clients sending in step, which changes Dragonfly's CPU by itself (1.80 to 1.31 CPU-s/s with
        nothing changed); one at a time keeps them out of step (1.69)."""
        c = c or self.c; me = str(c.cmd('CLIENT', 'ID'))
        ids = [m.group(1) for r in c.cmd('CLIENT', 'LIST').splitlines() for m in [re.search(r'\bid=(\d+)', r)]
               if m and m.group(1) != me and 'flags=S' not in r and 'flags=M' not in r]
        random.Random(len(self.handovers)).shuffle(ids)
        for i in ids:
            try: c.cmd('CLIENT', 'KILL', 'ID', i)
            except Exception: pass
            time.sleep(spread_s / max(1, len(ids)))
        return len(ids)

    def drop_standby(self):
        if not self.standby: return
        sp, slog = self.standby[0], self.standby[1]
        try: self.dead_cpu += cpu(sp)
        except OSError: pass
        sp.kill(); sp.wait(); slog.close(); self.standby = None

    def handover(self, over, live_values, keep_standby=True):
        t0 = time.monotonic(); over = dict(over)
        if self.standby and self.standby[3] == over:                # undo: the standby already holds this setting
            sp, slog, sport, sover = self.standby; self.standby = None
            cs = Conn(sport); deadline = t0 + 120
            while not (_rep(cs).get('master_link_status') == 'up' and _rep(cs).get('master_sync_in_progress', '1') == '0'):
                if time.monotonic() > deadline: raise RuntimeError('standby not caught up in 120 s')
                time.sleep(.02)
            for k, v in live_values.items(): S.apply(cs, k, v)
            cs.close(); t_sync = time.monotonic() - t0; tp = time.monotonic()
            keys = self._pause_until_caught_up(sport)
            self._retire_current_to(sp, slog, sport, sover, keep_standby=False)
            kind = 'undo: standby promoted'
        else:
            self.drop_standby()
            new_port = self.port + 100 + len(self.handovers) % 60
            if new_port == self.port: new_port += 1
            np_, nlog = X.start(new_port, {**over, 'replicaof': f'127.0.0.1:{self.port}'}); nc = Conn(new_port)
            deadline = t0 + 600
            while True:
                r = _rep(nc)
                if r.get('master_link_status') == 'up' and r.get('master_sync_in_progress', '1') == '0': break
                if time.monotonic() > deadline: raise RuntimeError('replica did not finish its copy in 600 s')
                time.sleep(.05)
            for k, v in live_values.items(): S.apply(nc, k, v)
            nc.close(); t_sync = time.monotonic() - t0; tp = time.monotonic()
            try: keys = self._pause_until_caught_up(new_port)
            except Exception:
                np_.kill(); np_.wait(); nlog.close(); raise
            self._retire_current_to(np_, nlog, new_port, over, keep_standby)
            kind = 'new process; the old one kept as standby' if keep_standby else 'new process'
        rec = {'to': over, 'kind': kind, 'copy_s': round(t_sync, 3), 'pause_to_switch_s': round(time.monotonic() - tp, 3),
               'total_s': round(time.monotonic() - t0, 3), 'keys_matched_at_switch': keys, 'keys_after': self.c.cmd('DBSIZE'),
               'pair_rss_mb': round(self.pair_peak_mb, 1),'integrity':self.last_integrity}
        self.handovers.append(rec); return rec

    def memory(self):
        m = info(self.c, 'MEMORY'); st = {}
        for row in pathlib.Path(f'/proc/{self.p.pid}/status').read_text().splitlines():
            k, _, v = row.partition(':')
            if k in ('VmHWM', 'VmRSS'): st[k] = int(v.split()[0]) / 1024.
        if self.standby: self.pair_peak_mb = max(self.pair_peak_mb, _rss_mb(self.p.pid) + _rss_mb(self.standby[0].pid))
        peak = max(st.get('VmHWM') or 0., self.pair_peak_mb)
        return {'peak_rss_mb': peak, 'rss_mb': st.get('VmRSS'), 'handover_pair_peak_mb': self.pair_peak_mb or None,
                'used_memory_mb': m.get('used_memory', 0) / 2**20, 'used_memory_peak_mb': m.get('used_memory_peak', 0) / 2**20}

    def close(self):
        self.drop_standby()
        try: self.c.close()
        except OSError: pass
        stop(self.p, self.log)
        try: _nat('-D', self.front, self.routed)
        except Exception as e: R['errors'].append(f'front redirect removal: {e!r}')


class Stream:
    """One memtier run with Dragonfly's command. memtier's own StatsD stream is read live, one record a second."""
    def __init__(self, srv, test, seconds, label):
        self.srv = srv
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); self.sock.bind(('127.0.0.1', 0))
        self.sock.settimeout(.5)
        self.json = pathlib.Path(f'memtier_{label}.json').resolve(); self.json.unlink(missing_ok=True)
        self.logf = open(f'memtier_{label}.log', 'w')
        rate = ['--rate-limiting', str(RATE[test])] if RATE.get(test) else []
        if pipeline(test) > 1: rate += ['--pipeline', str(pipeline(test))]
        self.cmd = [MT, '-s', FRONT_ADDR, '-p', str(srv.front), *VENDOR, '--ratio', {'SET': '1:0', 'GET': '0:1'}[spec(test)[0]], *rate, '--test-time', str(seconds),
                    '--reconnect-on-error', '--retry-on-error',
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

    def drain(self):
        out = []
        while True:
            try:
                x = self.q.get_nowait()
                if x is None: self.q.put(None); break
                out.append(x)
            except queue.Empty: break
        return out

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


LAT_FIELDS={'mean':'latency_ms','p50':'latency_p50','p95':'latency_p95','p99':'latency_p99',
            'p999':'latency_p99_9','p9999':'latency_p99_99','max':'latency_p100'}

def tick_lat(t):
    """Missing or invalid measurements stay missing; no mean substitution or invented deadline."""
    def measured(k):
        x=t.get(k)
        return x if isinstance(x,(int,float)) and math.isfinite(x) and x>0 and t.get('ops_sec',0)>0 else None
    return {k:measured(v) for k,v in LAT_FIELDS.items()}

def sample(ticks, counters=None):
    """Mean of per-window vendor readings; not pooled request percentiles.
    Whole-arm quantiles come directly from memtier's JSON in totals()."""
    ops=sum(t.get('ops_sec',0.) for t in ticks); errs=sum(t['errors'] for t in ticks)
    lat=[tick_lat(t) for t in ticks]; c=sum(t['cpu_s'] for t in ticks); el=sum(t['dt'] for t in ticks)
    metrics={k:statistics.mean(x[k] for x in lat) if all(x[k] is not None for x in lat) else None for k in LAT_FIELDS}
    p99=metrics['p99']; fail=1. if ops<=0 else errs/(ops+errs)
    valid=ops>0 and el>0 and c>0 and all(metrics[k] is not None for k in LAT_FIELDS)
    signals={'cpu_per_verified':c/max(1.,ops),'useful_fraction':1.-fail,
             'work_rate':ops/max(1e-9,el),'pending_fraction':0.,**(counters or {})}
    if p99 is not None: signals['p95_ms']=p99
    return {'offered':int(ops+errs),'work':int(ops),'verified':int(ops),'errors':int(errs),'fail':fail,
            'p95':p99,'brain_latency_input':'vendor P99 (memtier live, per second)',
            'latency_ms':metrics,'telemetry_valid':valid,'pending':0,'pods':1,'nodes':1,
            'power_w':0,'cpu_s':c,'elapsed_s':el,'signals':signals}


def counters_per_op(pre, after, ops):
    return {k: (after[k] - pre[k]) / max(1., ops) for k in set(pre) & set(after)
            if after[k] >= pre[k] and re.search(r'total|count|calls|commands|bytes|usec', k, re.I)
            and re.search(r'queue|batch|pipeline|squash|yield|throttl|schedule|memory|defrag|garbage|preempt', k, re.I)}


def discover():
    """The same response screen as the self-wiring harness, with Dragonfly's own SET command as the load and memtier's
    own live numbers as the readings. Sham probes (nothing written) must pass silent first."""
    global WINDOWS
    docs, manual = S.manual(BIN); pathlib.Path('vendor-manual.txt').write_text(manual)
    srv = Server(PORT); st=None; c=None
    try:
        if spec(SCREEN_TEST)[0]=='GET': R['discovery_prefill']=prefill(srv,'discovery');save()
        st=Stream(srv,SCREEN_TEST,7200,'discovery');c=Conn(PORT)
    except BaseException:
        if st is not None:st.kill()
        srv.close();raise
    try:
        def measure():
            st.tick()                                    # the second in which the setting changed is not scored
            pre = info(c); ticks = [st.tick() for _ in range(WINDOWS)]; after = info(c)
            if CALIBRATING[0]: NATIVE_SECONDS.extend(y for x in ticks if x is not None for y in [tick_lat(x)['p99']] if y is not None)
            if any(t is None for t in ticks): raise RuntimeError('memtier stream ended during the screen')
            return sample(ticks, counters_per_op(pre, after, sum(t.get('ops_sec', 0.) for t in ticks)))
        for _ in range(5): st.tick()                     # warm-up seconds
        # Calibrate the screen on this machine: the smallest response floor (2%, 4%, then the default 8%) and the shortest
        # phase (2, 4, 8 seconds) at which sham probes, nothing written, stay silent and safe. A fixed 8% floor hid every
        # change of a few percent (run 53060064029); the floor used is the one the shams earn, written in the receipt.
        R['noise_floor'] = []; clean = False; CALIBRATING[0] = True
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
        CALIBRATING[0] = False
        secs = sorted(NATIVE_SECONDS)
        if not secs: raise RuntimeError('no valid native tail telemetry')
        med = statistics.median(secs); q99 = secs[min(len(secs) - 1, int(.99 * len(secs)))]
        LINE = max(med / 0.55, q99 / 0.90)
        R['service_line'] = {'native_p99_median_ms': med, 'native_p99_q99_second_ms': q99, 'seconds': len(secs), 'line_ms': LINE,
                             'rule': 'every native second of the sham calibration: the line puts a typical native second at or '
                                     'below the band\'s middle (median / 0.55) and native\'s 1-in-100 worst second below the '
                                     'wall (q99 / 0.90), whichever is higher'}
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
        live_names = set(S.live(c))
    finally:
        st.kill(); c.close(); srv.close()
    return {**active, **{'flag:' + k: v for k, v in restart_screen(manual, live_names).items()}}


TRIALS = [0]
def trial(over):
    """A fresh Dragonfly started with these start-up values under the same load: 3 warm-up seconds, then WINDOWS
    scored seconds, then stopped. Ports rotate so a closing socket never blocks the next start."""
    TRIALS[0] += 1; port = PORT + 300 + TRIALS[0] % 50
    srv=Server(port,over);st=None;c=None
    try:
        if spec(SCREEN_TEST)[0]=='GET': prefill(srv,f'trial{TRIALS[0]}')
        st=Stream(srv,SCREEN_TEST,3600,f'trial{TRIALS[0]}');c=Conn(port)
        for _ in range(WARMUP_S):
            if st.tick() is None:raise RuntimeError('stream ended during restart warmup')
        pre = info(c); ticks = [st.tick() for _ in range(WINDOWS)]; after = info(c)
        if any(t is None for t in ticks): raise RuntimeError('memtier stream ended during a restart trial')
        x = sample(ticks, counters_per_op(pre, after, sum(t.get('ops_sec', 0.) for t in ticks)))
        x['started_with'] = {k: S.flag_value(srv.p.pid, k, v) for k, v in over.items()}
        return x
    finally:
        if st is not None:st.kill()
        if c is not None:c.close()
        srv.close()


def restart_screen(manual, live_names):
    """Start-up settings Dragonfly's help lists and the running server does not let be changed. The same screen, each
    A, B and A2 a fresh process under this run's load. Restart shams (fresh processes, nothing changed) must pass silent
    first. The concurrency class (threads, workers, pools, shards, I/O) is judged first, then the rest, inside a time
    budget; whatever the budget leaves is written as not judged."""
    global WINDOWS
    budget = float(os.environ.get('OMNI_RESTART_BUDGET_MIN', '75'))
    R['restart_noise_floor'] = []
    for w in sorted({WINDOWS, 8}):
        WINDOWS = w; trials = S.sham_restart(trial)
        clean = all(t['safe'] and not t['response'] for t in trials)
        R['restart_noise_floor'].append({'windows': w, 'clean': clean, 'trials': trials}); save()
        print('RESTART NOISE', json.dumps({'windows': w, 'clean': clean, 'flags': [(sorted(t['response']), t['safe']) for t in trials]}), flush=True)
        if clean: break
    else:
        R['restart_stop'] = 'restart shams not silent at 8 seconds a phase; start-up settings not judged'; save(); return {}
    flags = S.startup_flags(manual); R['startup_flags_listed'] = len(flags)
    order = lambda k, desc: 0 if re.search(r'thread|worker|pool|shard|concurren|parallel|proactor|\bio\b', k + ' ' + desc, re.I) else 1
    def checkpoint(records): R['restart_discovery'] = records; save()
    records, active = S.commission_restart(flags, live_names, NATIVE, trial, checkpoint, order=order,
                                           deadline=time.monotonic() + 60 * budget)
    R['restart_qualified'] = active; save()
    for r in records:
        if 'probes' not in r and r['status'] != 'not_judged_time_budget': continue
        tried = [(side, e.get('target'), e.get('verdict') or e.get('error')) for side, es in (r.get('probes') or {}).items() for e in es]
        print('START-UP SETTING', json.dumps({'field': r['field'], 'native': r.get('native'), 'status': r['status'],
              'tried': tried, 'kept_values': r.get('depth_values')}), flush=True)
    print('RESTART COMMISSION', json.dumps({'listed': len(flags), 'judged': len(records),
          'states': {x: sum(r['status'] == x for r in records) for x in sorted({r['status'] for r in records})}, 'active': active}), flush=True)
    return active


def calibrate_rate():
    """For the part-load tests: plain Dragonfly's full-speed rate on this machine (Dragonfly's SET command, 12 seconds,
    the median of the last 8), then each part-load test's per-connection rate."""
    if not any(spec(t)[1] for t in list(TESTS) + [SCREEN_TEST]): return
    srv=Server(PORT+250);st=None
    try:
        operation=spec(SCREEN_TEST)[0]
        if operation=='GET':prefill(srv,'rate_calibration')
        st=Stream(srv,operation,14,'rate_calibration')
        ticks = [t for t in iter(st.tick, None)]
        full = statistics.median(t['ops_sec'] for t in ticks[-8:])
    finally:
        if st is not None:st.kill()
        srv.close()
    for t in list(TESTS) + [SCREEN_TEST]:
        frac = spec(t)[1]
        if frac: RATE[t] = max(1, int(frac * full / CONNS))
    R['part_load'] = {'native_calibration_operation':operation,'native_full_rate_ops_per_s': full, 'per_connection_rate': dict(RATE), 'connections': CONNS}
    print('PART LOAD', json.dumps(R['part_load']), flush=True); save()


def prefill(srv, label):
    """GET reads stored data: before each GET run (both arms alike) the vendor's command writes the whole default key
    range once, in order (memtier's own fill: --key-pattern P:P -n allkeys)."""
    t = time.monotonic()
    with open(f'memtier_{label}_fill.log', 'w') as log:
        rc = subprocess.run([MT, '-s', FRONT_ADDR, '-p', str(srv.front), *VENDOR, '--ratio', '1:0', '--key-pattern', 'P:P',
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
    key = f'{test}:{pair + 1}:{mode}'
    port = PORT + 1 + 2 * (pair % 10) + (mode == 'omni') + 20 * TEST_LIST.index(test)
    srv = Server(port); arm = {'test': test, 'mode': mode, 'samples': [], 'writes': [], 'events': [], 'handback': {},
                               'handovers': [], 'handover_seconds_not_fed_to_brain': 0}
    R['arms'][key] = arm; save()
    mapping = active if mode == 'omni' else {}
    live = {k: v for k, v in mapping.items() if not k.startswith('flag:')}
    flags = {k[5:]: v for k, v in mapping.items() if k.startswith('flag:')}
    live_now = {k: v[0] for k, v in live.items()}; over = {}
    st = None
    try:
        if spec(test)[0] == 'GET': arm['prefill'] = prefill(srv, key.replace(':', '_').replace('@', '_at'))
        native = S.live(srv.c)
        for k, steps in live.items():
            if k not in native or not S.same(native[k], steps[0]): raise RuntimeError('configuration drift ' + k)
        brain = None
        if mapping:
            ms = [{'id': k, 'part': 'body', 'silo': 'resp', 'max_more': int(1 in v), 'max_less': int(-1 in v)} for k, v in mapping.items()]
            # A batch of 4 one-second readings (the self-wiring harness used 2): memtier's per-second P99 swings by a third
            # from one second to the next at part load, and with 2-second batches no trial could bound the tail within the
            # brain's 2% (a smoke run saw CPU per operation fall 25% and the trial refused for want of a tail bound).
            brain = Brain(ms, {'tick_s': 1., 'settle_s': 2., 'settle_floor_s': 2., 'settle_cap_s': 10., 'batch_ticks': BATCH_TICKS,
                               'batches': 4, 'slo_ms': LINE or SLO, 'recheck_s': 1800.})
        e0 = ENERGY.read()
        st = Stream(srv, test, ticks, key.replace(':', '_').replace('@', '_at')); clock = time.monotonic(); prior_ctl = 0.; n = 0
        quiet = 0                                          # seconds still not fed to the brain after a reconnect
        # Every arm, native and Omni-Compass alike, starts with one staggered reconnect of all clients at its third
        # second, so every arm runs in the state a handover leaves (see Server.stagger_reconnect); its seconds are in
        # both arms' totals and are not fed to the brain.
        for _ in range(3):
            x = st.tick(); n += 1
            if x is None: break
        arm['start_reconnect'] = srv.stagger_reconnect(); st.drain(); quiet = 3
        while True:
            t = st.tick()
            if t is None: break
            if quiet:
                quiet -= 1; n += 1; arm['handover_seconds_not_fed_to_brain'] += 1
                arm['samples'].append({'t': round(time.monotonic() - clock, 3), 'ops': int(t.get('ops_sec', 0)),
                                       'errors': int(t['errors']), 'cpu_s': round(t['cpu_s'], 6), 'reconnect': True})
                continue
            n += 1; s = sample([t]); s['t'] = time.monotonic() - clock
            arm['samples'].append({'t': round(s['t'], 3), 'ops': s['work'], 'errors': s['errors'], 'cpu_s': round(s['cpu_s'], 6),
                                   'telemetry_valid':s['telemetry_valid'], **{k: round(v,4) if v is not None else None for k,v in s['latency_ms'].items()}})
            if brain is not None:
                if not s['telemetry_valid']:
                    # Do not allow an incomplete observation to pass as a safe trial. The
                    # existing finally block restores native; completed vendor evidence remains separate.
                    arm['telemetry_abort']={'tick':n,'missing':[k for k,v in s['latency_ms'].items() if v is None]}
                    save()
                    raise RuntimeError('invalid live observation; stop governance and restore native')
                if n == ticks - 36:
                    for m in brain.ms: m['max_more'] = m['max_less'] = 0    # last 36 seconds: everything handed back
                s['resource_costs'] = {'cpu_seconds': s['cpu_s'] + prior_ctl}
                t0 = time.process_time(); dec = brain.tick(s); again = False
                for k, d in dec['writes']:
                    if k.startswith('flag:'):
                        f = k[5:]; v = flags[f][d]
                        if S.same(v, flags[f][0]): over.pop(f, None)
                        else: over[f] = v
                        again = True; arm['writes'].append({'t': n, 'field': k, 'depth': d, 'restart': True})
                    else:
                        S.apply(srv.c, k, live[k][d]); live_now[k] = live[k][d]
                        arm['writes'].append({'t': n, 'field': k, 'depth': d, 'readback': S.get(srv.c, k)})
                prior_ctl = time.process_time() - t0
                if again:
                    # The handover runs while the load keeps coming; the seconds it spans are in memtier's own totals (the
                    # arm's numbers) but are not fed to the brain as if they were the new setting's.
                    rec = srv.handover(dict(over), live_now, keep_standby=STANDBY); rec['t'] = n; arm['handovers'].append(rec)
                    for w in arm['writes']:
                        if w.get('restart') and 'readback' not in w:
                            w['readback'] = S.flag_value(srv.p.pid, w['field'][5:], flags[w['field'][5:]][0])
                    gone = st.drain(); arm['handover_seconds_not_fed_to_brain'] += len(gone); quiet = WARMUP_S
                    for g in gone: arm['samples'].append({'t': round(time.monotonic() - clock, 3), 'ops': int(g.get('ops_sec', 0)),
                                                          'errors': int(g['errors']), 'cpu_s': round(g['cpu_s'], 6), 'handover': True})
                    print(key, n, 'handover', json.dumps(rec), 'seconds not fed to the brain', len(gone), flush=True)
                arm['samples'][-1]['controller_cpu_s'] = round(prior_ctl, 6)
                for e in dec['events']:
                    arm['events'].append({'t': n, **e})
                    if e.get('kind') == 'keep' and srv.standby and not again: srv.drop_standby()   # kept: no undo needed
                if dec['events']: print(key, n, dec['events'], flush=True)
            if n % 20 == 0: print(key, n, 'ops', s['work'], 'P99', round(s['latency_ms']['p99'],3) if s['latency_ms']['p99'] is not None else None, 'CPU', round(s['cpu_s'], 3), flush=True)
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
        if st is not None and st.p.poll() is None: st.kill()
        try:
            if over: over.clear(); srv.handover({}, {k: v[0] for k, v in live.items()}, keep_standby=False)
            for f, steps in flags.items(): arm['handback']['flag:' + f] = S.flag_value(srv.p.pid, f, steps[0])
            for k, steps in live.items():
                S.apply(srv.c, k, steps[0]); arm['handback'][k] = S.get(srv.c, k)
        except Exception as e: R['errors'].append(f'handback {key}: {e!r}')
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
        omni_arms=[R['arms'].get(f'{test}:{i}:omni',{}) for i in range(1,REPS+1)]
        kept=sum(sum(e.get('kind')=='keep' for e in arm.get('events',[])) for arm in omni_arms)
        complete=all(R['arms'].get(f'{test}:{i}:{mode}',{}).get('vendor') for i in range(1,REPS+1) for mode in ('native','omni'))
        out[test + ' tally'] = tally(rows, bool(complete and kept and all(not a.get('telemetry_abort') for a in omni_arms)))
        out[test + ' tally']['kept_trials']=kept
        out[test + ' Omni-Compass own cost'] = {
            'changes_made': writes,
            'governor_cpu_s': sum(R['arms'].get(f'{test}:{i}:omni', {}).get('vendor', {}).get('governor_cpu_s') or 0 for i in range(1, REPS + 1)),
            'charged_in': 'Total CPU per operation incl. Omni-Compass itself'}
    # Different workload regimes and correlated metrics are not averaged into a gain claim.
    return out


def tally(rows, active_evidence=False):
    """Independent quantities; CPU is CPU, not electricity. Raw directions are not causal verdicts."""
    marks={m:sum(r['verdict']==m for r in rows) for m in ('GAIN','LOSS','EVEN','GRAY')}
    by={r['field']:r for r in rows}
    def ratio(f, higher):
        r=by.get(f,{})
        n,o=r.get('native_mean'),r.get('omni_mean')
        if not active_evidence or n is None or o is None or min(n,o)<=0:return None
        return 100.*((o/n if higher else n/o)-1.)
    return {**marks,'rows_counted':0,'rows_index_pct':None,'omni_index_pct':None,
            'omni_index_measures':'not combined; separate physical metrics',
            'active_governance_evidence':active_evidence,
            'work_per_machine_second_pct':ratio('ops_per_machine_s',True),
            'work_per_cpu_second_pct':ratio('total_cpu_us_per_op',False),
            'work_per_joule_pct':ratio('energy_uj_per_op',False),
            'interpretation':'descriptive ratios only; use individual paired intervals and protected service outcomes'}


def main():
    global ENERGY
    ENERGY = Energy(); R['energy_reader'] = {'available': ENERGY.available, 'tried': ENERGY.tried,
                                             'scope': 'whole processor package, both arms alike'}
    R['host'] = {'machine': platform.machine(), 'kernel': platform.release(), 'cpus': os.cpu_count(),
                 'memtotal_mb': int(re.search(r'MemTotal:\s+(\d+)', pathlib.Path('/proc/meminfo').read_text()).group(1)) // 1024,
                 'memtier': subprocess.run([MT, '--version'], capture_output=True, text=True).stdout.splitlines()[0],
                 'dragonfly': re.sub(r'\x1b\[[0-9;]*m', '', subprocess.run([BIN, '--version'], capture_output=True, text=True).stdout).strip().splitlines()[0]}
    R['deviations'] += ['one workload per qualification job; matching operation and prefill in screen, with 25-second default restart warm-up',
                         'missing live measurements are not imputed; interrupted control trials fail closed',
                         'memtier and Dragonfly share one machine here; Dragonfly ran its client on a separate instance',
                        'no snapshot file is written (--dbfilename empty), so the vendor memory-during-snapshot test is not run',
                        'memtier also streams its per-second numbers to the governor over loopback UDP (StatsD), in both arms',
                        f'each run lasts {BASE_TICKS} s or more instead of 100 s, so the brain has time to try each setting',
                        'GET runs read the vendor key range after one ordered fill (the README does not say how it filled)',
                        'memtier runs with --reconnect-on-error --retry-on-error in every arm (they act only when a connection drops)',
                        'a start-up setting is changed by a replica handover that keeps the data (copy, write pause, promotion, '
                        'front-port redirect); its copy, pause and reconnect gap are in the run\'s own numbers',
                        'tests marked @N run the same command held at N% of plain Dragonfly\'s full-speed rate here: an '
                        'Omni-Compass addition, not in the README; tests marked p30 are Dragonfly\'s own pipeline mode (--pipeline=30)',
                        'every arm starts with one staggered reconnect of its clients (native and Omni-Compass alike), the state '
                        'a handover leaves']
    save()
    global REPS
    calibrate_rate()
    active = discover()
    # Three pairs cannot call a change of a few percent (the 95% interval over three pairs is several percent wide on
    # this machine). When a setting passed the screen, run six pairs so a real change of that size can be marked.
    if active: REPS = max(REPS, int(os.environ.get('OMNI_VENDOR_PAIRS_ACTIVE', '6')))
    R['pairs'] = REPS
    n_restart = sum(k.startswith('flag:') for k in active)
    # A live wire's trial takes about 30 batches of brain time; a restart wire's adds two handovers and two warm-ups.
    ticks = max(BASE_TICKS, 36 + 30 * BATCH_TICKS * (len(active) - n_restart) + (30 * BATCH_TICKS + 2 * WARMUP_S + 20) * n_restart)
    R['seconds_per_run'] = ticks; R['batch_ticks'] = BATCH_TICKS; R['warmup_s'] = WARMUP_S; save()
    for test in TESTS:
        for pair in range(REPS):
            for mode in (('native', 'omni') if pair % 2 == 0 else ('omni', 'native')):
                run_arm(test, pair, mode, active, ticks)
            R['table'] = table(); save()
    R['table'] = table(); R['cpu_reader'] = sorted(CPU_READER)
    R['handback_clean'] = all(S.same(str(a['handback'].get(k)), str(v[0])) for a in R['arms'].values() if a['mode'] == 'omni'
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

