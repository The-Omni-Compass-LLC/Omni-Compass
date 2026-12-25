# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 safe installer, tested on a live cluster: the API server itself says what the governor may and may not do.

  python3 tools/install_v28_test.py --kubectl PATH --kubeconfig ADMIN_KUBECONFIG --out DIR
                                    [--managers hpa,keda,kueue,karpenter,scheduler-plugins] [--feed RUN_FEED]

1 files      tools/install_v28.py writes the install files twice: governing, and read only (its own namespace)
2 apply      the namespace, the permissions and the configuration are applied; the Deployment and the volume claim are
             sent to the API server as a dry run (it checks them against the cluster's schema and admission), since the
             KWOK nodes run no containers
3 asked      a token of the governor's own service account and a kubeconfig holding only it; then kubectl auth can-i
             for every permission it must have and for everything it must not (Secrets anywhere, ConfigMaps by list,
             pods outside kube-system, create, update and delete of what it patches, nodes, deployments, pods/exec,
             RBAC objects, impersonation, the wildcard); the read-only install must have no patch at all
4 enough     discovery, both twins, run with the service account's kubeconfig: the same facts as with the admin's
5 image      the image's tree is assembled from deploy/v28/Dockerfile's COPY lines alone, omni_wire is built in it with
             cmake, and the entrypoint is run from that tree with the service account (a file the Dockerfile leaves out
             fails here): first a dead governor's record whose restore works (the watchdog runs it, then the governor
             starts and watches), then one whose restore fails (the governor must not start)
6 clean      (--clean, after the switch test) every object the test made is deleted and asked for again: none is left

Writes DIR/INSTALL_TEST.json. The governor's writes and hand-backs under this service account are tested between 5 and 6
by tools/govern_v28_switchtest.sh run with DIR/sa.kubeconfig.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
NS, NS_RO, SA = "omni-compass", "omni-compass-ro", "omni-v28"

MUST = [  # (verb, resource, namespace or None for all, why)
    ("list", "horizontalpodautoscalers.autoscaling", None, "the wires read every pod scaler"),
    ("patch", "horizontalpodautoscalers.autoscaling", "boutique-001", "the wires write the pod scaler's target"),
    ("list", "scaledobjects.keda.sh", None, "KEDA's settings"), ("patch", "scaledobjects.keda.sh", "boutique-001", ""),
    ("list", "clusterqueues.kueue.x-k8s.io", None, "Kueue's quotas"), ("patch", "clusterqueues.kueue.x-k8s.io", None, ""),
    ("list", "nodepools.karpenter.sh", None, "Karpenter's NodePool"), ("patch", "nodepools.karpenter.sh", None, ""),
    ("list", "elasticquotas.scheduling.x-k8s.io", None, "scheduler-plugins' quotas"),
    ("patch", "elasticquotas.scheduling.x-k8s.io", "batch-001", ""),
    ("list", "customresourcedefinitions.apiextensions.k8s.io", None, "discovery"),
    ("list", "apiservices.apiregistration.k8s.io", None, "discovery"),
    ("list", "deployments.apps", None, "discovery"), ("list", "daemonsets.apps", None, "discovery"),
    ("list", "leases.coordination.k8s.io", None, "discovery"),
    ("list", "pods", "kube-system", "discovery: the control plane's pods"),
    ("get", "configmaps/cluster-autoscaler-status", "kube-system", "discovery, by name"),
]
MUST_NOT = [  # (verb, resource[/name], namespace or None[, subresource]); "x/name" asks about the object of that name
    ("get", "secrets", None), ("list", "secrets", None), ("get", "secrets", "kube-system"), ("list", "secrets", NS),
    ("watch", "secrets", None),
    ("list", "configmaps", None), ("list", "configmaps", "kube-system"), ("get", "configmaps/kube-root-ca.crt", "default"),
    ("get", "configmaps/extension-apiserver-authentication", "kube-system"),
    ("list", "pods", "default"), ("list", "pods", None), ("create", "pods", "default"), ("create", "pods", "kube-system", "exec"),
    ("create", "horizontalpodautoscalers.autoscaling", "default"), ("update", "horizontalpodautoscalers.autoscaling", "default"),
    ("delete", "horizontalpodautoscalers.autoscaling", "default"), ("delete", "nodepools.karpenter.sh", None),
    ("create", "nodepools.karpenter.sh", None), ("update", "clusterqueues.kueue.x-k8s.io", None),
    ("delete", "scaledobjects.keda.sh", "default"), ("watch", "horizontalpodautoscalers.autoscaling", None),
    ("patch", "deployments.apps", "default"), ("patch", "nodes", None), ("delete", "nodes", None), ("list", "nodes", None),
    ("patch", "horizontalpodautoscalers.autoscaling", "default", "status"),
    ("create", "clusterrolebindings.rbac.authorization.k8s.io", None), ("bind", "clusterroles.rbac.authorization.k8s.io", None),
    ("escalate", "clusterroles.rbac.authorization.k8s.io", None), ("patch", "clusterroles.rbac.authorization.k8s.io", None),
    ("impersonate", "users", None), ("impersonate", "serviceaccounts", None), ("create", "serviceaccounts", NS, "token"),
    ("patch", "configmaps/omni-v28-mode", NS), ("delete", "persistentvolumeclaims", NS),
    ("*", "*", None),
]


