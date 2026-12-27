# Omni-Compass omni-v28: the operator's manual

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**For the board, the CTO and the engineers who run it.** One document, three depths: part A in two pages for the people
who decide, part B for the people who install and operate, part C for the people who audit the mathematics and the code.
Where this manual and an older page differ (`docs/PILOT_MANUAL_V28.md`, `docs/INTEGRATION_MANUAL.md`,
`docs/OPERATOR_MANUAL.md`), this manual is current; where it and `LICENSE` differ, `LICENSE` governs.

---

## Part A. For the board and the CTO

### A1. What it is

Omni-Compass is a supervisory governor. It sits on top of the controllers a system already runs (Kubernetes' pod
scaler and scheduler, KEDA, Kueue, Karpenter, VPA, a database's pool, a DNS server's cache, a machine's kernel) and
moves only the settings those controllers already accept, each inside a safe range, one trial at a time, keeping a step
only where the whole system shows it does more work for less: fewer machines, less energy, no response time or failure
rate made worse. It never replaces a controller and never acts outside the settings its tables name. When it cannot show
an improvement, a setting stays where the operator left it.

### A2. What it does by itself, and what a person does

| By itself, with nobody typing anything | By a person, on purpose |
| --- | --- |
| finds what it sits on: every manager running in the cluster, by its own signs (a ready Deployment or StatefulSet, a renewed lease, a served API, a definition installed) | installs it once (`kubectl apply` or `helm install`) |
| wires every manager whose wires are built and live-tested, and every scaled service under a running scaler; reads the cluster again every five minutes and wires what appears, drops what goes | holds the owner's arming key, which alone lets it write (without it, it only watches) |
| reads every setting before its first write and keeps it as the original | owns the kill switch |
| tries each first write on the API server as a dry run before any live write | signs the settings of software it has never seen before it writes them |
| decides each step by the compass law and keeps it only on the verdict (part C) | |
| puts every setting back on any stop, any doubt or any fault, and proves it by reading each one again | |

The two places a person acts are the security design, not gaps in it: the arming key keeps anyone else from turning it
on, and the signature keeps a machine from guessing at an unknown setting inside someone's production system.

### A3. What is proven, and what is not

Every result names its class: **P** a physical meter, **L** live software, **S** our own models. A model is never
presented as proof.

- The wires: of the 449 settings in real software in the organism, 444 are wired and 440 are live-tested on a
  Kubernetes 1.37.4 API server in both twins (moved inside their ranges and handed back exactly, on the kill switch and
  after a hard kill); the card's 5 are the card governor's; the 4 not live-tested are named in part B, section B10.
- The planner's two twins (Python and C++) agree on 444,816 of 444,816 wire cases; their discovery on 502 of 502.
- Benchmarks: every receipt, on the engine it ran on, losses included, is in `results/RECEIPTS.md`. omni-v28's organism
  (1,751 muscles: 1,107 modelled, 103 scaled services, 541 real manager settings, 195 of them the rival methods' own parameters, SelfTune's two among them) runs on GitHub's machines as class S;
  it has no standing receipt yet. No result is read across engine versions.

**The load the benchmarks use: the jump generator.** Every benchmark day is drawn by the founder's jump generator
(`standard/montecarlo.py`; its seeds from `tools/engine_runs.py`). It starts from four public recordings of real traffic
(Wikipedia, Azure Functions, Alibaba, Google) and pushes random workload into every hour of the day: the whole day busier
or quieter (0.85 to 1.15 times), the day's shape an hour early or late, each hour's own wobble (about 8% either way), and
sudden jumps in demand, 1.3 to 2.0 times the hour's load for 1 to 3 hours, that start without warning (each hour has a 1
in 20 chance), up to twice the recorded peak: overload the managers must meet. The jumps follow no schedule; neither native
nor Omni-Compass knows when or where the next one lands. Each day comes from its own seed, so native and Omni-Compass on
top meet exactly the same day, repetitions A, B and C meet three different days, and anyone can draw any day again from
its seed and get it byte for byte.

