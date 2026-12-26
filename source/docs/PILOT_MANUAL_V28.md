# The omni-v28 governor on a buyer's cluster: the pilot manual

> © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. `SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0` All patents, copyrights and trademarks filed in the USA. www.omni-compass.com

For the people who install it, run it and stop it. The pilot's contract and its paired A/B/C plan are in
`docs/PILOT_PROTOCOL.md`; this manual is the machinery. Every command here was run on the test stack (a real Kubernetes
control plane, its managers, KWOK nodes, modelled load, class S); what was not run is said in section 9.

> **The current manual for the whole engine is [`docs/OMNI_V28_OPERATOR_MANUAL.md`](OMNI_V28_OPERATOR_MANUAL.md)**: self-wiring
> on every software the wires reach, the arming, the kill switch, the security model and the license terms. This page
> keeps the pilot's steps; where the two differ, the operator's manual is current.

> **Which pilot this is.** The Evaluation Trial, at no charge, lets the engine act on your own systems for up to 14 days, once, to
> see that it works, every setting handed back at its end (`LICENSE`, 1.15). Running it longer, or keeping its savings in
> production, is a Paid Pilot of up to 90 days, signed and paid before day one (`LICENSE`, 1.16 and 5.4), then the
> Enterprise License. The steps below are the same for both; the paper decides how long it may run.

## 1. What it is

The governor sits on top of the cluster's own managers (the pod scaler, KEDA, Kueue, Karpenter, scheduler-plugins'
quotas) and never replaces them. It reads the body's gauges from the cluster's Prometheus every 5 s, and the omni-v28
brain decides, one trial at a time, whether moving one setting a step inside its safe range makes the whole body cheaper
(fewer machines, less energy per unit of work) without making anything worse. A step is kept only if it reads better
against the setting before and after it, no cost reads worse, every estimated change is within 0.5% and every 95% upper
bound within the 2% verdict, no application gets worse beyond its 5% cushion, and the load did not move during the
trial. Everything else is undone. It starts in WATCH, where it decides and writes nothing.

## 2. What it needs

