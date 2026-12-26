# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The kill switch on the C++ chip agent (cpp/agent), on the stand-in card (tests/standin_gpu/nvidia-smi), live (the agent
running on its own clock, not stepped):

  off       python3 tools/omni_switch.py off stops a running agent: it puts the card back (clocks reset, the start power
            limit, read back) and exits; the switch tool waits for it and exits 0
  refuse    with the switch OFF, the agent takes no authority: it refuses at start and touches nothing
  watchdog  an agent killed outright (SIGKILL: no chance to restore) leaves its registered restore commands; the watchdog
            (python3 tools/omni_switch.py watchdog --once) runs them and the card is back as it was read at start
  watch     watch mode writes nothing to the card; recommend mode writes nothing and reports the settings it would hold
  kill file the agent's own kill file stops it the same way

Usage: python tests/test_cpp_gpu_agent_switch.py OMNI_GPU_AGENT"""
import json, os, signal, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
SMI = str(ROOT / "tests" / "standin_gpu" / "nvidia-smi")
BASE = {"limit": {"0": 150.0}, "default": 150.0, "min": 100.0, "max": 150.0, "draw_w": 220.0, "util": 100, "temp": 60,
        "clock_top": 1695.0, "busy_clock": 900.0}


class Rig:
    def __init__(self, exe):
        self.exe = exe
        self.d = Path(tempfile.mkdtemp())
        os.chmod(self.d, 0o700)
        self.state = self.d / "smi.json"
        self.state.write_text(json.dumps(BASE))
        self.env = {**os.environ, "STANDIN_SMI_STATE": str(self.state), "OMNI_MASTER_OFF": str(self.d / "sw" / "OFF"),
                    "OMNI_REGISTRY": str(self.d / "sw" / "running")}
        (self.d / "sw").mkdir(mode=0o700)

    def st(self):
        return json.loads(self.state.read_text())

    def set(self, **kw):
        s = self.st(); s.update(kw); self.state.write_text(json.dumps(s))

    def start(self, mode="auto", audit="a.jsonl"):
        self.audit = self.d / audit
        return subprocess.Popen([self.exe, "--mode", mode, "--backend", "smi", "--smi", SMI, "--gpus", "0", "--interval", "0.4",
                                 "--floor-w", "105", "--learn-samples", "5", "--audit", str(self.audit),
                                 "--kill-file", str(self.d / "kill")], env=self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)

    def switch(self, *args, timeout=90):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "omni_switch.py"), *args], env=self.env,
                              capture_output=True, text=True, timeout=timeout)

    def wait_lowered(self, p, limit=40.0):
        """Learn the card's own busy level (saturated), then partial load: the agent lowers the power limit to its lid."""
        t0 = time.time()
        while time.time() - t0 < 4.0:
            time.sleep(0.2)
        self.set(util=70)
        while time.time() - t0 < limit:
            if self.st()["limit"]["0"] < 150.0:
                return True
            if p.poll() is not None:
                raise AssertionError(f"the agent exited early: {p.stderr.read()}")
            time.sleep(0.2)
        return False

    def records(self):
        return [json.loads(l) for l in self.audit.read_text().splitlines() if l.strip()]


def back_as_read(rig, what):
    s = rig.st()
    assert s["limit"]["0"] == 150.0, f"{what}: power limit {s['limit']['0']} W, not the 150 W read at start"
    assert "0" not in s.get("clock_lock", {}), f"{what}: clocks still locked {s.get('clock_lock')}"