**It is a theoretical workload, class S.** The control plane, the managers and Omni-Compass are the real software; the
load the jump generator pushes and the machines (KWOK nodes) are modelled. A result on it shows how the governor behaves
against random, bursting demand; it is not a company's traffic and not a receipt from a company's system. That receipt
comes only from the company's own systems (the Evaluation Trial or a Paid Pilot, `LICENSE` 1.15 and 1.16).

**Why a random number generator, and why Monte Carlo.** The jump generator is a seeded random number generator (RNG): a
mulberry32 stream, its seeds spaced by the golden-ratio jump (0x9E3779B9) so that runs land far apart among its 4.29
billion (2^32) seeds, each seed a different day. Drawing many random days and judging the system over all of them is the
Monte Carlo method, the standard way in benchmarking, reliability engineering, finance and physics to test a system
against variation it cannot predict: random noise is injected on purpose, so a result cannot rest on one lucky or
convenient day. The seed makes it fair and checkable: every draw is reproducible, and both arms meet exactly the same
draw.

### A4. Risk and control

| Risk | Control |
| --- | --- |
| it makes something worse | the verdict: a step is kept only with a gain somewhere (one that passes Holm's correction across the costs read at once) and no loss anywhere, every cost's estimated change within +0.5% and its 95% upper bound within +2%; anything else is undone (part C) |
| it is taken over | the tables are sealed by the release's fingerprint; writing needs an arming token signed with the owner's key; every write is checked again apart from the brain (range, rate, how many settings away from native); every action is on a signed, chained audit file (part B, section B7) |
| it cannot be stopped | off needs nothing and wins every race: the kill switch, a scale to zero, a WATCH mode, an expired arming, a broken seal, a lost feed each put every setting back; a switch it cannot read, or one in a directory another user could control, reads as off; a separate watchdog puts back what a dead governor wrote |
| it leaves something moved | before each setting's first write, its hand-back command is on disk; a governor that cannot record it does not write |

### A5. Ownership, license and versions

Omni-Compass is proprietary software of Dubra Software Inc. / The Omni-Compass LLC. It is **not open source**. This is an
**early release**, published for evaluation, reproduction, audit and simulation (`LICENSE`, sections 2 and 9A):

- **One engine, four tiers.** The engine published for evaluation and the engine licensed are the same code at the same
  version; the license decides what may be done with it:

  | | What it is | What it allows | What it costs |
  | --- | --- | --- | --- |
  | **Evaluation and Simulation** | the whole engine, from the public repository | read it, run its tests, benchmarks and simulations, run it watching, in shadow or in a test environment on your own systems, publish your results with every row | no charge |
  | **Evaluation Trial** | the same engine, acting on your own systems, production included | up to 14 consecutive days for each organization, once, to see that it works; never on a safety-critical system; at the end every setting goes back to native and it is set to watch or removed; nothing of it kept in operations | no charge |
  | **Paid Pilot** | the same engine, under a pilot agreement | up to 90 days on the systems and dates it names: production use, its savings and its receipts are yours | signed and paid before day one |
  | **Omni-Compass Enterprise License** | the same engine, licensed | production, commercial use, hosting, embedding, as the license names; updates and support as it states | signed and paid |

- **The source may not stay public.** It may stop being published, the repository may be made private, and later versions
  may be offered only in compiled form or only to licensees, at any time. A copy already obtained stays under the license
  it came with.
- **Later versions will come**, as with any software, and may change features, settings, results and terms. Each copy
  names its version by its fingerprint (`python3 tools/omni_version.py`). Plans are expectations, not commitments.
- **No warranty, limited liability, no safety-critical use** under the evaluation license (`LICENSE`, sections 10, 15
  and 16). All patents, copyrights and trademarks filed in the USA.

Every program of the engine says so itself: `--notice` prints the owners' notice, every governor writes it on its log
at start and beside its records (`NOTICE.txt`), every object the installer writes carries the owner, the license
identifier and the terms as annotations, and both container images carry them in their standard labels.

---

## Part B. For the engineers

### B1. The parts

| Part | Files | What it does |
| --- | --- | --- |
| the executor a customer runs (C++) | `cpp/v28/omni_wire.cpp` (with `plan.hpp`, `jsonv28.hpp`, `brain.hpp`, `guard.hpp`) | snapshot, commissioning, the brain's loop, writes, hand-back, guard, kill switch; modes watch, recommend, auto, govern |
| discovery (C++) | `cpp/v28/discover.cpp` | reads the cluster (list and get only) and decides what to wire |
| the node agent (C++) | `cpp/v28/node.cpp` | a machine's own settings, only those its table names |
| the Python twins | `omni_v28/` (`wires.py`, `brain.py`, `guard.py`, `organs.py`, `notice.py`), `tools/govern_v28.py`, `tools/wire_v28.py`, `tools/discover_v28.py`, `tools/feed_prom_v28.py`, `tools/selfwire_v28.py` | the reference the C++ is proven against, line for line |
| the tables | `v28/wires_v28.csv` (every muscle, its field, unit, native, range, direction), `v28/wire_objects_v28.csv` (where each lives), `v28/discovery_v28.csv` (each manager's signs), `v28/wire_tests_v28.csv` (the live tests), `v28/node_fields_v28.csv`, `v28/corefile_defaults_v28.csv`, `v28/list_defaults_v28.csv`, `v28/wire_needs_v28.csv` | data, not code: the Python and the C++ read the same files |
| the kill switch and the watchdog | `omnicompass/master.py`, `cpp/agent/src/master.cpp`, `tools/omni_switch.py` | one switch for every governor on a machine; the watchdog hands back for a dead one |
| the installer | `tools/install_v28.py`, `deploy/v28/Dockerfile`, `deploy/v28/Dockerfile.node`, `deploy/v28/entrypoint.sh` | the least permissions derived from the tables, plain manifests or a Helm chart, the images |
| the fingerprint | `OMNI_V28.json`, `tools/omni_version.py` | the SHA-256 of every engine file |

### B2. How it wires itself

1. **Discovery** (read only). It lists definitions, API services, Deployments, StatefulSets, DaemonSets, leases,
   kube-system's pods, pod scalers and ScaledObjects, and gets by name only the ConfigMaps its signal table names (it
   never lists ConfigMaps). A Deployment or StatefulSet counts as running only with a ready replica; a lease only while its
   holder renews it. Each manager's signs are rows of `v28/discovery_v28.csv`.
2. **Self-wiring.** A manager running with wires built and live-tested is wired; the scaled services under a running
   scaler are wired; everything else stays native, each with its reason in `discovery.json`. Every five minutes it reads
   the cluster again: a manager installed later is wired, one removed is dropped, every setting written handed back first.
3. **The snapshot.** Every setting is read before anything is written, and kept on disk as the original it is put back to.
   A setting another manager owns (a pod scaler KEDA created, say) is left to its owner: one field, one setter.
4. **One owner a setting.** A wire that names its object owns that field of it; a kind's general wire leaves it. No
   setting is reached by two muscles.
5. **Commissioning.** For each muscle and each direction, its first write is sent to the API server as a server-side dry
   run: the object, the field, the permission, the schema and the cluster's own admission webhooks judge it, and nothing
   changes. A direction refused is barred; the brain never steps that way.
6. **Governing.** The brain decides (part C); the executor turns a depth into a value inside the wire's range, checks it
   again through the guard, writes it, and logs it.
7. **Hand-back.** On any stop, every written setting goes back to its snapshot and is read again to prove it.

The kinds of wire, each built and live-tested in both twins: an object's field (merge patch, or a JSON patch on a list item
with a test on the item's identity); a JSON or YAML document inside a ConfigMap (YAML lists by selector); a CoreDNS
Corefile (one word of one line); a manager's flags, environment or configuration file (the manager restarted as the
kubelet would); the API server's priority levels (with their keep-as-written annotation); a server's own command
(Valkey's CONFIG GET and SET); the node agent (a kubelet file checked by the real kubelet, sysctls, /sys files); a
DaemonSet's restart.

### B3. Installing

1. **The image.** `docker build -f deploy/v28/Dockerfile --build-arg KUBECTL_VERSION=<the cluster's> -t REGISTRY/omni-v28:TAG .`,
   pushed and pinned by digest.
2. **The files.** `python3 tools/install_v28.py --image REGISTRY/omni-v28@sha256:... --out omni-install` (add
   `--helm omni-chart` for a chart; `--read-only` for a governor that can only ever watch; `--exec-namespaces NS,...` to
   allow a server's own command in those namespaces only; `--node-agent IMAGE` for the node agent's DaemonSet). Every
   permission and its reason is in `omni-install/permissions.json`: no wildcard, no Secret read, ConfigMaps by name only,
   patch only on the kinds its wires write, pods/exec only where named.
3. **Apply.** `kubectl apply -f omni-install/` (or `helm install omni omni-chart -n omni-compass --create-namespace --set image=...`).
   It starts in WATCH: it decides and writes nothing.
4. **Arming** (the owner, once a day at most: a token lasts up to 24 hours, and each is accepted once):

   ```
   head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n' > KEY          # the owner's key: 64 hex characters, kept by the owner
   python3 -c "import os,sys,time; sys.path.insert(0,'.'); from omni_v28 import guard as G; \
     print(G.issue(open('KEY').read().strip().encode(), 'omni', int(time.time())+24*3600, os.urandom(8).hex()))" > TOKEN
   kubectl -n omni-compass create secret generic omni-v28-arming --from-file=key=KEY --from-file=token=TOKEN
   ```

   (`omni` is the cluster's name as `--cluster` gave it to the installer.) Without a valid token it only watches.
5. **AUTO.** `kubectl -n omni-compass patch configmap omni-v28-mode -p '{"data":{"mode":"AUTO"}}'`. It reads every setting
   afresh, keeps that as the original, commissions, and begins its trials.

The step-by-step pilot, its gauges and its paired protocol are in `docs/PILOT_MANUAL_V28.md` and `docs/PILOT_PROTOCOL.md`.

### B4. Stopping it

| To | Do | What happens |
| --- | --- | --- |
| stop it writing, keep it watching | the mode ConfigMap to `WATCH` | every setting put back and read again; it keeps deciding and logging |
| stop it now | `kubectl -n omni-compass scale deploy/omni-v28 --replicas=0` | the stop signal: it hands everything back and exits |
| the kill switch (security) | `kubectl -n omni-compass exec deploy/omni-v28 -c governor -- python3 /opt/omni/tools/omni_switch.py off` | every governor hands everything back at once, writes its last audit line and exits; none starts while OFF; `on` restarts nothing, and writing again needs a fresh arming token |
| take its authority away | delete the Secret `omni-v28-arming` | at the next start it only watches; a running one hands back when its token expires |

It also stops by itself and hands everything back: when the gauges stop for 60 s, when a table changes while it runs
(the seal; exit 3), when its arming expires, when the guard refuses three writes (exit 4), and when it cannot read the
switch. A governor killed outright is handed back by the watchdog from the commands it recorded before its first write.

### B5. What it writes, and how to read it

In the state directory (`/state/gov` in the pod):

| File | Holds |
| --- | --- |
| `NOTICE.txt` | the owners' notice, the owner and the license |
| `discovery.json`, `selfwire.jsonl` | what it found, what it wired, what stays native and why |
| `snapshot.json` | every setting's original value, the one it is put back to |
| `commission.json` | each muscle's dry-run result each way |
| `decisions.jsonl` | the brain's line each tick: the body's position, the force, the trial, the events |
| `writes.jsonl` | every write: the setting, the object, the value before and after, the depth, the API server's answer |
| `handbacks.jsonl` | every hand-back: why, how many written, how many failed, how many not back (must be 0) |
| `summary.json` | the counts of every event and the depth of every setting at the end |
| `audit_chain.jsonl` | every write, hand-back and stop, chained by SHA-256 and signed with the arming key |

`python3 tools/gov_summary_v28.py /state/gov` prints all of it in a page: per software what it found and wired, the writes
and refusals, the hand-backs, the proven governors' own record, and how the run ended.

### B6. The proven governors inside (the organs)

The engine's earlier governors, proven on their own receipts, run unchanged inside omni-v28 on the knobs the tables give
them (`omni_v28/organs.py`): the Kubernetes replica governor (`omni_controller/controller.py`) and the card governor
(`omni_controller/gpu_compass.py`). They write only while the brain keeps their switch on (the muscle `organs`, sixteenth
stamp): at the start they watch, deciding and never writing; the brain tries them A/B/A like any wire and keeps them only
where the body's cost shows they pay, re-tests them and questions them in its self-check. They are stopped at every
hand-back and started again when governing resumes. Their own records are under `organ_k8s/` and `organ_chip/` in the
state directory; the governor's log counts `organs on` and `organs off`.

### B7. Security

| Guard | What it does |
| --- | --- |
| seal | the tables it reads must carry the SHA-256 the release names (`OMNI_V28.json`); a changed table keeps it watching, or stops it if changed while running |
| arming | omni-v28-arm:v1:<cluster>:auto:<not_after>:<nonce>:<HMAC-SHA256>; names its cluster, expires within 24 hours, never accepted twice |
| limits | every write checked again apart from the brain: inside the range, commissioned, direction not barred, at most 30 writes a minute, at most half the muscles away from native at once; three refusals stop it |
| chain | every action a line holding the previous line's SHA-256, signed; a changed, removed or added line is found |
| feed | a reading no body can show is refused before the brain sees it |
| kill switch | as in B4; a switch that cannot be read, or that sits in a directory another user owns or every user can write, reads as OFF |
| node agent | only the settings its table names; a value only of letters, digits, dots, dashes and underscores (64 at most); /sys files only |
| the pod | user 65532, read-only root file system, every capability dropped, no privilege escalation, default seccomp, one replica |

The threats, guards, evidence and open items are in `docs/THREAT_MODEL.md` (T1 to T19). Open: an outside penetration test,
and a signing key the governor cannot read (the arming key is symmetric today).

### B8. Versions

`python3 tools/omni_version.py` prints the engine a checkout carries and its fingerprint; a single changed file breaks the
match. Every change to a rule, a table or the executor makes a new stamp (`docs/CHANGE_CONTROL.md`), and every result is
read only on the engine it ran on.

### B9. Software it has never seen

`tools/selfwire_v28.py` reads an unseen manager's objects and flags, proposes wires with ranges read from its own
documentation and defaults, tries each first write as a dry run, and writes `SENSED_WIRES.csv`; the owner signs the ones
to allow (`SENSED_SIGNED.json`, under the arming key), and the installer's `--sensed` gives the governor those and only
those. Unsigned, they are read and never written.

### B10. Limits to know

- The 4 real settings not live-tested: the API server's 2 flags (they restart the API server itself) and the scheduler's
  2 debugfs files (not mounted on the test machine). The card's 5 settings are the card governor's.
- Valkey and the node agent were run as real processes; the other servers' pods in the test clusters are KWOK's, so a
  write to their objects was taken by the API server but not acted on by the server itself.
- Results on GitHub's machines are class S (real control plane and managers, modelled load). A receipt in the buyer's own
  cluster is the pilot's paired run (`docs/PILOT_PROTOCOL.md`).

---

## Part C. For the auditors: the mathematics and the code

### C1. The compass law

Each part's position `p` sits in a band: 0 calm, the centre at 0.3, the wall at 0.95 (5% cushions). The position is read
from the part's response time between its bare service time (a tenth of the line) and the line (the service level, 500 ms
on the standard stack); a pod waiting, a failed share at 1% or a response time at the line reads as past the wall. Two
antagonist forces push the position toward the centre; the force is smooth (tanh), damped (60 s), never hammering
(`omnicompass/compass_law.py`, unchanged since omni-v2).

### C2. Trials and the verdict

- **No forcing.** A step toward more capacity is tried only where its part pushes up; a step toward less only where its part
  pulls down and the whole body is calm (its force below the release line, −0.2, and below the centre).
- **One trial at a time**, granted to the wire asking loudest. Each trial runs A (as it stands), B (one step moved), A
  again, each phase after a 120 s settling time, 3 minutes of samples a phase (six batch means of six 5 s ticks).
- **The verdict.** For each cost (machines per unit of work, energy per unit of work, response time, failed share), the
  change in log cost and its 95% interval (Welch's error on batch means, Student's t at its degrees of freedom). A step is
  kept only if it shows a gain somewhere that also passes Holm's correction across the costs read at once (so one cost
  among several cannot pass for a gain on noise) and no loss anywhere (a loss read uncorrected), against the A before and the A after alike, every cost's estimated change within +0.5% and its 95%
  upper bound within +2%, and no part's own response time or failed share worse beyond 5%. A trial whose load moved
  outside its two A's (widened by 2%) is not judged.
