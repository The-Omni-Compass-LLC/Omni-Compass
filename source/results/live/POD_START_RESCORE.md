> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Pod start wait read both ways: the rule before 21 December 2026 and the rule now

Each run's own signed raw files (each arm's `pod_watch.json`, the API server's watch stream), read twice by `pilot/bench_report.py` `pod_starts`: **old**, a pod deleted before it was ever Ready counted waiting until the end of the window; **now**, its wait ends at its deletion stamp (the API server's `metadata.deletionTimestamp`, which includes the grace period, so a deleted pod's wait is counted a little long, never short). A pod Ready before its deletion is read the same by both rules. Means over the repetitions both arms hold; the paired difference is Omni-Compass on native less native, with its 95% interval (Student t). No run is pooled with another, and no engine with another. Built by `python3 tools/rescore_starts.py`.

## Azure AKS, omni-v27 tuning case 45500458659 (one repetition, the decision every 10 s; a tuning case, never counted)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-45500458659/; the Omni-Compass arm `compass10`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 1 | 8.0 | 32.0 | +300.0% | +24.0 (— to —) |
| pods started | now | 1 | 8.0 | 32.0 | +300.0% | +24.0 (— to —) |
| pod start wait, total (s) | old | 1 | 211.0 | 2,085.0 | +888.2% | +1,874.0 (— to —) |
| pod start wait, total (s) | now | 1 | 211.0 | 518.0 | +145.5% | +307.0 (— to —) |
| time no machine would take a pod (pod-minutes) | old | 1 | 2.6 | 33.2 | +1151.6% | +30.5 (— to —) |
| time no machine would take a pod (pod-minutes) | now | 1 | 2.6 | 7.0 | +166.0% | +4.4 (— to —) |

## Azure AKS, omni-v26 work meter, run A (43005182097)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43005182097/; the Omni-Compass arm `compass`. Left out of both readings by their own integrity check: compass 1 (pod watch did not complete: pod watch history expired across a change to a watched pod); native 2 (pod watch did not complete: pod watch history expired across a change to a watched pod).

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.0 | 28.2 | +252.5% | +20.2 (15.7 to 24.7) |
| pods started | now | 10 | 8.0 | 28.2 | +252.5% | +20.2 (15.7 to 24.7) |
| pod start wait, total (s) | old | 10 | 233.0 | 1,058.5 | +354.3% | +825.5 (492.4 to 1,158.6) |
| pod start wait, total (s) | now | 10 | 233.0 | 1,040.4 | +346.5% | +807.4 (503.2 to 1,111.6) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.1 | 15.2 | +391.9% | +12.1 (6.9 to 17.3) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.1 | 14.9 | +382.1% | +11.8 (7.1 to 16.5) |

## Azure AKS, omni-v26 work meter, run B (43177138720)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43177138720/; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.0 | 26.6 | +232.5% | +18.6 (14.5 to 22.7) |
| pods started | now | 10 | 8.0 | 26.6 | +232.5% | +18.6 (14.5 to 22.7) |
| pod start wait, total (s) | old | 10 | 236.9 | 921.8 | +289.1% | +684.9 (400.0 to 969.8) |
| pod start wait, total (s) | now | 10 | 236.9 | 921.8 | +289.1% | +684.9 (400.0 to 969.8) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.2 | 13.1 | +316.1% | +10.0 (5.7 to 14.3) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.2 | 13.1 | +316.1% | +10.0 (5.7 to 14.3) |

## Azure AKS, omni-v26 work meter, run C (43364393684)

Signed raw files: the raw archive (The-Omni-Compass-LLC/The-Omni-Compass-LLC, branch raw), run-43364393684/; the Omni-Compass arm `compass`. Left out of both readings by their own integrity check: compass 2 (pod watch did not complete: pod watch history expired across a change to a watched pod).

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 8.2 | 28.7 | +250.0% | +20.5 (16.9 to 24.1) |
| pods started | now | 10 | 8.2 | 28.7 | +250.0% | +20.5 (16.9 to 24.1) |
| pod start wait, total (s) | old | 10 | 269.7 | 1,150.5 | +326.6% | +880.8 (536.5 to 1,225.1) |
| pod start wait, total (s) | now | 10 | 269.7 | 1,150.5 | +326.6% | +880.8 (536.5 to 1,225.1) |
| time no machine would take a pod (pod-minutes) | old | 10 | 3.6 | 16.2 | +346.0% | +12.5 (7.6 to 17.5) |
| time no machine would take a pod (pod-minutes) | now | 10 | 3.6 | 16.2 | +346.0% | +12.5 (7.6 to 17.5) |

