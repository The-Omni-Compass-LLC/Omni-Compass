# Referee consensus audit of the omni-v28 organism, 27 December 2026

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

The founder's orders of 27 December ask for the engine to be referee-proof: its science, mathematics, physics, software,
wiring and mechanism audited. Every number below was produced by the repository's own tools on the
commits named; nothing is typed from memory. A result stands only where two independent readings agree: the Python
reference and its C++ twin decide alike, the solver proves what the code claims, a live API server accepts what the wire
writes, and a reading of every changed line finds nothing left. What did not agree is listed with what was done about it.

Commits audited: the branch `claude/omni-v28-s11` from the eleventh stamp (`ebccf73490542f45`, 66794e0) to the fourteenth
(`91315f0fdf6976d7`, 088271f), and the fifteenth built on it. Organism: 1,751 muscles = 1,107 tower + 103 scaled services +
541 manager settings, 195 of them the rival methods' own (`results/organism_v28/ORGANISM_V28.json`).

## 1. The mathematics

| Check | Result |
|---|---|
| Machine-checked properties (`tools/formal_checks.py`, Z3) | 16 PROVED, 7 branches REACHABLE, 1 COUNTEREXAMPLE: the known card-governor clip (`omni_controller/gpu_compass.py`, `cpp/agent/src/agent.cpp`), recorded since omni-v27, untouched because it is the governor of the A10 and A100 receipts; it waits on the founder's word |
| The compass law | Unchanged (`omnicompass/compass_law.py`); the brain's balance point is its own middle, 0.5 |
| The verdict's interval | **Finding F1, fixed in the fifteenth stamp.** The brain read each cost's 95% interval with 1.96, the large-sample normal point. Its samples are six batch means a phase (three a half for the clock), where Student's t at the Welch-Satterthwaite degrees of freedom is 2.2 to 2.8: the intervals were up to 30% too narrow, so a step could read GAIN or LOSS on noise. Now the verdict uses the engine's own Student's t (`omnicompass/student_t.py`, a sealed twin), in both twins; over the same 400 parity bodies, with Student's t alone, it keeps 232 steps where it kept 350. The clock's drift check keeps 1.96 on purpose: there a missed drift is the unsafe side |
| Many costs, one keep | **Finding F2, fixed in the fifteenth stamp.** A step was kept on a GAIN in any body cost with no LOSS in any, against the A before and the A after. Across about four body costs the chance of one spurious GAIN was not bounded as one family. Now a GAIN stands only where Holm's step-down correction across every body cost read in the trial also rejects "no better" (one-sided, 2.5% for the family, each cost's p-value the larger of its two), in both twins; a LOSS is read uncorrected, so harm is sensed at full sensitivity. Over the 1,500 parity bodies: 597 steps kept where 774 were with Student's t alone; `tests/test_holm_v28.py` |
| The two layers | Every silo names its own loudest wire, the top moves them all at once, a refused whole is halved down to one wire: a step that pays is kept only inside a whole that pays, and a wire that costs is isolated by halving. Proved by tests (`tests/test_two_layers_v28.py`), not by the solver: the trial sequence is not yet in the Z3 model |
| Each wire's own clock | Doubling on drift, halving on calm, between 10 s and 600 s; a trial waits for its slowest wire. A wire whose small effect arrives late can be under-measured and refused: the safe side, and the recheck tries it again |
| The self-check | Calm for 900 s with a kept spend and no give-back tried raises the alarm and re-tests every kept spend at once, under the same verdict; nothing is pulled back without measurement |

## 2. The physics of the organism (class S)

The load is modelled (`standard/plant.py`): a service answers in BASE_MS / (1 - rho), one server's queue capped at rho 0.95,
the share 1 - 1/rho failing past rho 1; a machine draws 100 W idle and 300 W busy for each 8 cores, linear between. The
managers, the control plane and Omni-Compass are the real programs; the machines are KWOK records. Every organism result is
class S and is never presented as a meter's (class P) or a real cluster's (class L). The day is drawn by the jump generator
from four recordings, now all from 2024 to 2026 (amendment 6t).

## 3. The software