- **Nothing permanent.** Every kept step is re-tested after 30 minutes and pulled back unless it still pays. At the wall,
  the trial in flight is undone and every give-back walks one step back toward native each tick while the wall holds.

### C3. The twins and their proofs

| Proof | Tool | Result on this stamp |
| --- | --- | --- |
| the wire planner, Python against C++, every wire, 1, 10 and 100 copies, both ways, four step sizes | `tools/wire_v28_parity.py` | 444,816 of 444,816 identical |
| discovery, Python against C++ | `tools/discover_v28_parity.py` | 502 of 502 identical |
| the brain, tick for tick | `tools/brain_v28_parity.py` | `results/organism_v28/BRAIN_PARITY.json` |
| the guard | `tools/guard_v28_parity.py` | `results/organism_v28/GUARD_PARITY.json` |
| every wire kind live, both twins, kill switch and hard kill | `tools/wire_v28_livetest.py` | `results/organism_v28/live_wire_*` |
| the release | `tools/release_manifest.py` (every check, Python 3.12) | `RELEASE_MANIFEST.json` |

### C4. Where to read further

`docs/OMNI_V28.md` (the engine and its fingerprint), `docs/ORGANISM_V28.md` (the organism), `docs/book/THEORY.md` (the
theory of the mechanism), `docs/engine/LIVE_ENGINE_MONOGRAPH.md` (the monograph), `docs/audits/REFEREE_CONSENSUS_AUDIT_2026-12-25.md`
(the referee audit), `docs/THREAT_MODEL.md` (security), `DISCLOSURES.md` (every declaration), `LICENSE` (the binding
terms), `LICENSING_FAQ.md` (plain answers).

### C5. Glossary

**Native**: the system's own controllers and settings as the operator left them. **Muscle**: one setting the governor may
move. **Wire**: how a muscle is read, written and handed back. **Organism**: every muscle of a body in one brain. **Hand-back**:
every written setting returned to its snapshot and read again. **Arming**: the owner's signed permission to write.
**Seal**: the tables' fingerprint check. **Class P, L, S**: physical meter, live software, our own models. **Jump
generator**: the benchmarks' load maker (`standard/montecarlo.py`): random jumps, bursts and wobble pushed into public
traffic recordings, one seed a day, the same day in both arms; a theoretical workload, class S.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
