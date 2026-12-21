> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# The A10's capped full-load runs (omni-v23) read for the same work, and its clock decisions replayed

**Post hoc, exploratory, class P.** An outside reading of 20 December 2026 proposed both readings after the three-run table (`results/gpu/V23_A10_CAP_FULL_ABC.md`) was written; this page recomputes them from the runs' own signed raw files with `tools/a10_matched_work.py`. A reading found after looking at the data is a lead for a preregistered run, never a result of its own. The card's sampled power and its energy counter are the meter; no host or facility energy is in it. One A10 at a 105 W limit; runs A, B and C used different physical cards; five pairs a run; each pair ran native, watch (Omni-Compass observing only) and Omni-Compass in control.

Source archives (the archive's branch raw, verified by their Git blob identifiers before reading): A run 41243352339, blob `27ccc0a4f6da63c52573cca329ebda0d8fbe235e`; B run 41243355485, blob `5c1afe3f7aa3a023be38a2553494be6c520d6d0d`; C run 41243358705, blob `ddecf4619e58e7846fd55aafba311f59771e8eb1`.

## Omni-Compass in control against native

| Measure | A | B | C | Mean of A, B, C | Pairs toward the aim (of 15) |
|---|---:|---:|---:|---:|---:|
| served requests per kJ, the measured window (the table's rule) | +1.82% | +1.37% | +0.79% | +1.33% | 15 |
| served requests per kJ, the card's energy counter | +1.83% | +1.36% | +0.84% | +1.34% | 15 |
| seconds to the 500th completion | +0.04% | −0.39% | +0.53% | +0.06% | 6 |
| card energy to the 500th completion (J) | −0.30% | −0.92% | −0.25% | −0.49% | 13 |
| seconds to the 1,000th completion | −0.53% | −0.73% | +0.96% | −0.10% | 10 |
| card energy to the 1,000th completion (J) | −0.87% | −1.33% | −0.33% | −0.84% | 14 |
| seconds to the 1,500th completion | −0.97% | −0.69% | +0.81% | −0.28% | 9 |
| card energy to the 1,500th completion (J) | −1.31% | −1.32% | −0.61% | −1.08% | 15 |
| seconds to the 2,000th completion | −1.27% | −0.75% | +0.73% | −0.43% | 10 |
| card energy to the 2,000th completion (J) | −1.61% | −1.40% | −0.74% | −1.25% | 15 |

## Omni-Compass in control against watch

| Measure | A | B | C | Mean of A, B, C | Pairs toward the aim (of 15) |
|---|---:|---:|---:|---:|---:|
| served requests per kJ, the measured window (the table's rule) | +2.01% | +1.47% | +1.01% | +1.50% | 15 |
| served requests per kJ, the card's energy counter | +2.00% | +1.48% | +1.02% | +1.50% | 15 |
| seconds to the 500th completion | −0.14% | −0.62% | +0.41% | −0.12% | 7 |
| card energy to the 500th completion (J) | −0.54% | −1.01% | −0.53% | −0.69% | 14 |
| seconds to the 1,000th completion | −1.00% | −0.83% | +0.57% | −0.42% | 11 |
| card energy to the 1,000th completion (J) | −1.38% | −1.36% | −0.82% | −1.19% | 15 |
| seconds to the 1,500th completion | −1.46% | −0.74% | +0.55% | −0.55% | 11 |
| card energy to the 1,500th completion (J) | −1.83% | −1.33% | −0.94% | −1.37% | 15 |
| seconds to the 2,000th completion | −1.54% | −0.83% | +0.54% | −0.61% | 11 |
| card energy to the 2,000th completion (J) | −1.90% | −1.44% | −0.99% | −1.45% | 15 |

## What it says

For the same 2,000 requests the card used less energy with Omni-Compass in control than native in 15 of 15 pairs (A, B, C −1.61%, −1.40%, −0.74%), and took less time in 10 of 15: run C took longer in every pair. The full window's work per energy repeats the table's own numbers. Overlapping prefixes of the same runs are not separate results.

## The clock decisions replayed

`results/gpu/a10-v23-replay/trace.csv` holds every decision the governor logged in the 15 Omni-Compass arms (2,433 rows), written from the audits by this tool (sha256 `c7cd0130348ba676c43c5bb1a823c11e0e623b1f00a818e67d8a57153b88f35f`). The C replay (`tools/a10_ceiling_replay.c`) predicts each ceiling from the telemetry before it reads the logged one: every ceiling and every steady hold agrees, with no mismatch. It checks the decision logic for this captured setup only; it predicts no new speed or energy result, and no benefit follows from moving the rule onto the chip.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
