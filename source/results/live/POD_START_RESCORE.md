> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Pod start wait read both ways: the rule before 21 December 2026 and the rule now

Each run's own signed raw files (each arm's `pod_watch.json`, the API server's watch stream), read twice by `pilot/bench_report.py` `pod_starts`: **old**, a pod deleted before it was ever Ready counted waiting until the end of the window; **now**, its wait ends at its deletion stamp (the API server's `metadata.deletionTimestamp`, which includes the grace period, so a deleted pod's wait is counted a little long, never short). A pod Ready before its deletion is read the same by both rules. Means over the repetitions both arms hold; the paired difference is the Omni-Compass arm less the base arm (native unless the section names another), with its 95% interval (Student t). No run is pooled with another, and no engine with another. Built by `python3 tools/rescore_starts.py`.

## Azure AKS, omni-v27 tuning case 45500458659 (one repetition, the decision every 10 s; a tuning case, never counted)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-45500458659/; the arm `compass10` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 1 | 8.0 | 32.0 | +300.0% | +24.0 (— to —) |
| pods started | now | 1 | 8.0 | 32.0 | +300.0% | +24.0 (— to —) |
| pod start wait, total (s) | old | 1 | 211.0 | 2,085.0 | +888.2% | +1,874.0 (— to —) |
| pod start wait, total (s) | now | 1 | 211.0 | 518.0 | +145.5% | +307.0 (— to —) |
| time no machine would take a pod (pod-minutes) | old | 1 | 2.6 | 33.2 | +1151.6% | +30.5 (— to —) |
| time no machine would take a pod (pod-minutes) | now | 1 | 2.6 | 7.0 | +166.0% | +4.4 (— to —) |

## Azure AKS, omni-v26 work meter, run A (43005182097)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43005182097/; the arm `compass` against `native`. Left out of both readings by their own integrity check: compass 1 (pod watch did not complete: pod watch history expired across a change to a watched pod); native 2 (pod watch did not complete: pod watch history expired across a change to a watched pod).

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.0 | 28.2 | +252.5% | +20.2 (15.7 to 24.7) |
| pods started | now | 10 | 8.0 | 28.2 | +252.5% | +20.2 (15.7 to 24.7) |
| pod start wait, total (s) | old | 10 | 233.0 | 1,058.5 | +354.3% | +825.5 (492.4 to 1,158.6) |
| pod start wait, total (s) | now | 10 | 233.0 | 1,040.4 | +346.5% | +807.4 (503.2 to 1,111.6) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.1 | 15.2 | +391.9% | +12.1 (6.9 to 17.3) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.1 | 14.9 | +382.1% | +11.8 (7.1 to 16.5) |

## Azure AKS, omni-v26 work meter, run B (43177138720)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43177138720/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.0 | 26.6 | +232.5% | +18.6 (14.5 to 22.7) |
| pods started | now | 10 | 8.0 | 26.6 | +232.5% | +18.6 (14.5 to 22.7) |
| pod start wait, total (s) | old | 10 | 236.9 | 921.8 | +289.1% | +684.9 (400.0 to 969.8) |
| pod start wait, total (s) | now | 10 | 236.9 | 921.8 | +289.1% | +684.9 (400.0 to 969.8) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.2 | 13.1 | +316.1% | +10.0 (5.7 to 14.3) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.2 | 13.1 | +316.1% | +10.0 (5.7 to 14.3) |

## Azure AKS, omni-v26 work meter, run C (43364393684)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43364393684/; the arm `compass` against `native`. Left out of both readings by their own integrity check: compass 2 (pod watch did not complete: pod watch history expired across a change to a watched pod).

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.2 | 28.7 | +250.0% | +20.5 (16.9 to 24.1) |
| pods started | now | 10 | 8.2 | 28.7 | +250.0% | +20.5 (16.9 to 24.1) |
| pod start wait, total (s) | old | 10 | 269.7 | 1,150.5 | +326.6% | +880.8 (536.5 to 1,225.1) |
| pod start wait, total (s) | now | 10 | 269.7 | 1,150.5 | +326.6% | +880.8 (536.5 to 1,225.1) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.6 | 16.2 | +346.0% | +12.5 (7.6 to 17.5) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.6 | 16.2 | +346.0% | +12.5 (7.6 to 17.5) |

## KEDA head-to-head, omni-v27, setup both, run A (50606526563)

Signed raw files: evidence/keda/addons-run-50606526563/both/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.2 | 7.6 | +46.2% | +2.4 (1.2 to 3.6) |
| pods started | now | 10 | 5.2 | 7.6 | +46.2% | +2.4 (1.2 to 3.6) |
| pod start wait, total (s) | old | 10 | 7.6 | 11.9 | +56.6% | +4.3 (1.9 to 6.7) |
| pod start wait, total (s) | now | 10 | 7.6 | 11.9 | +56.6% | +4.3 (1.9 to 6.7) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run A (50606526563)

