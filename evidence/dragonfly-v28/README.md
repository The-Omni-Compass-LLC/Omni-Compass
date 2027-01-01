> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# V28 Dragonfly autonomous qualification — iteration 2

Preserves iteration 1 evidence (run 52944376415; no gain). This branch implements live RESP discovery and generalized safety classification from all CONFIG GET entries plus vendor help. No preselected Dragonfly control list. Each record includes a reason, including protected or unsupported semantics, unknown units, unproven direction, and inactive settings. Conservatively inferred numeric boundaries are approximately ±5% of the native value, with percentage/proportion caps; they are provisional sandbox bounds, not certified production limits. Each candidate direction is independently perturbed, read back, measured on an actual concurrent commissioning workload and restored; a response must recur above native variation, with correctness and latency checks. Direction remains a semantic or workload-based hypothesis. Missing evidence leads to abstention, not forced actuation. Holdout workload is fixed independently of commissioning, replays distinct keys and burst patterns, and runs two AB/BA pairs on fresh server processes. The Python Brain consumes live server CPU seconds plus prior decision/executor CPU per deadline-qualified operation through an optional generic resource channel. Existing law and verdict are unchanged; prior streams without resource_costs are unchanged by this addition. C++ parity and independent production authorization/watchdog remain unqualified for the new optional extension.

Probe and held-out results are not equivalent to a universal proof of productivity. Response screening is an engineering gate, not replicated statistical proof. If the engineering gate cannot verify response and governing actuation, it fails explicitly. The local service is isolated and disposed; no production target, no signing key. No energy or dollar measurement. Dragonfly v2.2.0 DSAL source-available, non-production evaluation only; release SHA pinned exactly as iteration 1. No binary committed. The entire audit, native/Omni raw measurements, retained/refused settings and restoration are uploaded even if the qualification fails.

The workflow may use more than its default measurement windows if necessary to finish all candidate feedback trials. No main, website or release claims changed.

## Iteration 3

Iteration 2 archived run 53023443043: 80 audited settings, 9 candidates, 18 reversible directions, zero response-qualified, zero active writes; no enhancement claim. Iteration 3 automatically calibrates concurrent native workload pressure across a bounded deterministic schedule, uses fast exact RESP byte validation to reduce load-generator bottleneck, records server and generator CPU, and selects the first safe scale meeting its CPU-pressure target or last safe measured scale. The holdout trace remains distinct and matched. Candidate probing now escalates the perturbation scale from 5% to 20% to 50% only after a safe nonresponsive/nonrepeatable result, using repeated two-window A/B/A measurements; stops at safety barriers. These are conservative disposable-instance experimental boundaries, not production-certified. The gate is not weakened; zero qualified paths terminates before wasting holdout compute. Actual governing trials remain required. Python optional resource feedback is unmodified from iteration 2; production signing/watchdog and C++ parity are outstanding. No guarantee of gain.

## Iteration 4 (Claude, 31 December 2026)

Iteration 3, run 53034054083 attempt 1: the load stopped at its last fixed scale (12) with the server at 0.60 CPU-s/s, short of the iteration's own 0.9 target; 80 settings audited, 9 tried in both directions, none response-qualified, no enhancement arms run; the job exited 1, which GitHub reports as a failed run although nothing broke. Three corrections, no change to the law, the verdict rule, the screening threshold or the brain:

1. **CPU reader.** Server CPU is read in nanoseconds from the scheduler, summed over every server thread (`/proc/<pid>/task/*/schedstat`), as the code's own comment said; iteration 3 read clock ticks of 10 ms, coarse against 1 s windows. Where a kernel reports zeros there, the tick reader is used and the receipt names the reader.
2. **Load.** The calibration keeps climbing (1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128) until the 0.9 CPU-s/s target is met or the load stops being safe (a miss, a pending burst, a deadline breach); the last safe scale is used.
3. **Exit meaning.** 0 = qualified; 2 = ran, measured and restored cleanly, nothing qualified (a verdict: a warning on the run and the full verdict on its summary page and in the receipt); anything else = the run broke and the job fails. The time limit is 60 minutes for the longer calibration.

