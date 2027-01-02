# Omni v28: the multi-stack governor, the 1,385-piece organism and every wired manager, one engine

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Omni v28 (`OMNI_V28.json`, digest `e0fec040e9f902a0`, 102 files) is the engine that stands, declared by the founder on
25 December 2026: "Everything I built is 28. Why are you talking about 27 anymore". Check it with
`python3 tools/omni_version.py`: a checkout carrying these 91 files byte for byte prints `omni-v28`. It was first stamped
that morning (`b367b920bb7d8a82`, 90 files) and stamped again that night on the founder's orders that every manager applies
and the organism holds only the 9-best stack's managers: the brain (its law, gains, guards and verdict) byte for byte; the
organism refilled, every manager's start-up flags, environment and configuration file wired, and the hand-back proven
after native managers settle (`98cb0404b1c64648`, 91 files); and stamped a third time late that night, the engine already built carried in: the proven governors as organs, the engine's own steps, one manager per job and the guard (section 3b; `docs/CHANGE_CONTROL.md`). A result is read only on the stamp it ran on.

## 1. What is in the fingerprint

| Part | Files | What it holds |
|---|---:|---|
| The compass law, the verdict and the realms, carried byte for byte from omni-v27 | 65 | `omnicompass/`, `omni_controller/`, `omni_orchestrator/`, `realms/`, the store wires' shared rules and the runners: the same 65 files and bytes as `OMNI_V27.json` |
| The v28 brain, organs and guard, Python | 5 | `omni_v28/brain.py` (the compass law, the trials, the 2% verdict and the load-moved check over every wire), `omni_v28/wires.py` (the move within range, the hand-back, the embedded-document writer), `omni_v28/organs.py` (the proven governors run unchanged on the knobs the tables give them), `omni_v28/guard.py` (the seal, the arming, the write limits, the signed audit chain), `omni_v28/__init__.py` |
| The v28 brain, governor and guard, C++ twin | 10 | `cpp/v28/`: `brain.hpp`, `plan.hpp`, `omni_wire.cpp`, `discover.cpp`, `wire.cpp`, `brain_main.cpp`, `jsonv28.hpp`, `sha256.hpp`, `guard.hpp`, `guard_main.cpp` |
| The tools that hold its rules | 7 | `tools/govern_v28.py`, `wire_v28.py`, `snapshot_v28.py`, `discover_v28.py`, `organism_v28.py`, `install_v28.py`, `feed_prom_v28.py` |
| The organism and wire tables | 8 | `v28/catalog_v28.csv` (the 1,385 pieces), `wires_v28.csv`, `wire_objects_v28.csv`, `list_defaults_v28.csv`, `wire_tests_v28.csv`, `discovery_v28.csv`, `managers_v28.csv`, `candidates_v28.csv` |
| **Total** | **95** | |

The test stack (`standard/`), the tests and the founder's text and its map (`v28/text_251*.csv`) are the harness and the
record, outside the fingerprint. A version declared before omni-v28 never covered the v28 files: a commit carrying omni-v27's
65 files byte for byte still reads `omni-v27`, so no omni-v27 result is relabelled.

## 2. The organism: 1,385 pieces

| Layer | Pieces |
|---|---:|
| A. The tower: the whole catalog once, 70 families over four realms (compute 444, distribution 277, energy 249, robotics 137), the 267-muscle spine among them once; our own models, class S | 1,107 |
| B. Real application services, one scaling target each: Online Boutique 10, TeaStore 5, Sock Shop 8, DeathStarBench hotel 8, social network 13 and media 14, Train-Ticket 41, the KEDA layer 4 | 103 |
| C. Manager settings, from 26 manager entries (`docs/ORGANISM_V28.md`, section 1): 156 at the declaration, 19 more the same day on the founder's order | 175 |
| **Total** | **1,385** |

