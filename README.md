> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Omni-Compass

[![Verify source and receipts](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/workflows/verify-record.yml/badge.svg)](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/workflows/verify-record.yml) [![Receipts signed](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/workflows/receipt.yml/badge.svg)](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/workflows/receipt.yml) [![Evidence site](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/workflows/pages.yml/badge.svg)](https://the-omni-compass-llc.github.io/Omni-Compass/) [![License: LicenseRef-OmniCompass-Evaluation-1.0 (not open source)](https://img.shields.io/badge/license-Evaluation%20only%20%C2%B7%20not%20open%20source-b31b1b)](LICENSE) [![Engine](https://img.shields.io/badge/engine-omni--v27-0a7ea4)](source/OMNI_V27.json)

Omni-Compass is a **supervisory governing engine**: one published mathematical law that sits on top of the controllers a system already runs (the Kubernetes autoscaler and scheduler, KEDA, a database's pool, a GPU card's power and clock controls) and moves their setpoints so the same machines do more useful work, faster, without making anything worse. It never replaces a native controller and never runs alone: Kubernetes still schedules every pod, the card's firmware still runs the card, and when Omni-Compass stops, every setting it touched walks back to the value it found. Every claim below is a receipt: a paired run of native against Omni-Compass on native, on the same machines, signed and kept in this repository, with its losses printed beside its gains.

[**Live benchmark engine**](https://claude.ai/artifact/PmGS8ogFLMQiuyjU2YEFn3) · [**Inspect the benchmarks**](EVIDENCE.md) · [**Choose an engine version**](versions/README.md) · [**Every receipt, by place and engine**](source/results/RECEIPTS.md) · [**Open the software**](source/) · [**Website**](https://www.omni-compass.com/)

**Contents:** [Use and license](#use-and-license) · [Intellectual property](#intellectual-property-and-what-is-claimed) · [What it is](#what-it-is-and-where-it-sits) · [How it works](#how-it-works-the-loop-the-law-and-the-rule-that-it-does-no-harm) · [The receipts](#the-receipts-what-the-measurements-show) · [Every receipt](#every-receipt-by-the-one-key) · [How to read a receipt](#how-to-read-any-receipt) · [Proved, measured, open](#what-is-proved-what-is-measured-what-is-open) · [How every claim is sealed](#how-every-claim-is-sealed) · [What is here to run](#what-is-here-to-run-and-what-each-piece-is) · [Versions](#every-engine-version) · [Start here](#start-here-by-reader) · [Words](#words-used-here)

## Use and license

- **Evaluation and simulation use only.** Omni-Compass is proprietary software of Dubra Software Inc. / The Omni-Compass LLC and its entities. It is **not open source**.
- **Any commercial use, commercialization, monetization, production use, redistribution or hosted service requires a signed, paid agreement:** the [Omni-Compass Enterprise License](source/ENTERPRISE_LICENSE.md), or, for a pilot, a signed, paid pilot agreement for the systems and dates it names ([pilot protocol](source/docs/PILOT_PROTOCOL.md)). Terms: [LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md) · [licensing questions](source/LICENSING_FAQ.md).
- **The tiers, one engine in all** ([LICENSE](LICENSE), sections 1.4, 1.15, 1.16, 5.1 and 5.4): **Evaluation and Simulation** at no charge; one **Evaluation Trial** at no charge, the engine acting on your own systems, production included, for up to 14 consecutive days for your whole organization, solely to see that it works, every setting handed back at its end and nothing of it kept in operations; a **Paid Pilot** of up to 90 days on the systems and dates it names, signed and paid before day one, its production use, savings and receipts yours; then the **Omni-Compass Enterprise License**.
- **What the license allows** ([LICENSE](LICENSE), section 2): to download, copy, read, run and modify the software free of charge, **solely for Evaluation and Simulation**; to reproduce the published benchmarks and publish your own results with the notice and the engine version (section 4). Licensed, not sold; non-exclusive, non-transferable, non-sublicensable, revocable.
- **What it does not allow without a signed, paid Enterprise License** (section 3): any production or commercial use; commercializing or monetizing the software, the mechanism, a derivative or a result in any way, including charging for access, services, savings or outcomes; offering it as a hosted service; selling, reselling, licensing, sublicensing, leasing, renting, lending or distributing it as a package or binary; incorporating it into any product, platform, appliance, image or firmware; using it or its results to build, train, tune or improve a competing product or to re-implement the mechanism; training or evaluating a machine-learning model to reproduce or substitute for it; removing any notice or SPDX identifier, or circumventing the kill switch or the hand-back to native settings; using the marks beyond [TRADEMARKS.md](TRADEMARKS.md).
- **Safety** (section 10): not designed, tested or certified for safety-critical use; under this license it may not write to any system whose failure could cause death, injury, environmental damage or significant property damage (vehicles, aircraft, medical devices, grid protection and dispatch, industrial and life-safety systems); those are studied only in simulation.
- **Provided as is, without warranty; liability limited** (sections 15 and 16). Patents, copyrights and trademarks filed in the USA ([PATENTS.md](PATENTS.md) · [TRADEMARKS.md](TRADEMARKS.md)); ownership and rights defence in sections 6 and 7; export control and sanctions in section 11.
- **For license and security scanners (Black Duck, FOSSA, ScanCode, Snyk and others):** the license is `LicenseRef-OmniCompass-Evaluation-1.0`, its text in [LICENSES/](LICENSES/). Every file carries its copyright and license as the REUSE Specification 3.3 reads them ([REUSE.toml](REUSE.toml); [the December 19 scan](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50565539776) covered 7,641 files; the current count is checked on each push); the package metadata declares the same license ([source/pyproject.toml](source/pyproject.toml)); the bill of materials is in [source/sbom/](source/sbom/); dependencies are pinned with their hashes ([source/requirements-lock.txt](source/requirements-lock.txt)) and audited against the public vulnerability database on every push. A scanner reports this code as a custom, non-open-source license, which a company's policy flags for review. Third-party material keeps its own terms ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Security reports: [SECURITY.md](SECURITY.md).

## Intellectual property, and what is claimed

**All patents, copyrights and trademarks covering the Omni-Compass engine, its mathematics and its software have been filed in the
United States by Dubra Software Inc. / The Omni-Compass LLC** ([LICENSE](LICENSE), section 6.2; [PATENTS.md](PATENTS.md);
[TRADEMARKS.md](TRADEMARKS.md)): among them a nonprovisional utility patent application, *The Omni-Compass*, with the United
States Patent and Trademark Office. No filing number is published here and no grant or registration is claimed; the status of
each filing is held by the office where it was filed, and is shown to a licensee under a signed Enterprise License.

**What is claimed, and what is not.** The laws of physics, and the mathematics that describes them, belong to no one: Lyapunov
stability, the bounded hyperbolic tangent, the double-well dynamics of an order parameter with a healthy and a failed basin,
critical damping, Runge–Kutta integration, Student's *t*. Omni-Compass claims none of them. It claims their **engineering**: the
particular way this engine selects, couples and bounds them into a supervisory governor, and writes them as software in Python
and C++. The filings cover, among other things ([PATENTS.md](PATENTS.md)):

- the six-state closed law and its bounded control command held through the integration step;
- the compass law: the service position pulled to the middle of its band by a bounded push and pull, with fail-up at the wall;
- the antagonist up/down wiring of each muscle, and the plug contract (one restore point, read-back, one writer);
- the two-wire governance of a processor (clock ceiling and power limit);
- the two-way nervous system that grants and withdraws authority organ by organ;
- one governor over many machines and realms on one clock.

**Re-implementation and reverse engineering.** The source is published so that it can be evaluated, reproduced and audited, and
for no other purpose. Under the license, any modification, adaptation, translation, port, extension or **re-implementation** of
the software or of the mechanism, and any work built using it as a reference, is a Derivative (section 1.9), owned by the
Licensor to the extent it embodies the software and the mechanism (section 6.1). The license forbids using the software, the
mechanism, the documentation or the results to re-implement the mechanism, or to design, build, train, tune or improve a
competing product (section 3(f)), and forbids training or evaluating a machine-learning model to reproduce, imitate or
substitute for it (section 3(g)). Publishing the source grants no right to re-implement it and no patent license. Any use
outside the license is unlicensed and infringes (section 6.3); a claim brought against the software's rights ends the license
(section 7). **Everyone who downloads, copies, forks, scans or runs this repository is on notice of these filings and of
this license.**

## What it is, and where it sits

Every layer of a modern system already has its own controller, closing its own loop on its own signal: the card's firmware on
power and heat, the cloud's node autoscaler on machine count, Kubernetes' pod autoscaler on CPU, each database on its own pool.
Each is good at its own job and blind to the others. Omni-Compass is an **outer, supervisory loop over those inner loops**: it
reads every controller's own meters as one body, decides with one law, and writes only the setpoints those controllers already
accept, through their own interfaces ([industry landscape](source/docs/INDUSTRY_LANDSCAPE.md)). Of the chip, cloud and software tools that document compares, none acts as one published outer law over the native controllers of all three layers, hands every setting back when it stops, and carries paired, signed receipts against native, losses included.

| | Chip-layer tools | Cloud-layer tools | Software-layer controllers | Omni-Compass, on top of native |
|---|---|---|---|---|
| Acts on | the silicon and the card's controls | the machine fleet and its price | placement, replicas, each service's setting | the setpoints of the native controllers in all three layers |
| Reads | the card | the fleet and the bill | its own signal | every controller's own meters, as one body |
| Loop | inner, its own clock | inner or advisory | inner, its own clock | outer, supervisory, one decision a beat |
| Replaces a native controller | no | some replace the node autoscaler | they are the native controllers | never |
| If it stops | — | — | — | every setting walks back to native |
| Decision law | vendor-specific | mostly unpublished | each project's own rule | published in full, with its mathematics and source |
| Evidence against native | vendor claims | vendor claims | — | paired runs on the same machines, every gauge reported, losses included |

```mermaid
flowchart TB
  O["Omni-Compass · one published law · an outer supervisory loop, one decision a beat"]
  subgraph SW["Software layer · its own native controllers"]
    K["Kubernetes scheduler · pod autoscaler · KEDA"]
    D["each service's own control: a database's pool, a cache's memory, a broker's consumers"]
  end
  subgraph CL["Cloud layer · its own native controller"]
    N["the cloud's node autoscaler"]
  end
  subgraph CH["Chip layer · its own native controller"]
    G["the card's firmware: power, clocks, heat"]
  end
  O -->|reads their meters, writes only setpoints they accept| K
  O --> D
  O --> N
  O --> G
  K -.->|still schedules every pod| W(("the work"))
  D -.-> W
  N -.->|still makes every machine| W
  G -.->|still runs the card| W
```

| Layer | What Omni-Compass moves there | Through |
|---|---|---|
| The chip | the card's power limit and clock ceiling, under the operator's own cap | the card's management interface (nvidia-smi) |
| The cloud | machines the cloud's own autoscaler made and the work does not need, closed for that autoscaler to remove (it holds no cloud credential); the autoscalers' ranges | the Kubernetes API |
| The software | the pod autoscalers' targets, replicas ahead of the load, the processor a machine can spare given to its pods, a database's pool, a cache's memory, a broker's consumers | the Kubernetes API and each service's own administrative interface |

## How it works: the loop, the law, and the rule that it does no harm

**The loop, once a beat** (10 s on site, 60 s through a cloud, the factory defaults):

1. **Read** each native controller's own meters (response time, queue, CPU, power, temperature) through a plug with one wire in.
2. **Place** each reading in its band: position *p* from 0 (calm) to 1 (the service line), the target at the centre, a 5% cushion inside each wall.
3. **Decide** with the compass law below, one force per setting.
4. **Write** one value through the plug's one wire out, clipped to the setting's hard range, then **read it back**; a value someone else wrote is left alone (one writer).
5. **Hand back**: the setting's value was read once, before the first write; on stop, crash or the kill switch every setting returns to it.

```mermaid
flowchart LR
  R["Read each native meter"] --> P["Place it in its band (0 calm · 1 the line)"]
  P --> F["Compass law: a smooth force, never more than A"]
  F --> V{"Verdict: costs nothing?"}
  V -->|yes| Wr["Write one value, clipped to its range"]
  Wr --> B["Read it back · one writer only"]
  B --> R
  V -->|no| Nt["Stay native"]
  KS[["Kill switch · stop · crash · lease expired"]] --> H["Every setting back to the value read before the first write"]
```

**The law** (`source/omnicompass/compass_law.py`): a ball in a bowl with the right friction.

```text
f = A · tanh( (k_p · (p − c) + k_d · v) / A )      the force on a setting, |f| ≤ A always
p ≥ 0.95  →  f = A                                  past the wall: full force up at once (fail up)
f < 0 while v > 0 and p > c  →  f = 0               never take capacity back while the reading climbs above centre
k_d = max(0, 2·√(k_p·τ/Δt) − 1)·Δt                  damping chosen for the setting's own response time τ: no overshoot
```

*p* is the reading's position in its band, *c* the centre, *v* its smoothed rate of change, *A* the authority (the most one
decision may move), *k_p* the pull toward the centre, *k_d* the push against whatever is shoving the reading. Because tanh
bends over and flattens at *A*, no reading, however extreme, can make the law hammer a setting: the force is a spring near the
centre and a fixed maximum near the walls. A positive force adds capacity, power, cooling or speed; a negative one takes it
back; each side has its own gain, because adding and taking back do not cost the same.

**Do no harm, as code** (`source/omnicompass/verdict.py`): a setting is moved past native only where a paired trial on the
running system measures that the step costs the muscle nothing. The trial's change in cost is read as a 95% interval on the
log of each piece of work's cost; an interval wholly above zero is a LOSS, the step is refused and undone at once; where no
step is allowed the setting stays native. The verdict narrows where the law may go; it never makes the law more aggressive.

**What the engine that stands adds** (omni-v27, `source/docs/OMNI_V27.md`): it asks for no pod that has no machine to run on,
and withdraws the ones it asked for while they wait (place before asking); its scale-up reads the slope of demand over the last
three beats and projects it over the time a machine takes to arrive, holding no reserve while demand is flat or falling.

**Behind the law**: a six-state model of the whole system (energy *E*, order *U*, integrated need *I*, stress *S*, a damped
bath *B*, Ḃ; `source/omnicompass/core.py`) integrated by 4th-order Runge–Kutta, its drive bounded by tanh, and written twice:
in Python and in C++, the two agreeing to 3.6 × 10⁻¹⁵ on 500 reference trajectories ([mechanism of action](source/docs/MECHANISM_OF_ACTION.md)).

## The receipts: what the measurements show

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

## Every receipt, by the one key

**The register** ([`source/results/THE_BENCHMARK.md`](source/results/THE_BENCHMARK.md)): of 118 scenarios with a three-run
receipt, **0 run on the engine that stands (omni-v28), 18 carry to it, 100 run again on it** (the standard organism's
runs on GitHub's machines are the first). On omni-v28's own receipts, Omni-Compass on native against native alone
reads **none judged** yet. On omni-v27, the engine before it, the same register read GAIN 63, LOSS 34, power given 20, the runs
disagree 19, STEADY 59; those stay v27 records under their own label. Every LOSS row is printed and kept
([loss ledger](source/docs/LOSS_LEDGER.md)).

| Receipt | Engine · class | Runs | What it shows | What it cost |
|---|---|---|---|---|
| [KEDA head-to-head, CPU and requests](source/results/live/V27_KEDA_CPU_REQUESTS.md) | omni-v27 · L | three signed runs of ten pairs | KEDA alone against KEDA with Omni-Compass on top: 95th-percentile response time **−35.9% · −42.2% · −43.6%** (250.6 → 160.6 ms in run A), the same machines | CPU used +51% to +54%, Omni-Compass's own included; total pod start wait **LOSS** (more pods started) |
| [KEDA head-to-head, HTTP add-on](source/results/live/V27_KEDA_REQUESTS.md) | omni-v27 · L | three signed runs of ten pairs | 95th-percentile response time **−71.0% · −69.0% · −69.4%** (409.9 → 119.1 ms in run A), the same machines | CPU used +58% to +62%; one failed request in run C (0.012 points) |
| [The Omni index](source/results/OMNI_INDEX.md) | omni-v26 · L | three-run tables of six software categories | **+20.0%** on work, speed and machines combined (+96.5% on work and speed alone); Kubernetes composite **+22.2%**, Kafka +221.1% | PostgreSQL −1.8%, Redis −4.9%, MongoDB −7.1%, MySQL −12.5%: four of six categories fell |
| [Oversight: alert minutes and pages](source/results/OVERSIGHT.md) | omni-v27 · L | eleven Kubernetes tests | alert minutes **−25.3%** (116.6 → 87.1); estimated pages to a person **−21.3%** | minutes above target rose in two tests (batch, Kueue) |
| [NVIDIA A10, capped, full load](source/results/gpu/V23_A10_CAP_FULL_ABC.md) | omni-v23 · P | three runs of five pairs, the card's own meter | energy per request served **−1.79% · −1.35% · −0.78%** (13.250 → 13.012 J in run A) | run C served 0.70% fewer requests and its 95th percentile rose 2.25% |
| [The A10 for the same work](source/results/gpu/a10-v23-replay/MATCHED_WORK.md) | omni-v23 · P, post hoc | the same 15 pairs | energy for the same first 2,000 requests lower in 15 of 15 pairs (mean −1.25%) | a lead for a planned run, not a result of its own |

## How to read any receipt

- **Two arms, always.** *Native* is the system running its own controllers. *Omni-Compass on native* is the same system with
  Omni-Compass on top. The same machines, the same load, paired repetition by repetition, the reset to native checked between.
- **Three runs, A, B and C.** Each test runs three separate times on one frozen engine. A row reads **in all three of our runs**
  when all three move the same way with every 95% interval clear of zero; otherwise **by the mean of our three runs**, with the
  count beyond the noise beside it; **the runs disagree** when clear runs point different ways.
- **One key, read by what the gauge is for, never by its sign.** **GAIN**: toward the gauge's aim (more work, a shorter wait,
  fewer failures). **LOSS**: away from it. **STEADY**: within 0.5%. **Power given**: a resource Omni-Compass spent to buy the
  work beside it (machines, CPU, energy, a bill); never called a loss, because the work per resource is judged beside it. A
  response time that fell is GAIN; failed requests that rose are LOSS ([the key](source/docs/HOW_TO_READ_THE_RESULTS.md)).
- **Three evidence classes, never merged.** **P**, a physical meter on the hardware. **L**, real software on real machines.
  **S**, our own models: shown for understanding, never as proof. Each receipt names its class and its engine version, and no
  result is read across versions.
- **Signed.** Each run's files are listed with their SHA-256 sums and the list is signed with Sigstore under this repository's
  own workflow; `python3 source/tools/verify_receipt.py <folder>` checks a receipt offline.

## What is proved, what is measured, what is open

| Status | What | Where |
|---|---|---|
| Proved, unconditionally | the law's force is bounded, \|f\| ≤ A, for every reading and any authority A > 0 (tanh and the wall) | `source/omnicompass/compass_law.py` |
| Proved, under stated conditions | the compass loop without damping moves the reading toward the centre and holds it in a bounded ball under a bounded push (conditional on its model); the named engine coordinates stay within declared bounds from a declared admissible start set (computer-assisted, conditional on its certificate) | [formal status](source/docs/FORMAL_STATUS.md) · [engine proofs](source/docs/ENGINE_PROOFS.md) |
| Verified in code | Python and C++ agree on all 18 sealed twin pairs; 100,000,000 decisions run with none out of range; 256 recorded sets of 500 seeded model runs reproduced exactly | [`SEAL.json`](source/results/SEAL.json) · [`SOAK.json`](source/results/SOAK.json) · [run ledger](source/results/RUNS_LEDGER.md) |
| Measured | the receipts above, each against native on the same machines | [every receipt](source/results/RECEIPTS.md) |
| Open | a stability certificate for the damped loop with a lagging muscle; reproduction by an outside party; a customer's own metered deployment | [formal status](source/docs/FORMAL_STATUS.md) · [referee checklist](source/docs/REFEREE_CHECKLIST.md) |

**What it is not.** Not a replacement for Kubernetes, a scheduler, a cloud autoscaler or a card's firmware: it runs on top of
them and needs them. Not a smaller cloud invoice: on Azure the invoice rose and bought more work per dollar. Not a sum: the
Azure, software and chip receipts are separate experiments on separate engines and are never added into one number. Not
independently reproduced yet. Not "deterministic SLAs", not "no engineers needed": a person keeps the kill switch.

## Running now, and next

- **Now:** every benchmark that needs a v27 receipt is running again on GitHub's machines (66 runs, three per test), scored by the pod-start clock as fixed on 21 December 2026; each table is written when its three runs are signed.
- **Next, on the founder's word:** the stack on bare metal with Kubernetes on the chip, native Kubernetes and the card's own firmware against Omni-Compass on both, on a rented GPU machine; not yet run, and no number stands for it.

## How every claim is sealed

| Seal | What it covers | Check it yourself |
|---|---|---|
| Engine fingerprint | SHA-256 over every file of the engine that stands (omni-v27, digest `34548e45437a05bd`); any changed byte is a new engine, and no result is read across engines | `python3 source/tools/omni_version.py` · [`OMNI_V27.json`](source/OMNI_V27.json) · [all 26 manifests](versions/README.md) |
| Python ↔ C++ seal | the law, the core, the governor's decisions and the rest written twice and held equal after their parity tests, each pair sealed by SHA-256 | [`SEAL.json`](source/results/SEAL.json) · `bash source/scripts/prove_runs.sh` |
| Run receipts | every file every run handed in, listed with its SHA-256, the list signed with Sigstore (keyless, in its public transparency log) under this repository's own workflow | `python3 source/tools/verify_receipt.py evidence/keda/addons-run-50606526563` · [`evidence/`](evidence/) |
| Every push | the full verification (unit and function tests, the legal notice on every file, every link and path, the receipts) recorded with its result before anything is pushed, and run again by GitHub | [`RELEASE_MANIFEST.json`](source/RELEASE_MANIFEST.json) · [`VERIFY_RECEIPT.txt`](source/results/VERIFY_RECEIPT.txt) · the badge above |
| The front page | the Azure table, the register's tally and every receipt number on this page recomputed from the records; a number that drifts fails the push | `python3 verify_archive.py` |
| License and supply chain | an SPDX header and copyright on every file (REUSE 3.3), a bill of materials, dependencies pinned by hash and audited for known vulnerabilities, the workflows and the Python scanned (zizmor, bandit) | [`REUSE.toml`](REUSE.toml) · [`source/sbom/`](source/sbom/) · [`requirements-lock.txt`](source/requirements-lock.txt) · [static scan](source/docs/audits/STATIC_SCAN_2026-12-20.md) |

## What is here to run, and what each piece is

| Piece | What it is | Where |
|---|---|---|
| The Kubernetes governor | the supervisory controller, in Python: reads the cluster's meters, moves the autoscalers' targets and caps through the Kubernetes API, hands back on stop | [`source/omni_controller/`](source/omni_controller/) · container recipe [`source/deploy/Dockerfile`](source/deploy/Dockerfile) · install [`source/deploy/install/omni-compass.yaml`](source/deploy/install/omni-compass.yaml) (through a cloud: [`omni-compass-cloud.yaml`](source/deploy/install/omni-compass-cloud.yaml)) · least-privilege access [`rbac-*.yaml`](source/deploy/) · a watch-only pilot [`source/deploy/pilot/`](source/deploy/pilot/) |
| The GPU governor | the card's power limit and clock ceiling under the operator's cap, through nvidia-smi | [`source/omni_controller/gpu_compass.py`](source/omni_controller/gpu_compass.py) |
| The kill switch | one OFF for the whole harness, in a person's hand: every governor stops, puts back every setting to the value it found, reads each back, and none starts again until switched on; a governor that died without handing back is found and restored | `python3 source/tools/omni_switch.py off` · [`source/omnicompass/master.py`](source/omnicompass/master.py) · tested by `tests/test_master_switch.py`, `tests/test_switch_trust.py` |
| The C++ chip agent | the GPU governor in C++, through NVIDIA's own driver library (NVML) or nvidia-smi: the same decisions as `gpu_compass.py`, proved decision for decision on one stand-in card (every decision, verdict, write and restore identical), with modes off, watch, recommend and auto and the same kill switch; built from source with `bash source/cpp/agent/build.sh`; chosen in a chip run with `OMNI_ENGINE=cpp` | [`source/cpp/agent/`](source/cpp/agent/) · [manual](source/cpp/agent/README.md) · [`test_cpp_gpu_agent.py`](source/tests/test_cpp_gpu_agent.py) |
| The C++ twin | the law, the engine core, the governor's decisions, the verdict, the look-ahead and the rest written a second time in C++ and held to the Python to the last bit (18 sealed pairs); it proves the arithmetic, it is not a separate controller | [`source/cpp/`](source/cpp/) · [`SEAL.json`](source/results/SEAL.json) · `bash source/scripts/prove_runs.sh` |
| The 1,107 muscles | every muscle named, by realm and family, with what it reads, the knob it moves and its result: 1,107 rows in 70 families over four realms, each a software model of a real control system (class S) run by the Python harness through one of five physical model types (compute pool, thermal zone, energy storage, motion axis, process loop) | [`source/docs/MUSCLE_CATALOG.md`](source/docs/MUSCLE_CATALOG.md) · [`source/realms/catalog_v5.csv`](source/realms/catalog_v5.csv) · results per muscle [`source/results/realms_v5/MUSCLES_V5.csv`](source/results/realms_v5/MUSCLES_V5.csv) · [organism by organism](source/docs/REALM_MUSCLES.md) |
| The benchmark harness | the paired native-against-Omni runs on real Kubernetes (kind) used for every L receipt here | [`source/docs/HARNESS.md`](source/docs/HARNESS.md) · [`source/scripts/kind_paired.sh`](source/scripts/kind_paired.sh) · the workflows in [`.github/workflows/`](.github/workflows/) |

The container image is built from source (`docker build -f source/deploy/Dockerfile`); no prebuilt image is published. Wiring
into a system is the [integration manual](source/docs/INTEGRATION_MANUAL.md); a first deployment starts watch-only
([pilot protocol](source/docs/PILOT_PROTOCOL.md)). Running it outside evaluation and the Evaluation Trial needs a Paid Pilot or the signed, paid license above.

## Every engine version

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

## Words used here

| Word | Meaning |
|---|---|
| Native | the system with only its own controllers (Kubernetes, KEDA, the card's firmware, the cloud's autoscaler) |
| Omni-Compass on native | the same system with Omni-Compass supervising those controllers |
| Muscle | one setting Omni-Compass can move, with its meter (1,107 in the catalogue, each a software model of a real control system) |
| Beat | one decision; 10 s on site, 60 s through a cloud by default |
| Band, centre, wall | a reading's range from calm (0) to the service line (1); the target at its centre; a 5% cushion inside each wall |
| Authority (A) | the most one decision may move a setting |
| Power given | a resource spent to buy the work beside it; shown, never called a loss |
| Work per dollar | useful work divided by the bill, so the bill is already inside it |
| A, B, C | three separate runs of one test on one frozen engine |
| P, L, S | physical meter, live software, our own model |
| omni-v27 | the engine that stands, 65 fingerprinted files, digest `34548e45437a05bd` |

## Where the history lives

This is the working repository. The project is in **source/**. Historical workflow definitions under that folder are inactive; they cannot schedule cloud jobs or repeatedly save large pages here. The original import was [verified file by file](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50542305405) before the reporting changes.

[Original source at 0334c46a0b](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/0334c46a0b6fa68e8ab142461f40d7da499761cd) · [Original history](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/commits/0334c46a0b6fa68e8ab142461f40d7da499761cd/) · [Raw runs at 31cd48b2a2](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/tree/31cd48b2a2f29367781c9819fcc4307879abb691) · [Unmodified import](https://github.com/The-Omni-Compass-LLC/Omni-Compass/tree/61bb97cae061baa3b5b5313308d3b03c021c45441650bcf5e95e41b7e8962dc9/source) · [Migration notes](MIGRATION.md)

[LICENSE](LICENSE) · [NOTICE](NOTICE) · [DISCLOSURES.md](DISCLOSURES.md) · [PATENTS.md](PATENTS.md) · [TRADEMARKS.md](TRADEMARKS.md)

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
