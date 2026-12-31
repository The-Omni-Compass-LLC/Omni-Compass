# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
import socket,subprocess,os,time,json,pathlib
BIN=str(pathlib.Path(os.environ['OMNI_RESP_BINARY']).resolve())
def enc(*args):
 args=[str(a).encode() for a in args];return b'*%d\r\n'%len(args)+b''.join(b'$%d\r\n'%len(a)+a+b'\r\n' for a in args)
class Conn:
 def __init__(self,port):
  self.s=socket.create_connection(('127.0.0.1',port),timeout=3);self.f=self.s.makefile('rb')
 def read(self):
  l=self.f.readline();t,x=l[:1],l[1:-2]
  if t==b'+':return x.decode()
  if t==b'-':raise RuntimeError(x.decode())
  if t==b':':return int(x)
  if t==b'$':
   n=int(x)
   if n==-1:return None
   v=self.f.read(n);self.f.read(2);return v.decode(errors='replace')
  if t==b'*':return [self.read() for _ in range(int(x))]
  raise RuntimeError(repr(l))
 def cmd(self,*a):self.s.sendall(enc(*a));return self.read()
 def close(self):self.f.close();self.s.close()
# The harness's own start-up settings (native for every arm); a restart wire overrides one of them or adds one.
HARNESS={'bind':'127.0.0.1','proactor_threads':'2','maxmemory':'768mb','force_epoll':'true','dbfilename':''}
def start(port,extra=None):
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',port))
 d=pathlib.Path(f'data_{port}').resolve();d.mkdir(exist_ok=True)
 log=open(f'process_{port}_{time.time_ns()}.log','w')
 args=dict(HARNESS);args.update({'port':str(port),'dir':str(d)});args.update(extra or {})
 p=subprocess.Popen([BIN]+[f'--{k}={v}' for k,v in args.items()]+['--logtostderr'],stdout=log,stderr=log)
 for _ in range(100):
  if p.poll() is not None: raise RuntimeError(f'exit {p.returncode}; see process log')
  try:
   c=Conn(port);c.cmd('PING'); info=c.cmd('INFO','SERVER');c.close()
   if f'process_id:{p.pid}\r\n' not in info: raise RuntimeError('not owned server')
   return p,log
  except (OSError,RuntimeError):time.sleep(.1)
 p.terminate();p.wait(timeout=5);raise RuntimeError('start timeout')
