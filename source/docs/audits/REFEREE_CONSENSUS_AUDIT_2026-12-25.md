# Referee consensus audit of the omni-v28 organism as built, 25 December 2026, late night

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The founder's order: a referee's formal sweep of the science, the mathematics, the physics, the software, the wiring
and the mechanism of the organism as it stands, before anything runs. Every number below was produced by the
repository's own tools on the commit this file is part of; nothing is typed from memory. Where two independent
readings were possible they were both made, and a result stands only where they agree: the Python reference and its
C++ twin decide alike, the solver proves what the code claims, the live API server accepts what the wire writes,
and a second reader of every changed line finds nothing left. What did not agree is listed with what was done.

Engine audited: omni-v28, `OMNI_V28.json`, digest `86b0f3655db530f3`, 97 files (the fourth stamp). Stamped again since: a fifth time with self-wiring in both twins (`3cae913f9acc25f2`), on which the wire parity and the live self-wiring runs of both twins were repeated and the release check passed; a sixth time (`70812156f44807dd`, 98 files) with the API server's priority levels, CoreDNS, Valkey and the autoscaler's node groups wired and three faults fixed, whose release check passed; a seventh time (`baa967dc36df150f`, 100 files, `docs/CHANGE_CONTROL.md`) with llm-d and the node agent wired and three more faults fixed (section 6), on which the wire parity (444,816 of 444,816, and the Corefile, server-answer, pointer and YAML-list checks) and every live run of 26 December, both twins, were repeated; its release check passed; an eighth time (`c0d311b9b6b8fe7c`, never released) with self-wiring sensing every software the wires reach and three more faults fixed (section 6), on which the wire parity (444,816 of 444,816), the discovery parity (502 of 502) and the new live runs, both twins, were run; and a ninth (`41a3edb48c9055ea`, 102 files) with the owners' notice built into every engine program and the kill switch's two fixes (`docs/THREAT_MODEL.md`, T18); the other checks in this audit were run on the fourth stamp, and the release check of the ninth follows.
Organism: 1,556 muscles = 1,107 tower + 103 scaled services + 346 settings of 28 managers doing 26 jobs
(`results/organism_v28/ORGANISM_V28.json`).

## 1. The two twins decide alike (Python the referee, C++ what a customer embeds)

| Check | Tool | Result |
|---|---|---|
| The wires: every move, patch and hand-back of every wired setting, at 1, 10 and 100 copies, both directions, four step sizes | `tools/wire_v28_parity.py` | 444,816 of 444,816 identical (376,570 moves, 68,246 refused) |
| A manager's start-up lists | the same | 4,000 of 4,000 |
| A manager's configuration files | the same | 4,021 of 4,021 |
| The brain: every decision line | `tools/brain_v28_parity.py` | 1,500 of 1,500 cases identical (634,018 ticks, 55,988 writes) |
| The guard: every attack judged | `tools/guard_v28_parity.py` | 6,762 of 6,762 identical; 2,827 of 3,000 forged arming tokens refused by both |
| Discovery: which managers a cluster runs | `tools/discover_v28_parity.py` | 502 of 502 |
| The gauge reader: a company's own Prometheus | `tools/feed_v28_parity.py` | 11 of 11, one against a real Prometheus 3.17.0 server, 20 ticks each |

## 2. The mathematics: machine-checked (Z3)

`tools/formal_checks.py`: 16 properties PROVED, 7 branches REACHABLE, 1 COUNTEREXAMPLE.

- PROVED, among them: the force never exceeds its authority, either way; past the wall it is the full authority up, at
  once; at or above the center and not falling it never pulls down, below it and not rising it never pushes up; the
  card's power limit never above the limit read at start nor below its envelope; while the card reports heat the clock
  ceiling is never lowered, and never set under the card's own busy clock (never slower than native); a step the
  interval reads as a LOSS is never allowed; a step whose cost per piece of work is past the allowance is never
  allowed; no trial step is held while the service is not calm.
- COUNTEREXAMPLE (known, recorded since omni-v27): the card governor's verdict trial sets the clock ceiling to
  `top - deepest x step` without clipping it to the card's lowest allowed clock (`omni_controller/gpu_compass.py`,
  the `verdict_trial` branch; `cpp/agent/src/agent.cpp`, the same). The clip is proved in the next row. **The record
  said omni-v28 applies the clip; it does not**: omni-v28 runs the card governor of the A10 and A100 receipts byte for
  byte, as ordered. The note is corrected (`tests/test_formal_checks.py`). Applying the clip changes that proven
  governor and its receipts' engine, so it waits on the founder's word.

## 3. The wiring, on a real Kubernetes API server (class L for the wiring; nothing measured)

