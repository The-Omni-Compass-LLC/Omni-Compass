# The model gate, omni-v28 against its predecessor: its reading

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

omni-v28 carries omni-v27's 65 engine files byte for byte, so every model gauge should read the same. 104 of 104 gauges
read STEADY; 102 are identical to the last digit. Two gauges of one model (onsite_shipped: the hourly pod-scaler
shortfall, 1.0816 against 1.0807 minutes, and the 95th percentile, 56.760 against 56.764 ms) differ, both from seed 2,
where the governor's cluster reads differ (14,782 against 14,769 an hour).

Root cause, found: the governor keeps its demand history by the real clock (`time.time()` in
`omni_controller/controller.py`, lines 604, 612, 1272, 1831 to 1834 and 1920), while the model runs it on simulated time.
On a loaded machine (this gate ran beside two live test stacks) fewer readings fall inside a window, and a decision can
move. Proof: seed 2 run twice more on the same omni-v28 code on a quiet machine gave the same numbers to the last digit
both times (52.7007 ms, 1.0556 minutes, 14,787 reads an hour; only the governor's own CPU seconds, a measured time,
differ), and those differ from both of the gate's loaded runs. It is the model's timing, not the engine: on a live system
the real clock is the right clock. Open for the model harness: give the governor the model's own clock, so a loaded
machine can never move a model's reading.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
