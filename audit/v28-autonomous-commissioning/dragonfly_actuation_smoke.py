# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Disposable single-process RESP transport smoke ONLY.
Constrained discovery policy: documented boolean pipeline response flushing.
No named parameter allowlist, no resource envelope change, no performance score.
RESP has no general atomic configuration CAS; NOT a commission() transport.
"""
import hashlib,json,pathlib,re,socket,subprocess,tempfile,time,sys
from dragonfly_inventory import command

def run(binary):
    binary=pathlib.Path(binary).resolve()
    h=subprocess.run([str(binary),'--helpfull'],capture_output=True,text=True,timeout=20)
    help_text=h.stdout+'\n'+h.stderr
    docs={}
    for m in re.finditer(r'^\s*--([\w.\-]+)\s+\(((?:(?!\n\s*--).)*?)\);\s*default:\s*(true|false);',help_text,re.M|re.S):
        desc=' '.join(m[2].split())
        # Only the vendor's documented reply flushing behavior, not generic
        # word matching for security, capacity, persistence, or data ownership.
        if re.fullmatch(r'if true will flush pipeline response after each pipeline squashing',desc,re.I):
            docs[m[1]]=desc
    with tempfile.TemporaryDirectory() as tmp:
        with socket.socket() as pick:
            pick.bind(('127.0.0.1',0));port=pick.getsockname()[1]
        with open(pathlib.Path(tmp)/'server.log','wb') as log:
            p=subprocess.Popen([str(binary),'--bind=127.0.0.1',f'--port={port}','--proactor_threads=2','--maxmemory=768mb','--force_epoll=true','--dbfilename=',f'--dir={tmp}','--logtostderr'],stdout=log,stderr=log)
            try:
                for _ in range(100):
                    if p.poll() is not None:raise RuntimeError("server exited")
                    try:
                        s=socket.create_connection(('127.0.0.1',port),timeout=1);break
                    except OSError:time.sleep(.1)
                else:raise RuntimeError("startup timeout")
                with s,s.makefile('rb') as f:
                    def cmd(*a):return command(s,f,*a)
                    if f'process_id:{p.pid}\r\n' not in cmd('INFO','SERVER'):raise RuntimeError("wrong process")
                    def config():
                        r=cmd('CONFIG','GET','*')
                        if len(r)%2 or len(set(r[::2]))!=len(r)//2:raise RuntimeError("bad config inventory")
                        return dict(zip(r[::2],r[1::2]))
                    initial=config()
                    candidates=[k for k in sorted(docs) if initial.get(k) in ('true','false')]
                    # Do not broadcast an arbitrary write if policy matches multiple controls.
                    if len(candidates)!=1:return {"scope":"transport_smoke","status":"abstain_ambiguous_or_absent","candidates":candidates,"writes":0}
                    k=candidates[0];native=initial[k];alt='true' if native=='false' else 'false'
                    expected={f'omni-commission:{i}':f'verified:{i}' for i in range(32)}
                    for key,val in expected.items():
                        if cmd('SET',key,val)!='OK':raise RuntimeError("fixture setup failed")
                    def verify():
                        actual={key:cmd('GET',key) for key in expected}
                        if actual!=expected:raise RuntimeError("correctness mismatch")
                        return len(actual)
                    a=verify()
                    if config()!=initial:raise RuntimeError("unexpected configuration drift before test")
                    if cmd('CONFIG','SET',k,alt)!='OK':raise RuntimeError("write failed")
                    changed=initial|{k:alt}
                    try:
                        if config()!=changed:raise RuntimeError("unexpected configuration after trial write")
                        b=verify()
                    finally:
                        if config()!=changed:raise RuntimeError("state changed or unknown; do not overwrite; destroy disposable instance")
                        if cmd('CONFIG','SET',k,native)!='OK' or config()!=initial:raise RuntimeError("native restoration not verified")
                    z=verify()
                    return {"scope":"real local transport smoke, not autonomous core or gain benchmark","status":"write_readback_restore_verified","field_discovered":k,"documentation":docs[k],"native":native,"trial":alt,"restored":native,"correct_readbacks":[a,b,z],"unchanged_other_enumerated_config":True,"writes":2,"resource_entitlement_change":False,"binary_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),"atomic_cas":False,"performance_claim":False}
            finally:
                if p.poll() is None:p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),indent=2,sort_keys=True))