Iteration 3's Python-only change to `source/omni_v28/brain.py` (the optional resource channel) is unchanged here and still has no C++ twin; it enters the engine only through a stamp with both twins and a release check.

### Iteration 4, second commit: the sham check, and what the first commit read

Run 53036023254 (first commit): the nanosecond reader shows the server at **1.29 CPU-s/s at scale 12**, where iteration 3's
tick reader showed 0.60 at the same scale; the load had reached its target, and the old reader saw about half of it. 80
settings audited, 9 tried, none qualified; the job reported it as a verdict (warning), not a failure.

A local run with the same binary showed the screen reacting to noise at load: raising `maxclients` from 64,000 to 67,200,
with 9 clients connected, "responded" on four readings and was marked unsafe. Before any real setting is judged, three sham
probes (A/B/A with nothing written) must now pass the same screen silent and safe; if not, each phase is measured longer
(2, 4, 8 one-second windows), then at a lighter calibrated scale (two steps at most); the windows and scale that pass are
used for every probe and recorded (`noise_floor`). The pending-burst safety bar allows the native windows' own spread
(`max(1, 2|A1-A2|)`, as the response screen already allows 2|A1-A2|); errors, lost work and latency keep their fixed bars.
Local result with the sham check: sham probes silent at the first try; with a clean screen, the 9 settings Dragonfly lets
be changed while running showed no effect on its work at this load; none qualified.

## Iteration 5 (Claude, 31 December 2026): restart wires

Run 53037276689 (iteration 4 with the sham check): screen silent at 4 windows; the 9 settings Dragonfly lets be changed
while running showed no effect at 583,680 operations a second; 52 moves, 52 put back, no errors; none qualified.

Dragonfly lists 279 start-up settings; its thread count, shard count and dispatch limits are among them and take effect
only at start. **Restart wires** reach them with the same machinery:

- **Discovery:** every setting in the vendor's help with its default, less the ones changeable while running (judged as
  live wires); the harness's own start-up values (2 threads, memory cap) are native there. Same classification and
  bounds; the protected classes are the same, plus append-only files, logs and warnings (start-up words are not a risk
  class for a start-up wire).
- **Screen:** A, B and A2 are three fresh processes (one unscored warm-up window each); restart shams (three fresh
  processes, nothing changed) must pass silent first, else longer windows; the value the process actually started with is
  read from its own command line (readback) and the native one after (restored).
- **Governing:** the brain trials a restart wire like any wire; a write is a **handover** (the new process starts on the
  other port with the new value and the live wires' current values while the old one serves; between two windows the
  clients move to it; the old one stops). Charged to the Omni arm on that tick: the clients' switch time as lost work and
  failed share, and the new process's start-up CPU. Hand-back: a handover to native, checked on the command line.
- **Not measured:** the trace keeps no data across bursts, so no state is copied in a handover; a store holding data
  needs a replica sync first, whose cost this sandbox does not measure.

Local check (same binary): 3 threads against the harness's 2 read P95 2.07 against 2.96 ms on one fresh pair; the thread
count passed the restart screen in both directions; in a governed arm the brain tried 1 thread, ran the trial to its
full measurement, and refused it (CPU per operation better, response time worse) and handed back 2 threads; switch time
3 ms for two handovers; no errors. No change to the law, the verdict or the brain.

### Iteration 5, run 53043745824, and the arm length

