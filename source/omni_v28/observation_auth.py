# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Independent reference/controlled observation signatures.

Public verification keys, not signing secrets, are held by the supervisor.
An authentic signer can still lie: physical provenance requires separate
qualification. This binds role, data, epoch, settings, scope and freshness.
"""
from dataclasses import dataclass,asdict
import copy,math
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from omni_v28.collective_organism import Frame,canonical,Refused,valid_value,sha

@dataclass(frozen=True)
class SignedObservation:
    role: str
    observed_at: float
    initial: dict
    frame: Frame
    challenge: str
    signature: str

def payload(role,observed_at,initial,frame,challenge):
    return ("omni-observation:v2:"+canonical({"role":role,"challenge":challenge,"observed_at":observed_at,"initial":initial,"frame":asdict(frame)})).encode()

def attest(private,role,observed_at,initial,frame,*,challenge):
    if not isinstance(private,Ed25519PrivateKey) or role not in {"native_reference","controlled"} or not valid_value(observed_at) or not sha(challenge):raise Refused("invalid observation signer")
    initial,frame=copy.deepcopy((initial,frame))
    return SignedObservation(role,observed_at,initial,frame,challenge,private.sign(payload(role,observed_at,initial,frame,challenge)).hex())

def verify(public,observation,role,now,max_age,challenge):
    if not isinstance(public,Ed25519PublicKey) or not isinstance(observation,SignedObservation) or not valid_value(now) or not valid_value(max_age) or not 0<max_age<=60:raise Refused("invalid observation trust contract")
    o=copy.deepcopy(observation)
    if not sha(challenge) or o.challenge!=challenge or o.role!=role or not valid_value(o.observed_at) or not 0<=now-o.observed_at<=max_age:raise Refused("wrong role or stale observation")
    try:public.verify(bytes.fromhex(o.signature),payload(o.role,o.observed_at,o.initial,o.frame,o.challenge))
    except (InvalidSignature,ValueError,TypeError):raise Refused("invalid observation signature") from None
    return o.initial,o.frame
