# Static scan of the workflows and the Python, 20 December 2026

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Two code scanners were run over the working repository and every finding at medium severity or above was read by hand.
GitHub's own code-scanning alerts (the repository's Security tab) cannot be read by this session's GitHub access; this
note covers what the same kinds of scanner find, and the repository's check now runs both on every push
(`../../.github/workflows/verify-record.yml`: a high finding stops the push).

## The workflows: zizmor 1.33.1 (`zizmor --offline .github/workflows/`)

Eleven high findings on the first scan, every one fixed at its cause:

| Finding | Where | Fixed by |
|---|---|---|
| A value typed in at the start of a run pasted into a shell script (template injection), 5 | `capacity.yml`, `robustness.yml` | the values reach the shell as environment values, never as script text; `reps` must be a whole number |
| Write rights given to the whole workflow (excessive permissions), 4 | `pages.yml`, `receipt.yml` | each right moved to the one job that needs it; the workflows themselves read only |
| An outside action not pinned to an exact commit (unpinned uses), 3 | `pages.yml` | the site is published through GitHub's documented Pages deployment interface with the pinned upload action; no outside action holds a right |
| A trigger that runs with the repository's own rights (dangerous triggers), 1 | `receipt.yml` (`workflow_run`) | kept, with its reason written on the trigger: the job acts only on a run started by hand in this repository, of a listed benchmark, and never runs that run's code (it reads the artifacts as data and checks out main's own snapshot) |

After the fixes: no finding at the default level (one ignored, the trigger above, with its reason), and under the auditor
level 0 high, 0 medium, 12 low (no concurrency limit on a workflow) and 25 informational (a step without a name).

## The Python: bandit 1.9.4 (`bandit -r omnicompass tools scripts benchmarks`)

475 findings: **0 high**, 35 medium, 440 low (the low ones are subprocess calls and asserts in tests and tools, as expected
of a benchmark harness). Every medium one, read:

| Kind (count) | Where | Reading |
|---|---|---|
| B310 `urlopen` accepts any scheme (13) | the Prometheus, Kubernetes and Redfish readers, the legal-file fetch, the trace and tour tools | each address is fixed in the code or given by the operator; nothing reads an address from outside input |
| B108 a fixed path under `/tmp` (10) | the benchmark harnesses (Kafka, Redis, the grid dispatcher), the GPU watchdog's lock, the control panel's kill file, and `omnicompass/master.py` | the harness paths are on a throwaway runner. The master switch's default folder is the threat model's T4 (`../THREAT_MODEL.md`): off is the safe direction, `status` warns when another user can write the folder, and an operator sets `OMNI_MASTER_OFF` to a folder only the governors' user can write; the default moves with the next engine version, since `master.py` is fingerprinted |
| B610 Django `extra` (6) | `tools/live_reps.py` | not Django: a local function of the same name |
| B608 an SQL string built in code (3) | `tools/run_pgbench.py`, `tools/run_sysbench.py` | the role, database and event names are the benchmark's own, in a throwaway database; no outside input reaches them |
| B506 `yaml.load` (1) | `scripts/restart_aks.py` | called with `yaml.BaseLoader`, which builds no objects (safe) |
| B103 a folder's permissions (1) | `tools/run_pgbench.py` | `0o755` on PgBouncer's own folder, owned by postgres: readable by all, writable only by its owner |
| B323 an unverified certificate context (1) | `tools/wall_meter.py` | only when the operator sets `REDFISH_INSECURE=1` for a self-signed management controller on a private network; otherwise the system's or the operator's certificate authority is checked |

No file locked by the engine's fingerprint was changed; the engine stays omni-v27.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