Signed raw files: evidence/keda/addons-run-50606526563/http/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.9 | 2.3 | -20.7% | -0.6 (-1.0 to -0.2) |
| pods started | now | 10 | 2.9 | 2.3 | -20.7% | -0.6 (-1.0 to -0.2) |
| pod start wait, total (s) | old | 10 | 4.0 | 3.6 | -10.0% | -0.4 (-1.7 to 0.9) |
| pod start wait, total (s) | now | 10 | 4.0 | 3.6 | -10.0% | -0.4 (-1.7 to 0.9) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup both, run B (50606535959)

Signed raw files: evidence/keda/addons-run-50606535959/both/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.0 | 7.3 | +46.0% | +2.3 (0.4 to 4.2) |
| pods started | now | 10 | 5.0 | 7.3 | +46.0% | +2.3 (0.4 to 4.2) |
| pod start wait, total (s) | old | 10 | 7.3 | 12.2 | +67.1% | +4.9 (1.5 to 8.3) |
| pod start wait, total (s) | now | 10 | 7.3 | 12.2 | +67.1% | +4.9 (1.5 to 8.3) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run B (50606535959)

Signed raw files: evidence/keda/addons-run-50606535959/http/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.8 | 2.5 | -10.7% | -0.3 (-0.9 to 0.3) |
| pods started | now | 10 | 2.8 | 2.5 | -10.7% | -0.3 (-0.9 to 0.3) |
| pod start wait, total (s) | old | 10 | 4.1 | 3.5 | -14.6% | -0.6 (-1.8 to 0.6) |
| pod start wait, total (s) | now | 10 | 4.1 | 3.5 | -14.6% | -0.6 (-1.8 to 0.6) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup both, run C (50606546854)

Signed raw files: evidence/keda/addons-run-50606546854/both/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 4.7 | 6.5 | +38.3% | +1.8 (0.7 to 2.9) |
| pods started | now | 10 | 4.7 | 6.5 | +38.3% | +1.8 (0.7 to 2.9) |
| pod start wait, total (s) | old | 10 | 7.0 | 10.9 | +55.7% | +3.9 (0.8 to 7.0) |
| pod start wait, total (s) | now | 10 | 7.0 | 10.9 | +55.7% | +3.9 (0.8 to 7.0) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run C (50606546854)