| Need | What | Where it comes from |
| --- | --- | --- |
| a Prometheus the pod can reach | the body's 95th percentile response time, its failed share, the machines ready, the pods waiting; per application: the work served, its 95th percentile, its failed share; optionally the machines' power | the buyer's own exporters: an HTTP latency histogram and request counter, kube-state-metrics, Kepler (`v28/feed_prom_example_kube.json` maps them; adjust the names) |
| the image | `deploy/v28/Dockerfile`, built and pushed to the buyer's registry, pinned by digest | `docker build -f deploy/v28/Dockerfile --build-arg KUBECTL_VERSION=<the cluster's> -t REGISTRY/omni-v28:TAG .` |
| a volume claim of 1 GiB | the hand-back records and the governor's logs, kept across pods | the cluster's default storage class (`--state emptydir` keeps them in the pod only) |
| the managers' names | which managers' settings it may drive | the read-only discovery (step 5.1) |

## 3. What it may do, and why

`tools/install_v28.py` derives every permission from the code and the tables; nothing is typed in. For the pod scaler,
KEDA, Kueue, Karpenter and scheduler-plugins it writes:

| Permission | On | Why |
| --- | --- | --- |
| get, list | CustomResourceDefinitions, APIServices, Deployments, DaemonSets, Leases | discovery: which managers run |
| get, list | the kube-system namespace's pods (a Role there only) | discovery: the control plane's own components |
| get, by name only | the ConfigMaps `cluster-autoscaler-status`, `config-autoscaler`, `yunikorn-configs` | discovery's signals; listing ConfigMaps would read them all, so it never lists |
| get, list | HorizontalPodAutoscalers, ScaledObjects, ClusterQueues, NodePools, ElasticQuotas | the 125 wires of these managers read their settings |
| patch | the same five kinds, nothing else | the wires write a setting inside its range and put it back |

It may never: read a Secret; list ConfigMaps; read pods outside kube-system; create, update or delete anything; patch
a status, a Deployment, a node or an RBAC object; exec into a pod; impersonate; use a wildcard. `tools/install_v28_test.py`
asks the API server each of these under the governor's own token (section 8). `--read-only` leaves out the patch role and
the switch: the governor can then only watch.

The pod runs as user 65532, not root, with a read-only root file system, every Linux capability dropped, no privilege
escalation, the runtime's default seccomp profile, no host network, no host path. One replica, replaced by Recreate, so
two governors never run at once.

## 4. The switches

| To | Do | What happens |
| --- | --- | --- |
| let it govern | `kubectl -n omni-compass patch configmap omni-v28-mode -p '{"data":{"mode":"AUTO"}}'` | within about a minute (the kubelet's refresh of the mounted ConfigMap) it reads every setting afresh, keeps that as the original, and begins its trials |
| stop it governing, keep it watching | the same with `WATCH` | every setting it wrote is put back to the original and read again to prove it; it keeps deciding and logging |
| stop it now | `kubectl -n omni-compass scale deploy/omni-v28 --replicas=0` | the stop signal: it hands everything back (it has 120 s) and exits |
| the master switch (security) | `kubectl -n omni-compass exec deploy/omni-v28 -c governor -- python3 /opt/omni/tools/omni_switch.py off` | it hands everything back at once and stops writing; `on` lets it write again |

It also hands everything back by itself: when the gauges stop for 60 s (Prometheus down, a required reading missing: a
reading is never invented, so no tick is written), and when its wires table changes while it runs (then it stops for
good, exit 3). When the gauges come back it reads every setting afresh before it writes again.

## 5. The pilot, step by step

1. **Nothing to wire.** The governor wires itself. Its discovery (read only: it lists and gets, never writes) finds every
   manager the cluster runs (a Deployment with a ready replica, a lease its holder is renewing, a registered API),
   wires each one that has a v28 wire built and live-tested, and the scaled services under a running scaler; everything
   else stays native, each with its reason. It reads the cluster again every 5 minutes: a manager installed later is
   wired, one removed is dropped (every setting it wrote handed back first). The reader finds the cluster's own
   Prometheus the same way. To see beforehand what it will wire, from a laptop: `python3 tools/discover_v28.py --kubectl
   kubectl --json discovery.json` (the `selfwire` part of the report).
2. **The install files.** `python3 tools/install_v28.py --image REGISTRY/omni-v28@sha256:... --queries <the adjusted
   queries> --out omni-install`. No managers and no Prometheus address are named (both default to `auto`); the
   permissions cover every manager the governor can wire, patch on those object kinds only. Read
   `omni-install/permissions.json`: every rule and the reason for it. (`--managers keda,kueue,...` and `--prometheus
   http://...` name them by hand instead, for an operator who wants fewer.)
3. **Apply.** `kubectl apply -f omni-install/`. It starts in WATCH. Or with Helm: add `--helm omni-chart` to step 2, then `helm install omni omni-chart --namespace omni-compass --create-namespace --set image=REGISTRY/omni-v28@sha256:...` (values: `prometheus`, `engine`, `readOnly`, `state`, `stateSize`, `queries`). The chart holds exactly the objects of the files, whatever its values (section 8).
4. **The gauges.** `kubectl -n omni-compass logs deploy/omni-v28 -c reader`; the feed is `/feed/ticks.csv` in the pod.
   A tick every 5 s; if the reader writes no tick, a required query returns nothing: fix the query, never the rule.
5. **Watch for at least a day.** `kubectl -n omni-compass exec deploy/omni-v28 -c governor -- tail /state/gov/decisions.jsonl`.
   Section 6 says how to read it.
6. **AUTO** (section 4), with the buyer's operator present for the first hour.
7. **The paired pilot**: native against Omni on top, three runs (A, B, C), as `docs/PILOT_PROTOCOL.md` sets out.
8. **Uninstall.** WATCH first (everything handed back), then `kubectl delete -f omni-install/` (or `helm uninstall omni -n omni-compass`).

## 6. Reading what it wrote

