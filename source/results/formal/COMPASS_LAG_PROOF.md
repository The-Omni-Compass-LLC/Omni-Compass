# The damped, lagging compass loop: proved bounded, inside the wall

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Class T: a computer-assisted proof with rigorous interval arithmetic, written by `tools/prove_compass_lag.py`. It closes the item `docs/ENGINE_PROOFS.md` left open: the loop with the engine's default damping on a muscle that reacts late. The model is M2 of `tools/compass_loop.py`, the loop the engine's own records computed, with the engine's own law (`omnicompass/compass_law.py`, `CompassLaw.force`): the pull kp e, the damping kd v on the law's smoothed velocity estimate, the smooth cap A tanh, fail up past the wall, no take-back while the reading climbs above the centre. The muscle follows its lever with response time tau (an exact first-order step). Each beat the load takes a push d of any size up to D, any sign, in any order.

**The claim, for each proved row.** From the centre, for every sequence of pushes with |d| <= D, the reading never goes further than e_max from the centre, for ever. It never reaches the wall (0.45 from the centre). The state (reading, muscle target, velocity estimate) stays inside a set that one beat provably maps into itself.

**How it is proved.** Two independent methods; a row is proved if either closes, and the smaller bound is shown.

- *Ellipsoid.* A set {x : |T x|^2 <= c}, its shape searched for and then checked: the set is cut into boxes, and for each box the one-beat image over the whole box and every push is enclosed (mean value form, tanh enclosed by its monotonicity at 120 bits, outward rounding); every box must land inside. Boxes are split until they do.
- *Cells.* No shape assumed. The state space is cut into small cells with power-of-two sizes; starting from the cell holding the centre, each cell's image over the whole cell and every push is enclosed in a box (outward-rounded interval arithmetic: tanh at the cell's corners at 120 bits, every other step in double precision moved one unit outward), and every cell it touches is added, until nothing new appears. Every cell of the set has been mapped and everything it reaches is in the set, so the set holds the loop for ever. A second enclosure, the map written again in mpmath interval arithmetic, re-checks 2,000 cells (the furthest first).

**Lemma N (no take-back never fires on this law).** The rule needs f < 0 with e > 0 and v > 0; there raw = kp e + kd v > 0 (kp > 0, kd >= 0), so f > 0. The rule cannot change any beat of this loop.

## Result: 8 of 8 proved

| kp | A | b | tau (beats) | Damping cd | Push D | R* | Proved | By | e_max | e_max / R* | Margin to the wall | Ellipsoid | Cells |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 0.4 | 0.25 | 0.0000 | 0.05826 | 0.14670 | **yes** | ellipsoid | 0.157571 | 1.0741 | 0.292429 | 0.1576 | 0.2695 |
| 1 | 1 | 0.4 | 1 | 1.0000 | 0.05826 | 0.14670 | **yes** | ellipsoid | 0.228544 | 1.5579 | 0.221456 | 0.2285 | 0.2500 |
| 1 | 1 | 0.4 | 2 | 1.8284 | 0.05826 | 0.14670 | **yes** | cells | 0.244141 | 1.6642 | 0.205859 | 0.2642 | 0.2441 |
| 1 | 1 | 0.4 | 4 | 3.0000 | 0.05826 | 0.14670 | **yes** | cells | 0.240234 | 1.6376 | 0.209766 | not closed | 0.2402 |
| 4 | 0.3 | 0.2 | 0.25 | 1.0000 | 0.02998 | 0.04116 | **yes** | cells | 0.10498 | 2.5503 | 0.34502 | not closed | 0.1050 |
| 4 | 0.3 | 0.2 | 1 | 3.0000 | 0.02998 | 0.04116 | **yes** | cells | 0.095703 | 2.3249 | 0.354297 | not closed | 0.0957 |
| 4 | 0.3 | 0.2 | 2 | 4.6569 | 0.02998 | 0.04116 | **yes** | cells | 0.091797 | 2.23 | 0.358203 | not closed | 0.0918 |
| 4 | 0.3 | 0.2 | 4 | 7.0000 | 0.02998 | 0.04116 | **yes** | cells | 0.092773 | 2.2537 | 0.357227 | not closed | 0.0928 |

R* = (A / kp) artanh(D / (b A)) is the steady offset a constant push holds the loop at, and the ball the undamped proof keeps (L3); e_max / R* above 1 is room the proof allows for the lag and the damping's estimate (the runs in `results/model_gate/COMPASS_LOOP.md` stay within 1.105 R* with the default damping). The bounds are what the two methods can certify, not the worst case itself.

## What this does not claim

- It is a theorem about model M2 with the constants shown (double-precision values, as the engine computes them), in exact real arithmetic. It is not a measurement of any machine (class P or L).
- It covers these 8 cases: the two gain sets and four response times of `tools/compass_loop.py`, default damping.
- A real muscle may not be first order, and its delay may differ from the tau the damping was set for; those cases are not covered here.

Every ellipsoid (T, c, every c tried, box counts) and every cell set (cell sizes, count, a SHA-256 of the set) is in `COMPASS_LAG_PROOF.json`; `python3 tools/prove_compass_lag.py` rebuilds it (about 10 minutes on 4 cores).

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
