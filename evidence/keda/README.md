# KEDA head-to-head receipts

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Each folder `addons-run-<id>/` is one run of [the KEDA head-to-head](../../.github/workflows/keda-head-to-head.yml): native
Kubernetes with KEDA owning the autoscaler, against the same with Omni-Compass on top, ten paired repetitions on GitHub's
virtual machines (class L, real Kubernetes in kind, no bill read). In each folder, per KEDA setup (`both`: the CPU target and
the live requests in flight; `http`: KEDA's HTTP add-on on the requests in flight alone):

- `LIVE_REPS.md` and `LIVE_REPS.json`: the paired table of that run (`source/tools/live_reps.py`);
- `raw.tar.xz`: every repetition's raw files, both arms.

`SHA256SUMS_ALL.txt` lists every file with its SHA-256, and `SHA256SUMS_ALL.txt.sigstore.json` is its Sigstore signature,
made by that workflow on `main` of this repository and entered in Sigstore's public log. The workflow saved each receipt on
the branch `receipts`; it was copied here unchanged. To check one:

    pip install sigstore==4.5.1
    cd source && python3 tools/verify_receipt.py ../evidence/keda/addons-run-<id>      # add --offline without network

The three runs of 20 December 2026 (omni-v27, commit `56b84f2b0bbd`) make the three-run tables
[V27_KEDA_CPU_REQUESTS](../../source/results/live/V27_KEDA_CPU_REQUESTS.md) and
[V27_KEDA_REQUESTS](../../source/results/live/V27_KEDA_REQUESTS.md):

| Run | GitHub run | Receipt |
|---|---|---|
| A | [50606526563](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50606526563) | [addons-run-50606526563](addons-run-50606526563/) |
| B | [50606535959](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50606535959) | [addons-run-50606535959](addons-run-50606535959/) |
| C | [50606546854](https://github.com/The-Omni-Compass-LLC/Omni-Compass/actions/runs/50606546854) | [addons-run-50606546854](addons-run-50606546854/) |

Every judged row is in those tables, the losses included. Company-produced results; no outside party has reviewed them.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
