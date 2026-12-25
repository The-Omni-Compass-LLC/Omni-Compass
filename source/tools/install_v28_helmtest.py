# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The omni-v28 Helm chart: the same objects as the safe installer's files, whatever its values; installed and removed.

  python3 tools/install_v28_helmtest.py --helm PATH/helm --out DIR [--kubectl PATH --kubeconfig ADMIN]
                                        [--managers hpa,keda,kueue,karpenter,scheduler-plugins]

1 lint      helm lint, with an image set
2 same      helm template for each of: governing with a volume claim, read only, the records in the pod (emptydir);
            each rendering must hold exactly the objects tools/install_v28.py writes as files with the same choices
            (the Namespace aside: helm makes it with --create-namespace), field for field
3 required  without an image the chart refuses to render
4 live      (with --kubectl) helm install into its own namespace on a live cluster; the API server is asked under the
            chart's service account (patch a pod scaler: yes; read a Secret: no); helm uninstall; every object it made
            is asked for again: none is left
Writes DIR/HELM_TEST.json. PyYAML reads the renderings (a test's need, not the chart's).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
NS = "omni-helm"


def load(text):
    return [d for d in yaml.safe_load_all(text) if d]


def key(o):
    m = o["metadata"]
    return (o["kind"], m.get("namespace", ""), m["name"])


def plain(a, out, extra):
    subprocess.run([PY, str(ROOT / "tools/install_v28.py"), "--managers", a.managers, "--image", "omni-v28:test",
                    "--out", str(out), "--namespace", NS, "--prometheus", "http://prom.example:9090", *extra],
                   check=True, capture_output=True)
    objs = []
    for f in sorted(out.glob("*.yaml")):
        objs += [o for o in load(f.read_text()) if o["kind"] != "Namespace"]
    return {key(o): o for o in objs}


def render(a, chart, sets):
    r = subprocess.run([a.helm, "template", "omni", str(chart), "--namespace", NS,
                        *sum((["--set", s] for s in sets), [])], capture_output=True, text=True)
    return r, ({key(o): o for o in load(r.stdout)} if r.returncode == 0 else {})