A Kubernetes API server run by kwokctl v0.8.0 (version 1.36.1, kwokctl's own, for the runs before 26 December; 1.37.4 for
the runs of 26 December: the priority levels, CoreDNS, Valkey, the autoscaler's node groups, llm-d and the node agent),
each maker's own object definitions installed, sample objects at their native values,
then: watch (nothing written), recommend (the C++ plan compared line by line with the Python's), auto with the kill
switch mid-run, and auto killed outright with the watchdog restoring. Every move checked to stay inside its range and
go the asked way; the cluster afterwards equal to the start, every touched object's whole spec.

| Department | Object kinds | Settings read | Result |
|---|---|---|---|
| Data stores: CloudNativePG (PostgreSQL, PgBouncer), Strimzi (Kafka) | Cluster, its parameters, Pooler, its parameters, Kafka config, KafkaNodePool | 41 | all held |
| Front door and mesh: Envoy Gateway, Istio | BackendTrafficPolicy, ClientTrafficPolicy, EnvoyProxy, DestinationRule, istiod env | 25 | all held |
| Storage: Rook with Ceph | CephCluster cephConfig, CephFilesystem | 5 | all held |
| OpenKruise | ImagePullJob, WorkloadSpread, kruise-daemon flag | 3 | all held |
| Network: Cilium | cilium-config, its DaemonSet restarted | 7 | all held |

Faults the live runs found, all fixed and run again: a decimal setting the operator never set was stepped as a whole
number; Istio refuses its warmup strength without a warmup duration (a new companion table keeps such a setting
native until the operator sets its companion, `v28/wire_needs_v28.csv`); the warmup duration moved to Istio 1.32's
current field; the live test's own direction check misread a choice setting. Evidence:
`results/organism_v28/live_wire_data_mesh/`, `live_wire_data_mesh_warmup_off/`, `live_wire_cilium/`.

## 4. The software: a second reading of every changed line

Every line changed since the last passed release check (`e49a905`) read again, hunk by hunk, with its callers, its
failure paths, odd inputs and its twin. Two faults found, both fixed in both twins and every check above run again:

1. A decimal setting the operator wrote as a whole number (`"4"` for PostgreSQL's random_page_cost, `1` for Istio's
   warmup strength, `"1"` for VPA's eviction rate) was stepped as a whole number, so it stuck or jumped. Now decimal.
2. The C++ gauge reader tried only the first address a name resolves to; Python tries each. Now each.

## 5. The release check, the claims, the legal notice and the words

| Check | Result |
|---|---|
| `tools/release_manifest.py` under Python 3.12 | see `results/VERIFY_RECEIPT.txt` on this commit |
| `tools/claims_check.py` | every published word reads by the one key |
| `tools/legal.py --check` | 0 problems |
| `tools/lint_names.py` | 0 findings |

## 6. What is not built yet (the honest list)

- Of the 449 settings in real software, all 444 outside the card are wired, 440 of them live-tested, and the card's 5 are
  the card governor's. A correction (26 December, evening): the count written here before, 442 live-tested, was 21 too
  high: vLLM's 12 engine arguments and the Power Manager's 7 objects were wired but had no live run, and the API
  server's own 2 flags still have none. vLLM and the Power Manager were then run live in both twins
  (`results/organism_v28/live_wire_vllm_power/`), as were the two settings added after their managers' first runs, the
  DNS autoscaler's includeUnschedulableNodes (`live_wire_cpa_map/`) and Kueue's Ray queue (`live_wire_kueue_ray/`); the
  4 not live-tested are the API server's 2 flags (they restart the API server itself, which the test stack does not hold
  under the manager host) and the scheduler's 2 debugfs files (below). Those runs found three faults, fixed in both twins:
  vLLM v0.36.0 has no --swap-space (retired under its number, V28-0230; --kv-offloading-size, the job it had, takes
  V28-0528; vLLM would refuse to start with the old one); in the mode where the operator names the direction, a setting
  at the end of its range was written again at the same number, which restarts a server reading it at launch for
  nothing; and Kueue's Ray queue had its quotas reached by two muscles (its own and the general queue's), now one: a
  wire that names its object owns that field of it. Since
  this audit was first written: the API server's priority levels (18, each write carrying the keep-as-written
  annotation, `results/organism_v28/live_wire_apf/`) and CoreDNS (11, the Corefile editor in both twins, the root
  zone's server block read as CoreDNS reads it, one word of one line written, what the file does not write taken at
  CoreDNS's own fixed values from its source, `v28/corefile_defaults_v28.csv`; on kubeadm's own Corefile 8 move and 3
  stay native by CoreDNS's own rules: prefetch is off there, and the success line's minimum TTL can be written only
  beside a TTL that follows the cache line's; both twins moved the 8, handed the file back whole, the C++ plan the
  Python's; CoreDNS 1.15.0 itself started on every Corefile seen while the wires wrote live, 10 of 10, and on every one the
  brain's steps can write, 109 of 109, and answered the cluster's own name from the API server each time:
  `results/organism_v28/live_wire_coredns/`) and Valkey (6, through its own command in its pod, valkey-cli CONFIG GET
  and SET, never the pod object: two real Valkey 9.2.2 servers behind a Kubernetes 1.37.4 API server, 5 moved on both
  and handed back by both twins, the idle timeout native where it is off, one step Valkey refused at the machine's
  open-file limit left nothing changed and was never asked again: `results/organism_v28/live_wire_valkey/`) and the
  cluster autoscaler's node group sizes (2, inside its node templates' JSON in their ConfigMap, the autoscaler
  restarted on them: `results/organism_v28/live_wire_ca_nodegroup/`) and llm-d's scheduler (5, through its
  configuration file's YAML lists, each list item a setting of its own; both twins; every file written loads in a full
  YAML reader, equals the original but for the governed values and holds them inside llm-d's own limits, 13 of 13:
  `results/organism_v28/live_wire_llmd/`) and a machine's own settings through the node agent (27: the kubelet's 18 keys,
  6 sysctls, transparent huge pages and the scheduler's 2 debugfs files; `cpp/v28/node.cpp`, reached only through its own
  command in its pod, touching only what its table names; live on this machine's own Linux kernel, both twins, the
  machine and the kubelet's file back as they were, every kubelet file written read and checked by the real kubelet
  1.37.4, 122 taken: `results/organism_v28/live_wire_node/`). The 2 debugfs files are written the same way as the /sys
  files but were not live-tested: debugfs is not mounted on the test machine, and the agent leaves a file it cannot
  read native.
