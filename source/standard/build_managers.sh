#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The standard organism's native managers, built from their official release tags (the same code their released images
# carry), and the pinned tools: kwokctl (checked against its SHA-256) and helm (built from its release module).
# Usage: bash standard/build_managers.sh OUT_DIR       (writes OUT_DIR/bin/* and OUT_DIR/VERSIONS.txt)
set -euo pipefail
OUT="${1:?OUT_DIR}"; mkdir -p "$OUT/bin"; OUT="$(cd "$OUT" && pwd)"
SRC="$(mktemp -d)"; trap 'rm -rf "$SRC"' EXIT
export GOFLAGS=-trimpath CGO_ENABLED=0 GOTOOLCHAIN=auto
if ! command -v go >/dev/null 2>&1; then     # GitHub's images keep Go in the tool cache; GOTOOLCHAIN fetches the release each needs
  gobin="$(ls -d /opt/hostedtoolcache/go/*/x64/bin 2>/dev/null | sort -V | tail -1)"
  [ -n "$gobin" ] || { echo "no Go found" >&2; exit 1; }
  export PATH="$gobin:$PATH"
fi
go version
KWOK_VERSION=v0.8.0
KWOKCTL_SHA256=d5743166c657283d6e827c7c4c20cacfd9009fd94830f06718ca7b2c7099461f
build() {   # name repo tag dir pkg out
  local name=$1 repo=$2 tag=$3 dir=$4 pkg=$5 out=$6
  [ -x "$OUT/bin/$out" ] && { echo "$out: already built"; return 0; }
  [ -d "$SRC/$name" ] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$tag" "https://github.com/$repo.git" "$SRC/$name"
  ( cd "$SRC/$name/$dir" && go build -o "$OUT/bin/$out" "$pkg" )
  echo "$out $repo@$tag $(git -C "$SRC/$name" rev-parse HEAD)" | tee -a "$OUT/VERSIONS.txt"
}
build ca      kubernetes/autoscaler        cluster-autoscaler-1.37.0    cluster-autoscaler       .             cluster-autoscaler
build vpa     kubernetes/autoscaler        vertical-pod-autoscaler-1.8.1 vertical-pod-autoscaler ./pkg/recommender vpa-recommender
build vpa     kubernetes/autoscaler        vertical-pod-autoscaler-1.8.1 vertical-pod-autoscaler ./pkg/updater vpa-updater
build vpa     kubernetes/autoscaler        vertical-pod-autoscaler-1.8.1 vertical-pod-autoscaler ./pkg/admission-controller vpa-admission-controller
build desched kubernetes-sigs/descheduler  v0.37.0                      .                        ./cmd/descheduler descheduler
build keda    kedacore/keda                v2.21.2                      .                        ./cmd/operator keda-operator
build keda    kedacore/keda                v2.21.2                      .                        ./cmd/adapter  keda-adapter
build kueue   kubernetes-sigs/kueue        v0.21.2                      .                        ./cmd/kueue    kueue
build karpenter kubernetes-sigs/karpenter  v1.16.0                      .                        ./kwok         karpenter-kwok
build schedplug kubernetes-sigs/scheduler-plugins v0.36.8               .                        ./cmd/scheduler kube-scheduler-plugins
build kruise  openkruise/kruise            v1.9.3                       .                        .              kruise-manager
build kuberay ray-project/kuberay           v1.8.0                       ray-operator             .              kuberay-operator
build volcano volcano-sh/volcano           v1.16.1                      .                        ./cmd/scheduler vc-scheduler
build volcano volcano-sh/volcano           v1.16.1                      .                        ./cmd/controller-manager vc-controller-manager
build lws     kubernetes-sigs/lws          v1.1.0                       .                        ./cmd          lws-manager
build jobset  kubernetes-sigs/jobset       v0.13.1                      .                        .              jobset-manager
build knative knative/serving              knative-v1.24.2              .                        ./cmd/autoscaler knative-autoscaler
build cpa     kubernetes-sigs/cluster-proportional-autoscaler v1.11.0   .                        ./cmd/cluster-proportional-autoscaler cluster-proportional-autoscaler
build koord   koordinator-sh/koordinator   v1.9.0                       .                        ./cmd/koord-manager koord-manager
build koord   koordinator-sh/koordinator   v1.9.0                       .                        ./cmd/koord-scheduler koord-scheduler
build yunikorn apache/yunikorn-k8shim      v1.10.0                      .                        ./pkg/cmd/shim yunikorn-scheduler
build argo    argoproj/argo-workflows      v4.1.8                       .                        ./cmd/workflow-controller argo-workflow-controller
# the launchers read a few of each manager's own files at run time (its object types, its configuration, its webhooks):
# those paths are kept under OUT/src, nothing else of the source tree
keep() {   # name path...
  local name=$1; shift
  for p in "$@"; do
    [ -e "$OUT/src/$name/$p" ] && continue
    [ -e "$SRC/$name/$p" ] || { echo "keep: $name/$p is not in the source tree" >&2; exit 1; }
    mkdir -p "$OUT/src/$name/$(dirname "$p")"
    # -L: a release links some of its files to others in its tree (Karpenter's KWOK node class, Knative's networking types);
    # the file itself is kept, never a link that points nowhere once the rest of the tree is gone (25 December)
    cp -rL "$SRC/$name/$p" "$OUT/src/$name/$p"
  done
}
if [ -d "$SRC/karpenter" ]; then keep karpenter kwok/charts/crds; fi
if [ -d "$SRC/schedplug" ]; then keep schedplug manifests/capacityscheduling; fi
if [ -d "$SRC/volcano" ]; then keep volcano config/crd/volcano/bases config/crd/jobflow/bases installer/helm/chart/volcano/config/volcano-scheduler.conf; fi
if [ -d "$SRC/kuberay" ]; then keep kuberay ray-operator/config/crd/bases; fi
if [ -d "$SRC/lws" ]; then keep lws config/crd/bases config/webhook; fi
if [ -d "$SRC/jobset" ]; then keep jobset config/components/crd/bases config/components/webhook; fi
if [ -d "$SRC/knative" ]; then keep knative config/core; fi
if [ -d "$SRC/koord" ]; then keep koord config/crd/bases; fi
if [ -d "$SRC/argo" ]; then keep argo manifests/base/crds/minimal; fi
go clean -cache
if [ ! -x "$OUT/bin/kwokctl" ]; then
  curl -fsSL --retry 4 -o "$OUT/bin/kwokctl" "https://github.com/kubernetes-sigs/kwok/releases/download/$KWOK_VERSION/kwokctl-linux-amd64"
  echo "$KWOKCTL_SHA256  $OUT/bin/kwokctl" | sha256sum -c - && chmod +x "$OUT/bin/kwokctl"
  echo "kwokctl kubernetes-sigs/kwok@$KWOK_VERSION sha256 $KWOKCTL_SHA256" >> "$OUT/VERSIONS.txt"
