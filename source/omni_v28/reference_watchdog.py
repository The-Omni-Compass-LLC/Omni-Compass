# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
"""Independent reference-store watchdog with parent-death fencing.

A pipe is held open by the supervising process. EOF means the parent closed
or crashed, so the child stops and restores the reference authority. The
heartbeat is monotonic and process-specific. Not an external actuator watchdog.
"""
import argparse,os,pathlib,select,subprocess,sys,time,tempfile,json,math
from omni_v28.group_transport import AtomicSettings,Refused

def serve(db,heartbeat,interval,nonce):
    store=AtomicSettings(db)
    heartbeat=pathlib.Path(heartbeat)
    try:
        while True:
            store.snapshot()
            tmp=heartbeat.with_suffix(".tmp")
            tmp.write_text(json.dumps({"nonce":nonce,"pid":os.getpid(),"monotonic":time.monotonic()}))
            os.replace(tmp,heartbeat)
            readable,_,_=select.select([sys.stdin.buffer],[],[],interval)
            if readable:
                # Neither command execution nor parent data is accepted. Any
                # input/EOF revokes the reference authority.
                store.stop()
                break
    finally:store.close()

class ReferenceWatchdog:
    def __init__(self,db,interval=.05):
        if not isinstance(interval,(int,float)) or not math.isfinite(interval) or not .01<=interval<=1:raise ValueError("invalid watchdog interval")
        import secrets
        self.nonce=secrets.token_hex(16);self.interval=interval
        self.tmp=tempfile.TemporaryDirectory();self.heartbeat=pathlib.Path(self.tmp.name)/"heartbeat.json"
        self.process=subprocess.Popen([sys.executable,"-m","omni_v28.reference_watchdog",str(db),str(self.heartbeat),str(interval),self.nonce],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        deadline=time.monotonic()+5
        while not self.alive() and time.monotonic()<deadline:
            if self.process.poll() is not None:break
            time.sleep(.01)
        if not self.alive():
            self.close();raise Refused("independent watchdog did not establish heartbeat")
    def alive(self):
        if self.process.poll() is not None:return False
        try:
            h=json.loads(self.heartbeat.read_text());age=time.monotonic()-h["monotonic"]
            return h["nonce"]==self.nonce and h["pid"]==self.process.pid and 0<=age<=max(.25,4*self.interval)
        except (OSError,ValueError,KeyError,TypeError):return False
    def close(self):
        if self.process.stdin and not self.process.stdin.closed:self.process.stdin.close()
        try:self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            # Do not assert a restoration that was not verified. The caller
            # must inspect the authority store/recover it explicitly.
            self.process.terminate();self.process.wait(timeout=5)
            raise Refused("watchdog failed to finish")
        finally:self.tmp.cleanup()
        if self.process.returncode!=0:raise Refused("watchdog exited without clean revocation")
    def __enter__(self):return self
    def __exit__(self,*args):self.close()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("db");p.add_argument("heartbeat");p.add_argument("interval",type=float);p.add_argument("nonce")
    a=p.parse_args();serve(a.db,a.heartbeat,a.interval,a.nonce)
