> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# OC-GIBS: the Omni-Compass Global Infrastructure Benchmark Standard, with the Benchmark Contribution Credit Program

**First edition, draft of 31 December 2026, for the founder.** Not published, not on the website, not an offer and not a
contract. The credit terms and the disclosure text need legal review before anyone outside sees them. This page holds
**no result**: results come only from receipts (`docs/THE_RECEIPTS.md`), read on the stamp that stands. It gathers what the
founder worked out on 30 and 31 December with the assistants (Claude and ChatGPT, with Grok and Gemini to review) and maps
it onto what the repository already has and what is still to build.

## 1. The question the standard answers

How much more useful work, per dollar, per kilowatt-hour and per second, does the strongest openly available native
infrastructure deliver when Omni-Compass governs it from on top, with nothing taken away and nothing made worse?

| Arm | What runs | Reads |
|---|---|---|
| A | Native software, as its makers ship it | the baseline |
| B | A + Omni-Compass on top | B against A: what Omni-Compass adds to plain native (the scientific reading) |
| C | The strongest openly available optimizer on that native, or native tuned by hand where no open optimizer exists (named as such, never as a product) | C against A: what the industry's own tuning adds |
| D | C + Omni-Compass on top | **D against C: what Omni-Compass adds to already-optimized infrastructure (the headline)** |

One writer per knob (the 28 December rule, `docs/OMNI_V28_PLAN.md`): a native manager and Omni-Compass never write the
same setting without a written arbitration; nothing native is removed from an arm to make another look better.

## 2. Two gates, in this order

### Gate 1: Autonomous Integration Qualification (AIQ)

Omni-Compass must wire itself before its performance is judged. A benchmark wired by hand cannot tell a failure of the
engine from a failure of the person wiring it, so no hand wiring is ever substituted for self-wiring and then shown as
self-wiring. The harness itself, not the contributor, does these steps and writes each into the receipt:

1. Discover the system and every setting it exposes, while running and at start-up.
2. Sort each setting by what it does, from the vendor's own documentation, with fixed risk classes left alone
   (security, persistence, replication, eviction, logging, scripts, time-outs, experimental).
3. Find the telemetry that reads work, latency, errors, backlog and resource use, and the governor's own overhead.
4. Prove the screen is quiet: sham probes, with nothing changed, must read no effect before any real setting is judged.
5. Move each candidate setting both ways in growing steps, inside provisional bounds, and keep only a response that
   repeats and stays safe.
6. Read back every write from the system itself, and hand every setting back to native at the end.
7. Write the AIQ receipt: what was sensed, what was left alone and why, what qualified, every move and every hand-back.

Where this already runs: the Kubernetes managers (self-wiring steps 1 and 2, `docs/OMNI_V28.md`), and a Redis-protocol
engine on branch `v28-dragonfly-selfwire-v4` (live settings and, since 31 December, start-up settings by handover). The
gate's result describes **the experiment, not the engine**:

| Gate result | Means |
|---|---|
| Qualified | Self-wiring complete; the performance reading counts, whatever it reads (gain, no difference or loss) |
| Inconclusive | Too little evidence for a performance reading; reported, not scored |
| Invalid | A wiring, workload or measurement fault; reported as such, never as a performance loss |
| Unsupported | The system cannot yet be self-wired; recorded as an integration finding, not as a performance loss |

### Gate 2: Scientific execution

The repository's standing rules (`docs/REFEREE_VERSION_AND_BENCHMARK_STANDARD.md`, the preregistrations): the same
trace in every arm, fingerprinted (SHA-256); fresh processes; arm order alternated (AB/BA); at least ten matched pairs to
start, which is a first replication and not a promise of a clear reading; each row read in one of the house words (better,
worse, no difference beyond the noise, or the runs disagree); every row shown, losses included; Omni-Compass's own CPU,
memory and calls counted against it; a restart's switch time and start-up CPU charged to the arm that restarted; energy
only from a meter (class P), never inferred; evidence classes kept apart (P a meter, L the real software, S our own
models).

## 3. The suite: 15 sectors, 20 primary configurations (candidates)

The founder's rule: the best and newest openly available software in each sector, one or two a sector, nothing beneath
it. Enhancing the strongest covers everything it already outperforms on the same measure; a stronger candidate replaces
a weaker one rather than being added. Every entry below is a **candidate** until it passes admission (section 3a).

| # | Sector | Primary configuration (candidate) | Count |
|---|---|---|---|
| 1 | In-memory computing | Microsoft Garnet | 1 |
| 2 | Transactional databases | PostgreSQL, MySQL | 2 |
| 3 | Analytical databases | ClickHouse | 1 |
| 4 | Vector and search | Qdrant, OpenSearch | 2 |
| 5 | Streaming | Kafka with Cruise Control and Strimzi | 1 |
| 6 | Distributed storage | Ceph with Rook | 1 |
| 7 | Networking | Cilium | 1 |
| 8 | Microservices | DeathStarBench application stack | 1 |
| 9 | Container orchestration | Kubernetes | 1 |
| 10 | Resource management | Kubernetes with HPA, VPA, KEDA and node autoscaling | 1 |
| 11 | HPC and batch scheduling | Slurm, Kueue | 2 |
| 12 | AI inference engines | two finalists of vLLM, SGLang and TensorRT-LLM | 2 |
| 13 | Distributed AI serving | NVIDIA Dynamo, llm-d | 2 |
| 14 | Distributed AI training | PyTorch distributed | 1 |
| 15 | Runtime security | Falco with Tetragon | 1 |
| | **Total** | | **20** |