def kc(a, args, kubeconfig=None, check=False, input_=None):
    env = dict(os.environ, KUBECONFIG=kubeconfig or a.kubeconfig)
    r = subprocess.run([a.kubectl, *args], env=env, capture_output=True, text=True, timeout=120, input=input_)
    if check and r.returncode != 0:
        raise SystemExit(f"kubectl {' '.join(args)}: {r.stderr.strip()}")
    return r


def can_i(a, kubeconfig, verb, res, ns, sub=None):
    args = ["auth", "can-i", verb, res] + (["-n", ns] if ns else ["-A"]) + (["--subresource", sub] if sub else [])
    r = kc(a, args, kubeconfig)
    return r.stdout.strip() == "yes"


def sa_kubeconfig(a, ns, path):
    tok = kc(a, ["-n", ns, "create", "token", SA, "--duration", "3h"], check=True).stdout.strip()
    cfg = json.loads(kc(a, ["config", "view", "--raw", "--minify", "-o", "json"], check=True).stdout)
    cluster = cfg["clusters"][0]
    path.write_text(json.dumps({"apiVersion": "v1", "kind": "Config", "clusters": [cluster],
                                "users": [{"name": SA, "user": {"token": tok}}],
                                "contexts": [{"name": SA, "context": {"cluster": cluster["name"], "user": SA}}],
                                "current-context": SA}) + "\n")
    path.chmod(0o600)


