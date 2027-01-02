# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Conservative JSON Schema numeric-leaf discovery extension.
An authoritative schema must explicitly attest unit, owner, reversibility and
probe step. These annotations are transport/provider contracts, NOT permission.
Unresolved $ref/union/array paths remain unqualified rather than guessed.
"""
from commission import Control, digest, finite
import math

def discover(instance,schema,*,resource_identity,schema_origin):
    if not all(isinstance(v,str) and v.strip() for v in (resource_identity,schema_origin)):
        raise ValueError("stable resource and schema origin required")
    source=schema_origin+"#sha256="+digest(schema)
    records=[];controls=[];live={}
    def walk(x,s,path,blocked=None):
        if not isinstance(s,dict): s={}
        if s.get("readOnly") is True:blocked="read_only"
        if any(k in s for k in ("$ref","allOf","anyOf","oneOf","not","if","patternProperties","dependentSchemas","unevaluatedProperties")):blocked="unsupported_schema_composition"
        if isinstance(x,dict):
            props=s.get("properties",{})
            if not isinstance(props,dict):props={}
            for k,v in sorted(x.items()):
                walk(v,props.get(k,{}),path+"/"+k.replace("~","~0").replace("/","~1"),blocked)
            return
        identity=resource_identity+path
        if isinstance(x,list):
            records.append({"id":identity,"status":"array_not_expanded"});return
        if not finite(x):
            records.append({"id":identity,"status":"non_numeric_or_nonfinite"});return
        live[identity]=x
        why=blocked
        if why is None:
            if s.get("type") not in ("integer","number") or (s.get("type")=="integer" and type(x)!=int):why="schema_type_unqualified"
            elif any(k in s for k in ("enum","const","exclusiveMinimum","exclusiveMaximum")):why="unsupported_numeric_constraint"
            elif not all(finite(s.get(k)) for k in ("minimum","maximum","x-omni-probe-step")):why="missing_bounds_or_step"
            elif s.get("x-omni-reversible") is not True or not all(isinstance(s.get(k),str) and s[k].strip() for k in ("x-omni-unit","x-omni-owner")):why="missing_semantic_attestation"
            else:
                lo,hi,step=s["minimum"],s["maximum"],s["x-omni-probe-step"]
                multiple=s.get("multipleOf")
                if not lo<=x<=hi or not 0<step<=hi-lo:why="out_of_domain"
                elif s["type"]=="integer" and any(int(a)!=a for a in (lo,hi,step)):why="nonintegral_integer_domain"
                elif multiple is not None and (not finite(multiple) or multiple<=0 or any(not math.isclose(a/multiple,round(a/multiple),abs_tol=1e-10,rel_tol=0) for a in (x,step))):why="unsupported_multiple"
                else:
                    controls.append(Control(identity,identity,s["x-omni-unit"],lo,hi,step,source,s["x-omni-owner"]))
        records.append({"id":identity,"status":why or "schema_eligible_not_authorized"})
    walk(instance,schema,"")
    return live,controls,records