Signed raw files: evidence/keda/addons-run-50606546854/http/raw.tar.xz; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.9 | 2.1 | -27.6% | -0.8 (-1.4 to -0.2) |
| pods started | now | 10 | 2.9 | 2.1 | -27.6% | -0.8 (-1.4 to -0.2) |
| pod start wait, total (s) | old | 10 | 3.8 | 2.7 | -28.9% | -1.1 (-2.4 to 0.2) |
| pod start wait, total (s) | now | 10 | 3.8 | 2.7 | -28.9% | -1.1 (-2.4 to 0.2) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, All four in one run (V27_ALL_FOUR), run A (44664572156)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44664572156/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.9 | 9.9 | +67.8% | +4.0 (1.7 to 6.3) |
| pods started | now | 10 | 5.9 | 9.9 | +67.8% | +4.0 (1.7 to 6.3) |
| pod start wait, total (s) | old | 10 | 9.0 | 16.0 | +77.8% | +7.0 (2.2 to 11.8) |
| pod start wait, total (s) | now | 10 | 9.0 | 16.0 | +77.8% | +7.0 (2.2 to 11.8) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, All four in one run (V27_ALL_FOUR), run B (44680366764)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44680366764/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.4 | 9.5 | +75.9% | +4.1 (2.2 to 6.0) |
| pods started | now | 10 | 5.4 | 9.5 | +75.9% | +4.1 (2.2 to 6.0) |
| pod start wait, total (s) | old | 10 | 7.5 | 14.9 | +98.7% | +7.4 (2.7 to 12.1) |
| pod start wait, total (s) | now | 10 | 7.5 | 14.9 | +98.7% | +7.4 (2.7 to 12.1) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, All four in one run (V27_ALL_FOUR), run C (44695279547)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44695279547/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.0 | 9.9 | +98.0% | +4.9 (2.9 to 6.9) |
| pods started | now | 10 | 5.0 | 9.9 | +98.0% | +4.9 (2.9 to 6.9) |
| pod start wait, total (s) | old | 10 | 8.3 | 18.4 | +121.7% | +10.1 (5.9 to 14.3) |
| pod start wait, total (s) | now | 10 | 8.3 | 18.4 | +121.7% | +10.1 (5.9 to 14.3) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, Wandering demand (V27_WANDERING), run A (44664565856)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44664565856/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.6 | 10.5 | +87.5% | +4.9 (2.7 to 7.1) |
| pods started | now | 10 | 5.6 | 10.5 | +87.5% | +4.9 (2.7 to 7.1) |
| pod start wait, total (s) | old | 10 | 8.4 | 16.6 | +97.6% | +8.2 (4.1 to 12.3) |
| pod start wait, total (s) | now | 10 | 8.4 | 16.6 | +97.6% | +8.2 (4.1 to 12.3) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, Wandering demand (V27_WANDERING), run B (44680359486)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44680359486/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.7 | 8.7 | +52.6% | +3.0 (1.0 to 5.0) |
| pods started | now | 10 | 5.7 | 8.7 | +52.6% | +3.0 (1.0 to 5.0) |
| pod start wait, total (s) | old | 10 | 9.1 | 15.4 | +69.2% | +6.3 (2.4 to 10.2) |
| pod start wait, total (s) | now | 10 | 9.1 | 15.4 | +69.2% | +6.3 (2.4 to 10.2) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, Wandering demand (V27_WANDERING), run C (44695273057)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44695273057/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.3 | 10.1 | +90.6% | +4.8 (3.2 to 6.4) |
| pods started | now | 10 | 5.3 | 10.1 | +90.6% | +4.8 (3.2 to 6.4) |
| pod start wait, total (s) | old | 10 | 8.3 | 18.8 | +126.5% | +10.5 (7.2 to 13.8) |
| pod start wait, total (s) | now | 10 | 8.3 | 18.8 | +126.5% | +10.5 (7.2 to 13.8) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, The Google cluster trace of 2011 (V27_TRACE_GOOGLE2011), run A (44666378039)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44666378039/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 6.2 | 19.4 | +212.9% | +13.2 (10.4 to 16.0) |
| pods started | now | 10 | 6.2 | 19.4 | +212.9% | +13.2 (10.4 to 16.0) |
| pod start wait, total (s) | old | 10 | 9.6 | 31.2 | +225.0% | +21.6 (14.8 to 28.4) |
| pod start wait, total (s) | now | 10 | 9.6 | 31.2 | +225.0% | +21.6 (14.8 to 28.4) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, The Google cluster trace of 2011 (V27_TRACE_GOOGLE2011), run B (44680393256)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44680393256/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 6.6 | 16.9 | +156.1% | +10.3 (5.9 to 14.7) |
| pods started | now | 10 | 6.6 | 16.9 | +156.1% | +10.3 (5.9 to 14.7) |
| pod start wait, total (s) | old | 10 | 10.2 | 26.6 | +160.8% | +16.4 (8.0 to 24.8) |
| pod start wait, total (s) | now | 10 | 10.2 | 26.6 | +160.8% | +16.4 (8.0 to 24.8) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, The Google cluster trace of 2011 (V27_TRACE_GOOGLE2011), run C (44695306073)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44695306073/; the arm `compass` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 6.2 | 18.3 | +195.2% | +12.1 (8.0 to 16.2) |
| pods started | now | 10 | 6.2 | 18.3 | +195.2% | +12.1 (8.0 to 16.2) |
| pod start wait, total (s) | old | 10 | 9.3 | 33.3 | +258.1% | +24.0 (16.1 to 31.9) |
| pod start wait, total (s) | now | 10 | 9.3 | 33.3 | +258.1% | +24.0 (16.1 to 31.9) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## omni-v27, Omni-Compass by itself against native (V27_SOLO), run A (44664553782)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44664553782/; the arm `solo` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

## omni-v27, Omni-Compass by itself against native (V27_SOLO), run B (44678602353)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44678602353/; the arm `solo` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

## omni-v27, Omni-Compass by itself against native (V27_SOLO), run C (44693360659)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44693360659/; the arm `solo` against `native`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

## omni-v27, Omni-Compass by itself against Omni-Compass on native (V27_SOLO_VS_ON_NATIVE), run A (44664553782)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44664553782/; the arm `solo` against `compass`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

## omni-v27, Omni-Compass by itself against Omni-Compass on native (V27_SOLO_VS_ON_NATIVE), run B (44678602353)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44678602353/; the arm `solo` against `compass`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

## omni-v27, Omni-Compass by itself against Omni-Compass on native (V27_SOLO_VS_ON_NATIVE), run C (44693360659)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-44693360659/; the arm `solo` against `compass`.

| Gauge | Rule | Repetitions | Base arm | Omni-Compass arm | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|

**Of the 25 runs read here, the two rules differ in 2**: Azure AKS, omni-v27 tuning case 45500458659 (one repetition, the decision every 10 s; a tuning case, never counted); Azure AKS, omni-v26 work meter, run A (43005182097).

Where the two rules agree, no pod was deleted while it waited. Where they differ, the old rule counted time after a pod no longer existed; the rule now is the one every table reads from 21 December 2026 on. The tables already written read each run's signed summary as it was handed in; this page is the reading beside them.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