In-memory computing: Garnet is the candidate because it is MIT-licensed and published ahead of others on some operations;
leadership changes with the operation, so the admission comparison on our own trace decides. Valkey stays as the
self-wiring regression target (it has receipts). Dragonfly is source-available (its own licence, not an open-source one)
and stays as an evaluation exception and the self-wiring development target, labelled as such wherever it appears.

### 3a. Admission: what a candidate must show before it counts

1. Current stable release, pinned by version and commit.
2. An open-source licence that allows running it and publishing results (an exception is named as one).
3. A reproducible workload, with its own published benchmark where one exists.
4. Its strongest native configuration, written out.
5. It runs natively and under Omni-Compass on the identical trace, through Gate 1.
6. On the shared measure, it is at least as strong as the alternatives it replaces (the selection receipt is kept).

## 4. Supporting benchmark families (open source only; candidates)

These sit under the 20 configurations as workload sources and measuring instruments, not as extra headline entries. Each
is pinned and its licence checked at admission. Results produced with a public reference implementation are never
presented as the official results of the body that publishes it.

| Area | Open-source family (candidate) |
|---|---|
| Processor work | The open-source applications industry CPU suites draw on (compilers, compression, chess search, SQLite, molecular dynamics, climate and fluid codes...), built and driven by our own harness and jump generator; never presented as any vendor's score |
| Broad hardware | Phoronix Test Suite (GPL-3.0, hundreds of test profiles) |
| Multicloud | PerfKitBenchmarker (Apache-2.0) |
| AI inference | InferenceX (Apache-2.0), NVIDIA AIPerf (Apache-2.0), the MLPerf Inference and Endpoints reference implementations |
| AI training, storage, power | The MLPerf Training, Storage and Power reference implementations |
| Numerical | HPL, HPCG, STREAM |
| GPU communication | NCCL tests |
| Kubernetes scale | ClusterLoader2, kube-burner |
| Resilience | Chaos Mesh |
| Databases and data | ClickBench, the Garnet benchmark tool, OpenMessaging Benchmark, VectorDBBench, sysbench |
| Storage and network | fio, iperf3, sockperf |
| Security | Atomic Red Team (ATT&CK-mapped tests) |
| CI machines | CI Bench and RunnersBench (reported 2026 studies; licences to check) |

## 5. Platforms

| Platform | Use | Cost rule |
|---|---|---|
| GitHub machines | Gate 1, smoke runs, the modelled organism, the rerun kit | no money |
| Azure, AWS, Google Cloud | Managed Kubernetes at list price, bill from each cloud's own billing export | on the founder's word, price first |
| Bare-metal CPU | Intel and AMD with readable energy counters (class P) | on the founder's word, price first |
| GPU | The newest NVIDIA generation that can actually be rented (Rubin where available, otherwise Blackwell B300/B200); card meter through DCGM | on the founder's word, price first |

## 6. The four readings every receipt carries

