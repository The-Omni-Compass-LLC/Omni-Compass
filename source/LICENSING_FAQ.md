# Licensing: Questions and Answers

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Plain answers to the questions buyers, engineers and their lawyers ask. The binding terms are in `LICENSE`; where
this page and `LICENSE` differ, `LICENSE` governs. Every declaration is in `DISCLOSURES.md`.

**Is Omni-Compass open source?** No. The source is published so that it can be evaluated, reproduced and audited. It is
licensed under the Omni-Compass Evaluation License 1.0 (`LicenseRef-OmniCompass-Evaluation-1.0`), which permits
evaluation and simulation only.

**Is the engine I evaluate the same engine that is licensed?** Yes. There is one engine: the copy published for evaluation
and the copy licensed under an Enterprise License are the same code at the same version. Nothing in the code is switched
on or off by the license; the license decides what may be done with it (`LICENSE`, section 9A.7). Check which engine a
copy carries with `python3 tools/omni_version.py`: it prints the version and its fingerprint, and a single changed file
breaks the match.

**Will the source always be public?** No. This is an early release, published for review now (`LICENSE`, section 9A).
The source may stop being published, the repository may be made private, and later versions may be offered only in
compiled form or only to licensees, at any time and without notice. A copy you already have stays under the license it
came with, and may never be used commercially without an Enterprise License.

**Will there be later versions?** As with any software, yes: later versions may add, change or remove features, settings,
wiring, results and terms, and each is governed by the license published with it. Plans are expectations, not
commitments, and are not a basis for a purchase or an investment. Updates, support and service levels come only with a
signed Enterprise License or pilot agreement (`LICENSE`, sections 9A.4 and 9A.5).

**What may I do without a commercial license?** Evaluation and simulation, free of charge (`LICENSE`, sections 1.4,
1.5 and 2): read the code; run `verify.py`, the simulations and the benchmarks; reproduce the published results and
publish your own, every row included (`LICENSE`, section 4); run Omni-Compass in watch, dry-run or shadow mode, or in a test
environment, on systems you own or control; and one Evaluation Trial at no charge (below). A limited patent license comes with it,
for evaluation only (`LICENSE`, section 2.2).

**May I let it act on my real systems to see that it works?** Yes, once: the Evaluation Trial (`LICENSE`, 1.15). Up to 14
consecutive days for your whole organization, counted from its first write to any of your systems, on systems you own or
control, production included, never on a safety-critical system, at your own risk. At the end, every setting goes back to
native (the governor's own hand-back does it) and it is set to watch or removed; nothing of it is kept in operations. It
cannot be restarted by reinstalling, renaming or moving systems.

**And after two weeks?** A Paid Pilot (`LICENSE`, 1.16 and 5.4): up to 90 days on the systems and dates it names, signed
and paid before day one; production use, its savings and its receipts are yours for those systems and dates. Or the
Enterprise License. Running past the trial, or keeping its benefits in operations, without one of them is a breach of the
license.

**The four tiers, one engine in all:**

| | What it is | What it allows | What it costs |
| --- | --- | --- | --- |
| **Evaluation and Simulation** | the whole engine, from the public repository | read it, run its tests, benchmarks and simulations, run it watching, in shadow or in a test environment on your own systems, publish your results with every row | no charge |
| **Evaluation Trial** | the same engine, acting on your own systems, production included | up to 14 consecutive days for each organization, once, to see that it works; never on a safety-critical system; at the end every setting goes back to native and it is set to watch or removed; nothing of it kept in operations | no charge |
| **Paid Pilot** | the same engine, under a pilot agreement | up to 90 days on the systems and dates it names: production use, its savings and its receipts are yours | signed and paid before day one |
| **Omni-Compass Enterprise License** | the same engine, licensed | production, commercial use, hosting, embedding, as the license names; updates and support as it states | signed and paid |


**What needs the Omni-Compass Enterprise License?** Every commercialization or monetization of any kind; production
use; operating any system beyond evaluation; offering it, or its function, as a hosted, managed or software-as-a-service
offering; redistributing it; incorporating it, or any part or derivative of it, into a product, service, appliance or
firmware; using it or its results to build or train a competing product (`LICENSE`, sections 3 and 5). The Enterprise
License is a written agreement signed by Dubra Software Inc. / The Omni-Compass LLC and paid for; its standard terms are summarized in
`ENTERPRISE_LICENSE.md` (production, hosted service, OEM and embedded, managed service provider, research).

**May I run a pilot on my own production systems first?** Two ways. To see that it works: the Evaluation Trial at no charge,
up to 14 days, once, every setting handed back at its end (`LICENSE`, 1.15). To run it in production and keep its
savings: a Paid Pilot of up to 90 days, under a pilot agreement signed with Dubra Software Inc. / The Omni-Compass LLC and
paid before the pilot's first day (`LICENSE`, sections 1.16 and 5.4; the pilot's steps are `docs/PILOT_PROTOCOL.md`). A
Paid Pilot permits only the systems, the dates and the uses it names. It is not an Enterprise License: every other
production use, commercialization or monetization still needs one.

