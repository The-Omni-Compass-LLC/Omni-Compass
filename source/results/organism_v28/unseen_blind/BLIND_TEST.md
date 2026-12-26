# the self-wiring proof test: the organism's tables hidden, what the unseen-stack reader finds on its own

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

Managers: cilium, cloudnative-pg, envoy-gateway, istio, openkruise, rook-ceph, strimzi. Facts read from a live cluster: `results/organism_v28/unseen_blind/FACTS.json`.

| Reader | Settings the tables hold | Found as knobs | Set aside with a reason | Missed | Knobs beyond the tables |
|---|---|---|---|---|---|
| as first built | 82 | 34 | 1 | 47 | 828 |
| reading open maps | 82 | 44 | 1 | 37 | 828 |

## Every setting, the reader reading open maps

| Setting | Manager | Field | Result | Reason |
|---|---|---|---|---|
| V28-0431 | envoy-gateway | `spec.circuitBreaker.maxConnections` | found |  |
| V28-0432 | envoy-gateway | `spec.circuitBreaker.maxPendingRequests` | found |  |
| V28-0433 | envoy-gateway | `spec.circuitBreaker.maxParallelRequests` | found |  |
| V28-0434 | envoy-gateway | `spec.circuitBreaker.maxRequestsPerConnection` | found |  |
| V28-0435 | envoy-gateway | `spec.circuitBreaker.perEndpoint.maxConnections` | found |  |
| V28-0436 | envoy-gateway | `spec.loadBalancer.type` | found |  |
| V28-0437 | envoy-gateway | `spec.loadBalancer.slowStart.window` | found |  |
| V28-0438 | envoy-gateway | `spec.rateLimit.local.rules[].limit.requests` | found |  |
| V28-0439 | envoy-gateway | `spec.connection.connectionLimit.value` | found |  |
| V28-0440 | envoy-gateway | `spec.connection.bufferLimit` | found |  |
| V28-0441 | envoy-gateway | `spec.http2.maxConcurrentStreams` | found |  |
| V28-0442 | envoy-gateway | `spec.provider.kubernetes.envoyDeployment.replicas` | found |  |
| V28-0443 | istio | `spec.trafficPolicy.connectionPool.tcp.maxConnections` | found |  |
| V28-0444 | istio | `spec.trafficPolicy.connectionPool.http.http1MaxPendingRequests` | found |  |
| V28-0445 | istio | `spec.trafficPolicy.connectionPool.http.http2MaxRequests` | found |  |
| V28-0446 | istio | `spec.trafficPolicy.connectionPool.http.maxRequestsPerConnection` | found |  |
| V28-0447 | istio | `spec.trafficPolicy.connectionPool.http.idleTimeout` | set aside | a: failure handling only |
| V28-0448 | istio | `spec.trafficPolicy.connectionPool.http.h2UpgradePolicy` | found |  |
| V28-0449 | istio | `spec.trafficPolicy.connectionPool.http.maxConcurrentStreams` | found |  |
| V28-0450 | istio | `spec.trafficPolicy.loadBalancer.simple` | found |  |
| V28-0451 | istio | `spec.trafficPolicy.loadBalancer.warmup.duration` | found |  |
| V28-0452 | istio | `spec.trafficPolicy.loadBalancer.warmup.aggression` | found |  |
| V28-0453 | istio | `PILOT_PUSH_THROTTLE` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0454 | istio | `PILOT_MAX_REQUESTS_PER_SECOND` | missed | the controller does not run with this flag or variable set: the cluster does not show it |
| V28-0455 | istio | `PILOT_DEBOUNCE_AFTER` | found |  |
| V28-0456 | istio | `PILOT_DEBOUNCE_MAX` | found |  |
| V28-0457 | cloudnative-pg | `spec.instances` | found |  |
| V28-0458 | cloudnative-pg | `spec.postgresql.parameters.max_connections` | found |  |
| V28-0459 | cloudnative-pg | `spec.postgresql.parameters.shared_buffers` | found |  |
| V28-0460 | cloudnative-pg | `spec.postgresql.parameters.work_mem` | found |  |
| V28-0461 | cloudnative-pg | `spec.postgresql.parameters.maintenance_work_mem` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0462 | cloudnative-pg | `spec.postgresql.parameters.effective_cache_size` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0463 | cloudnative-pg | `spec.postgresql.parameters.max_parallel_workers_per_gather` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0464 | cloudnative-pg | `spec.postgresql.parameters.max_parallel_workers` | found |  |
| V28-0465 | cloudnative-pg | `spec.postgresql.parameters.max_worker_processes` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0466 | cloudnative-pg | `spec.postgresql.parameters.max_parallel_maintenance_workers` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0467 | cloudnative-pg | `spec.postgresql.parameters.random_page_cost` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0468 | cloudnative-pg | `spec.postgresql.parameters.effective_io_concurrency` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0469 | cloudnative-pg | `spec.postgresql.parameters.checkpoint_completion_target` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0470 | cloudnative-pg | `spec.postgresql.parameters.max_wal_size` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0471 | cloudnative-pg | `spec.postgresql.parameters.min_wal_size` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0472 | cloudnative-pg | `spec.postgresql.parameters.wal_buffers` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0473 | cloudnative-pg | `spec.postgresql.parameters.autovacuum_max_workers` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0474 | cloudnative-pg | `spec.postgresql.parameters.autovacuum_naptime` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0475 | cloudnative-pg | `spec.postgresql.parameters.temp_buffers` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0476 | cloudnative-pg | `spec.postgresql.parameters.commit_delay` | missed | a key inside spec.postgresql.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0477 | cloudnative-pg | `spec.instances` | found |  |
| V28-0478 | cloudnative-pg | `spec.pgbouncer.parameters.default_pool_size` | found |  |
| V28-0479 | cloudnative-pg | `spec.pgbouncer.parameters.max_client_conn` | found |  |
| V28-0480 | cloudnative-pg | `spec.pgbouncer.parameters.min_pool_size` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0481 | cloudnative-pg | `spec.pgbouncer.parameters.reserve_pool_size` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0482 | cloudnative-pg | `spec.pgbouncer.parameters.reserve_pool_timeout` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0483 | cloudnative-pg | `spec.pgbouncer.parameters.max_db_connections` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0484 | cloudnative-pg | `spec.pgbouncer.parameters.server_idle_timeout` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0485 | cloudnative-pg | `spec.pgbouncer.parameters.server_lifetime` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0486 | cloudnative-pg | `spec.pgbouncer.parameters.max_prepared_statements` | missed | a key inside spec.pgbouncer.parameters, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0487 | strimzi | `spec.kafka.config.num.io.threads` | found |  |
| V28-0488 | strimzi | `spec.kafka.config.num.network.threads` | found |  |
| V28-0489 | strimzi | `spec.kafka.config.queued.max.requests` | found |  |
| V28-0490 | strimzi | `spec.kafka.config.num.replica.fetchers` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0491 | strimzi | `spec.kafka.config.background.threads` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0492 | strimzi | `spec.kafka.config.socket.send.buffer.bytes` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0493 | strimzi | `spec.kafka.config.socket.receive.buffer.bytes` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0494 | strimzi | `spec.kafka.config.replica.fetch.max.bytes` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0495 | strimzi | `spec.kafka.config.replica.fetch.wait.max.ms` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0496 | strimzi | `spec.kafka.config.compression.type` | missed | a key inside spec.kafka.config, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0497 | strimzi | `spec.replicas` | found |  |
| V28-0504 | cilium | `bpf-ct-global-tcp-max` | found |  |
| V28-0505 | cilium | `bpf-ct-global-any-max` | found |  |
| V28-0506 | cilium | `bpf-nat-global-max` | missed | the ConfigMap does not hold this key |
| V28-0507 | cilium | `bpf-lb-map-max` | found |  |
| V28-0508 | cilium | `bpf-lb-algorithm` | missed | the cluster holds it (random), but neither its name nor its maker's words tell the reader it moves capacity, pace, placement or admission |
| V28-0509 | cilium | `k8s-client-qps` | found |  |
| V28-0510 | cilium | `k8s-client-burst` | missed | the ConfigMap does not hold this key |
| V28-0511 | rook-ceph | `spec.cephConfig.osd.osd_memory_target` | found |  |
| V28-0512 | rook-ceph | `spec.cephConfig.osd.osd_op_num_shards_ssd` | missed | a key inside spec.cephConfig, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0513 | rook-ceph | `spec.cephConfig.osd.osd_op_num_threads_per_shard_ssd` | missed | a key inside spec.cephConfig, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0514 | rook-ceph | `spec.cephConfig.osd.osd_mclock_profile` | missed | a key inside spec.cephConfig, a map the maker leaves open: no live object sets it, and the cluster does not name it (the maker's own manual does) |
| V28-0515 | rook-ceph | `spec.metadataServer.activeCount` | found |  |
| V28-0525 | openkruise | `--max-workers-for-pull-image` | found |  |
| V28-0526 | openkruise | `spec.parallelism` | found |  |
| V28-0527 | openkruise | `spec.subsets[].maxReplicas` | found |  |

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