Calibration reached scale 24 (1,167,360 operations a second, 1.21 server CPU-s/s), sham probes silent at 4 windows.
Live: one setting passed the screen (`pipeline_squash_limit`, halved). Start-up: 279 listed, 197 judged, two passed the
restart screen: the thread count (2 to 3: P95 0.49 against 1.00 and 0.97 ms; 2 to 1: unsafe, P95 36.4 ms) and
`container_iteration_yield_interval_usec` (500 to 475, P95 worse). In the arms the brain trialed the squash limit
(refused, both pairs) and the yield interval (refused, pair 1); the thread count never had its turn: 126 ticks an arm,
about 51 a wire. Every setting handed back; 2 handovers, 1 ms switch time; no errors. With nothing kept, the arms'
differences are not Omni-Compass's effect. Arms now run 36 + 60 ticks per qualified wire.


## Dragonfly on its own benchmark (Claude, 1 January 2027)

Rule from the founder: every target is first run on the benchmark its makers use to show they are better, in the same
columns, native against Omni-Compass on top. Dragonfly's README shows itself with memtier_benchmark
(`-c 20 -t 4 -d 256 --distinct-client-seed`, SET `--ratio 1:0`, GET `--ratio 0:1`) on operations a second, P99 and
P99.9, and memory. `source/tools/dragonfly_vendor_bench_v28.py` and the workflow `v28-dragonfly-vendor-bench.yml` run
exactly that:

- the same Dragonfly binary (v2.2.0, pinned hash) at **Dragonfly's own default settings** (no thread cap, no memory cap;
  the self-wiring harness above capped native at 2 threads, so its thread-count reading is not used);
- memtier_benchmark 2.6.2 built from its pinned commit (GPL-2.0, open source);
- the brain's live wires are Dragonfly's own columns: memtier's per-second stream (operations, P50 to P99.99, maximum)
  and the server CPU; the brain's latency input is the vendor's P99;
- three pairs per test in alternating order, each run 120 s or more, both SET and GET (GET after one ordered fill of the
  vendor's key range);
- each row is read against the spread between the native runs themselves; a change inside that spread is written as
  run-to-run noise, and where Omni-Compass changed nothing the row says so;
- only live settings are governed: a restart empties the store being measured, so start-up settings wait for a replica
  handover.

Receipt: one table per test in Dragonfly's columns first (operations a second, P99, P99.9, peak memory), then mean,
P50, P95, P99.99, maximum, KB a second, hits and misses, connection errors, server CPU, CPU per operation, operations per
machine-second, governor CPU and writes. Energy: not exposed (no meter on a GitHub machine).

### Run 53060064029 (commit 43c0fad): Dragonfly's own benchmark, result

No setting passed the screen under Dragonfly's own load (80 live settings tested; sham probes needed 8-second phases to
be silent), so Omni-Compass changed nothing and both arms ran Dragonfly's defaults: no change below is beyond the noise.
Means of three pairs, each row marked by the direction of its change:

| Column | SET native | SET Omni | Change | Mark | GET native | GET Omni | Change | Mark |
|---|---|---|---|---|---|---|---|---|
| Operations a second | 100,504 | 101,113 | +0.61% | GAIN | 104,014 | 104,504 | +0.47% | GAIN |
| P99 latency, ms | 1.802 | 1.804 | +0.15% | LOSS | 1.788 | 1.788 | 0.00% | EVEN |
| P99.9 latency, ms | 3.039 | 3.023 | −0.53% | GAIN | 3.034 | 3.071 | +1.23% | LOSS |
| Peak memory, MB | 2,004 | 2,015 | +0.55% | LOSS | 2,692 | 2,692 | +0.003% | LOSS |
| Server CPU per operation, µs | 19.80 | 19.61 | −0.96% | GAIN | 18.87 | 18.73 | −0.76% | GAIN |
| Connection errors | 0 | 0 | 0 | EVEN | 0 | 0 | 0 | EVEN |
| Electricity | not measured | not measured | — | GRAY | not measured | not measured | — | GRAY |

From this run on, every row carries a mark by direction (GAIN or LOSS by any amount, EVEN only when equal, GRAY when not measured) and a second reading, whether the change is beyond the machine's noise (see `verdict()` in the harness). When a
setting passes the screen, the run uses eight pairs, because three pairs give 95% intervals several percent wide here.

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
