# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; see LICENSE, NOTICE and DISCLOSURES.md.
"""Transactional REFERENCE actuator. Only controls stored in this database.
It makes no claim of transactionality for external Kubernetes/GPU/RESP systems.
All writers must go through this service; filesystem bypass is outside its trust model.
"""
import json, sqlite3, time, secrets, math
from contextlib import contextmanager
from pathlib import Path

def encode(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def valid_value(x):return type(x) in (int,float) and math.isfinite(x)

class Refused(RuntimeError):pass

class AtomicSettings:
    def __init__(self,path,native=None,clock=time.monotonic,boot_id=None):
        self.db=sqlite3.connect(str(path),isolation_level=None,timeout=5)
        self.clock=clock
        self.boot_id=boot_id or Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        if not self.boot_id:raise ValueError("boot identity required")
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1), rev INTEGER NOT NULL,
            vals TEXT NOT NULL, stopped INTEGER NOT NULL, token TEXT, expiry REAL, baseline TEXT, boot TEXT);
            CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY, event TEXT NOT NULL, revision INTEGER NOT NULL, detail TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS runtime_replay(scope TEXT NOT NULL, replay TEXT NOT NULL, PRIMARY KEY(scope,replay));
            CREATE TABLE IF NOT EXISTS work_history(scope TEXT NOT NULL, item TEXT NOT NULL, status TEXT NOT NULL, PRIMARY KEY(scope,item));
            CREATE TABLE IF NOT EXISTS lease_pending(token TEXT PRIMARY KEY, revision INTEGER NOT NULL, challenge TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS lease_clock(id INTEGER PRIMARY KEY CHECK(id=1), last REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS lease_feedback(token TEXT NOT NULL, revision INTEGER NOT NULL, challenge TEXT NOT NULL UNIQUE, evidence TEXT NOT NULL UNIQUE, PRIMARY KEY(token,revision));""")
        with self.tx():
            if not self.db.execute("SELECT 1 FROM state WHERE id=1").fetchone():
                if not isinstance(native,dict) or not native or not all(isinstance(k,str) and k and valid_value(v) for k,v in native.items()):raise ValueError("finite native settings required")
                self.db.execute("INSERT INTO state VALUES(1,0,?,0,NULL,NULL,NULL,NULL)",(encode(native),))
                self.log("initialized",0,{"native":native})
    @contextmanager
    def tx(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
    def log(self,event,rev,detail):
        self.db.execute("INSERT INTO audit(event,revision,detail) VALUES(?,?,?)",(event,rev,encode(detail)))
    def row(self):
        rev,v,stop,token,expiry,base=self.db.execute("SELECT rev,vals,stopped,token,expiry,baseline FROM state WHERE id=1").fetchone()
        return rev,json.loads(v),bool(stop),token,expiry,None if base is None else json.loads(base)
    def _recover(self):
        rev,v,stop,token,expiry,base=self.row()
        boot=self.db.execute("SELECT boot FROM state WHERE id=1").fetchone()[0]
        now=self.clock()
        last=self.db.execute("SELECT last FROM lease_clock WHERE id=1").fetchone()
        if token is not None and (stop or boot!=self.boot_id or not valid_value(now) or not valid_value(expiry) or now>=expiry or last is None or now<last[0]):
            self.db.execute("UPDATE state SET rev=?,vals=?,token=NULL,expiry=NULL,baseline=NULL,boot=NULL WHERE id=1",(rev+1,encode(base)))
            self.db.execute("DELETE FROM lease_pending")
            self.db.execute("DELETE FROM lease_clock")
            self.log("recovered",rev+1,{"reason":"stop" if stop else "boot_changed" if boot!=self.boot_id else "expiry_or_invalid_clock","native":base})
        elif token is not None:
            self.db.execute("INSERT OR REPLACE INTO lease_clock VALUES(1,?)",(now,))
    def snapshot(self):
        with self.tx():
            self._recover()
            rev,v,stop,token,expiry,base=self.row()
            return {"rev":rev,"values":v,"stopped":stop,"leased":token is not None}
    def begin(self,expected,desired,*,ttl):
        """Whole-group CAS, lease and rollback snapshot committed together."""
        if not valid_value(ttl) or not 0<ttl<=60:raise ValueError("lease must be 0..60 seconds")
        result=None
        with self.tx():
            self._recover()
            rev,v,stop,token,_,_=self.row()
            if not stop and token is None and expected=={"rev":rev,"values":v,"stopped":False,"leased":False} and set(desired)==set(v) and all(valid_value(x) for x in desired.values()):
                now=self.clock()
                if not valid_value(now):raise Refused("invalid monotonic clock")
                token=secrets.token_hex(24)
                self.db.execute("UPDATE state SET rev=?,vals=?,token=?,expiry=?,baseline=?,boot=? WHERE id=1",(rev+1,encode(desired),token,now+ttl,encode(v),self.boot_id))
                self.db.execute("INSERT OR REPLACE INTO lease_clock VALUES(1,?)",(now,))
                self.log("group_applied",rev+1,{"before":v,"after":desired})
                result=token,rev+1
        # Do not raise inside the transaction after expiry restoration: that
        # would roll back the recovery along with the refused operation.
        if result is None:raise Refused("stopped, leased, invalid or stale snapshot")
        return result
    def confirm(self,token,revision):
        ok=False
        with self.tx():
            self._recover()
            rev,v,stop,owner,_,_=self.row()
            if not stop and owner is not None and isinstance(token,str) and owner==token and type(revision)==int and rev==revision:
                self.log("group_verified",rev,{"settings":v})
                ok=True
        if not ok:raise Refused("authority expired, stop or ownership changed")
    def arm_feedback(self,token,revision,challenge):
        """Record a single challenge under the current lease revision."""
        if not isinstance(challenge,str) or len(challenge)!=64 or any(c not in "0123456789abcdef" for c in challenge):
            raise Refused("invalid feedback challenge")
        ok=False
        with self.tx():
            self._recover()
            rev,_,stop,owner,_,_=self.row()
            if not stop and owner is not None and isinstance(token,str) and owner==token and type(revision)==int and revision==rev:
                cur=self.db.execute("INSERT OR IGNORE INTO lease_pending VALUES(?,?,?)",(token,rev,challenge))
                ok=cur.rowcount==1
        if not ok:raise Refused("feedback challenge cannot be armed")
    def _history_valid(self,scope,admitted,queued):
        if any(not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x) for x in [scope,*admitted,*queued]) or len(set(admitted))!=len(admitted) or len(set(queued))!=len(queued) or set(admitted)&set(queued):
            return False
        for item in admitted:
            if self.db.execute("SELECT 1 FROM work_history WHERE scope=? AND item=?",(scope,item)).fetchone():return False
        for item in queued:
            row=self.db.execute("SELECT status FROM work_history WHERE scope=? AND item=?",(scope,item)).fetchone()
            if row is not None and row[0]!="pending":return False
        return True
    def check_work_history(self,scope,admitted,queued):
        with self.tx():
            ok=self._history_valid(scope,admitted,queued)
        if not ok:raise Refused("work identity was already admitted or terminal")
    def renew(self,token,revision,*,ttl,challenge=None,evidence=None,work_epoch=None):
        """Renew only an active, unchanged lease; retain its original baseline."""
        if not valid_value(ttl) or not 0<ttl<=60:raise ValueError("invalid renewal ttl")
        if any(not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x) for x in (challenge,evidence)):
            raise Refused("fresh feedback challenge and evidence required")
        result=None
        with self.tx():
            self._recover()
            rev,values,stop,owner,_,base=self.row()
            if not stop and owner is not None and isinstance(token,str) and owner==token and type(revision)==int and rev==revision:
                now=self.clock()
                if not valid_value(now):raise Refused("invalid monotonic clock")
                history_ok=True
                if work_epoch is not None:
                    scope,admitted,queued,terminal,remaining=(work_epoch[k] for k in ("scope","admitted","queued_before","terminal","queued_after"))
                    history_ok=(self._history_valid(scope,admitted,queued) and len(set(terminal))==len(terminal) and len(set(remaining))==len(remaining) and not set(terminal)&set(remaining) and set(admitted)|set(queued)==set(terminal)|set(remaining))
                pending=self.db.execute("SELECT revision,challenge FROM lease_pending WHERE token=?",(token,)).fetchone()
                cur=self.db.execute("INSERT OR IGNORE INTO lease_feedback(token,revision,challenge,evidence) VALUES(?,?,?,?)",(token,revision,challenge,evidence)) if pending==(revision,challenge) and history_ok else None
                if cur is not None and cur.rowcount==1:
                    if work_epoch is not None:
                        self.db.executemany("INSERT OR REPLACE INTO work_history VALUES(?,?,?)",[(scope,i,"terminal") for i in terminal]+[(scope,i,"pending") for i in remaining])
                    self.db.execute("DELETE FROM lease_pending WHERE token=?",(token,))
                    self.db.execute("UPDATE state SET expiry=?,rev=? WHERE id=1",(now+ttl,rev+1))
                    self.log("lease_renewed",rev+1,{"settings":values,"challenge":challenge,"evidence":evidence})
                    result=rev+1
        if result is None:raise Refused("lease cannot be renewed")
        return result
    def restore(self,token):
        result=None
        with self.tx():
            self._recover()
            rev,v,stop,owner,_,base=self.row()
            if owner is not None and owner==token:
                self.db.execute("UPDATE state SET rev=?,vals=?,token=NULL,expiry=NULL,baseline=NULL,boot=NULL WHERE id=1",(rev+1,encode(base)))
                self.db.execute("DELETE FROM lease_pending")
                self.db.execute("DELETE FROM lease_clock")
                self.log("restored",rev+1,{"native":base})
                result=rev+1
        if result is None:raise Refused("no owned lease; inspect current state")
        return result
    def stop(self):
        with self.tx():
            self.db.execute("UPDATE state SET stopped=1 WHERE id=1")
            self._recover()
            rev,_,_,_,_,_=self.row()
            self.db.execute("UPDATE state SET rev=? WHERE id=1",(rev+1,))
            self.log("stop",rev+1,{})
    def external_write(self,desired):
        """Other authorized writers cannot bypass an active group lease."""
        ok=False
        with self.tx():
            self._recover()
            rev,v,stop,token,_,_=self.row()
            if token is None and not stop and set(desired)==set(v) and all(valid_value(x) for x in desired.values()):
                self.db.execute("UPDATE state SET rev=?,vals=? WHERE id=1",(rev+1,encode(desired)))
                self.log("external",rev+1,{"values":desired})
                ok=True
        if not ok:raise Refused("exclusive group lease, stop or invalid state")
    def claim_replay(self,scope,replay):
        """Durable replay fence for the reference authority domain.
        Persists across supervisor/process restart; no guesses about remote stores.
        """
        if any(not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x) for x in (scope,replay)):
            raise Refused("invalid replay identity")
        accepted=False
        with self.tx():
            self._recover()
            rev,_,stop,token,_,_=self.row()
            if not stop and token is None:
                cur=self.db.execute("INSERT OR IGNORE INTO runtime_replay(scope,replay) VALUES(?,?)",(scope,replay))
                if cur.rowcount==1:
                    self.log("replay_claimed",rev,{"scope":scope,"replay":replay})
                    accepted=True
        if not accepted:raise Refused("replay fence unavailable or replay consumed")
    def claim_owned_replay(self,token,revision,scope,replay):
        """Persist fresh epoch identity while a verified continuous lease is held."""
        if any(not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x) for x in (scope,replay)):
            raise Refused("invalid replay identity")
        accepted=False
        with self.tx():
            self._recover()
            rev,_,stop,owner,_,_=self.row()
            if not stop and owner is not None and isinstance(token,str) and owner==token and type(revision)==int and rev==revision:
                cur=self.db.execute("INSERT OR IGNORE INTO runtime_replay(scope,replay) VALUES(?,?)",(scope,replay))
                if cur.rowcount==1:
                    self.log("owned_replay_claimed",rev,{"scope":scope,"replay":replay})
                    accepted=True
        if not accepted:raise Refused("active replay fence unavailable or consumed")
    def events(self):
        return self.db.execute("SELECT event,revision,detail FROM audit ORDER BY seq").fetchall()
    def close(self):self.db.close()


def watchdog(path,interval=.1,once=False):
    """Independent reference service. Recovery on each poll, not merely governor calls."""
    if not valid_value(interval) or not .01<=interval<=10:raise ValueError("watchdog interval")
    store=AtomicSettings(path)
    try:
        while True:
            store.snapshot()
            if once:return
            time.sleep(interval)
    finally:store.close()

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("path");p.add_argument("--interval",type=float,default=.1);p.add_argument("--once",action="store_true")
    a=p.parse_args()
    watchdog(a.path,a.interval,a.once)
