# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Independent evaluator attestation boundary. The old two-column feed cannot issue this.
No key or release credential is supplied by this module. An authorized evaluator
must independently verify the raw receipts before attesting, not merely hash a report.
"""
import hashlib,hmac,json,math,re,time
from pathlib import Path
from omni_v28.guard import mac

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def verified_engine_digest(root):
    """Refuse an unsealed checkout and bind evidence to the exact engine."""
    root=Path(root)
    rec=json.loads((root/"OMNI_V28.json").read_text())
    files=rec["files"]
    if "omni_v28/commission_evidence.py" not in files:
        raise ValueError("commission evidence implementation is not in the release seal")
    for name,h in files.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=h:
            raise ValueError("engine file differs from release seal: "+name)
    d=hashlib.sha256("".join(f"{h}  {n}\n" for n,h in sorted(files.items())).encode()).hexdigest()
    if d!=rec["digest"]:
        raise ValueError("engine seal digest differs")
    return d


def verify(report,key,cluster,tables,now=None,*,engine_digest):
    """Return qualified individually deployable controls, digest and expiry.
    No old/unauthenticated diagnostic report or joint-only candidate is eligible.
    This validates a signed evaluator attestation, NOT the physical truth of inputs.
    """
    now=time.time() if now is None else now
    if not isinstance(report,dict) or set(report)!={"attestation","mac"}:
        raise ValueError("independent commission attestation required")
    a=report["attestation"]
    if not isinstance(a,dict) or not hmac.compare_digest(mac(key,"omni-commission:v2:"+canonical(a)),str(report["mac"])):
        raise ValueError("commission attestation signature invalid")
    if a.get("version")!=2 or a.get("cluster")!=cluster or a.get("tables_sha256")!=tables or a.get("status")!="qualified":
        raise ValueError("wrong scope or incomplete qualification")
    issued,expiry=a.get("issued"),a.get("expires")
    if type(issued) not in (int,float) or type(expiry) not in (int,float) or not all(map(math.isfinite,(issued,expiry))) or not issued<=now<expiry<=issued+86400:
        raise ValueError("qualification expired or invalid clock")
    for k in ("engine_sha256","replay_sha256","entitlement_sha256","raw_receipts_sha256","policy_sha256","realization_sha256"):
        if not isinstance(a.get(k),str) or not re.fullmatch(r"[0-9a-f]{64}",a[k]):
            raise ValueError("missing qualification digest: "+k)
    if a["engine_sha256"]!=engine_digest:
        raise ValueError("qualification belongs to another engine")
    if a.get("native_restored") is not True or a.get("matched_resources") is not True or a.get("correct_work_verified") is not True:
        raise ValueError("qualification protections not attested")
    controls=a.get("controls")
    if not isinstance(controls,list):raise ValueError("missing controls")
    ids=set()
    for c in controls:
        if not isinstance(c,dict) or c.get("mode")!="individual" or c.get("qualified") is not True:
            raise ValueError("joint or unqualified control cannot be flattened")
        k=c.get("id")
        if not isinstance(k,str) or not k or k in ids or not isinstance(c.get("receipt_sha256"),str) or not re.fullmatch(r"[0-9a-f]{64}",c["receipt_sha256"]):
            raise ValueError("duplicate control or missing receipt")
        ids.add(k)
    return ids,digest(report),expiry
