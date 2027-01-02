# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Actual local process discovery only. No CONFIG SET, no workload benchmark.
Supply your own legally obtained Dragonfly binary. No vendor binary included.
"""
import hashlib,json,pathlib,re,socket,subprocess,tempfile,time,sys

def command(sock,stream,*args):
    a=[x.encode() for x in args]
    sock.sendall(b'*%d\r\n'%len(a)+b''.join(b'$%d\r\n'%len(x)+x+b'\r\n' for x in a))
    def read():
        line=stream.readline()
        if not line.endswith(b'\r\n'):raise RuntimeError("truncated response")
        t,x=line[:1],line[1:-2]
        if t==b'+':return x.decode()
        if t==b'-':raise RuntimeError(x.decode())
        if t==b':':return int(x)
        if t==b'*':return [read() for _ in range(int(x))]
        if t==b'$':
            n=int(x)
            if n==-1:return None
            data=stream.read(n)
            if len(data)!=n or stream.read(2)!=b'\r\n':raise RuntimeError("invalid bulk")
            return data.decode()
        raise RuntimeError("unknown response")
    return read()

def run(binary):
    binary=pathlib.Path(binary).resolve()
    help_=subprocess.run([str(binary),'--helpfull'],capture_output=True,text=True,timeout=20)
    help_text=re.sub(r'\x1b\[[0-9;]*m','',help_.stdout+'\n'+help_.stderr)
    flags=set(re.findall(r'^\s*--([\w.\-]+)\s+\(',help_text,re.M))
    if not flags:raise RuntimeError("help discovery unavailable")
    with tempfile.TemporaryDirectory() as tmp:
        with socket.socket() as pick:
            pick.bind(('127.0.0.1',0));port=pick.getsockname()[1]
        with open(pathlib.Path(tmp)/'server.log','wb') as log:
            p=subprocess.Popen([str(binary),'--bind=127.0.0.1',f'--port={port}','--proactor_threads=2','--maxmemory=768mb','--force_epoll=true','--dbfilename=',f'--dir={tmp}','--logtostderr'],stdout=log,stderr=log)
            try:
                for _ in range(100):
                    if p.poll() is not None:raise RuntimeError("server exited")
                    try:
                        with socket.create_connection(('127.0.0.1',port),timeout=1) as s, s.makefile('rb') as f:
                            info=command(s,f,'INFO','SERVER')
                            if f'process_id:{p.pid}\r\n' not in info:raise RuntimeError("not owned server")
                            raw=command(s,f,'CONFIG','GET','*')
                        break
                    except OSError:time.sleep(.1)
                else:raise RuntimeError("startup timeout")
                if len(raw)%2 or len(set(raw[::2]))!=len(raw)//2:raise RuntimeError("malformed inventory")
                live=set(raw[::2]);both=flags&live
                # Names only: do not export config values, credentials, or other secrets.
                rows=[{"id":k,"status":"observed_help_match_no_authority" if k in both else "observed_no_help_match" if k in live else "help_only_not_live_enumerated"} for k in sorted(flags|live)]
                return {"scope":"live_local_discovery_only","binary_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),"help_sha256":hashlib.sha256(help_text.encode()).hexdigest(),"live_count":len(live),"help_count":len(flags),"intersection":len(both),"live_only":len(live-flags),"help_only":len(flags-live),"authorized_writes":0,"qualified_controls":0,"rows":rows}
            finally:
                if p.poll() is None:p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),indent=2,sort_keys=True))