| Check | Result |
|---|---|
| Brain parity, Python against C++ | 400 of 400 bodies identical at every stamp: 167,481 ticks (twelfth), 162,093 (fourteenth, 1,309 alarms), 162,093 (fifteenth, 428 alarms); then the full record on the fifteenth, 1,500 of 1,500 cases, 637,325 ticks, 186,149 writes, no difference (`results/organism_v28/BRAIN_PARITY.json`) |
| Live wire tests, both executors | The rival methods' ConfigMap: 195 settings read, 115 to 139 moved within range, every one handed back on the kill switch and restored by the watchdog after a hard kill; the C++ plan identical to the Python's (`results/organism_v28/live_wire_methods*/`) |
| Finding F3, fixed | The C++ live test showed the twins printing a parameter of 1e-08 differently, and the wires write four decimals, so such a parameter could not be moved faithfully. The filters' process noises are now set on their base-10 logarithm and the gradient methods' numerical guard is fixed (a constant of the arithmetic, not a control) |
| The rival methods | 75 methods in 21 families, each citing its paper; `tests/test_methods.py`: every controller holds use better than a fixed count or keeps the service alive, every estimator within twice the naive forecast, every tuner finds a noisy bowl, every allocator inside its budget, the exact solvers agreeing |
| Finding F4, fixed in the tests | The first PID was positional on the relative error and went unstable on the multiplicative plant (y = d / u): rewritten on the logarithm of use, where the plant is linear; the UKF forecast read the median of a lognormal and ran 2% low: it now returns the predictive mean |
| Finding F6, fixed | The first GitHub runs of the together, company and methods stacks (runs 42 to 45, 27 December) stopped in both arms before any load: the stacks named scheduler-plugins' files under a folder the build does not keep (`$S/scheduler-plugins` where `standard/build_managers.sh` keeps `$S/schedplug`). Fixed; `tests/test_machine_start.py` now checks that every source folder a stack names is one the build makes and keeps. No row was produced, so none is missing |
| Finding F7, fixed before any run | With machines that start before they are Ready (preregistration 6v), the plant counted, billed and powered only Ready machines, so a starting one would have been free. It now counts every machine from its launch, at its idle power, as a cloud bills it; only a Ready one takes pods (`standard/plant.py`; the test above) |
| Finding F8, fixed in the sixteenth stamp | The first results on the fourteenth stamp (runs 39 and 40) read a loss on cost, worse in all three runs: 10.5% and 6.2% more machine-hours, 12.8% and 9.9% more dollars, for the same work. The brain kept nothing; the Kubernetes organ, the engine's proven governor run unchanged inside v28, asked for more machines than it saw in 77 of its 83 decisions, outside the brain's verdict and its self-check. Now the organs write only while the brain keeps their switch, tried and judged like any wire, native at the start (`docs/OMNI_V28.md`, section 3h; `tests/test_organs_switch_v28.py`) |
| Finding F9, fixed 31 December | A pod placed on a new machine in the instant it had no Ready reading stayed not ready for good, in both arms of the fifteenth-stamp runs. New machines carry `omni.io/starting`, lifted by the plant once Ready (preregistration 6x; `tests/test_machine_start.py`) |
| Finding F10, fixed 31 December | The company limit range gave a default limit (1 core, 1 GiB) below the requests some stores set without a limit of their own; the API server refused those pods, in both arms. Default requests only now (preregistration 6x; `tests/test_company_layers.py`) |
| The methods' manager | `tests/test_methods_local.py` against an in-memory API: takeover, defaults, parameters read back inside their ranges, scaling both ways inside the HPA's bounds |

## 4. The wiring

1,751 muscles. The 195 method settings are found by a ConfigMap signal (`v28/discovery_v28.csv`) and written through its
JSON wire (`v28/wire_objects_v28.csv`), with a live-test row (`v28/wire_tests_v28.csv`). The manager takes the services it
controls from the pod scaler before Omni-Compass starts, so no copy count has two setters (`standard/owners.py` records the
rest). Microsoft's SelfTune is installed from its own source at a pinned commit when a run asks for it, named as itself.

## 5. Fairness of the benchmark

Both arms run the same stack, the same plan of methods, the same drawn day; the methods' manager's own processor time
counts as a manager's in both. Each stack is its own three-run table, never pooled. **Finding F5, a risk:** the web
recording is read from Wikimedia's public API, which refused this machine's requests as too many; a run whose recording
cannot be read stops (nothing is substituted), so a refusal on GitHub's machines would stop that run, never bias it.

## 6. What is not built yet

The company platform layers beyond budgets, quotas and priorities (Git-driven deployment, policy engines, the monitoring
stack); Autothrottle, which reads real containers' CPU throttling and needs real machines; SelfTune and OPPerTune as rivals
on their own wires beyond the methods' tuner; the octopus's arms acting when the head is cut off (today the native
managers carry on and every setting is handed back); the card governor's clip.

## 7. Verdict

Sound as built, with two statistical faults fixed (F1, F2), seven code faults fixed (F3, F4, F6 to F10) and one run
risk named (F5). F9 and F10 were faults of the harness in both arms; the fifteenth-stamp runs they touched are kept and not read as a result. The first results on the fourteenth stamp read a loss on cost and are kept with every row; the cause (F8) is fixed in the
sixteenth stamp, and every stack runs again on it.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