## KEDA head-to-head, omni-v27, setup both, run A (50606526563)

Signed raw files: evidence/keda/addons-run-50606526563/both/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.2 | 7.6 | +46.2% | +2.4 (1.2 to 3.6) |
| pods started | now | 10 | 5.2 | 7.6 | +46.2% | +2.4 (1.2 to 3.6) |
| pod start wait, total (s) | old | 10 | 7.6 | 11.9 | +56.6% | +4.3 (1.9 to 6.7) |
| pod start wait, total (s) | now | 10 | 7.6 | 11.9 | +56.6% | +4.3 (1.9 to 6.7) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run A (50606526563)

Signed raw files: evidence/keda/addons-run-50606526563/http/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.9 | 2.3 | -20.7% | -0.6 (-1.0 to -0.2) |
| pods started | now | 10 | 2.9 | 2.3 | -20.7% | -0.6 (-1.0 to -0.2) |
| pod start wait, total (s) | old | 10 | 4.0 | 3.6 | -10.0% | -0.4 (-1.7 to 0.9) |
| pod start wait, total (s) | now | 10 | 4.0 | 3.6 | -10.0% | -0.4 (-1.7 to 0.9) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup both, run B (50606535959)

Signed raw files: evidence/keda/addons-run-50606535959/both/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 5.0 | 7.3 | +46.0% | +2.3 (0.4 to 4.2) |
| pods started | now | 10 | 5.0 | 7.3 | +46.0% | +2.3 (0.4 to 4.2) |
| pod start wait, total (s) | old | 10 | 7.3 | 12.2 | +67.1% | +4.9 (1.5 to 8.3) |
| pod start wait, total (s) | now | 10 | 7.3 | 12.2 | +67.1% | +4.9 (1.5 to 8.3) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run B (50606535959)

Signed raw files: evidence/keda/addons-run-50606535959/http/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.8 | 2.5 | -10.7% | -0.3 (-0.9 to 0.3) |
| pods started | now | 10 | 2.8 | 2.5 | -10.7% | -0.3 (-0.9 to 0.3) |
| pod start wait, total (s) | old | 10 | 4.1 | 3.5 | -14.6% | -0.6 (-1.8 to 0.6) |
| pod start wait, total (s) | now | 10 | 4.1 | 3.5 | -14.6% | -0.6 (-1.8 to 0.6) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup both, run C (50606546854)

Signed raw files: evidence/keda/addons-run-50606546854/both/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 4.7 | 6.5 | +38.3% | +1.8 (0.7 to 2.9) |
| pods started | now | 10 | 4.7 | 6.5 | +38.3% | +1.8 (0.7 to 2.9) |
| pod start wait, total (s) | old | 10 | 7.0 | 10.9 | +55.7% | +3.9 (0.8 to 7.0) |
| pod start wait, total (s) | now | 10 | 7.0 | 10.9 | +55.7% | +3.9 (0.8 to 7.0) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

## KEDA head-to-head, omni-v27, setup http, run C (50606546854)

Signed raw files: evidence/keda/addons-run-50606546854/http/raw.tar.xz; the Omni-Compass arm `compass`.

| Gauge | Rule | Repetitions | Native | Omni-Compass on native | Change | Paired difference (95%) |
|---|---|---:|---:|---:|---:|---|
| pods started | old | 10 | 2.9 | 2.1 | -27.6% | -0.8 (-1.4 to -0.2) |
| pods started | now | 10 | 2.9 | 2.1 | -27.6% | -0.8 (-1.4 to -0.2) |
| pod start wait, total (s) | old | 10 | 3.8 | 2.7 | -28.9% | -1.1 (-2.4 to 0.2) |
| pod start wait, total (s) | now | 10 | 3.8 | 2.7 | -28.9% | -1.1 (-2.4 to 0.2) |
| time no machine would take a pod (pod-minutes) | old | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |
| time no machine would take a pod (pod-minutes) | now | 10 | 0.0 | 0.0 | — | +0.0 (0.0 to 0.0) |

Where the two rules agree, no pod was deleted while it waited. Where they differ, the old rule counted time after a pod no longer existed; the rule now is the one every table reads from 21 December 2026 on. The tables already written read each run's signed summary as it was handed in; this page is the reading beside them.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
