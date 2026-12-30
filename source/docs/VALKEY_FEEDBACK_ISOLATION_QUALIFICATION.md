© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Valkey: committed feedback and matched plant alignment

Qualification-only candidate, based on sealed v28, with a separately computed candidate digest. This is not a replacement or reseal of OMNI_V28.json. The governing law, existing mathematical parameters, offered demand, acceptance screen and historical receipts are retained.

## Source evidence

[Run 52750722955](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52750722955), commit `12c38034fbd16097de0f5c97b3c94b6f7393b912620c9244fcc06385d3cf425d`, tested candidate digest `6489aad5f5588e7c9be9fcd8feade329d8fdbf27ae278e21bdbd81ae89ee8be7`. Both sequences completed 8,800,000 operations per arm and passed 220/220 comprehensive measurement records. Native-first failed the unchanged service screen; Omni-first passed. Two paired comparisons on different GitHub virtual runners (class L), no physical meter, bill or independent reproduction.

| Gauge | Native-first Native | Native-first Omni | Omni-first Native | Omni-first Omni |
|---|---:|---:|---:|---:|
| Mean response (µs) | 78.09220498909129 | 75.9499189709091 | 90.99327854090956 | 87.13115322181819 |
| P95 (µs) | 95.487 | 89.471 | 109.247 | 102.527 |
| P99 (µs) | 437.247 | 499.455 | 558.079 | 529.919 |
| P99.9 (µs) | 2199.551 | 2260.991 | 2322.431 | 2277.375 |
| P99.99 (µs) | 3563.519 | 3514.367 | 3733.503 | 3516.415 |
| Maximum (µs) | 21823.487 | 6205.439 | 24281.087 | 7737.343 |
| Client CPU (µs/op) | 28.86991295454546 | 29.30265431818182 | 34.10854613636363 | 33.54388352272728 |
| Server CPU (µs/op) | 23.403988409090914 | 21.60898886363636 | 25.541544772727274 | 25.24145795454545 |

Native-first P99 +14.2272%, P99.9 +2.7933%, client CPU +1.4989% observed adverse. Omni-first host iowait rose (not app-attributed). Both arms' process disk read/write deltas and backlog were observed zero; percent undefined for a zero native denominator. Governor overhead was not included in server/client CPU figures. The native-first P99 difference also exists before the first nonnative setting write. Native-first I/O threads 2→1 at t=315, back to 2 at t=440 (no-response guard); Omni-first 2→1 at t=315, restored at t=380 (P99 guard). Neither retained the nonnative setting. The independently paired whole-run benefit cannot be attributed exclusively to these probes.

[Native-first artifact](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52750722955/artifacts/18244235471) / [Omni-first artifact](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52750722955/artifacts/18243422514).

## Corrections under qualification

- Valkey's application row is flushed before its corresponding tick. Consume that committed pair without deliberately waiting for the next tick; reread application rows after reading ticks to close the read/write race. Missing or duplicated application rows fail the required feedback contract. Legacy multi-application feeds retain their original barrier. Both Python and C++ executors implement this rule.
- P99, P99.9, P99.99, and maximum response are actual measured control inputs. Extend the existing reversible probe interlock to maximum response as an extreme, rather than an average. The existing tolerance and acceptance screen are unchanged. A sustained worst-response increase across the existing consecutive windows invokes native handback; the original A/B/A judge still determines whether to retain a surviving move.
- Exact per-arm demand and stream hashes remain mandatory. Start a fresh native process before each counted arm, verify the same image and different pod identity, bind client and server to distinct guest-visible physical cores with both SMT siblings, verify all server threads at both boundaries. This controls a documented contention risk, not all hypervisor interference. No claim that this necessarily explains the prior losses.
- Independent receipts require every tail field as well as all eight comprehensive measurements for all 220 intervals. The terminal tick must reach the live brain; no copying of native latency results or substitution of zero for unavailable counters.
- Any measured adverse result remains an adverse result; no guaranteed improvement or financial claim. Report actual new numbers only from the next completed qualification.

Local tests: seven targeted feedback/guard tests passed (including both brain implementations); 50/50 general parity cases, 20,444 ticks identical; C++ live executor compiled; YAML/bash syntax checked. The repository model gate's verdict simulation (300 trials per input condition, two rates) found identical allowed fractions across all ten conditions against the sealed standing engine. The model is class S and is not a live Valkey result. The full qualification on GitHub remains decisive.

© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