def kc(a, args):
    return subprocess.run([a.kubectl, *args], env=dict(os.environ, KUBECONFIG=a.kubeconfig), capture_output=True,
                          text=True, timeout=180)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--helm", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--managers", default="hpa,keda,kueue,karpenter,scheduler-plugins")
    ap.add_argument("--kubectl", default="")
    ap.add_argument("--kubeconfig", default="")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    chart = out / "chart"
    subprocess.run([PY, str(ROOT / "tools/install_v28.py"), "--managers", a.managers, "--image", "omni-v28:test",
                    "--out", str(out / "unused"), "--prometheus", "http://prom.example:9090", "--helm", str(chart)],
                   check=True, capture_output=True)
    ver = subprocess.run([a.helm, "version", "--short"], capture_output=True, text=True).stdout.strip()
    report = {"helm": ver, "managers": a.managers}

    lint = subprocess.run([a.helm, "lint", str(chart), "--set", "image=omni-v28:test"], capture_output=True, text=True)
    report["1 lint"] = {"exit": lint.returncode, "said": lint.stdout.strip().splitlines()[-3:], "held": lint.returncode == 0}

    cases = {"governing, volume claim": ([], ["image=omni-v28:test", "prometheus=http://prom.example:9090"]),
             "read only": (["--read-only"], ["image=omni-v28:test", "prometheus=http://prom.example:9090",
                                             "readOnly=true"]),
             "records in the pod": (["--state", "emptydir"], ["image=omni-v28:test",
                                                             "prometheus=http://prom.example:9090", "state=emptydir"]),
             "python engine": (["--engine", "python"], ["image=omni-v28:test", "prometheus=http://prom.example:9090",
                                                        "engine=python"])}
    same = {}
    for name, (extra, sets) in cases.items():
        want = plain(a, out / ("plain-" + name.replace(" ", "-").replace(",", "")), extra)
        r, got = render(a, chart, sets)
        diff = sorted(set(want) ^ set(got))
        unequal = [list(k) for k in sorted(set(want) & set(got)) if want[k] != got[k]]
        same[name] = {"objects": len(got), "only on one side": [list(k) for k in diff], "differ": unequal,
                      "held": r.returncode == 0 and not diff and not unequal and len(got) > 0}
    report["2 same"] = {**same, "held": all(v["held"] for v in same.values())}

    r = subprocess.run([a.helm, "template", "omni", str(chart), "--namespace", NS], capture_output=True, text=True)
    report["3 required"] = {"exit": r.returncode, "said": r.stderr.strip()[-200:], "held": r.returncode != 0
                            and "set image" in r.stderr}

    if a.kubectl:
        inst = subprocess.run([a.helm, "install", "omni", str(chart), "--namespace", NS, "--create-namespace",
                               "--set", "image=omni-v28:test", "--set", "state=emptydir", "--wait=false"],
                              env=dict(os.environ, KUBECONFIG=a.kubeconfig), capture_output=True, text=True, timeout=180)
        made = subprocess.run([a.helm, "get", "manifest", "omni", "--namespace", NS],
                              env=dict(os.environ, KUBECONFIG=a.kubeconfig), capture_output=True, text=True).stdout
        objs = load(made)
        (out / "installed.yaml").write_text(made)
        tok = kc(a, ["-n", NS, "create", "token", "omni-v28", "--duration", "1h"]).stdout.strip()
        # a kubeconfig holding only the chart's token: kubectl --token on top of the admin's file would still present
        # the admin's client certificate, and the API server would answer for the admin
        cfg = json.loads(kc(a, ["config", "view", "--raw", "--minify", "-o", "json"]).stdout)
        cluster = cfg["clusters"][0]
        sa_kc = out / "chart-sa.kubeconfig"
        sa_kc.write_text(json.dumps({"apiVersion": "v1", "kind": "Config", "clusters": [cluster],
                                     "users": [{"name": "omni-v28", "user": {"token": tok}}],
                                     "contexts": [{"name": "sa", "context": {"cluster": cluster["name"],
                                                                             "user": "omni-v28"}}],
                                     "current-context": "sa"}) + "\n")
        sa_kc.chmod(0o600)
        asks = {}
        for verb, res, ns, want in (("patch", "horizontalpodautoscalers.autoscaling", "boutique-001", "yes"),
                                    ("patch", "nodepools.karpenter.sh", None, "yes"),
                                    ("get", "secrets", "kube-system", "no"), ("list", "secrets", None, "no"),
                                    ("list", "configmaps", None, "no"), ("delete", "horizontalpodautoscalers.autoscaling",
                                                                         "boutique-001", "no")):
            r = subprocess.run([a.kubectl, "auth", "can-i", verb, res] + (["-n", ns] if ns else ["-A"]),
                               env=dict(os.environ, KUBECONFIG=str(sa_kc)), capture_output=True, text=True, timeout=60)
            asks[f"{verb} {res} in {ns or 'all'}"] = {"answer": r.stdout.strip(), "want": want}
        un = subprocess.run([a.helm, "uninstall", "omni", "--namespace", NS, "--wait", "--timeout", "120s"],
                            env=dict(os.environ, KUBECONFIG=a.kubeconfig), capture_output=True, text=True, timeout=200)
        left = []
        for o in objs:
            args = ["get", o["kind"].lower(), o["metadata"]["name"], "--ignore-not-found", "-o", "name"]
            if o["metadata"].get("namespace"):
                args += ["-n", o["metadata"]["namespace"]]
            left += [x for x in kc(a, args).stdout.split() if x]
        kc(a, ["delete", "namespace", NS, "--ignore-not-found", "--wait=true", "--timeout=120s"])
        report["4 live"] = {"install exit": inst.returncode, "install said": (inst.stdout + inst.stderr).strip()[-300:],
                            "objects made": [list(key(o)) for o in objs], "asked": asks,
                            "uninstall exit": un.returncode, "left after uninstall": left,
                            "held": inst.returncode == 0 and un.returncode == 0 and not left and len(objs) > 0
                            and all(v["answer"] == v["want"] for v in asks.values())}

    report["all held"] = all(v["held"] for v in report.values() if isinstance(v, dict) and "held" in v)
    (out / "HELM_TEST.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: (v["held"] if isinstance(v, dict) and "held" in v else v) for k, v in report.items()}))
    return 0 if report["all held"] else 1


if __name__ == "__main__":
    sys.exit(main())