Every setting the written rule keeps goes into the organism (the founder's order of 24 December), so the count grows with
every manager added (`docs/MANAGERS_V28.md`: 96 open-source managers found, 18 in the stack, 78 to add).

## 3. Where the wires stand (25 December, night)

| | Pieces |
|---|---:|
| A live wire tested on a real Kubernetes API with KWOK nodes in both governors (read, moved where the test's direction allows, handed back, the kill switch and a kill outright each bringing every setting back): the 103 services and 119 settings (Kubernetes' scheduler 18, its controller manager 11, KEDA 15, Karpenter 15, VPA 14, Kueue 10, JobSet and LeaderWorkerSet 10, Argo 8, KubeRay 7, the HPA objects 6, the proportional autoscaler 5) | 222 |
| The manager runs in the stack, its wire not live-tested: Kueue's Ray queue 2 (kept native: the queue setting above already moves every ClusterQueue, and one field takes one setter), the proportional autoscaler's file setting 1, metrics-server 1 | 4 |
| The manager is not in this stack: the Cluster Autoscaler 23 (Google's native, where Karpenter has no provider; Karpenter here), the GPU side 29 (vLLM 12, llm-d 5, the card 5, the power manager 7), for the 8-card machines | 52 |
| The tower, class S | 1,107 |
| **Total** | **1,385** |

Of the 119, four read live and stay native in this stack by their own state, never by a choice of ours: the scheduler's
topology skew (Kubernetes' System defaulting writes no constraint to move) and three Karpenter requirements (the
capacity type, spot against on-demand, and the two machine-size bounds; a value inside a requirement's list of strings is
not written yet, and spot on KWOK nodes, which are never interrupted, would be a saving no real cloud pays out).

The tests of 25 December, night (`results/organism_v28/live_wire_host/` and `live_wire_host_cpp/` for the twelve
managers, `live_wire_hpa/` and `live_wire_hpa_cpp/` for the HPA objects): 153 settings of twelve managers, 109 moved then
handed back on the kill switch and 103 on a kill outright, the same in both governors, whose plans read identical line
for line; 717 settings of the 103 HPA objects, 693 and 396 moved and handed back, the same in both; 0 writes outside a
range. The managers ran under the manager host (`standard/manager_host.py`: each a Deployment, restarted on a change to its
pod template as the kubelet does), the scheduler on Kubernetes' defaults written out and proven identical by the scheduler
itself (`results/organism_v28/scheduler_file/`): 231 restarts, 0 refusals. A first run found two faults of ours, never in
a benchmark (a ConfigMap key holding a dot, a whole count of seconds written with a unit); both are fixed and now a test
(`tests/test_wire_objects_v28.py`). Two more were found by a last run with the pod scaler and KEDA wired together, and
fixed before the stamp: a write read its object by listing the whole kind (thousands of objects at 100 copies; now read
by name), and the HPA wire reached the HPAs KEDA builds and keeps from its ScaledObjects, a second setter on one field
(an object kept by a controller is now left to its owner, the setting carried by the owner's own object). That run on
the stamped code (`results/organism_v28/live_wire_final/` and `live_wire_final_cpp/`): the pod scaler, the controller
manager, KEDA, Karpenter and Kueue, 785 settings, 768 moved and handed back on the kill switch and 464 on a kill
outright, the same in both governors; 27 left native with their reasons, 24 of them on KEDA's own HPAs. The installer's
permissions on the same cluster: patch only on the managers' own
Deployments and files, by name; no workload, no Secret, no delete (`results/organism_v28/live_wire_host/RBAC_CHECK.json`).

## 3a. Self-wiring: nobody wires it

The engine wires itself, in Python and in C++, the same way the industry's own controllers find what a cluster runs: by
reading the Kubernetes API, read only.

1. **Discovery** (`tools/discover_v28.py`, its twin `cpp/v28/discover.cpp`) reads every manager's sign of life: a
   Deployment with a ready replica, a leader-election lease its holder is renewing (renewed within twice its duration,
   at least 60 s), a registered API that answers. A crashed controller leaves its lease and its Deployment behind, so
   neither counts unless it is alive.
2. **The decision** is part of discovery's report (`selfwire`): every manager running with a v28 wire built and
   live-tested is wired, and the scaled services under a running scaler; every other manager found stays native, with
   its reason. Both twins write the same bytes (the discovery twin check covers it, 502 of 502).
3. **The governor** (`--managers auto`, the default) wires what the report names, and reads the cluster again every 5
   minutes: a manager that appeared is wired, one that went is dropped, and any change hands every written setting back
   first, then every setting is read again and a new brain starts.
4. **The gauges**: the reader (`tools/feed_prom_v28.py --prometheus auto`, the default) finds the cluster's own
   Prometheus (the Prometheus Operator's, kube-prometheus-stack's, the community chart's, OpenShift's), never an
   Alertmanager or an exporter.
5. **The install** (`tools/install_v28.py`, defaults `--managers auto --prometheus auto`) grants exactly what that needs:
   reads for discovery and for finding Prometheus, patch only on the object kinds the engine can wire. The image ships
   the discovery program beside the governor.

Proved live on the KWOK stack (`results/organism_v28/live_selfwire/`), both governors given no manager's name: each chose
the same 11 (the pod scaler's services, KEDA, Karpenter, Kueue, Volcano, Koordinator, KubeRay, Knative, JobSet and
LeaderWorkerSet, scheduler-plugins, Argo), byte for byte the test's own reading; 63 ticks decided identically; the kill
switch, a kill outright and the Python run's own end each put every setting back. A manager stopped mid-run was dropped by
both, its written setting handed back first; started again, it was wired again by both. The cluster-proportional
autoscaler runs outside the test cluster with no lease of its own, so it is not seen there (in a cluster its Deployment
is its sign).

## 3b. The engine already built, carried in (25 December, late night)

The founder's orders of that night: v28 is v1 to v27 carried forward with new pieces wired into it, never a new engine; the
mechanism of every real receipt kept; one manager per job; nobody can hijack it (`docs/STANDARD_ORGANISM_PREREGISTRATION.md`,
section 6i). Four changes, the same in both governors:

| Change | What it is |
|---|---|
| The organs (`omni_v28/organs.py`) | A knob the wires table gives to one of the engine's proven governors (column `engine_wire_today`) stays with it, run unchanged: the Kubernetes governor of the Azure receipts (`omni_controller/controller.py`, the compass law at the max dial with the closure law, nodepool mode with the machine lever, a decision every 60 s) on the 99 scaled services' HPA targets; the card governor of the A10 and A100 receipts (`omni_controller/gpu_compass.py`) on the cards. One master switch, one hand-back: the organs stop and are proved back at every hand-back. The C++ governor reaches them through one supervisor child (`python3 -m omni_v28.organs run`), so the two twins run the same organ code |
| The brain's steps | The engine's own move, the same on every muscle (`COMPASS_UP, COMPASS_DOWN = 0.10, 0.02`): toward more capacity a tenth of the safe range a step, toward less a fiftieth, each way out to the whole range. Planner parity over every step: 276,552 of 276,552 identical |
| Pods waiting, as the engine reads them | The brain's wall counts the pods waiting as a share of the pods there (the Kubernetes governor's queue ratio), where it read one waiting pod anywhere as the whole body at its wall; a part at its response or failure line is the wall whatever waits. Brain parity 1,500 of 1,500 cases |
| One manager per job | The organism's stack: the scheduler, the HPA, KEDA, VPA, Karpenter, Kueue, KubeRay, LeaderWorkerSet, JobSet, Argo Workflows and the cluster-proportional autoscaler, each with work of its own, none doing another's job; the cluster autoscaler is the machines' manager on Google's cloud (never beside Karpenter). Nothing a real stack runs leaves the organism: it stays at 1,385 (amendment 6j, 25 December, late night) |
| The guard (`omni_v28/guard.py`, `cpp/v28/guard.hpp`) | The tables' seal and the operator's signed, one-use, expiring arming token, both needed to write; every move away from native checked again apart from the brain (inside the safe range, commissioned, not barred, at most 30 writes a minute, at most half the muscles away from native; three refusals hand everything back and stop it); every write, refusal, hand-back and stop on a hash-chained, signed audit line; impossible readings refused. A move toward native never waits on it |

## 3c. The two layers (27 December, the eleventh stamp)

The founder's order of 27 December: Omni sits on every silo and on top of the whole together; one silo may gain and another
lose, the whole is what counts; the top moves them all at once. What the runs before it showed (runs 51927023877 and
51985250939, read back): the brain tried 30 steps in five runs and kept none; 13 of run 51985250939's 20 trials were ended by
one application's burst past its own line, a trial that had no wire of that application among them; the organs ran at the
max dial, which never gives a machine back below the cluster's own. Three changes, the same in both governors:

| Change | What it is |
|---|---|
| The two layers (`omni_v28/brain.py`, `cpp/v28/brain.hpp`) | Every silo, the software a wire belongs to (the wires table's own column, read by self-wiring; nobody names it), names its one wire asking loudest. The top layer moves every silo's wire at once as one trial (A, B, A) and judges the body's total by the same rule as before. A whole that pays is kept together; a whole refused is halved and each half tried again, first half first, down to one wire, so a wire that costs is found and refused on its own. Kept steps due their recheck are re-tested together the same way. One trial at a time in the body |
| The wall belongs to the body | The body at its line ends the trial in flight and brakes every give-back, as before. One part at its own line ends a trial only if a wire of the trial answers to that part, and brakes only that part's give-backs; its harm is still refused by the part's cushion in the judgement |
| The balance point and the dial | The brain's balance point is the band's middle (0.5), the compass law's own, where it stood at 0.3; the Kubernetes organ runs at the save dial: machines given back after their own trial where the response time allows, woken on a breach, the copies never fewer than the operator's target gives |

Brain parity: 400 of 400 cases identical, 166,716 ticks, every path (trial, keep, refuse, split, recheck, step stays, pulled
back, wall, brake, abandon, load moved) taken.

What the organism does not have yet (optimizers, control methods as rivals, company platform layers, hardware domains), with each component's licence and the order of work: `docs/ORGANISM_GAP_REGISTER.md`.

## 3d. Each wire's own clock (27 December, the twelfth stamp)

The founder's question of 27 December: why does a published scheduler test last 99 seconds and an Omni-Compass trial 15
minutes? The 99 seconds is one scheduler placing 5,000 pods once (Apache YuniKorn's test): no setting is moved and nothing is
judged. An Omni-Compass trial reads the body three times, as it stands (A), with the step moved (B) and as it stands again
(A), so that a step is kept only when it shows a gain and harms nothing, against the A before and the A after alike. Each
phase waited 120 s for the reaction to settle and then read 3 minutes of samples: 15 minutes, the same for every wire. That
was the fault: a scheduler's request rate shows its effect in seconds, a pod scaler gives machines back only after its own
five-minute window, so one fixed wait was too long for the first and too short for the second.

| What changed | How |
|---|---|
| Each wire's wait is its own | Every wire starts at 120 s. After each judged trial, B and A2 are each read in two halves; if a body cost still moved between the halves (its 95% interval clear of zero), the reaction outlasted the wait and every wire of the trial waits twice as long next time (at most 600 s); if the halves agree everywhere, each wire of the trial waits half as long (at least 10 s, two ticks) |
| A trial waits for its slowest wire | The top layer moves every silo's wire at once; the trial's wait is the longest of its wires' own, so every reaction is inside it |
| Unchanged | The samples (six batch means of 30 s a phase), the judge, the 2% verdict, the wall, the recheck and every other rule |

What it does: a fast wire's trial falls from 15 minutes to about 9.5 (three phases of 10 s and 3 minutes); a slow wire's grows
until its reaction is inside the wait (at most three phases of 10 and 3 minutes: 39 minutes). The 3 minutes of samples a phase
stay: they are what reads a 2% change against the body's own noise, and on a real cluster the gauges arrive every 15 to 30
seconds. Brain parity: 400 of 400 cases identical, 167,481 ticks; `tests/test_clock_v28.py` holds the three behaviours (a fast
wire's wait halves down to 10 s, a slow wire's doubles up to 600 s, a trial waits for its slowest wire).

## 3e. The rival methods, wired (27 December, the thirteenth stamp)

The founder's order of 27 December: the organism must carry the methods real stacks and laboratories use to control and
optimize (PID, MPC, Kalman filters, Adam and the rest), each running natively, and Omni-Compass on top of them, governing
each method without replacing it. Built:

| Part | What it is |
|---|---|
| The methods (`standard/methods`) | 75 published methods in 21 families, each our own implementation of the paper it cites (the benchmark rule: no product's name on a method that has no open product): classical (P, PI, PD, PID, cascade, feedforward), optimal (LQR, LQG, nonlinear and economic MPC), robust (sliding mode, tube MPC), adaptive (MRAC, self-tuning regulator), stability and safety (Lyapunov, control barrier filter), hybrid (switching, supervisory, event-triggered), fuzzy, learning (Q-learning, discrete SAC, PPO, multi-agent), decision (MDP, LinUCB), estimation (Kalman, extended and unscented Kalman, particle filter, moving-horizon), forecasting (Holt, Holt-Winters, ARIMA, Gaussian process, neural), gradient (SGD, momentum, Adam, AdamW, RMSProp, AdaGrad, L-BFGS), stochastic (Kiefer-Wolfowitz, SPSA, stochastic programming, Bayesian), online (online gradient, mirror descent, multiplicative weights), evolutionary and swarm (genetic, differential evolution, sep-CMA-ES, particle swarm, ant colony, annealing), mathematical programming (linear, quadratic, nonlinear, integer), distributed optimization (dual decomposition, primal-dual, ADMM), economic (utility maximization, pricing, auction), distributed control (decentralized and distributed MPC), self-organizing (consensus, gossip), networks and queues (AIMD, admission, max-weight, backpressure, load balancing) |
| The manager (`standard/methods_local.py`) | The same in both arms: takes a share of the pod scaler's services (each one's HPA removed), decides their copies every 15 s from the reading the HPA uses (CPU per copy over its request, from the metrics API), within the HPA's own bounds; a tuner tunes their use target each round from the stack's cost; an allocator divides each team's ceiling |
| What Omni-Compass governs | Every method's own parameters, in the ConfigMap omni-methods/method-params (one JSON document a method), read by the manager every tick: 193 muscles, V28-0529 to V28-0721, found by discovery (`v28/discovery_v28.csv`) and written through the ConfigMap's JSON wire (`v28/wire_objects_v28.csv`) |
| Live test | Both executors on a cluster (`results/organism_v28/live_wire_methods/`, `live_wire_methods_cpp/`): 193 settings read, 125 to 139 moved within their ranges, every one handed back on the kill switch and restored by the watchdog after a hard kill; the C++ plan identical to the Python's |
| The stack | `methods`: the company stack with the manager on half the pod scaler's services, each controller drawn by the run's seed, Adam tuning their target, utility maximization dividing each team's ceiling (`standard/rehearsal.sh`, preregistration 6s) |

A parameter finer than the wires' four decimals is held on its base-10 logarithm (the Kalman filters' process noises) or
fixed (the gradient methods' numerical guard, epsilon, a constant of the arithmetic, not a control): the C++ live test
sensed it, where the two twins printed 1e-08 differently. The organism is now 1,749 muscles: 1,107 tower, 103 scaled
services, 539 manager settings. The open-source optimizers Microsoft publishes (SelfTune and OPPerTune, Autothrottle, MLOS;
all MIT) are next, installed as rivals of their own with Omni-Compass on top (`docs/ORGANISM_GAP_REGISTER.md`, section C).

## 3f. The self-check: push without pull (27 December, the fourteenth stamp)

The founder's order: a governor that only ever adds capacity and never gives it back is broken, and it must sense that in
itself. The brain now does (both twins, `omni_v28/brain.py`, `cpp/v28/brain.hpp`): when the body has been calm for
`alarm_s` (900 s) while a step toward more capacity it kept is still standing, and no step giving capacity back has been
tried in that time, it raises an alarm, an event naming every kept spend, and brings each one's recheck forward to now. The
recheck steps the spend back and keeps it only if it still pays, by the same judge and the same 2% verdict; nothing is
forced back without that measurement. Once a window, so it does not hammer. Brain parity: 400 of 400 cases identical,
162,093 ticks, the alarm raised 1,309 times across them; `tests/test_selfcheck_v28.py` holds it (calm, a kept spend and
nothing given back raise it and the recheck follows; a busy body or no kept spend raise nothing).

## 3g. Student's t and Holm's correction in the verdict, and SelfTune's settings (27 to 28 December, the fifteenth stamp)

The referee consensus audit of 27 December (`docs/audits/REFEREE_CONSENSUS_AUDIT_2026-12-27.md`, finding F1) sensed that the
brain read each body cost's 95% interval with 1.96, the point for very many samples. A phase gives six batch means (three a
half for the clock), and for so few the exact two-sided 95% point of Student's t at the Welch-Satterthwaite degrees of freedom
is 2.2 to 2.8: the intervals were up to 30% too narrow, so a step could read as a gain or a loss on noise. The verdict now
reads Student's t, from the engine's own sealed twin (`omnicompass/student_t.py`, `cpp/src/student_t.cpp`, held to each other
by `tests/test_cpp_student_t_parity.py`), in both twins of the brain. Each wire's clock keeps 1.96 for its drift check on
purpose: there a drift missed is the unsafe side, so the clock errs toward "still moving" and waits longer. The same audit (finding F2) sensed that a step was kept on a gain in any one of
the body costs read at once, so with four costs the chance of one gain on noise was up to four times the single cost's. A
gain now stands only where Holm's step-down correction across every body cost read in the trial also rejects "no better"
(one-sided, 2.5% for the family; each cost's p-value the larger of its two, against the A before and the A after); a loss
is still read at full sensitivity, uncorrected, so harm is sensed as fast as before. Over the 1,500 parity bodies the brain
keeps 597 steps where the fourteenth stamp kept 707 (774 with Student's t alone), raises the self-check 995 times, and every
decision is identical in both twins: fewer steps kept on noise, and the wire stays native where no gain can be shown
(`tests/test_holm_v28.py`).

Microsoft SelfTune (MIT, `github.com/microsoft/SelfTune`, pinned at commit aa62e7d) runs in the methods stack when a run asks
for it (`--methods selftune`): its one-point bandit tunes each service's use target from the stack's own cost. Its two
settings, the step size eta (0.0001 to 0.5) and the probe radius delta (0.01 to 0.5), are wires V28-0722 and V28-0723 in the
rival methods' ConfigMap, so Omni-Compass governs SelfTune itself. The organism is 1,751 muscles: 1,107 tower, 103 scaled
services, 541 real manager settings, 195 of them the rival methods' own. The live wire test, both executors: 195 settings read,
moved within range, every one handed back on the kill switch and restored by the watchdog after a hard kill, the C++ plan
identical to the Python's (`results/organism_v28/live_wire_methods*/`). Brain parity on this stamp: 1,500 of 1,500 cases
identical, 637,325 ticks, 186,149 writes (`results/organism_v28/BRAIN_PARITY.json`).

## 3h. The organs under the brain's verdict (27 December, the sixteenth stamp)

The first GitHub runs on the fourteenth stamp (runs 39 and 40, 27 December, class S, 10 copies, A, B and C) read a loss: on
the small stack Omni-Compass paid 10.5% more machine-hours and 12.8% more dollars for the same work, on the typical stack 6.2%
more machine-hours and 9.9% more dollars, the dollars and the energy worse in all three runs on both (every row:
`results/organism_v28/runs/STAMP14_RUNS_39_41.md`). The brain had kept
nothing; every one of its writes ended native. The machines came from the Kubernetes organ, the engine's proven governor that
v28 runs unchanged on the knobs the wires table gives it (`omni_v28/organs.py`): on its own rule, at the max dial, it asked for
more machines than it saw in 77 of its 83 decisions, and nothing judged it. It was a push without a pull, outside the one
brain.

Now the organs write only while the brain keeps one muscle, the organs' switch (`organs`: one step toward more, none toward
less), in both twins (`tools/govern_v28.py`, `cpp/v28/omni_wire.cpp`). At zero, the start and native, the organs watch:
they decide and never write, and every setting of theirs is handed back. The brain tries the switch like any wire, A with the
organs watching, B with them writing, A again, judged on the body's cost by the same verdict (Student's t, Holm's
correction, the 2% allowance, no part worse); it is kept only where it pays, re-tested after the recheck time, and the
self-check questions it like any kept spend. An organ that only adds machines is refused and stays native; one that buys a
real gain without costing the body is kept (`tests/test_organs_switch_v28.py`). Checked live on KWOK with the C++ governor:
91 muscles for the brain, the organs' switch among them; the organs watched all day (no machine written, where the fourteenth
stamp's run had written the node pool 77 times), and the hand-back left nothing out. One body, one brain: nothing in the
engine writes now that the brain has not judged.

## 3i. The whole body judged (1 January 2027, the seventeenth stamp)

The founder's order of 1 January 2027: "certain things can get worse, and in the end the whole system ends up better ...
one thing is sacrificed to allow for the greater good of the whole system." The brain's keep rule (`Brain.judge`, both
twins) now reads the whole body:

- every body cost the trial read (machines, energy, resource channels such as CPU seconds, speed, failures; each per unit
  of work where it is a total) gives its log change against each reference, the A before and the A after;
- **the whole body** is the mean of those changes, equal weights: the geometric mean of the cost ratios, the same shape
  as the Omni index;
- **kept** when the whole body is better than the 0.5% floor against both references, a GAIN somewhere survives Holm's
  correction, failures read no LOSS (failures are never traded for anything) and no part is harmed past its cushion;
- a cost that worsens is still bounded: the wall ends any trial whose body reaches its line, and every reading, the
  worse one included, is written in the event (`~whole` carries the whole body's two changes).

Before this stamp every body cost had to stay within +0.5% on its estimate and +2% on its 95% bound, so a Dragonfly
trial at part load that cut CPU per operation 17% for a 9% longer P95, far inside the line, was refused. The optional
resource channel (`resource_costs` in a window's senses, written as `resource_<name>` per unit of work), which the
Dragonfly harness feeds with server CPU seconds, now has its C++ twin. Both twins decide the same on 1,500 modelled
bodies (635,109 ticks, `results/organism_v28/BRAIN_PARITY.json`). Every result runs again on this stamp.

## 3j. The whole body's own confidence, nothing silent (2 January 2027, the eighteenth stamp)

An outside audit of the seventeenth stamp named four weak points in the keep rule, and three more holes were named beside
them; the founder's order of 2 January 2027 ("fix. Fix.") closed all seven, in both twins:

| # | Weak point in the seventeenth stamp | The eighteenth stamp |
|---|---|---|
| 1 | The same reading counted twice: with no power meter, energy is machines times a fixed power, so machines weighed double in the whole | A cost that moves in exact proportion to one already counted (its log one constant apart, to 10⁻⁹, in every batch of every phase) counts once, in the whole and in Holm's family; it is still read and shown, and stands or falls with the cost it copies |
| 2 | A cost read in one phase and missing from another was dropped without a word | No verdict: the trial is refused with `missing <cost>` in its event, and the wire stays where it stood |
| 3 | Failures were protected only by their 95% bound (no LOSS), so a small rise inside the noise could pass | Failures never rise: any rise in the estimate, the body's or any part's, refuses the step, with `failed rose` (or the part's cost) in the event |
| 4 | The whole body was judged on its point estimate | The whole body must pass the 0.5% floor **and** its own 95% upper bound must be below zero, against both references; the bound's error is the mean of the counted costs' errors and its degrees of freedom the fewest among them, valid whatever the costs' correlation (`~whole` carries the two changes and the two bounds) |
| 5 | A run could override the rule's own numbers (`self.P.update(params)`) | Locked in the engine: center, cushion, release, fail_line, tol, allow, part_cushion. A run that sets one to another value is refused before any decision (both twins exit 2; the C++ governor refuses before any write). A run still sets its line (`slo_ms`) and its clock |
| 6 | The guard refused only impossible readings; a believable lie on the work meter passed | A second, independent work meter (`work_check`, e.g. the load generator's or the front door's count): a gap past a tenth between the two refuses the reading ("two meters of work disagree"); work may not be negative |
| 7 | The programs that turn live knobs for the brain sat outside the engine's seal | Sealed: `tools/selfwire_v28.py`, `tools/lever_audit_v28.py` and `tools/govern_valkey_v28.py` are in the fingerprint, so a changed executor is a changed engine |

What this stamp does not change: the costs still carry equal weights in the whole (a cost that moves its own way, even if
correlated with another, counts once each); a primary objective such as work per dollar with the governor's own use
counted is a different rule and waits for the founder's word. Tests: `tests/test_stamp18_v28.py` (each of the seven,
with the seventeenth stamp's verdict shown beside the eighteenth's) and `tests/test_guard_v28.py`. Both brains decide
the same on 1,500 modelled bodies and both refuse all seven locked numbers (`tools/brain_v28_parity.py`,
`results/organism_v28/BRAIN_PARITY.json`); both guards on every reading of their twin check (`tools/guard_v28_parity.py`).
Every result runs again on this stamp.

## 3k. Self-wiring that proves what it wires (2 January 2027, the nineteenth stamp)

The founder's order of 2 January 2027 ("keep building ... we're building the mechanism"): the self-wiring must find,
prove and wire the levers itself, and say plainly what it cannot yet do. The nineteenth stamp adds the step between
finding a lever and wiring it, and two corrections from the outside audit's branch `audit/v28-realization-correction-20270102`:

| # | Part | What it does |
|---|---|---|
| 1 | Commissioning (`omni_v28/commission.py`) | One mechanism for every system. A plug gives it three hands: read a lever, write a lever, measure the body (work and cost). **Screen:** every lever of a kind it may touch, one notch each way, native, notch, native, repeated; kept only where the change clears the noise (the 95% interval of its repeats excludes zero); a sham shows the machine's own noise beside every row. **Pairs:** among the levers that moved most, both, one, the other and neither in a fold-over order; the interaction (both, less each alone, plus neither, on the log scale) says whether two levers help each other, get in each other's way or act apart. **One writer:** a lever is written only if it still holds what Omni left there; otherwise the mechanism stops and overwrites nothing. Every lever is handed back, read back equal. Safety kinds are never screened; a memory ceiling is only raised and never from "no limit". |
| 2 | Plugs | Kubernetes objects (`omni_v28/commission_kube.py`: a field under /spec or /data, written with a JSON patch that first tests the value it expects, so the API server itself refuses a write over another controller's change); a Linux control group and a card's power limit (`omni_v28/commission_host.py`); any server speaking the Redis protocol (`tools/lever_audit_v28.py --screen --pairs`). One command for every plug: `tools/commission_v28.py`. |
| 3 | Self-wiring's commission step | `tools/selfwire_v28.py commission`: between the dry-run and the operator's signature, every sensed wire that passed the dry-run is screened on the live body; `sign` then signs only the wires that moved it, and every other stays native. |
| 4 | The load check (both brains) | A trial is judged when the load held; the load is now the **work offered** where the feed measures it (`offered_work`), else the work done. Before, a step that got more than the allowance more work done read as a load that moved and was never judged. |
| 5 | Cost per unit of work (both brains) | A batch's machines, energy and measured resources per unit of work are the batch's total over its total work, as a bill is read, never the mean of each tick's own ratio. |
| 6 | The six equations against a measured body | `tools/realization_v28.py`, the outside audit's own code: advances the original core between two readings of the six states from one named map of a body's meters and returns the gap. A diagnostic; it decides nothing, and no map from a real body's meters to the six states exists yet. |

The outside audit of this stamp's first build (commit d1f4f15, 2 January 2027) reproduced six defects, each now a test
(`tests/test_stamp19_audit_v28.py`, all six failing on d1f4f15 and passing here):

| # | Defect in d1f4f15 | Fixed |
|---|---|---|
| 1 | The Kubernetes write tested the value it had just read again, so a change another controller made after the mechanism's check passed as Omni's own and was overwritten | The plug's write is given the value Omni expects and the patch tests that value; a write refused because the field moved is someone else's lever (the mechanism stops, nothing overwritten) |
| 2 | The master switch, read inside the write, blocked the hand-back: a notch in place when the switch went OFF stayed | The switch is read before every move and never blocks a hand-back: OFF, the levers already moved are put back, then the mechanism stops |
| 3 | A memory ceiling was doubled with no limit: the unequal-allowance mistake could return | A memory setting is raised only inside an envelope the operator declares for it; no envelope, no memory step |
| 4 | A window's rows with no work or a missing reading were dropped, so a window could read better than it was | A row that burned the cost doing no work counts its cost; a missing reading gives no reading, and a lever or pair with any missing reading has no verdict |
| 5 | Two levers that act only together were never paired | The pairs take the levers that moved most, then, while there is room, levers that moved nothing alone, each at its first ("more") notch |
| 6 | Signing fell back to the dry-run alone when no commissioning file existed | Signing refuses without commissioning |

The same audit's second pass on the fixed build (commit a608425) confirmed those six fixed and reproduced six more, each
now a test (`tests/test_stamp19_audit2_v28.py`, failing on a608425 and passing here):

| # | Defect in a608425 | Fixed |
|---|---|---|
| 1 | The Linux, card and Redis plugs checked the value just before writing; another writer slipping in between was overwritten | A plug that cannot test the value at the source in the same write abstains and writes nothing, unless the operator grants the mechanism sole control of those levers (`--exclusive`, written in the signed log); only Kubernetes tests at the source |
| 2 | The master switch, thrown while the native was being measured, did not stop the next move | The switch is read at the moment of every move, inside the write step itself |
| 3 | In a pair, a lever held by someone else stopped the hand-back before the other lever was put back | Every lever is handed back on its own; those held by someone else are named after all were tried |
| 4 | A trial value a plug named (or supplied by hand) bypassed the declared envelope | Every write is held to the lever's envelope (and floor) at the point of writing; a hand-back to the lever's own value is always allowed |
| 5 | A pair proven to help only together was found but never signed, so the running governor could not use it | Both wires of a pair proven to help together are signed |
| 6 | A commissioning report with a bare list of claims and no measurements was accepted for signing | Commissioning is armed with the operator's key and signs its report and its write log; signing checks the key's signature, the tables, the cluster, that it is less than a day old, that the write log is intact and the one named, and that every wire or pair claimed is shown by the report's own measurements; one claim added by hand is refused |

The outside audit's own candidate (branch `audit/v28-stamp19-hardening-20270101`, built on a608425) caught four more,
taken in here with tests (`tests/test_stamp19_audit2_v28.py`, class FromTheAuditsOwnBranch): the Redis audit's liveness
test wrote a setting's own value back, which could land over another writer's change (now made only with sole control
granted, and `--wire` and `--screen` refuse without it); an infinite or undefined value could be stepped or read
(never now); a write reported refused was "repaired" over whatever value stood (now only from the notch Omni wrote, and a
value Omni did not leave is never written over); and commissioning did not check that its own code was the sealed engine
(commissioning and signing now refuse an engine whose commissioning files differ from its fingerprint, and every report
names the engine that made it). A Kubernetes write must name the value it expects, and one field is one lever.

Stated limits: a pair that acts only together is found when both levers fit under the pair limit (the limit bounds the
trials), and at the first notch only; the running brain moves two wires of one silo one at a time, so a signed pair on
one object is tried together only when its wires sit in different silos; the Linux, card and Redis plugs act only with
sole control granted; a wire over every
object of a type, a list item chosen by a selector and a setting inside a document are wired by the wire layer but not
screened yet; a card's clock ceiling is not offered because the card does not report it back. What is left to the founder:
the outside audit's one-main-cost verdict (the whole body judged stands, the founder's order of 1 January). Both brains
decide the same on 1,500 modelled bodies, half of them with the offered-work meter (agreement of two twins, not proof
that what they decide is right: the audit's tests check that). Every result runs again on this stamp.

## 3l. The chain on a live Kubernetes, nobody naming a knob (2 January 2027, the twentieth stamp)

The founder's order of 2 January 2027 ("keep giving me till it's a complete universal organism ... test it ... to see
if it does what it's supposed to do, which is self-automate, wire and run"). The nineteenth stamp's chain was run whole
on a live Kubernetes (kind, three machines, GitHub's own runner) with a real application, the Kubernetes project's own
autoscaling example (php-apache) under its own autoscaler and a stepped load, the organism's tables hidden
(the repository's workflow `v28-e2e-selfwire.yml`, `tools/e2e_selfwire_v28.py`; the load and its meter `tools/loadgen_v28.py`,
the feed from real meters only `tools/kind_feed_v28.py`). A test of the mechanism: no native arm and no gain claimed.
The first run (GitHub run 53253436049) read no type at all, because sense read only custom types and the autoscaler is
one of Kubernetes' own; it wrote nothing and changed nothing. Three changes, in sealed files:

| # | Part | What it does |
|---|---|---|
| 1 | Sense reads Kubernetes' own types (`tools/unseen_v28.py`) | The autoscaler (HorizontalPodAutoscaler) and the disruption budget (PodDisruptionBudget) are read like any custom type, from the schema the API server itself publishes (OpenAPI v3), its references written in place; list and get only |
| 2 | A wire over a whole type is screened (`tools/selfwire_v28.py commission`) | On its live objects, one at a time, at most three (the limit bounds the trials); each object is its own lever, and the wire counts as moved when any of them moved the body; a wire with no live object stays native |
| 3 | The write log always opens (`tools/selfwire_v28.py commission`) | Its first line names the engine, the cluster, the tables and the number of levers, so a run with nothing to wire signs cleanly instead of failing on a missing log |

The second run (GitHub run 53258695589, commit 0260c0e), every step on the live body:

| Step | What it did |
|---|---|
| Sense (tables hidden) | 2 of Kubernetes' own types read; 12 knobs sensed on 4 objects (29 more with no range and 15 set aside, never wired) |
| Dry-run | 12 of 12 passed (the API server accepted each write without making it) |
| Commission (armed) | 2 wires screened on the live body, 2 moved it alone, no pair helped, 10 not screened (the network proxy's flags, which need a restart) |
| Sign | 2 signed: the autoscaler's floor and ceiling of copies (`spec.minReplicas`, `spec.maxReplicas`); 10 left native |
| Govern (armed, 15 minutes) | 10 writes, all on the 2 signed wires |
| Hand-back | 2 settings, 2 written back, 0 failed, 0 not back |
| Read again | no setting Omni did not sign was written; the objects this second check read were as before the run, but it read only objects named one by one, not the autoscaler the two signed wires moved (a wire over a whole type): that one was checked by the governor's own read-back above (section 3n corrects the check) |

Stated limits: one cluster, one application, one load; a wire proven on at most three objects of a type is governed on
every object of it (the running brain's verdict judges each move there); the flags that need a restart are not screened;
no native arm was run and nothing here is a gain. Every result runs again on this stamp.

## 3m. Pairs that help only together, moved together (2 January 2027, the twenty-first stamp)

The founder's order of 2 January 2027 ("keep giving me till it's a complete universal organism"), and the nineteenth
stamp's own stated limit: a pair commissioning proved helps only together was signed, but the running brain moved its two
wires one at a time, so the pair's joint effect was tried only when the two sat in different silos. The outside audit's
branch `audit/v28-whole-organism-20270102` made the same point in its own terms (a joint configuration has its own
measured response, even where each part alone shows none). The twenty-first stamp governs such a pair as one muscle, in
both governors (`tools/govern_v28.py`, `cpp/v28/omni_wire.cpp`):

| # | Part | What it does |
|---|---|---|
| 1 | Commissioning names where each lever started (`omni_v28/commission.py`) | The pair trial's record carries each lever's own value beside its notch, so the way each moved in the trial that proved the pair is read from the record itself |
| 2 | Signing (`tools/selfwire_v28.py`) | A pair proven to help each other (the interaction, both less each alone plus neither, clear of the noise) where at least one wire moved nothing alone is signed as a joint wire: its two wires, each with the way it moved (+1 raised, -1 lowered). Two wires that each move the body alone stay single, tried and kept one by one, so neither loses its own move. A wire is in one joint at most. The arming key signs the joint wires with the rest (a second form of the signed text), so a joint wire added to, taken from or turned in a signed file breaks its signature |
| 3 | In the running brain (both governors) | A signed joint wire takes the place of its two wires in the brain's list as one muscle (named J28- and a hash of its wires and ways). One step of it moves every setting of both wires at once, each along its own ladder the way it moved in the trial (a ladder turned around where that way is its "less"); the brain tries and judges it A/B/A like any muscle, and hands it back like any. Its steps are bounded by its shorter ladder. A joint with a wire not governed here, or whose values read no order, stays two single muscles |
| 4 | The guard (both governors) | Each wire of a joint is checked as its own: its value inside its range, commissioned, its barred directions (turned with its ladder), and each write counted toward the writes a minute; the joint counts as one muscle away from native. If any wire fails, nothing of the move is sent and the counts of the wires before it are undone |
| 5 | The write log | Every write names the wire it wrote and the joint it belongs to, so a check of what was written against what was signed reads the wires themselves |

Both governors build the same joint muscles, the same turned ladders and the same signed text on 400 seeded cases,
malformed and overlapping joint wires among them (`tests/test_stamp21_v28.py`, the C++ governor's `--joint-test`).
Stated limits: joints are pairs (the pair trial's limit bounds which pairs are tried, at the first notch only); a joint
moves both wires by the same number of steps; no live body has yet shown a pair that helps only together (the live run
of section 3l found none), so the joint has run in the tests and the twins' comparison, not yet on a live body. Every
result runs again on this stamp.

## 3n. Start-up settings, settings files and time values, commissioned; the brain within the guard's limit (2 January 2027, the twenty-second stamp)

The founder's order of 2 January 2027 ("self-automate, wire and run and attach on all of the meters that would have shown
can benefit"). Commissioning tried only one plain field of an object; a program's own flags and environment, the settings
inside its settings file and every setting measured in time were sensed and wired but never tried, so never signed. The
twenty-second stamp tries them, each written compare-and-set at the source as before:

| # | Part | What it does |
|---|---|---|
| 1 | Time values (`omni_v28/commission.py`) | A value such as "30s", "500ms", "2m" or "1h" is doubled and halved in its own unit ("60s", "15s"), never below one of its unit; the unit is read as written, so "1M" (a size) is never a minute. A declared bound holds a time value only in the same unit; a bound in another unit is no bound read, and the value is refused |
| 2 | Start-up settings (`omni_v28/commission_kube.py`) | A flag ("--name=value") in a container's arguments (or in its command, where the wire layer writes it: the cluster autoscaler and kube-proxy keep their flags there) or a variable in its environment: the patch tests the container's name and its whole list as read, then writes the list with the one item changed, every other item kept; the workload rolls its pods out, and the write is done only when every pod runs the new value (`kubectl rollout status`) and the body has settled. A rollout that does not finish is reported refused and the setting is handed back. A variable read from a secret or a field, or a flag not there, is never moved or added; any lever whose field, container or file is not there reads as not set and is never written, and the run goes on |
| 3 | Settings files (`omni_v28/commission_kube.py`) | A setting inside a settings document (YAML or JSON) in a ConfigMap key: the patch tests the whole document as read, then writes it with the one line changed by the wire layer's own editor; while the file holds nothing but its first read with Omni's own settings in it, it is written as that first read with Omni's settings as they will stand, so every setting handed back leaves its line as it was and the file comes back byte for byte (a line changed by anyone else is kept). The measurement waits for the file to reach the pods |
| 4 | The operator's grant (`tools/selfwire_v28.py commission --restarts`) | Trying a start-up setting restarts pods, and some programs restart themselves when their settings file changes (kube-proxy does), so both are tried only where the operator grants restarts; the grant is written in the signed write log and the signed report. Without it they stay native, each with the reason |
| 5 | The brain knows the guard's limit (both brains, `omni_v28/brain.py`, `cpp/v28/brain.hpp`) | The guard lets at most half the muscles be away from native at once (never fewer than one) and trips after three refused writes. The brain's top layer moved every silo's loudest wire at once (the eleventh stamp) and kept what paid, so on a small body it asked for more than the guard allows: the third live run (GitHub run 53267803792, the twenty-first stamp, two signed wires each its own silo) governed 13 minutes, then the guard refused three writes and tripped, and both settings were handed back (2 written back, 0 not back). The second run passed only because the brain's moves never lined up that way. Now a step that takes a native muscle away from native is asked for only while the count stays within the guard's limit, loudest first; steps toward native are never held. On a body with many wires the limit seldom binds; on a small one, fewer silos move in one whole |

`tests/test_stamp22_v28.py` holds each part to a modelled API server and body (class S); the old brain fails its
test of the guard's limit with the live run's own refusal ("more than 1 muscles away from native at once"). Both brains
decide the same on 1,500 modelled bodies (`results/organism_v28/BRAIN_PARITY.json`, 626,731 ticks). The live test
(`v28-e2e-selfwire.yml`) now grants restarts on its test cluster, and its own before-and-after check now reads every
object of a wire over a whole type: in the run of section 3l it read only named objects, so the autoscaler its two signed
wires moved was checked by the governor's own read-back (2 settings, 0 not back), not by that second check. Stated limits:
a flag written as two words ("--name value") is not tried; a settings file in another
format (CoreDNS's Corefile) is not tried; each try of a start-up setting costs a rollout, so commissioning a body with many
takes long. Every result runs again on this stamp.

## 3o. Flags written as two words (2 January 2027, the twenty-third stamp)

The twenty-second stamp's stated limit: a flag written as two words ("--name value", two items in a container's list)
was neither read nor written, by the wire layer or by commissioning; self-wiring sensed it (the sensing reads both forms)
and left it. Many programs take their flags so. The twenty-third stamp reads and writes it where it stands, in both twins
of the wire layer (`omni_v28/wires.py` `word_value`, `list_value`, `list_set`; `cpp/v28/jsonv28.hpp`, the same), and so in
commissioning, which uses the wire layer's own list reader and writer: the word after the flag is its value when it is
text and not itself a flag (a negative number is a value); a write rewrites that word and keeps the two words; a flag
with nothing after it, or with another flag after it, reads as not set and is never written. Both twins write the same
lists on 4,000 seeded start-up list cases, two-word flags among them (`tools/wire_v28_parity.py`,
`results/organism_v28/WIRE_PARITY.json`); `tests/test_stamp23_v28.py`. Stated limit: where a flag is given twice, the
first is read (a program may take the last).

Commissioning's time budget (`omni_v28/commission.py screen`, `tools/selfwire_v28.py commission --budget`): the fourth
live run tried settings files, each write waiting for the file to reach the pods, under a live test that gave
commissioning a fixed time and would have stopped it outright at the end of it, with a setting possibly left moved.
Commissioning now takes a budget: no new try begins after it; a try already begun runs to its end and hands back; the
tries not begun are named in the report, each "the time budget ran out before it was tried", and stay native. The live
test gives commissioning a budget an hour inside its own limit (`tools/e2e_selfwire_v28.py --commission-budget`). Every
result runs again on this stamp.

## 3p. The six-state organ in the self-wiring (2 January 2027, the twenty-fourth stamp)

The founder's order of 2 January 2027 ("wire the six states"), from the consensus audit of the twenty-third stamp: the
six-state core (`omnicompass/core.py`: E, U, I_U, S, B, B_dot) drove the Kubernetes and chip organs, but never a knob
self-wiring sensed; those went to the compass-law brain, and the live self-wiring tests ran with the organs off. The
twenty-fourth stamp hands the organ what self-wiring proves:

| # | Part | What it does |
|---|---|---|
| 1 | The grant, signed (`tools/selfwire_v28.py sign`) | Each live autoscaler on which a floor or ceiling of copies moved the body in commissioning, by the report's own measurements, is signed to the six-state Kubernetes organ; the arming key signs the list with the wires, so an autoscaler added to or taken from it breaks the signature; a grant with no signed floor or ceiling under it, or a name that is not namespace/name, is refused. `--no-organs` signs the wires alone |
| 2 | The organ on the granted autoscalers only (`omni_v28/organs.py`) | The engine's Kubernetes organ (`omni_controller/controller.py`, driven by `omnicompass/adapter.py` over the six-state core) runs on exactly those autoscalers, with the engine's own law: each autoscaler's processor target set from the six-state demand, which the states I_U and E give. Every other muscle is left native: no machine lever, no pod resized, no clock, power, rollout or batch written. It watches (observe) until the brain's organ switch is kept, and hands everything back on the hand-back, as every organ |
| 3 | One writer (`omni_v28/organs.py split`, both governors) | The signed floor and ceiling of copies the organ takes over leave the ladder brain; with the organs off, the grant is dropped and they stay the brain's |
| 4 | Both governors (`tools/govern_v28.py`, `tools/wire_v28.py`, `cpp/v28/omni_wire.cpp`) | Both verify the grant word for word and hand over the same wires; the C++ governor's organ supervisor verifies the grant again itself. Both read the grant the same on 300 seeded cases, malformed ones among them (`tests/test_stamp24_v28.py`) |
| 5 | The six states, recorded and replayed (`omni_controller/controller.py`, `tools/six_state_live_v28.py`) | Every decision the organ records the six states before and after and every meter its Governor read. The live check replays the core on those meters (it must give the states the organ wrote: the six-state evolution is what decided) and sets the state the equations carried to the next decision against what the meters then showed, beside standing still. A diagnostic: it decides nothing and certifies neither the map nor the equations |
| 6 | The live test (`tools/e2e_selfwire_v28.py`, `tools/kind_feed_v28.py`) | Runs with the organs on for 30 minutes of governing; the feed writes the response-time file the organ reads; the test passes only if the organ wrote nothing but its granted autoscalers, and it prints the grant, the organ's writes, the brain's verdicts on the organ switch and the six-state check, with each signed wire's field by name |

A correction to the consensus audit's own words: the map from a body's meters to the six states exists
(`omnicompass/adapter.py` `assimilate`: the queue, the load, power, heat, drift and conflicts give E, U, I_U, S and B); what
had never been done is to test it against live readings, which the live check now does. Stated limits: only autoscalers of
Deployments (one of another kind signed is left native; the twenty-fifth stamp, section 3r, keeps every autoscaler
outside the grant wired by the brain); the organ's decision a minute is slow beside the brain's trials, so the brain may leave the switch off in a
short run (the six states still evolve and are recorded while the organ watches); one test cluster. Every result runs
again on this stamp.

## 3q. Commissioning in both twins (2 January 2027, the twenty-fifth stamp)

The consensus audit of the twenty-third stamp graded the twins "partly": commissioning, the step that proves which
levers move the body before anything is wired, ran in Python alone. The twenty-fifth stamp writes its C++ twin
(`cpp/v28/commission.hpp`, `cpp/v28/commission_main.cpp`), line for line: the screen (native, notch, native, repeated; a
lever kept only where the 95% interval of its repeats excludes zero), the sham beside it, the pairs (the fold-over
00 10 01 11 11 01 10 00 and the interaction on the log scale), one writer, the master switch read before every move,
every write held to the lever's declared envelope, memory only raised, time values stepped in their own unit, the
deadline. To agree to the last bit it sums as Python's `sum()` sums (Neumaier's compensated sum from Python 3.12), writes
numbers as Python's `repr` writes them, exact integers included, and calls the C library's `pow`, `log` and `exp` at run
time as Python does (the compiler had turned `pow(x, 2)` into `x * x`, which differs from the library's in the last bit
on one of 600 seeded cases).

Both twins on 100,000 seeded cases, on a modelled body (class S) both model the same way: every answer equal, every
write in the same order (1,853,800 writes), every interval to the last bit. The cases reached 30,528 pair tests, 4,436
levers held by someone else, 12,750 master-switch stops and 8,093 tries past the deadline
(`tools/commission_v28_parity.py`, `results/organism_v28/COMMISSION_PARITY.json`). Five mistakes planted in the C++
twin (the compensated sum off, the 2% line at 3%, the fold-over order changed, one hand-back removed, the interval's
n - 1 read as n) were each caught.

Building the twin showed three faults in the Python original, put right in both:

| # | Fault | Now |
|---|---|---|
| 1 | In the pair test, a write the system reported refused yet took was left in place | Omni's own value, handed back with the rest |
| 2 | A hand-back the system refused was reported as someone else's value ("left alone, nothing overwritten"), and on one path (a trial write reported refused yet taken) not reported at all | Named as Omni's own value left behind (`HandBack`: the lever and the value it holds); the commissioning step exits with an error (3), so the operator hands it back |
| 3 | A trial value the plug named that the lever already held was written | Recorded as "the lever already holds it: nothing to try" |

In the 100,000 cases every case ended with each of Omni's writes handed back, or with the one left behind named (9
cases). Stated limits: the plugs that talk to a live system (Kubernetes, a host, the Redis protocol) stay in Python, and
the live commissioning runs the Python twin; the C++ twin is proved on the modelled body. `tests/test_stamp25_v28.py`.
Every result runs again on this stamp.

## 3r. The organ's autoscalers, object by object (2 January 2027, the twenty-fifth stamp)

A floor or ceiling of copies that self-wiring senses is one wire over the whole autoscaler type. The twenty-fourth stamp
took the signed wire from the ladder brain on every autoscaler once any of them was signed to the six-state organ, and the
organ runs only on those signed; every other autoscaler's floor and ceiling were left native, wired by nobody. The
twenty-fifth stamp gives the grant object by object, as a wire that names its object already claims that object's field:
with the organs on, a signed autoscaler's floor and ceiling are the organ's; the same wires stay the brain's on every
other autoscaler; with the organs off they are the brain's everywhere (`tools/wire_v28.py` `organ_holds`;
`cpp/v28/omni_wire.cpp` `ORGAN_HOLDS`; `omni_v28/organs.py` `split`). Both twins walk the same autoscalers the same way on
200 seeded clusters, signed and unsigned, organs on and off, and the test fails when the C++ check is taken out
(`tests/test_stamp25_v28.py`). The live test now also fails if the brain writes a signed autoscaler's floor or ceiling
while the organs are on (`tools/e2e_selfwire_v28.py`).

## 4. The twins, proved before the declaration

| Check | Result |
|---|---|
| Planner, Python against C++ | 176,472 of 176,472 decisions identical (the 1,385 tables) |
| Embedded-document patches | 4,000 of 4,000 identical |
| Discovery | 502 of 502 cases identical (the 1,385 tables) |
| Governor feed test | 7 of 7 cases |
| The governor live over every wired manager | 112 of 112 decisions identical; the kill switch 0 failed, 0 not back |
| Commissioning (the twenty-fifth stamp) | 100,000 of 100,000 seeded cases identical; 1,853,800 writes in the same order |

## 5. How the stamp changes

A manager added, a wire built or a setting added changes the fingerprint. While the founder's manager list is worked down the
stamp is written again with `python3 tools/omni_version.py --write v28` on each such change, and the commit it was written in
is the stamp's record: a result counts only on the commit it ran on, read with `python3 tools/omni_version.py --commit <sha>`.
Every result is run again on omni-v28 (the A, B and C runs, `tools/confirm_abc.py`); no omni-v27 result is read as an omni-v28
one.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