| Pillar | Measure |
|---|---|
| Work | correct, completed work per second and per unit of capacity |
| Money | correct, completed work per dollar (the cloud's own bill) |
| Energy | correct, completed work per kilowatt-hour (a meter only) |
| Integrity | latency, errors, recovery, security, and the AIQ receipt |

## 6a. Two rules for every receipt (the founder's orders of 31 December)

**Rule 1: the vendor's own benchmark first.** For every target, the receipt first reproduces the benchmark its makers use
to show they are better: the same open tool, the same command, the same categories, native and with Omni-Compass on top.
Dragonfly, for example, shows itself with memtier_benchmark (`-c 20 --test-time 100 -t 4 -d 256 --distinct-client-seed`,
run as SET with `--ratio 1:0` and as GET with `--ratio 0:1`), on throughput (operations a second), P99 and P99.9 for SET
and for GET, and memory in use; so its receipt leads with exactly those, native against Omni-Compass.

**Rule 2: one blanket metric set in every receipt.** Every receipt carries the same block, every field filled where the
system gives it and written "not exposed" where it does not; each muscle and manager adds whatever else it reports.

| Group | Fields |
|---|---|
| Work | operations done, operations a second, completed within deadline |
| Correctness | errors, verification failures, misses where the system has them |
| Latency | mean, P50, P95, P99, P99.9, P99.99, maximum (per command where the tool splits them) |
| Backlog | requests or bursts pending at each window's end |
| Resources | server CPU seconds and CPU per operation, client and governor CPU, memory in use (peak), network bytes per operation, disk bytes per operation |
| Stability | restarts, downtime, recovery time |
| Money and energy | machine-seconds; dollars from the cloud's own bill (cloud runs); joules from a meter (class P runs) |
| The change | native against Omni-Compass for every field above, pair by pair, with the house reading |

## 7. The Benchmark Contribution Credit Program (draft)

**What it is:** a reward for running the harness on one's own workload and handing in the receipts. **What it is not:** a
competition against Omni-Compass, a prize for beating it, or payment for a favourable result.

- **Who:** any legally identifiable organization; no minimum size. Priority to large infrastructure operators, but a small
  team on a system nobody has measured can add more than a large one repeating a known case.
- **Prerequisite:** a Gate 1 receipt produced by the harness's own self-wiring. Invalid and Unsupported results are logged
  as integration findings and earn no credit; a Qualified result earns credit whatever it reads.
- **Scale classes:** I a single process; II one server or card; III 2-10 systems; IV 11-100; V 101-1,000; VI 1,001-10,000;
  VII 10,001-100,000; VIII more than 100,000. These are filing classes, not thresholds at which Omni-Compass starts or
  stops helping: the engine helps only where what it recovers exceeds what it costs, and stays native where it does not.
- **Workload classes:** a single application; bare-metal CPU; bare-metal GPU; multi-GPU; databases; containers; one
  cloud; several clouds; AI training and inference; distributed stacks; HPC; security; production systems; a whole data
  centre; hyperscale.
- **Score (100 points, proposed):** scientific validity 25, reproducibility 20, architectural complexity 15, scale 15,
  novelty 10, production relevance 10, named institutional attribution 5. Validity and receipt integrity are prerequisites
  whatever the total.
- **Credit (proposed, to calibrate before publication):** 60-69 points, 30 days; 70-79, 90 days; 80-89, six months;
  90-94, nine months; 95-100, one year; of a commercial licence for the deployment scope benchmarked.
- **Credit terms (for legal review):** not transferable; no cash value; good only against a future signed, paid licence
  (the licence model: a share of verified savings) for the scope benchmarked; expires; awarded for a valid contribution,
  never for a favourable reading; the contributor's workload and data stay theirs; anything published is mutually
  approved and, once published, shown with every row.
- **Cash prize:** none at launch. Considered: a prize from $1,000 to $1,000,000, or one funded later by a sponsor; the
  founder decides. The protection is the technical scope itself, set before any challenge opens, never a technicality
  written to refuse a valid winner.
- **What it has to stand beside:** reported programs that pay in money, credits or licences for benchmark work (a
  benchmark body's search program, cloud research credits, vendor evaluation programs, a database company's credits for
  published results). None reported combines institutional contributors, receipts checked against a self-wiring gate,
  and licence credit scaled to the infrastructure measured.

## 8. Disclosure for any published result (draft text, for legal review)

> Omni-Compass benchmark results require the harness's own verified self-wiring (an Autonomous Integration Qualification
> receipt), matched workloads in every arm, and receipts sufficient for independent reproduction. A result obtained with
> incomplete, manual, unauthorized or incorrectly configured integration is not an Omni-Compass-qualified result and must
> not be presented as one. Every qualified result is reported, whether it reads a gain, no difference or a loss.

## 9. What the repository already has, and what is still to build

| Piece | State on 31 December 2026 |
|---|---|
| Four-arm harness and the organism benchmark (`benchmark-reps.yml`) | built; organism runs are class S/L on GitHub's machines |
| Receipt signing (`receipt.yml`, the `receipts` branch), release check, rerun kit | built |
| Self-wiring for the Kubernetes managers (steps 1 and 2) | built |
| Self-wiring for a Redis-protocol engine: live settings, sham check, start-up settings by handover | qualification branch, not stamped |
| Valkey feedback overlays | qualification branches, not stamped |
| The optional resource channel in the brain | Python only, on qualification branches; needs its C++ twin and a stamp (the seventeenth) |
| AIQ receipt as a formal, signed gate object | to build |
| Contributor registration, scoring, duplicate detection, credit ledger, review | to build |
| A stranger reproducing a run from the kit alone | to do |
| The 20 admissions (section 3a) | to do, one sector at a time |

## 10. Where the first entries stand (receipts of 29-31 December)

| System | Reading |
|---|---|
| Valkey | +45.42% work per CPU-second in one pair on an unstamped test copy of the engine (run 52680395417); five-knob runs of 30 December (run 52882019163): CPU per operation lower in both arm orders (1.7% and 4.8%), tail latency better in one order and worse in the other (the runs disagree). Not a v28 result until stamped and rerun |
| Dragonfly | Self-wiring end to end on GitHub: 80 live settings sensed, none changes its work at load (run 53037276689); start-up settings by handover: the thread count passed the restart screen (P95 0.49 against 1.00 ms going from 2 to 3 threads), the brain refused two other settings and has not yet judged the thread count (run 53043745824). No gain or loss measured |

## 11. For the founder to decide

1. The name: OC-GIBS (this page), or another.
2. Credits only, or credits with a cash prize later; and the amount.
3. The credit tiers and terms, after legal review.
4. Who referees disputed results: an outside technical referee is proposed.
5. When it goes public: proposed, only after Gate 1 qualifies on at least three substantially different systems and a
   stranger has reproduced one run from the kit alone.

[LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [DISCLOSURES.md](../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
