# Useful work per dollar: what the comparison measures

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

A useful response is defined by the workload. Azure counts successful responses within its time limit. The A10 test counts served requests. Keep those units and cost boundaries separate.

## The equation

For a fixed workload and accounting boundary, let W be a useful count and B its attributable cost. Subscripts N and O denote native and Omni on native. With W_N, B_N and B_O positive:

    E = W / B                         useful responses per dollar
    w = W_O / W_N − 1                 fractional change in work
    b = B_O / B_N − 1                 fractional change in cost
    G = E_O / E_N − 1 = (w − b) / (1 + b)

G is positive exactly when w exceeds b. Subtracting the cost change again double counts it. Use absolute differences for zero baselines. A performance comparison also needs service, safety and resource limits; the ratio alone does not enforce them.

## What the receipts say today

**Azure AKS · omni-v26 · 30 matched pairs.** The primary [work-meter result](../results/live/V26_AKS_WORK_METER.md) is **+30.44% useful responses per list-price compute dollar**. The response rate within target changed by +64.1% and compute cost by +24.7%. These are separate equal means of set-level changes. The meter records increased scheduling and total startup waiting. Read the paired intervals and all adverse rows alongside the ratio.

For each repetition divide the number of qualifying responses by that repetition’s estimated compute cost. Average those ratios within each arm of a set. Compare the two arm means, then average the relative changes across sets. This is the primary column below.

| Run | Responses/s within target, N → O | Window cost, N → O | Primary: responses/$ | Secondary: rate/window cost |
|---|---:|---:|---:|---:|
| 43005182097 | 5.348 → 8.823 | $0.07288 → $0.09303 | +28.33% | +29.26% |
| 43177138720 | 5.441 → 8.651 | $0.07411 → $0.08740 | +34.23% | +34.83% |
| 43364393684 | 5.314 → 8.940 | $0.07229 → $0.09288 | +28.76% | +30.95% |

**Why the secondary result is +31.68%.** The historical JSON fields `Y_native` and `Y_omni` divide the arm’s mean response rate (requests/s) by its mean window cost ($). Their units are requests/(s·$), not requests/$. The field `G` compares these two quantities. Window lengths vary. Even at fixed duration, the mean of ratios and the ratio of means need not agree. The field `table_G` uses the original count-per-dollar measure. Do not combine the two percentages or assign one measure the other’s confidence intervals.

**The card on omni-v23, the power cap at 70% of the card's top, the full load (cap-full): three runs on an A10.** Cost is measured rental time priced at $1.29/hour. It is not an electricity bill. [Card results](../results/TWO_BILLS.md).

| Run | Served, N → O | Rental cost, N → O | Served per dollar, N → O | Change |
|---|---:|---:|---:|---:|
| 1 | 2,616.2 → 2,655.6 | $0.11941 → $0.11946 | 21,909 → 22,229 | +1.46% |
| 2 | 2,269.6 → 2,286.2 | $0.11889 → $0.11889 | 19,089 → 19,229 | +0.73% |
| 3 | 2,255.2 → 2,239.4 | $0.11892 → $0.11891 | 18,964 → 18,833 | -0.69% |

Source verdict: **the runs disagree**. The third run served fewer requests and had higher latency even though energy per served request fell. No paired interval is supplied for the rental-dollar ratio.

## Where the benefit lives and where it is counted

Only a common multiplier on the entire cost cancels in a relative comparison. Discounts, different machine mixes, startup time, data transfer and fixed fees can all change the result. A controller can request a change; it does not determine the provider’s delivery time or prices.

## The bill, line by line

For each non-overlapping cost item with positive native cost, weight its fractional change by its share of native cost. Add any new costs divided by total native cost. Count electricity only if priced separately. Include any license, operations, network and storage charges appropriate to the decision. [Alert minutes](../results/OVERSIGHT.md) are not staff hours or wages.

## Reading your own bill: a worked example

Example only: $3,240 compute + $40 transfer + $30 storage = $3,310. A 10% compute cut with everything else fixed saves $324, or 9.79% of this total. This is not an Azure receipt.

## A $100 million budget, read by the equation

Illustration only: a 12% increase in useful work for a 1% increase in cost gives 1.12 / 1.01 − 1 = 10.89% more work per dollar. Spending $101 million would then deliver the equivalent of $112 million of native work. At a fixed $100 million, the equivalent would be $110.89 million **if** that efficiency held at the new load. Neither is an observed saving.

## Is it proven?

For a portfolio scenario only, let S_p be native spending and value each workload at its own native price per useful unit over one period. Then:

    G_total = Σ S_p(1 + w_p) / Σ S_p(1 + b_p) − 1

This is a weighted mean of the individual gains with weights proportional to S_p(1 + b_p), not S_p alone. It requires non-overlapping costs, a declared valuation and comparable service. No such combined deployment is measured here. A different machine, delay, demand pattern or capacity cap may change the outcome. A 5% control cushion is not a 5% thermal margin.

[All four arms and other workloads](../results/TWO_BILLS.md) · [Calculation record](../results/WORK_PER_BILL.json) · [Earlier worked examples, retained for history](https://github.com/The-Omni-Compass-LLC/Omni-Compass/blob/4d826a6db43503704100059ad072b7511e35b8e9dc19323a885018fea89f03e4/source/docs/WORK_PER_BILL.md)

Run and scored by Dubra Software Inc. / The Omni-Compass LLC's own code. No outside party has reviewed or approved these results. Preregistered means the rules were written down in our own repository before the runs; nothing was filed with any outside body.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