- Six faults the live runs of 26 December found, fixed in both twins ((1) to (3) before the sixth stamp, (4) to (6)
  after it; (1), (2) and (4) each with a unit test that fails without the fix, (3), (5) and (6) with the live test's
  checks):
  (1) a duration written in another unit than its wire's ("2m" on a setting in seconds) was
  read as 2 of the wire's unit, so a step wrote "60m" for "60s"; it is now read in the wire's unit (120 s) and written
  in it. Every build before the sixth stamp carried it; on the standard stack it touched the cluster autoscaler's two
  scale-down times ("2m"), so the GitHub organism run of 26 December on build 995ef69 is not used and is run again on
  the sixth stamp. (2) A JSON pointer did not escape a key holding "/" (RFC 6901); no wired key held one before the
  node group sizes, which do. (3) A step the server itself refuses (Valkey's open-file limit) is now the end of that
  setting's steps that way, in both governors; before, the next step asked again (nothing changed either way). (4) A
  value the operator runs outside a setting's range (llm-d's strict affinity filter at 0.99 under a range to 0.95) was
  clamped into the range, so a step toward more moved it down; the range now reaches to the value the operator runs.
  (5) A setting measured in milliseconds that is a Go duration (the kubelet's cpuCFSQuotaPeriod, Istio's
  PILOT_DEBOUNCE_AFTER) was written as a bare number, which its reader refuses; it is now written with its unit, unless
  it is named as a count (maxTTFTPenaltyMs, replica.fetch.wait.max.ms). (6) A named choice whose native value is a
  description ("the host's") offered the description as a choice; it no longer does.
- The 1,107 tower muscles are wired and benchmarked in our own models (class S); their real software comes next.
- Self-wiring is built end to end since this audit was first written, in both twins: Omni-Compass sits on a body,
  senses it (the managers our tables know and everything else, with each program's own manual), turns each setting it
  senses into a wire, dry-runs it on the API server, and writes it only where the operator signed it
  (`tools/selfwire_v28.py`, `tools/wire_v28.py --sensed`, `omni_wire --sensed`; live on five managers with our tables
  hidden: 83 wires sensed, 42 passed and signed, moved and handed back, all held, the C++ plan the Python's; with no
  key, 0 writes: `results/organism_v28/selfwire_heldout/`). Its proof test, the tables hidden: 45 of the 46 settings
  the cluster shows on the tuning set, 17 of 23 held out on the reader as first frozen, 30 of 30 the cluster or the
  programs' manuals show once the reader read the manuals (`results/organism_v28/unseen_blind*`). Still to build:
  the reading of the makers' own manuals for settings no cluster shows (the AI reader, in its locked box, advising only)
  and the 25 jobs the organism does not do yet (`CLAUDE.md`).
- The card governor's trial clip (section 2): proved, waiting on the founder's word.
- The archive repository is over GitHub's size limit and refuses every push, its own front page job's included; that
  job fails on its timer (its disk runs out first). The organism lives in the working repository.

## 7. Verdict

On this commit the mechanism's twins agree everywhere they were set side by side, the solver proves the rules the
code states except one known card-governor property whose proved fix waits on the founder, the wiring holds on a real
API server for every department built, and a second reading found two faults, now fixed. Nothing was run on GitHub;
no benchmark number is in this audit.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