| File (in `/state/gov`) | One line per | Holds |
| --- | --- | --- |
| `decisions.jsonl` | tick | `t` the feed's clock (s); `p` the body's position on the compass (0 calm, 0.3 the centre, 0.95 the wall); `F` the law's force (+ wants more capacity, − less); `wall` 1 when the body or an application is at the wall; `trial` the setting on trial; `writes` the depths written this tick; `events` keep, refuse, re-test, pull back, load moved, abandon, wall, brake |
| `writes.jsonl` | write | the setting, the object, the value before and after, the depth, whether the API server took it |
| `handbacks.jsonl` | hand-back | why (switch, stop, stale gauges, master switch, tamper), how many settings, how many were written, how many failed, how many are not back (must be 0) |
| `summary.json` | run | the counts of every event and the depth of every setting left moved |
| `snapshot.json` | AUTO start | every setting's original value, the one it is put back to |

## 7. If the pod was killed outright

Before each record's first write, the governor puts that setting's hand-back command in its registry on the volume. The
next pod runs the watchdog before anything else, and the watchdog runs the commands of any governor that died. If a command
fails, the record stays and **the governor does not start**: it would take the moved value for the original. The pod
then fails where the operator sees it. `kubectl -n omni-compass logs deploy/omni-v28 -c governor` shows the record and
its commands. Run them by hand, or put the setting back yourself, then delete the record. The pod then starts.

## 8. What was tested, and how

| Test | Tool | On |
| --- | --- | --- |
| the reader against a real Prometheus (3.17.0) scraping the test stack's gauges | `tools/feed_prom_v28.py`, `tools/feed_prom_v28_check.py` | every reading the reader gave the governor equals the stack's own, by the clock (284 of 284 ticks; held to 4 machines, 219 of 219); against set answers (`tools/feed_prom_v28_apitest.py`), 14 of 14 cases, among them a non-zero failed share and every way a reading can be missing |
| the governor on that feed, both twins, the switch, the kill switch, the watchdog | `tools/govern_v28_livetest.py --feed <the reader's feed>`, `tools/govern_v28_switchtest.sh` | everything put back, every time |
| where a governor starts reading after a restart (never on readings taken before it began) | `tools/govern_v28_feedtest.py` | both twins, seven cases, all held |
| the permissions, asked of the API server under the governor's token | `tools/install_v28_test.py` | every must yes, every must-not no; discovery reads as much as the admin; Secrets refused |
| the image's contents | the same tool assembles the image's tree from the Dockerfile's COPY lines alone, builds `omni_wire` in it, and runs the entrypoint from it | the watchdog ran a dead governor's hand-back, then its successor watched; with a hand-back that fails, it refused to start |
| the governor's writes under its own token | `tools/govern_v28_switchtest.sh` with the test's `sa.kubeconfig` | writes accepted, everything put back |
| the Helm chart | `tools/install_v28_helmtest.py` (Helm 3.19, built from its source) | lint passes; for each of four sets of values the chart renders exactly the installer's objects, field for field; it will not render without an image; installed on the live cluster and asked under its own account (patch a pod scaler yes, Secrets no), then uninstalled: nothing left |

## 9. What has not been run

- No container runtime was available where this was built, so the image itself was never built with `docker build`. Its
  tree was assembled from the Dockerfile and built and run outside a container (section 8).
- The KWOK nodes run no containers, so the Deployment was checked by the API server as a dry run, not run as a pod. The
  kubelet's refresh of the mounted mode ConfigMap was therefore not timed.
- No buyer's cluster and no real traffic: the load is modelled (class S). The pilot itself is the first run on real
  traffic.

## 10. Limits to know

- Permissions are by kind: the API server lets it patch any field of a pod scaler. The governor itself writes only the
  wired fields, inside their ranges, and the test checks every write. A cluster that wants this enforced by the API server
  as well can add a ValidatingAdmissionPolicy for the governor's service account.
- It reads the specs of Deployments and DaemonSets cluster-wide (discovery). It never reads Secrets.
- With no traffic at all the failed share is 0/0, so there is no reading and no tick. After 60 s it hands everything back.
- Without a work reading (`app_served`), the load check cannot pass, so it keeps nothing.

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC.*

---

*© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. **Evaluation and Simulation use only.** Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with `LICENSE`, `NOTICE` and `DISCLOSURES.md`. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com*