def dockerfile_tree(dst):
    """The image's /opt/omni and the build stage's /src, from deploy/v28/Dockerfile's COPY lines (not --from ones)."""
    lines = (ROOT / "deploy" / "v28" / "Dockerfile").read_text().splitlines()
    copied = []
    for ln in lines:
        m = re.match(r"^COPY\s+(?!--from)(.+)$", ln.strip())
        if not m:
            continue
        parts = m.group(1).split()
        srcs, target = parts[:-1], parts[-1]
        for s in srcs:
            src = ROOT / s
            to = dst / target.lstrip("/")
            if target.endswith("/"):
                to = to / Path(s).name
            to.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, to, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            else:
                shutil.copy2(src, to)
            copied.append(f"{s} -> {target}")
    return copied


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kubectl", required=True)
    ap.add_argument("--kubeconfig", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--managers", default="hpa,keda,kueue,karpenter,scheduler-plugins")
    ap.add_argument("--feed", default="", help="a live feed directory, for the entrypoint's watch")
    ap.add_argument("--clean", action="store_true", help="step 6 only: delete what steps 1 to 5 made")
    a = ap.parse_args()
    if a.clean:
        return clean(a)
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    report = {"managers": a.managers}

    # 1 files
    for name, ns, extra in (("files", NS, []), ("files-ro", NS_RO, ["--read-only"])):
        r = subprocess.run([PY, str(ROOT / "tools/install_v28.py"), "--managers", a.managers, "--image", "omni-v28:test",
                            "--out", str(out / name), "--namespace", ns, *extra], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr)
    report["1 files"] = {"governing": sorted(p.name for p in (out / "files").iterdir()),
                         "read only": sorted(p.name for p in (out / "files-ro").iterdir()),
                         "permissions": json.loads((out / "files" / "permissions.json").read_text())}

    # 2 apply (the namespace, permissions, configuration); the Deployment and the claim as a server-side dry run
    applied, dry = [], []
    for name in ("files", "files-ro"):
        for f in ("00-namespace.yaml", "10-rbac.yaml", "20-config.yaml"):
            r = kc(a, ["apply", "-f", str(out / name / f)])
            applied.append({"file": f"{name}/{f}", "ok": r.returncode == 0, "said": (r.stdout + r.stderr).strip()[-400:]})
        for f in ("30-state.yaml", "40-deployment.yaml"):
            if (out / name / f).exists():
                r = kc(a, ["apply", "--dry-run=server", "-f", str(out / name / f)])
                dry.append({"file": f"{name}/{f}", "ok": r.returncode == 0, "said": (r.stdout + r.stderr).strip()[-400:]})
    report["2 apply"] = {"applied": applied, "dry run on the server": dry,
                         "held": all(x["ok"] for x in applied + dry)}

    # 3 asked: the API server's own answer, under the service account's token
    sa_kc, ro_kc = out / "sa.kubeconfig", out / "sa-ro.kubeconfig"
    sa_kubeconfig(a, NS, sa_kc)
    sa_kubeconfig(a, NS_RO, ro_kc)
    must = [{"verb": v, "resource": r, "namespace": n or "all", "yes": can_i(a, str(sa_kc), v, r, n), "why": w}
            for v, r, n, w in MUST]
    must_not = [{"verb": v, "resource": r + (f" ({x[0]})" if x else ""), "namespace": n or "all",
                 "yes": can_i(a, str(sa_kc), v, r, n, *x)} for v, r, n, *x in MUST_NOT]
    ro_patch = [{"verb": "patch", "resource": r, "namespace": n or "all", "yes": can_i(a, str(ro_kc), "patch", r, n)}
                for v, r, n, _ in MUST if v == "patch"]
    ro_read = [{"verb": v, "resource": r, "namespace": n or "all", "yes": can_i(a, str(ro_kc), v, r, n)}
               for v, r, n, _ in MUST if v != "patch"]
    secrets_try = kc(a, ["get", "secrets", "-A"], str(sa_kc))
    listing = kc(a, ["auth", "can-i", "--list", "-n", "kube-system"], str(sa_kc)).stdout
    (out / "can-i-list-kube-system.txt").write_text(listing)
    report["3 asked"] = {
        "must (all yes)": must, "must not (all no)": must_not,
        "read only: patch (all no)": ro_patch, "read only: read (all yes)": ro_read,
        "kubectl get secrets -A as the governor": {"exit": secrets_try.returncode,
                                                   "said": secrets_try.stderr.strip()[-300:]},
        "held": all(x["yes"] for x in must) and not any(x["yes"] for x in must_not)
        and not any(x["yes"] for x in ro_patch) and all(x["yes"] for x in ro_read) and secrets_try.returncode != 0}

    # 4 enough: discovery under the service account reads what the admin reads
    disc = {}
    for who, cfg in (("admin", a.kubeconfig), ("governor", str(sa_kc))):
        env = dict(os.environ, KUBECONFIG=cfg)
        subprocess.run([PY, str(ROOT / "tools/discover_v28.py"), "--kubectl", a.kubectl, "--record",
                        str(out / f"facts_{who}.txt"), "--json", str(out / f"discovery_{who}.json")],
                       env=env, capture_output=True, text=True, timeout=600)
        disc[who] = (out / f"facts_{who}.txt").read_text()
    report["4 enough"] = {"facts as admin": len(disc["admin"].splitlines()),
                          "facts as the governor": len(disc["governor"].splitlines()),
                          "held": disc["admin"] == disc["governor"] and len(disc["admin"]) > 0}

    # 5 image: the Dockerfile's tree, omni_wire built in it, the entrypoint run from it as the governor
    tree = out / "image"
    copied = dockerfile_tree(tree)
    b = subprocess.run(["cmake", "-S", str(tree / "src/cpp/v28"), "-B", str(out / "build"), "-DCMAKE_BUILD_TYPE=Release"],
                       capture_output=True, text=True)
    m = subprocess.run(["cmake", "--build", str(out / "build"), "--target", "omni_wire", "omni_discover", "-j4"], capture_output=True,
                       text=True) if b.returncode == 0 else b
    built = (out / "build" / "omni_wire").exists() and (out / "build" / "omni_discover").exists()
    if built:
        (tree / "opt/omni/bin").mkdir(parents=True, exist_ok=True)
        shutil.copy2(out / "build" / "omni_wire", tree / "opt/omni/bin/omni_wire")
        shutil.copy2(out / "build" / "omni_discover", tree / "opt/omni/bin/omni_discover")
    opt = tree / "opt/omni"
    feed = Path(a.feed) if a.feed else out / "emptyfeed"
    feed.mkdir(parents=True, exist_ok=True)
    runs = {}
    for case, restore in (("a dead governor's record that restores", ["true"]),
                          ("a dead governor's record that cannot restore", ["false"])):
        st = out / ("state_" + case.split()[-1])
        reg = st / "switch" / "running"
        reg.mkdir(parents=True)
        mode = out / "mode"
        mode.write_text("WATCH\n")
        dead = subprocess.Popen(["sleep", "0"])
        dead.wait()                                                  # a pid that ran and is gone
        (reg / f"{dead.pid}.json").write_text(json.dumps({
            "name": "omni-v28 governor (test)", "pid": dead.pid, "started": time.time() - 100, "lease": time.time() - 100,
            "stale_s": 60.0, "restore": [restore]}) + "\n")
        env = dict(os.environ, OMNI_ROOT=str(opt), OMNI_FEED=str(feed), OMNI_STATE=str(st), OMNI_MODE_FILE=str(mode),
                   OMNI_KUBECTL=a.kubectl, OMNI_MANAGERS=a.managers, OMNI_ENGINE="cpp", KUBECONFIG=str(sa_kc),
                   OMNI_PARAMS='{"settle_s": 20, "batch_ticks": 2, "batches": 3}', PYTHONDONTWRITEBYTECODE="1")
        env.pop("OMNI_MASTER_OFF", None)
        env.pop("OMNI_REGISTRY", None)
        p = subprocess.Popen(["sh", str(opt / "deploy/v28/entrypoint.sh")], env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, cwd=str(out))
        try:
            said, _ = p.communicate(timeout=40)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            p.terminate()                                            # the governor hands back on SIGTERM
            said, _ = p.communicate(timeout=60)
            rc = "ran until stopped (SIGTERM)"
        runs[case] = {"exit": rc, "said": said.strip().splitlines()[-6:], "record left": sorted(x.name for x in reg.iterdir()),
                      "decisions": len((st / "gov" / "decisions.jsonl").read_text().splitlines())
                      if (st / "gov" / "decisions.jsonl").exists() else None,
                      "writes": len((st / "gov" / "writes.jsonl").read_text().splitlines())
                      if (st / "gov" / "writes.jsonl").exists() else None}
    ok_run, bad_run = runs["a dead governor's record that restores"], runs["a dead governor's record that cannot restore"]
    report["5 image"] = {"copied by the Dockerfile": copied, "omni_wire built in the tree": built,
                         "build said": (m.stdout + m.stderr).strip().splitlines()[-2:], "entrypoint": runs,
                         "held": built and ok_run["exit"] == "ran until stopped (SIGTERM)" and not ok_run["record left"]
                         and ok_run["writes"] == 0 and bad_run["exit"] == 1 and bad_run["record left"] != []}

    report["all held"] = all(v.get("held") for v in report.values() if isinstance(v, dict) and "held" in v)
    (out / "INSTALL_TEST.json").write_text(json.dumps(report, indent=1) + "\n")
    summary = {k: v.get("held") for k, v in report.items() if isinstance(v, dict) and "held" in v}
    print(json.dumps({**summary, "all held": report["all held"]}))
    return 0 if report["all held"] else 1


def clean(a):
    """6: every object the test made, deleted (the namespaces take their own objects with them), then asked for again."""
    out = Path(a.out)
    said = []
    for name in ("files", "files-ro"):
        for f in ("20-config.yaml", "10-rbac.yaml", "00-namespace.yaml"):
            r = kc(a, ["delete", "--ignore-not-found", "--wait=true", "--timeout=120s", "-f", str(out / name / f)])
            said.append({"file": f"{name}/{f}", "exit": r.returncode})
    left = []
    for name in ("files", "files-ro"):
        for f in ("00-namespace.yaml", "10-rbac.yaml", "20-config.yaml"):
            r = kc(a, ["get", "--ignore-not-found", "-o", "name", "-f", str(out / name / f)])
            left += [x for x in r.stdout.split() if x]
    rep = json.loads((out / "INSTALL_TEST.json").read_text())
    rep["6 clean"] = {"deleted": said, "left": left, "held": not left and all(x["exit"] == 0 for x in said)}
    rep["all held"] = all(v.get("held") for v in rep.values() if isinstance(v, dict) and "held" in v)
    (out / "INSTALL_TEST.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({"6 clean": rep["6 clean"]["held"], "left": left, "all held": rep["all held"]}))
    return 0 if rep["6 clean"]["held"] else 1


if __name__ == "__main__":
    rc = main()
    sys.exit(rc)