**Who stands behind the disclaimers?** Dubra Software Inc. / The Omni-Compass LLC and all of their entities (`LICENSE`, 1.1):
the no-warranty, limitation-of-liability and indemnity sections (`LICENSE`, 15 to 17) are made by and for each of them.

**May I run it as a service for others?** Not without an Enterprise License with a hosted-service rider (`LICENSE`,
section 3(c); `ENTERPRISE_LICENSE.md`, section 1).

**May I connect it to a grid, a plant, a vehicle or a medical device?** Not under the evaluation license: such systems may
be studied only in simulation. A live connection to any physical system needs an Enterprise License and a written safety
case accepted by the system's owner (`LICENSE`, section 10).

**How is the Enterprise License priced?** Against the measured gain on the customer's own paired receipts (native
against Omni-Compass on the same system, the same load and the same clock). Terms are set in each signed agreement; no
price stated anywhere in this repository is an offer.

**Are patents involved?** All patents, copyrights and trademarks covering the
Omni-Compass engine, its mathematics and its software have been filed in the United States by Dubra Software Inc. / The Omni-Compass LLC
(`PATENTS.md`). The evaluation license grants no patent license beyond evaluation.

**May I use the name or the compass rose?** Only to refer to Omni-Compass accurately (`TRADEMARKS.md`).

**May I contribute?** Contributions require the contributor license agreement (`.github/CLA.md`): every contribution
is assigned to Dubra Software Inc. / The Omni-Compass LLC, with a patent license from the contributor.

**Does Omni-Compass send data anywhere?** No. The software contains no telemetry and makes no network connection of
its own except to the systems an operator points it at (a Kubernetes API, `nvidia-smi`, a meter command).

**What do scanners report?** The license is declared in machine-readable form for Black Duck, FOSSA, Snyk and REUSE
(`pyproject.toml`, `REUSE.toml`, `.fossa.yml`, `.snyk`, `sbom/`); third-party components are listed in
`THIRD_PARTY_NOTICES.md`.

**Can the terms change?** Yes. Dubra Software Inc. / The Omni-Compass LLC reserves the right to change the software, its documentation, its
results and these terms at any time, without notice; a changed version applies to copies obtained and uses made after it
is published (`LICENSE`, section 9). A signed Enterprise License governs its own term.

**Which law governs?** The laws of the State of Delaware and the federal laws of the United States, with exclusive
venue in the Delaware state courts and the United States District Court for the District of Delaware (`LICENSE`,
section 19). Dubra Software Inc. / The Omni-Compass LLC is based in Florida.

**Who do I contact?** Dubra Software Inc. / The Omni-Compass LLC, main office infrastructure, toll-free direct 1-888-339-9551, system route asset 1-888-DEX-YLL-1, landline 321-746-4411 registered in Florida, www.omni-compass.com.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
