# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""A manager's own admission webhooks, served by the manager running as a local process beside the stack's API server.

Many managers (LeaderWorkerSet, JobSet, OpenKruise, KAI, Knative, Koordinator) do part of their work in admission
webhooks: the LeaderWorkerSet's pod webhook labels each pod with its group, JobSet's its job. In a cluster the webhook is a
Service with a certificate the manager makes itself; here the manager runs beside the API server (the KWOK cluster's
binary runtime), so:

  certs()      a certificate authority and a serving certificate for 127.0.0.1 (openssl), made for this stack only
  register()   the manager's own webhook registrations from its release (manifests.yaml), with the release's own patches
               applied (they hold the object selectors that keep a pod webhook to the manager's own pods, the way the
               release's kustomization applies them), each webhook pointed at https://127.0.0.1:PORT and that authority,
               named after the manager so two managers' registrations never collide

Nothing else in the cluster calls them. Called by standard/more_managers_local.py."""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

import yaml


def certs(d):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    if (d / "tls.crt").exists():
        return d
    run = lambda *a: subprocess.run(list(a), check=True, capture_output=True, cwd=str(d))
    run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.crt", "-days", "7",
        "-subj", "/CN=omni-stack-webhook-ca")
    run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", "tls.key", "-out", "tls.csr", "-subj", "/CN=127.0.0.1")
    (d / "san.ext").write_text("subjectAltName=IP:127.0.0.1\n")
    run("openssl", "x509", "-req", "-in", "tls.csr", "-CA", "ca.crt", "-CAkey", "ca.key", "-CAcreateserial", "-out",
        "tls.crt", "-days", "7", "-extfile", "san.ext")
    return d


def _patch(doc, ops):
    for op in ops:
        if op.get("op") != "replace":
            continue
        parts = [p for p in op["path"].split("/") if p]
        cur = doc
        for k in parts[:-1]:
            cur = cur[int(k)] if isinstance(cur, list) else cur[k]
        last = parts[-1]
        if isinstance(cur, list):
            cur[int(last)] = op["value"]
        else:
            cur[last] = op["value"]


def register(arm, prefix, manifests, patches, port, cert_dir):
    """manifests: the release's webhook manifests.yaml; patches: its patch files (a name with "mutating" applies to the
    MutatingWebhookConfiguration, "validating" to the Validating one). Returns the registrations' names."""
    ca = base64.b64encode((Path(cert_dir) / "ca.crt").read_bytes()).decode()
    docs = [d for d in yaml.safe_load_all(Path(manifests).read_text()) if d]
    for pf in patches:
        ops = yaml.safe_load(Path(pf).read_text()) or []
        kind = "MutatingWebhookConfiguration" if "mutating" in Path(pf).name else "ValidatingWebhookConfiguration"
        for d in docs:
            if d.get("kind") == kind:
                _patch(d, ops)
    names = []
    for d in docs:
        if d.get("kind") not in ("MutatingWebhookConfiguration", "ValidatingWebhookConfiguration"):
            continue
        d["metadata"] = {"name": f"{prefix}-{d['metadata']['name']}", "labels": {"omni.io/stack": "webhook"}}
        for wh in d.get("webhooks", []):
            path = (wh.get("clientConfig", {}).get("service") or {}).get("path", "/")
            wh["clientConfig"] = {"url": f"https://127.0.0.1:{port}{path}", "caBundle": ca}
        names.append(d["metadata"]["name"])
    p = arm.work / f"{prefix}-webhooks.json"
    p.write_text(json.dumps({"apiVersion": "v1", "kind": "List", "items": docs}))
    arm.k("apply", "-f", str(p))
    return names
