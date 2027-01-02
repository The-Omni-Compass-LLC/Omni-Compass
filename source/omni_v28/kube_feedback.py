# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Kubernetes actuator transport for the isolated feedback qualifier.

An externally approved, schema-backed capability registry is required. The
adapter discovers the live field and uses an API-server atomic JSON Patch
test/write, not a read-then-unconditional-write. Any resourceVersion change
between write and rollback (including status changes) conservatively stops
the campaign. A human/operator must then resolve outstanding ownership.
"""
from dataclasses import dataclass
import json
import subprocess
from omni_v28.feedback_wiring import Capability

@dataclass(frozen=True)
class Binding:
    capability: Capability
    kind: str
    name: str
    namespace: str
    pointer: str

def at(obj,pointer):
    if not isinstance(pointer,str) or not pointer.startswith("/spec/"):
        raise ValueError("only explicitly approved spec fields")
    for item in pointer[1:].split("/"):
        item=item.replace("~1","/").replace("~0","~")
        obj=obj[int(item)] if isinstance(obj,list) else obj[item]
    return obj

class KubeNumericInterface:
    def __init__(self,bindings,*,kubectl="kubectl",context,isolated_namespace,run=subprocess.run):
        if not context or not isolated_namespace:
            raise ValueError("explicit isolated namespace/context required")
        self.bindings={b.capability.identity:b for b in bindings}
        if len(self.bindings)!=len(bindings):
            raise ValueError("duplicate identity")
        targets=[(b.kind,b.name,b.pointer) for b in bindings]
        if len(set(targets))!=len(targets):
            raise ValueError("duplicate target")
        for b in bindings:
            if b.namespace!=isolated_namespace or not b.pointer.startswith("/spec/"):
                raise ValueError("binding outside isolated namespace/spec")
        self.prefix=[kubectl,"--context",context,"-n",isolated_namespace]
        self.run=run
        self.versions={}
    def _get(self,b):
        r=self.run(self.prefix+["get",b.kind,b.name,"-o","json"],capture_output=True,text=True,check=True,timeout=20)
        return json.loads(r.stdout)
    def capabilities(self):
        # Unavailable fields are not falsely reported as active. Stop and expose
        # discovery failure instead of mutating an unknown target.
        result=[]
        for b in self.bindings.values():
            self.read(b.capability.identity)
            result.append(b.capability)
        return result
    def read(self,identity):
        b=self.bindings[identity]
        o=self._get(b)
        val=at(o,b.pointer)
        if isinstance(val,bool) or not isinstance(val,(int,float)):
            raise ValueError("not a numeric scalar")
        version=o["metadata"]["resourceVersion"]
        self.versions.setdefault(identity,version)
        return val
    def compare_and_set(self,identity,expected,value):
        b=self.bindings[identity]
        c=b.capability
        if not c.reversible or not c.lower<=value<=c.upper:
            return False
        o=self._get(b)
        version=o["metadata"]["resourceVersion"]
        if version!=self.versions.get(identity) or at(o,b.pointer)!=expected:
            return False
        patch=[{"op":"test","path":"/metadata/resourceVersion","value":version},
               {"op":"test","path":b.pointer,"value":expected},
               {"op":"replace","path":b.pointer,"value":value}]
        cmd=self.prefix+["patch",b.kind,b.name,"--type=json","-p",json.dumps(patch),"-o","json"]
        r=self.run(cmd,capture_output=True,text=True,check=False,timeout=20)
        if r.returncode!=0:
            return False
        changed=json.loads(r.stdout)
        if at(changed,b.pointer)!=value:
            # API accepted but the requested field did not land; caller must stop.
            return False
        self.versions[identity]=changed["metadata"]["resourceVersion"]
        return True
