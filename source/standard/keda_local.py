# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""KEDA beside the standard organism's control plane (the binary runtime has no machine to run its pods on): the
operator and the metrics adapter from their release source (standard/build_managers.sh), KEDA's own CRDs from its
release, the adapter registered as the external metrics API the way kwokctl registers the metrics server (an
ExternalName service to 127.0.0.1), and one TLS certificate pair for the operator's gRPC service and the adapter.
Called by standard/run_arm.py: start(arm)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

KEDA_TAG = "v2.21.2"


def certs(d: Path):
    d.mkdir(parents=True, exist_ok=True)
    if (d / "tls.crt").exists():
        return
    san = ("subjectAltName=DNS:localhost,DNS:keda-operator,DNS:keda-operator.keda.svc,DNS:keda-operator.keda.svc.cluster.local,"
           "DNS:keda-metrics-apiserver,DNS:keda-metrics-apiserver.keda.svc,IP:127.0.0.1")
    run = lambda *a: subprocess.run(list(a), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: E731
    run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", "/CN=keda-ca",
        "-keyout", str(d / "ca.key"), "-out", str(d / "ca.crt"))
    run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=keda-operator", "-keyout", str(d / "tls.key"),
        "-out", str(d / "tls.csr"))
    (d / "ext.cnf").write_text(san + "\nextendedKeyUsage=serverAuth,clientAuth\n")
    run("openssl", "x509", "-req", "-in", str(d / "tls.csr"), "-CA", str(d / "ca.crt"), "-CAkey", str(d / "ca.key"),
        "-CAcreateserial", "-days", "2", "-extfile", str(d / "ext.cnf"), "-out", str(d / "tls.crt"))


def start(arm):
    from run_arm import fetch  # noqa: PLC0415
    w = arm.work
    crds = fetch(f"https://github.com/kedacore/keda/releases/download/{KEDA_TAG}/keda-{KEDA_TAG[1:]}-crds.yaml", w / "keda-crds.yaml")
    arm.k("apply", "--server-side", "-f", str(crds))
    cd = w / "keda-certs"; certs(cd)
    off = arm.port_off
    grpc, adapter_port = 19666 + off, 16443 + off
    objs = [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": "keda"}},
            {"apiVersion": "v1", "kind": "Service", "metadata": {"name": "keda-metrics-apiserver", "namespace": "keda"},
             "spec": {"type": "ExternalName", "externalName": "127.0.0.1"}},
            {"apiVersion": "apiregistration.k8s.io/v1", "kind": "APIService", "metadata": {"name": "v1beta1.external.metrics.k8s.io"},
             "spec": {"group": "external.metrics.k8s.io", "version": "v1beta1", "groupPriorityMinimum": 100, "versionPriority": 100,
                      "insecureSkipTLSVerify": True,
                      "service": {"name": "keda-metrics-apiserver", "namespace": "keda", "port": adapter_port}}}]
    p = w / "keda-local.json"; p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": objs}))
    arm.k("apply", "-f", str(p))
    env = dict(arm.env, WATCH_NAMESPACE="", POD_NAMESPACE="keda", KEDA_CLUSTER_OBJECT_NAMESPACE="keda", OPERATOR_NAME="keda-operator")
    arm.spawn("keda-operator", [str(arm.bin / "keda-operator"), f"--kubeconfig={arm.kubeconfig}", "--leader-elect=false",
                                "--enable-cert-rotation=false", f"--cert-dir={cd}", "--enable-apiservice-patching=false",
                                f"--metrics-bind-address=127.0.0.1:{18080 + off}", f"--health-probe-bind-address=127.0.0.1:{18081 + off}",
                                f"--metrics-service-bind-address=127.0.0.1:{grpc}", "--zap-log-level=info"], env=env,
              deploy=("keda", "keda-operator", "keda-operator"))
    arm.spawn("keda-adapter", [str(arm.bin / "keda-adapter"), f"--kubeconfig={arm.kubeconfig}",
                               f"--authentication-kubeconfig={arm.kubeconfig}", f"--authorization-kubeconfig={arm.kubeconfig}",
                               f"--lister-kubeconfig={arm.kubeconfig}",
                               f"--tls-cert-file={cd / 'tls.crt'}", f"--tls-private-key-file={cd / 'tls.key'}", f"--cert-dir={cd}",
                               f"--secure-port={adapter_port}", "--bind-address=127.0.0.1",
                               f"--metrics-service-address=127.0.0.1:{grpc}", "--metrics-service-grpc-authority=keda-operator",
                               f"--port={18082 + off}", "--v=1"], env=env)
    arm.ran["keda"] = f"kedacore/keda {KEDA_TAG} (operator and metrics adapter; metrics-api scalers on the queue and the functions)"