fi
if [ ! -x "$OUT/bin/kubectl" ]; then     # the cluster's own version, checked against the checksum the release publishes
  base=https://dl.k8s.io/release/v1.37.4/bin/linux/amd64
  curl -fsSL --retry 4 -o "$OUT/bin/kubectl" "$base/kubectl"
  echo "$(curl -fsSL --retry 4 "$base/kubectl.sha256")  $OUT/bin/kubectl" | sha256sum -c - && chmod +x "$OUT/bin/kubectl"
  echo "kubectl v1.37.4 (dl.k8s.io, its published SHA-256)" >> "$OUT/VERSIONS.txt"
fi
if [ ! -x "$OUT/bin/helm" ]; then
  GOBIN="$OUT/bin" go install helm.sh/helm/v3/cmd/helm@v3.16.3
  echo "helm helm.sh/helm/v3@v3.16.3 (go install)" >> "$OUT/VERSIONS.txt"
fi
# the organism's other bodies (standard/bodies_local.py), the programs that run as themselves: Valkey from its source,
# CoreDNS and the kubelet as their releases publish them (each checked against its published checksum), the node agent
if [ ! -x "$OUT/bin/valkey-server" ]; then
  VALKEY_SHA256=3f9c5968701a17f16497f77396e2d1ea658c65533a455a0584d7d93fb6c072c8
  curl -fsSL --retry 4 -o "$SRC/valkey.tar.gz" https://github.com/valkey-io/valkey/archive/refs/tags/9.2.2.tar.gz
  echo "$VALKEY_SHA256  $SRC/valkey.tar.gz" | sha256sum -c -
  tar -xzf "$SRC/valkey.tar.gz" -C "$SRC"
  make -C "$SRC/valkey-9.2.2" -j4 BUILD_TLS=no > "$SRC/valkey-build.log" 2>&1 || { tail -40 "$SRC/valkey-build.log"; exit 1; }
  cp "$SRC/valkey-9.2.2/src/valkey-server" "$SRC/valkey-9.2.2/src/valkey-cli" "$OUT/bin/"
  echo "valkey-server, valkey-cli valkey-io/valkey@9.2.2 (source, sha256 $VALKEY_SHA256)" >> "$OUT/VERSIONS.txt"
fi
if [ ! -x "$OUT/bin/coredns" ]; then
  base=https://github.com/coredns/coredns/releases/download/v1.15.0
  curl -fsSL --retry 4 -o "$SRC/coredns.tgz" "$base/coredns_1.15.0_linux_amd64.tgz"
  echo "$(curl -fsSL --retry 4 "$base/coredns_1.15.0_linux_amd64.tgz.sha256" | cut -d' ' -f1)  $SRC/coredns.tgz" | sha256sum -c -
  tar -xzf "$SRC/coredns.tgz" -C "$OUT/bin" coredns && chmod +x "$OUT/bin/coredns"
  echo "coredns coredns/coredns@v1.15.0 (its release, its published SHA-256)" >> "$OUT/VERSIONS.txt"
fi
if [ ! -x "$OUT/bin/kubelet" ]; then
  base=https://dl.k8s.io/release/v1.37.4/bin/linux/amd64
  curl -fsSL --retry 4 -o "$OUT/bin/kubelet" "$base/kubelet"
  echo "$(curl -fsSL --retry 4 "$base/kubelet.sha256")  $OUT/bin/kubelet" | sha256sum -c - && chmod +x "$OUT/bin/kubelet"
  echo "kubelet v1.37.4 (dl.k8s.io, its published SHA-256)" >> "$OUT/VERSIONS.txt"
fi
if [ ! -x "$OUT/bin/omni_node" ]; then
  cmake -S cpp/v28 -B "$SRC/v28node" -DCMAKE_BUILD_TYPE=Release > /dev/null
  cmake --build "$SRC/v28node" --target omni_node -j4 > /dev/null
  cp "$SRC/v28node/omni_node" "$OUT/bin/"
  echo "omni_node cpp/v28/node.cpp (this commit)" >> "$OUT/VERSIONS.txt"
fi
ls -la "$OUT/bin"
