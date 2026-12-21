# Outside reading of 20 December 2026: v27 evidence and the chips, intake and answers

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

**Provenance.** On 21 December 2026 the founder supplied three files prepared by an outside AI assistant at his request: a
seven-page review ("Omni-Compass V27 and Chip Audit", dated 20 December 2026, kept as
[`outside/OMNI_COMPASS_V27_AND_CHIP_AUDIT_2026-12-20.pdf`](outside/OMNI_COMPASS_V27_AND_CHIP_AUDIT_2026-12-20.pdf)), an
"A10 Controller Replay" package (a C program, a Python energy recount and their inputs) and a "Chip Evidence" package (a
copy of the archive's front page of 14 December and a GPU viewer page). **It is a reading made for the company from the
company's own records, not an independent review and not a certification.** Every number taken from it below was
recomputed here from the signed records before it entered the repository; nothing was taken on its word.

## What was recomputed and kept

| The reading | Recomputed here | Where it now stands |
|---|---|---|
| The omni-v27 Azure tuning case 45500458659 counted 13 deleted pods as waiting to the end of the window: startup 2,085 s, 518 s when stopped at deletion (native 211 s); unscheduled time 33.17 against 7.05 minutes | the same figures from the same signed pod streams, independently of this reading (the fault was found and fixed the same day) | the clock fixed in `pilot/bench_report.py`; every kept run read both ways in [`results/live/POD_START_RESCORE.md`](../../results/live/POD_START_RESCORE.md) |
| The two penalties, startup wait and time with no machine, both charged the same post-deletion seconds | yes: both clocks ran to the window's end for a deleted pod | both now end at the deletion stamp |
| Azure omni-v26, pooled over 30 pairs: successful responses per machine-hour +6.22%, on-time share 74.30% → 91.01%, on-time per machine-hour +30.11% | the machine-hours (22.842 against 28.469) from the three signed aggregates, the responses from the recount | in [`EVIDENCE.md`](../../../EVIDENCE.md), checked by `verify_archive.py` |
| The A10 capped full-load runs (omni-v23): card energy for the first 2,000 completions lower with Omni-Compass in control in 15 of 15 pairs (−1.61%, −1.40%, −0.74%), time to them lower in 10 of 15 (run C longer in all five) | every row, from the three raw archives (blobs `27ccc0a4…`, `5c1afe3f…`, `ddecf461…`), by `tools/a10_matched_work.py`, to the second decimal and the pair counts | [`results/gpu/a10-v23-replay/MATCHED_WORK.md`](../../results/gpu/a10-v23-replay/MATCHED_WORK.md), marked post hoc and exploratory |
| A C program reproduces all 2,433 clock-ceiling decisions the v23 governor logged | the trace written here from the signed audits is byte for byte the package's; the C replay agrees on every decision, and a ceiling moved by one 15 MHz step is caught | `tools/a10_ceiling_replay.c`, `results/gpu/a10-v23-replay/trace.csv`, `tests/test_a10_ceiling_replay.py` |

## What it says that stands as written

- **One tuning pair is not a result.** The v27 Azure pair (one repetition, the decision every 10 s by an explicit
  override) gives no interval; its +57.9% timely rate and +46.1% per worker dollar stay a tuning case, excluded from the
  counted work meter (`results/live/AZURE_RECORD.md`).
- **Startup rose where latency fell.** Across the thirteen v27 Kubernetes tables, the 95th percentile fell clear of the
  noise in all three runs in eight, and total startup wait rose clear of the noise in all three runs in six; those rows
  read LOSS in their tables and stay. They were scored by the clock before 21 December; the reruns started that day are
  scored by the clock now, and the tables are written again from them.
- **The chip record.** The A10 and the A100 carry measurements (omni-v21, omni-v23); the H100, H200 and B200 carry none.
  No combined chip-and-cloud percentage follows from these experiments, and a cloud machine-hour and a card's kilojoule
  are different resources.
- **An embedded effect is unmeasured.** Moving the rule onto the card would need its own four-arm run (native, outside
  only, embedded only, both), preregistered; no benefit is assigned to it here.

## Not taken

- **The Chip Evidence package.** Its front page is the archive's of 14 December (it reads 11 / 18 / 89 where the register
  now reads 13 / 18 / 87) and its viewer repeats the nine GPU tables already here; the reading itself found its 2,499
  entries equal to the tables. Nothing in it is newer than the repository, so it is not copied in.
- **Pull request 23 of the archive.** It stays where it is (the archive is read only); the tuning pair it planned is
  already recorded as a tuning case.

## Open

- The reading counts 90 fewer entries in the eight-card A100 table (585) than its design allows (675). Whether those cells
  were never run or are missing from the table is to be read from the runs' raw files (A 41271477833, B 41279081905,
  C 41271481737) before the table is cited again.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
