> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Security policy

The full policy, its scope and how Omni-Compass is built to fail safe are in [source/SECURITY.md](source/SECURITY.md): report a
suspected vulnerability privately to Dubra Software Inc. / The Omni-Compass LLC as it describes, never in a public issue, pull
request or discussion. The threats of misuse, the guards against each and what is still open are in
[source/docs/THREAT_MODEL.md](source/docs/THREAT_MODEL.md).

- **What this repository runs on its own:** one check, [.github/workflows/verify-record.yml](.github/workflows/verify-record.yml),
  which reads files, recomputes the published arithmetic and scans licenses and dependencies. It starts no benchmark, rents no
  machine and holds no cloud credentials. The historical workflows under `source/.github/workflows/` are inactive here.
- **One benchmark, started by hand only:** [.github/workflows/keda-head-to-head.yml](.github/workflows/keda-head-to-head.yml)
  runs Kubernetes with KEDA, then the same with Omni-Compass on top, on GitHub's own machines, free to public repositories. It
  has no timer and no push trigger and holds no cloud credentials. It never writes to `main`: its last job, alone given write
  access, saves the run's receipt on the separate branch `receipts`, signed with Sigstore under that workflow's identity,
  which `source/tools/verify_receipt.py` trusts beside the archive's own; a person verifies a receipt before copying it to
  `evidence/keda/` on `main`.
- **The benchmarks brought over from the archive, started by hand only:** `kind-orchestrators.yml`, `benchmark-reps.yml`,
  `kind-crane.yml`, `kind-godel.yml`, `kind-group.yml`, `kind-goldilocks.yml`, `kind-cruisekube.yml`, `capacity.yml` and
  `robustness.yml` in [.github/workflows/](.github/workflows/): the archive's tests, steps and scripts unchanged, on GitHub's
  own machines (free), each with read-only access, no timer, no push trigger, no cloud credentials and nothing saved.
  [.github/workflows/receipt.yml](.github/workflows/receipt.yml) starts when one of them finishes (or by hand): it alone may
  write, and only to the branch `receipts`, where it saves the run's files packed with their SHA-256 list and its Sigstore
  signature; `source/tools/verify_receipt.py` trusts it on `main` and refuses every other signer in this repository. A person
  verifies each receipt before copying it to `evidence/runs/` on `main`.
- **The evidence site, started by hand:** [.github/workflows/pages.yml](.github/workflows/pages.yml) renders the front pages,
  the receipts and the tables with [site/build.py](site/build.py) and publishes them on GitHub Pages once Pages is switched on
  for this repository. It reads the repository and writes nothing to it; its three Pages actions are GitHub's own.
- **The software:** it contains no telemetry and makes no network connection of its own except to the systems an operator
  points it at; it writes only the settings it is granted, records each before its first write and hands every one back at the
  kill switch (`source/tools/omni_switch.py`).
- **Dependencies:** pinned with their hashes in [source/requirements-lock.txt](source/requirements-lock.txt) and audited against
  the public vulnerability database on every push.

Use of any part of Omni-Compass is for evaluation and simulation only; see [LICENSE](LICENSE), [NOTICE](NOTICE) and [DISCLOSURES.md](DISCLOSURES.md).

---

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
