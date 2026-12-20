> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Azure AKS · v26 · What happened to the requests?

With the same number sent to each arm, Omni-Compass returned **122,469 more successful responses within 500 ms**. These are counts across 30 matched pairs. They are not a rate or an invoice.

| Set | Arm | Within 500 ms | Late | Failed | Sent |
|---|---|---:|---:|---:|---:|
| [A](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43005182097) | Native | 65,298 | 21,416 | 30,286 | 117,000 |
| [A](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43005182097) | Omni on native | 106,749 | 10,251 | 0 | 117,000 |
| [B](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43177138720) | Native | 66,434 | 23,071 | 27,495 | 117,000 |
| [B](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43177138720) | Omni on native | 104,637 | 12,363 | 0 | 117,000 |
| [C](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43364393684) | Native | 65,254 | 23,653 | 28,093 | 117,000 |
| [C](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691/run-43364393684) | Omni on native | 108,069 | 8,931 | 0 | 117,000 |
| **Total** | **Native** | **196,986** | **68,140** | **85,874** | **351,000** |
| **Total** | **Omni on native** | **319,455** | **31,545** | **0** | **351,000** |

Each arm received 11,700 requests per repetition. Late means a successful response after the target; failed means an error or timeout. No requests were left unsent. Count failures here separately from the sampled latency probe and from workflow failures.

**Work per list-price compute dollar:** +30.4378% (equal mean of +28.3259%, +34.2287%, +28.7586%). Within each set, compare the two means of per-repetition counts divided by estimated cost. Price sampled worker time at $0.096 per hour. The logged windows ranged from 1,202 to 1,244 seconds. Counts, counts per second and counts per dollar therefore answer different questions.

[Exclusions, costs, adverse outcomes and paired intervals](../../EVIDENCE.md) · [All 27 gauges](../../source/results/live/V26_AKS_WORK_METER.md)

## How to check

Use the three [archived run directories](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691) linked above. From the repository root, run `python3 evidence/azure/recount.py /path/to/archive --check`. The directory must contain the three `run-…` folders. The verifier reads only local files. It checks each arm’s five inputs against its `SHA256SUMS.txt`: the final work meter, billed-node samples, both window markers and latency probe. It checks nine measures against each aggregate: useful rate, useful work per dollar, spend, hours, probe failures, mean, P95 and P99 latency, and time over target. Each check covers both means, the paired difference and its two 95% endpoints (Student t, 9 degrees of freedom, multiplier 2.262; absolute and relative arithmetic tolerances 1e-10). These tolerances compare computations, not outcomes.

This is a recount of company records, not a new experiment or independent replication. The 30 pairs are the units of comparison; individual requests are not independent trials.

[README](../../README.md) · [LICENSE](../../LICENSE) · [NOTICE](../../NOTICE) · [DISCLOSURES.md](../../DISCLOSURES.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
