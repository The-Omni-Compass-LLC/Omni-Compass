> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Omni-Compass

Omni-Compass is a unified mathematical governing software engine. It reads performance gauges and adjusts settings that existing controllers accept. In Kubernetes, for example, it can change the CPU target used to request application instances. Kubernetes still schedules the work.

[**Live benchmark engine**](https://claude.ai/artifact/PmGS8ogFLMQiuyjU2YEFn3) · [**Inspect the benchmarks**](EVIDENCE.md) · [**Choose an engine version**](versions/README.md) · [**Every receipt, by place and engine**](source/results/RECEIPTS.md) · [**Open the software**](source/) · [**Website**](https://www.omni-compass.com/)

## Use and license

- **Evaluation and simulation use only.** Omni-Compass is proprietary software of Dubra Software Inc. / The Omni-Compass LLC and its entities. It is **not open source**.
- **Any commercial use, commercialization, monetization, production use, redistribution or hosted service requires a signed, paid agreement:** the [Omni-Compass Enterprise License](source/ENTERPRISE_LICENSE.md), or, for a pilot, a signed, paid pilot agreement for the systems and dates it names ([pilot protocol](source/docs/PILOT_PROTOCOL.md)). Terms: [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md) · [licensing questions](source/LICENSING_FAQ.md).
- **For license and security scanners (Black Duck, FOSSA, ScanCode, Snyk and others):** the license is `LicenseRef-OmniCompass-Evaluation-1.0`, its text in [LICENSES/](LICENSES/). Every file carries its copyright and license as the REUSE Specification 3.3 reads them ([REUSE.toml](REUSE.toml); [the December 19 scan](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50565539776) covered 7,641 files; the current count is checked on each push); the package metadata declares the same license ([source/pyproject.toml](source/pyproject.toml)); the bill of materials is in [source/sbom/](source/sbom/); dependencies are pinned with their hashes ([source/requirements-lock.txt](source/requirements-lock.txt)) and audited against the public vulnerability database on every push. A scanner reports this code as a custom, non-open-source license, which a company's policy flags for review. Third-party material keeps its own terms ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Security reports: [SECURITY.md](SECURITY.md).

## What the measurements show

**Azure AKS · v26: 30.4% more on-time work for every compute dollar, after paying for the extra machines.**

**How to read this receipt.** The same 351,000 requests went to each side. Omni-Compass added machines ahead of the load, so the bill went up, and the work went up much more. Work per dollar is the work divided by the bill, so the higher bill is already paid for inside it. Pooled over all 30 matched pairs:

| | Native | Omni-Compass on native | Change |
|---|---:|---:|---:|
| Requests sent (the same load) | 351,000 | 351,000 | the same |
| **The work:** answered successfully within 500 ms | 196,986 | 319,455 | **+62.2%** |
| **The bill:** machine-hours billed (one fixed list price, so the bill moves with them) | 22.842 | 28.469 | **+24.6%** |
| **Work per dollar:** on-time answers per machine-hour | 8,624 | 11,221 | **+30.1%** |
| Failed requests | 85,874 | 0 | none failed |
| Answered, but later than 500 ms | 68,140 | 31,545 | −53.7% |

The arithmetic: **1.622 (work) ÷ 1.246 (bill) = 1.301**, so each dollar bought 30.1% more on-time work. Every 1% of extra spend bought about 2.5% more on-time work (62.2 ÷ 24.6). To deliver Omni-Compass's 319,455 on-time answers at native's 8,624 per machine-hour would take 37.0 machine-hours; Omni-Compass used 28.5, 23.1% fewer for the same work (that last step assumes native would scale in a straight line, which was not measured). In the tables the bill reads **power given**: what Omni-Compass spent to buy the work, never a loss, because the judged number is the work per dollar.

**The published figure, set by set** (each set ten matched pairs; [the three-run table](source/results/live/V26_AKS_WORK_METER.md)):

| Set | Work (on-time rate) | Bill | Work per dollar | Paired 95% interval of work per dollar |
|---|---:|---:|---:|---|
| A · [43005182097](evidence/azure/run-43005182097/live-reps-aks/LIVE_REPS.json) | +65.0% | +27.6% | **+28.33%** | clear of zero |
| B · [43177138720](evidence/azure/run-43177138720/live-reps-aks/LIVE_REPS.json) | +59.0% | +17.9% | **+34.23%** | clear of zero |
| C · [43364393684](evidence/azure/run-43364393684/live-reps-aks/LIVE_REPS.json) | +68.3% | +28.5% | **+28.76%** | clear of zero |
| Average of A, B, C | +64.1% | +24.7% | **+30.4%** | |

**Why 30.4% and 30.1% both appear.** The published 30.4% divides each repetition's own work by its own bill, then gives the three sets equal weight; the 30.1% pools every request and every machine-hour. Dividing the two averages directly (1.641 ÷ 1.247) gives 31.6%. All three are net of the bill and say the same thing: about 30% more on-time work per compute dollar. `python3 verify_archive.py` recomputes the pooled table from the recount and the three signed aggregates. The 99th-percentile response time of the latency probe fell **60.6%**. This is more work for each dollar, not a smaller invoice: the invoice rose 24.7% and bought 62% more on-time work. [Recount the requests](evidence/azure/RECOUNT.md).

**What being ready early cost in waiting.** To be ready before the load, Omni-Compass started 3.5 times as many application copies (835 against 242), and some waited minutes for Azure to add a machine. Their combined waiting rose 323.3% (LOSS by the table's rule, shown, never hidden); each copy's own wait rose 19.1%, inside the noise. No customer waited for them: this clock counts application copies, not requests, and it runs to the end of the test for a copy still waiting then. On 21 December 2026 the clock was fixed for one case it got wrong: a pod deleted before it was ever ready had been counted waiting to the end of the test. Read again from the same signed files, the v26 sets barely move (the pods that waited there were still waiting at the end, not deleted), and neither do the v27 Kubernetes tests whose total startup wait read LOSS (there the extra wait is the extra pods started, each about as quick as native's), while the one-repetition v27 tuning case falls from 2,085 to 518 seconds against native's 211 ([both readings, every kept run](source/results/live/POD_START_RESCORE.md)). [Inspect the pod timestamps](evidence/azure/STARTUP.md) · [All 27 gauges and intervals](source/results/live/V26_AKS_WORK_METER.md) · [Excluded attempts](EVIDENCE.md#which-repetitions-counted).

**Which version should I use?** For the measured Azure comparison, follow [v26 and its exact run commits](VERSIONS_AND_PROOF.md#choose-the-record-for-the-question). For current development, use [v27](source/OMNI_V27.json). The archive preserves the earlier code and measurements. The later controller changes require their own evidence.

| Evidence | What it supports | Boundary |
|---|---|---|
| [v27 · Current source](source/OMNI_V27.json) | [65 fingerprinted files](versions/v27/) · [benchmark register](source/results/THE_BENCHMARK.md) | [One Azure tuning pair](source/results/live/AZURE_RECORD.md#run-45500458659), excluded from the counted work meter. |
| [v27 · KEDA head-to-head](EVIDENCE.md#keda-head-to-head--v27--live-software-on-githubs-machines) | KEDA alone against KEDA with Omni-Compass on top, three signed runs of ten pairs: 95th-percentile response time [−36% to −44%](source/results/live/V27_KEDA_CPU_REQUESTS.md) (CPU and requests) and [−69% to −71%](source/results/live/V27_KEDA_REQUESTS.md) (HTTP add-on), the same machines. | CPU used rose 51% to 62%, Omni-Compass's own included; total pod start wait rose 56% to 67% in the CPU setup (LOSS); one failed request in run C. Live software on GitHub's virtual machines, not a bill. |
| [v26 · Azure](versions/v26/) | [Work per dollar](source/results/live/V26_AKS_WORK_METER.md): +28.3%, +34.2%, +28.8%, after the bill. | The bill rose 24.7% because the work rose 64.1%; the bill is already inside the work per dollar. Not a smaller invoice. |
| [v26 · Software](source/results/OMNI_INDEX.md) | +20.0% composite; +96.5% service-only; Kubernetes +22.2%. | Indices on GitHub machines. Four of six broad categories declined. |
| [v25 · Azure](versions/v25/) | [Full-control burst](source/results/live/V25_AKS_FULL_BURST.md), including losses. | A different workload from the v26 work meter. |
| [v23 · Physical GPUs](versions/v23/) | [Capped A10](source/results/gpu/V23_A10_CAP_FULL_ABC.md): 1.3% less GPU energy per served request. [Eight A100s](source/results/gpu/V23_A100_8CARD_STACKS_ABC.md). | A10 run C served fewer requests and had higher latency. |
| [v21 · Physical GPUs](versions/v21/) | [A100](source/results/gpu/V21_A100_CAP_FULL_ABC.md) · [A10 stacks](source/results/gpu/V21_STACKS_A10_ABC.md). | Hardware and workloads are specific to each receipt. |
| [v18 · Azure](versions/v18/) | [97 completed pairs and 3 failures](source/results/live/AKS_STEADY_100_OMNI_V18.md). | Machine-only trial; no work-per-dollar result. |

These company-produced tests are separate. No single trial establishes a combined whole-system benefit, universal capacity increase or customer bill reduction. [Loss ledger](source/docs/LOSS_LEDGER.md) · [Independent reproduction status](source/docs/REFEREE_CHECKLIST.md).

## Start here, by reader

| Reader | Read first | Then |
|---|---|---|
| CEO, board, acquirer | [Due diligence](source/docs/DUE_DILIGENCE.md) | [State of play](source/docs/STATE_OF_PLAY.md) · [claims register](source/docs/CLAIMS_REGISTER.md) · [every LOSS kept](source/docs/LOSS_LEDGER.md) · [limitations](source/docs/LIMITATIONS.md) |
| CFO, investment committee, whoever signs the checks | [What the benchmarks establish](EVIDENCE.md) | [Benefit sheet](source/docs/BENEFIT_SHEET.md) · [every receipt, by place and engine](source/results/RECEIPTS.md) · [the Omni index](source/results/OMNI_INDEX.md) · [the Enterprise License and the pilot](source/ENTERPRISE_LICENSE.md) |
| CTO, chief architect | [Mechanism of action](source/docs/MECHANISM_OF_ACTION.md) | [The engine that stands, omni-v27](source/docs/OMNI_V27.md) · [canonical engine](source/docs/CANONICAL_ENGINE.md) · [engine proofs](source/docs/ENGINE_PROOFS.md) · [formal status](source/docs/FORMAL_STATUS.md) · [every engine version](versions/README.md) |
| Engineers who run the harness, SRE | [The harness](source/docs/HARNESS.md) | [The Operator's Manual](source/docs/OMNI_COMPASS_MANUAL.md) · [integration manual](source/docs/INTEGRATION_MANUAL.md) · [pilot protocol](source/docs/PILOT_PROTOCOL.md) · the commands below |
| Security, legal, IP | [Security policy](SECURITY.md) | [Threat model](source/docs/THREAT_MODEL.md) · [safety case](source/docs/SAFETY_CASE.md) · [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md) |
| Benchmark referee | [How to read the results](source/docs/HOW_TO_READ_THE_RESULTS.md) | [Start here: source to receipts to claims](source/START_HERE.md) · [the referee's audit pack](source/docs/audit/README.md) · [every reading recomputed](source/docs/audit/STATISTICAL_VALIDATION.md) |
| AI assistants, search engines and crawlers | [llms.txt](llms.txt) | [Every receipt as data](source/results/RECEIPTS.json) · [CITATION.cff](CITATION.cff) · [codemeta.json](codemeta.json) · [the map of every file](source/docs/map/README.md) |

## Read the source and verify the record

- [Start here](source/START_HERE.md) · [Mechanism](source/docs/MECHANISM_OF_ACTION.md) · [Operating manual](source/docs/OMNI_COMPASS_MANUAL.md) · [C++ and Python seal](source/results/SEAL.json) · [Latest changes](source/CHANGELOG.md)
- [**Live benchmark engine, published**](https://claude.ai/artifact/PmGS8ogFLMQiuyjU2YEFn3) · [Browser engine in this repository](source/docs/engine/OMNI_COMPASS_LIVE_ENGINE.html) · [Build identity](source/docs/engine/LIVE_ENGINE_VERSION.json). Every copy of the page reads its build stamp from this repository's `main` and loads a newer build in place. A saved experiment is playback. Live model calculations are not a new physical test.
- [All 26 frozen manifests and their files](versions/README.md) · [All results](source/results/) · [Full technical README](source/README.md)

```sh
git clone https://github.com/The-Omni-Compass-LLC/Omni-Compass.git
cd Omni-Compass
python3 verify_archive.py
cd source
python3 tools/omni_version.py
python3 tools/azure_record.py --check
```

## Where the history lives

This is the working repository. The project is in **source/**. Historical workflow definitions under that folder are inactive; they cannot schedule cloud jobs or repeatedly save large pages here. The original import was [verified file by file](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50542305405) before the reporting changes.

[Original source at 0334c46a0b](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/0334c46a0b6fa68e8ab142461f40d7da499761cd) · [Original history](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/commits/0334c46a0b6fa68e8ab142461f40d7da499761cd/) · [Raw runs at 31cd48b2a2](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691) · [Unmodified import](https://github.com/The-Omni-Compass-LLC/Omni-Compass/tree/61bb97cae061baa3b5b5313308d3b03c021c45441650bcf5e95e41b7e8962dc9/source) · [Migration notes](MIGRATION.md)

[LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md) · [PATENTS.md](PATENTS.md) · [TRADEMARKS.md](TRADEMARKS.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
