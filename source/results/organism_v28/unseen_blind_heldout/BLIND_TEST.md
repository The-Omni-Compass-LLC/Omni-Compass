# the self-wiring proof test: the organism's tables hidden, what the unseen-stack reader finds on its own

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Managers: argo, jobset, karpenter, kuberay. Facts read from a live cluster: `results/organism_v28/unseen_blind_heldout/FACTS.json`.

| Reader | Settings the tables hold | Found as knobs | Set aside with a reason | Missed | Knobs beyond the tables |
|---|---|---|---|---|---|
| as first built | 34 | 12 | 3 | 19 | 394 |
| reading open maps | 34 | 14 | 3 | 17 | 399 |

## Every setting, the reader reading open maps

| Setting | Manager | Field | Result | Reason |
|---|---|---|---|---|
| V28-0132 | karpenter | `spec.disruption.consolidationPolicy` | found |  |
| V28-0133 | karpenter | `spec.disruption.consolidateAfter` | found |  |
| V28-0134 | karpenter | `spec.disruption.budgets[].nodes` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0135 | karpenter | `spec.template.spec.expireAfter` | found |  |
| V28-0136 | karpenter | `spec.limits.cpu` | found |  |
| V28-0137 | karpenter | `spec.limits.memory` | found |  |
| V28-0138 | karpenter | `BATCH_IDLE_DURATION` | found |  |
| V28-0139 | karpenter | `BATCH_MAX_DURATION` | found |  |
| V28-0140 | karpenter | `spec.template.spec.requirements[]` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0187 | kuberay | `spec.autoscalerOptions.upscalingMode` | found |  |
| V28-0188 | kuberay | `spec.autoscalerOptions.idleTimeoutSeconds` | set aside | a: failure handling only |
| V28-0189 | kuberay | `spec.workerGroupSpecs[].minReplicas` | found |  |
| V28-0190 | kuberay | `spec.workerGroupSpecs[].maxReplicas` | found |  |
| V28-0221 | jobset | `spec.startupPolicy.startupPolicyOrder` | set aside | e: start-up only |
| V28-0222 | jobset | `spec.replicas` | found |  |
| V28-0223 | jobset | `spec.leaderWorkerTemplate.size` | found |  |
| V28-0224 | jobset | `spec.rolloutStrategy.rollingUpdateConfiguration.maxSurge` | found |  |
| V28-0225 | jobset | `spec.rolloutStrategy.rollingUpdateConfiguration.maxUnavailable` | found |  |
| V28-0226 | jobset | `spec.startupPolicy` | set aside | e: start-up only |
| V28-0258 | argo | `parallelism` | missed | the ConfigMap does not hold this key |
| V28-0259 | argo | `namespaceParallelism` | missed | the ConfigMap does not hold this key |
| V28-0313 | karpenter | `KUBE_CLIENT_QPS` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0314 | karpenter | `KUBE_CLIENT_BURST` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0315 | karpenter | `spec.disruption.budgets[].nodes` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0316 | karpenter | `spec.disruption.budgets[].nodes` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0317 | karpenter | `spec.template.spec.requirements[]` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0318 | karpenter | `spec.template.spec.requirements[]` | missed | not a field the reader proposes from the maker's schema (its name and description say nothing it moves) |
| V28-0336 | kuberay | `--reconcile-concurrency` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0337 | kuberay | `--qps` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0338 | kuberay | `--burst` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0353 | argo | `--workflow-workers` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0354 | argo | `--cron-workflow-workers` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0355 | argo | `--qps` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0356 | argo | `--burst` | missed | the controller does not run with this flag or variable set: the cluster does not show it |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