def main(exe):
    # off: the switch stops a running agent, which puts the card back
    r = Rig(exe)
    p = r.start()
    assert r.wait_lowered(p), "the agent never lowered the power limit at partial load"
    lowered = r.st()["limit"]["0"]
    sw = r.switch("off", "--reason", "test", "--wait", "60")
    assert sw.returncode == 0, f"omni_switch off: {sw.returncode} {sw.stdout} {sw.stderr}"
    rc = p.wait(timeout=30)
    assert rc == 0, f"agent exit {rc}: {p.stderr.read()}"
    back_as_read(r, "after the switch")
    rest = [x for x in r.records() if "restored" in x]
    assert rest and rest[-1]["ok"] is True, rest
    print(f"off: the agent had lowered the power limit to {lowered:.0f} W; the switch stopped it, the limit is back at 150 W "
          f"and the clocks are reset (exit {rc})")
    # refuse: with the switch OFF, no authority taken
    p2 = r.start(audit="b.jsonl")
    rc2 = p2.wait(timeout=30)
    err = p2.stderr.read()
    assert rc2 == 1 and "master switch is OFF" in err, (rc2, err)
    assert not (r.d / "b.jsonl").exists() or "snapshot" not in (r.d / "b.jsonl").read_text()
    print("refuse: with the switch OFF the agent refused at start and read nothing from the card")
    assert r.switch("on").returncode == 0
    # refuse: a switch in a directory every user can write (another user could take it away or fake it) reads as OFF
    # (26 December 2026; the twin of omnicompass/master.py untrusted_dir)
    shared = r.d / "shared"; shared.mkdir(); os.chmod(shared, 0o777)
    env_ok = r.env
    r.env = {**env_ok, "OMNI_MASTER_OFF": str(shared / "OFF"), "OMNI_REGISTRY": str(r.d / "sw" / "running")}
    p3 = r.start(audit="c.jsonl")
    rc3 = p3.wait(timeout=30)
    err3 = p3.stderr.read()
    assert rc3 == 1 and "master switch is OFF" in err3 and "written by every user" in err3, (rc3, err3)
    r.env = env_ok
    print("refuse: a switch in a directory every user can write read as OFF; the agent refused at start")
    # watchdog: an agent killed outright is put back by its registered restore commands
    r2 = Rig(exe)
    p3 = r2.start()
    assert r2.wait_lowered(p3), "the agent never lowered the power limit at partial load"
    lowered = r2.st()["limit"]["0"]
    os.kill(p3.pid, signal.SIGKILL); p3.wait(timeout=10)
    assert r2.st()["limit"]["0"] == lowered, "the card changed by itself after the kill"
    wd = r2.switch("watchdog", "--once", "--stale", "5")
    assert wd.returncode == 0, f"watchdog: {wd.returncode} {wd.stdout} {wd.stderr}"
    back_as_read(r2, "after the watchdog")
    print(f"watchdog: the agent was killed with the limit at {lowered:.0f} W and could not restore; the watchdog ran its "
          "registered commands and the card is back at 150 W, clocks reset")
    # several cards in one process: killed outright with every card lowered, the watchdog puts every card back
    r4 = Rig(exe)
    s4 = r4.st(); s4["limit"] = {"0": 150.0, "1": 150.0, "2": 150.0}; r4.state.write_text(json.dumps(s4))
    p5 = subprocess.Popen([exe, "--mode", "auto", "--backend", "smi", "--smi", SMI, "--gpus", "0,1,2", "--interval", "0.4",
                           "--floor-w", "105", "--learn-samples", "5", "--audit", str(r4.d / "m.jsonl"),
                           "--kill-file", str(r4.d / "kill")], env=r4.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t0 = time.time()
    while time.time() - t0 < 4.0:
        time.sleep(0.2)
    r4.set(util=70)
    while time.time() - t0 < 40 and not all(v < 150.0 for v in r4.st()["limit"].values()):
        time.sleep(0.2)
    lowered = dict(r4.st()["limit"])
    assert all(v < 150.0 for v in lowered.values()), f"not every card was lowered: {lowered}"
    os.kill(p5.pid, signal.SIGKILL); p5.wait(timeout=10)
    wd = r4.switch("watchdog", "--once", "--stale", "5")
    assert wd.returncode == 0, f"watchdog: {wd.returncode} {wd.stdout} {wd.stderr}"
    back = r4.st()
    assert all(v == 150.0 for v in back["limit"].values()) and not back.get("clock_lock"), back
    print(f"several cards: one agent held 3 cards (limits {sorted(set(lowered.values()))} W) and was killed outright; the watchdog "
          "ran every card's registered commands and all 3 are back at 150 W, clocks reset")
    # watch and recommend: nothing written
    for mode in ("watch", "recommend"):
        r3 = Rig(exe)
        p4 = r3.start(mode=mode)
        time.sleep(4.0); r3.set(util=70); time.sleep(4.0)
        (r3.d / "kill").write_text("stop")                 # the agent's own kill file
        rc4 = p4.wait(timeout=30)
        assert rc4 == 0, (rc4, p4.stderr.read())
        assert not Path(str(r3.state) + ".writes").exists(), f"{mode}: the card was written to"
        recs = r3.records()
        would = [x for x in recs if "would_write" in x or "would_clock_write" in x]
        assert would, f"{mode}: no decision would have written anything (nothing exercised)"
        rec = [x for x in recs if "recommendation" in x]
        assert (mode == "recommend") == bool(rec), f"{mode}: recommendation record {'missing' if mode == 'recommend' else 'present'}"
        print(f"{mode}: {len(would)} settings it would have written, none written to the card"
              + (f"; recommends power limit {rec[0]['recommendation']['power_limit_w']} W" if rec else "")
              + "; stopped by its kill file")
    return True


if __name__ == "__main__":
    main(sys.argv[1])
