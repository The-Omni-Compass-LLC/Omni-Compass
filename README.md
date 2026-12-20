# Receipts

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Each folder keda/addons-run-<id>/ is one KEDA head-to-head run (.github/workflows/keda-head-to-head.yml on main):
per KEDA setup, LIVE_REPS.md and LIVE_REPS.json and every repetition's raw files (raw.tar.xz); SHA256SUMS_ALL.txt
lists every file and SHA256SUMS_ALL.txt.sigstore.json signs it under that workflow's identity. Check one with
`python3 source/tools/verify_receipt.py keda/addons-run-<id>` from main. This branch is written only by that workflow;
a verified receipt is copied to evidence/keda/ on main.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
