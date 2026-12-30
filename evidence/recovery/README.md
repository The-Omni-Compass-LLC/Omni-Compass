> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

# Historical replay of engine jobs 257–285

The original [daily jobs](https://github.com/The-Omni-Compass-LLC/The-Omni-Compass-LLC/actions/workflows/engine-runs.yml) failed to push after running. The seed manifest preserves their GitHub run IDs, base seeds and printed digest values. Each ID resolves under the legacy repository at `actions/runs/<id>`.

[Recovery](../../.github/workflows/recover-engine-records.yml) regenerates 500 engine and 500 core trials per seed with the imported source. It checks Python against C++ and the live page, the first 16 hexadecimal characters of each engine digest and all 64 of each core digest. The original logs only support a partial engine comparison. The output consists of new simulation receipts. Original timestamps, PDFs and machine measurements cannot be reconstructed from those digests. No release metric changes.

## Verified replay archives

[All four jobs passed](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/52840531375). The 29 sets contain 14,500 engine trials and 14,500 core trials. Each archive includes its per-set comparisons, full replay receipts and notices. The archive number is the remainder of (historical job number minus 257) divided by four.

| Archive | SHA-256 |
| --- | --- |
| [historical-replay-0.zip](historical-replay-0.zip) | `3e92c457735395ed3f69e5a0e63ec39681ab78976607987a89a5dffcced8128a` |
| [historical-replay-1.zip](historical-replay-1.zip) | `da79bcd0aeb53fe00ff29515894e3069e06e4a3668279f3378f3429bd2386067` |
| [historical-replay-2.zip](historical-replay-2.zip) | `71b87028b994becd93ce13be31b02aed30b5e54b06c9d2212ac8d724f5e40d69` |
| [historical-replay-3.zip](historical-replay-3.zip) | `c8ea07bc4871608bd5bd459f183e8fd5f70c5dfbe8d6effae3dfc3dd8531b3db` |
