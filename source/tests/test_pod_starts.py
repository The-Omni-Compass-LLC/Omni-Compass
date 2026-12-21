# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Exact pod-start timing from the API server's watch stream (pilot/bench_report.py pod_starts): each serving pod created
in the measured window waits from its creationTimestamp to the moment its Ready condition turned True; a pod deleted
before it was Ready stops waiting at its deletion stamp; a pod neither Ready nor deleted by the end waits until the end;
pods created before the window are not counted; the stream is kubectl's concatenated, indented JSON events, several per
pod. The reading before 21 December 2026 (legacy=True) counted a deleted pod to the end of the window."""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from pilot.bench_report import pod_starts


def pod(uid, created, ready=None, unsched=None, sched=None, deleted=None):
    cond = [{"type": "Ready", "status": "True" if ready else "False", "lastTransitionTime": ready or created}]
    if unsched:            # the scheduler found no machine to take it (amendment 10)
        cond.append({"type": "PodScheduled", "status": "False", "reason": "Unschedulable", "lastTransitionTime": unsched})
    if sched:
        cond.append({"type": "PodScheduled", "status": "True", "lastTransitionTime": sched})
    meta = {"uid": uid, "name": uid, "creationTimestamp": created}
    if deleted:            # the API server's own deletion stamp
        meta["deletionTimestamp"] = deleted
    return {"metadata": meta, "status": {"conditions": cond}}


def main():
    d = Path(tempfile.mkdtemp())
    t0 = 1790550000
    iso = lambda s: __import__("datetime").datetime.fromtimestamp(t0 + s, __import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    events = [{"type": "ADDED", "object": pod("old", iso(-300), iso(-296))},          # before the window: not counted
              {"type": "ADDED", "object": pod("a", iso(10))},
              {"type": "MODIFIED", "object": pod("a", iso(10), iso(13))},            # 3 s
              {"type": "ADDED", "object": pod("b", iso(100))},
              {"type": "MODIFIED", "object": pod("b", iso(100), iso(105))},          # 5 s
              {"type": "MODIFIED", "object": pod("b", iso(100), iso(105))},
              {"type": "ADDED", "object": pod("b", iso(100), unsched=iso(100))},     # no machine for 60 s, then placed
              {"type": "MODIFIED", "object": pod("b", iso(100), iso(165), sched=iso(160))},
              {"type": "ADDED", "object": pod("c", iso(890))}]                       # never Ready: waits to the end (10 s)
    (d / "pod_watch.json").write_text("\n".join(json.dumps(e, indent=4) for e in events) + "\n")
    (d / "window_start.txt").write_text(f"{t0}\n"); (d / "window_end.txt").write_text(f"{t0 + 900}\n")
    g = pod_starts(d)
    assert g == {"pods started": 3.0, "pod start wait, total (s)": 18.0, "pod start wait, mean (s)": 6.0,
                 "pods with no machine to take them (unschedulable)": 1.0, "time pods had no machine to take them, pod-minutes": 1.0}, g
    assert pod_starts(Path(tempfile.mkdtemp())) == {}, "no stream, no gauge"
    # a pod created at 200 s, never Ready, deleted at 230 s while no machine would take it: it waits 30 s, not to the end
    events += [{"type": "ADDED", "object": pod("d", iso(200), unsched=iso(200))},
               {"type": "MODIFIED", "object": pod("d", iso(200), unsched=iso(200), deleted=iso(230))},
               {"type": "DELETED", "object": pod("d", iso(200), unsched=iso(200), deleted=iso(230))},
               # a pod Ready at 304 s and deleted later in a scale-down: its wait is 4 s, the deletion does not touch it
               {"type": "ADDED", "object": pod("e", iso(300))},
               {"type": "MODIFIED", "object": pod("e", iso(300), iso(304))},
               {"type": "DELETED", "object": pod("e", iso(300), iso(304), deleted=iso(600))}]
    (d / "pod_watch.json").write_text("\n".join(json.dumps(e, indent=4) for e in events) + "\n")
    g = pod_starts(d)
    assert g == {"pods started": 5.0, "pod start wait, total (s)": 52.0, "pod start wait, mean (s)": 10.4,
                 "pods with no machine to take them (unschedulable)": 2.0,
                 "time pods had no machine to take them, pod-minutes": 1.5}, g
    old = pod_starts(d, legacy=True)                            # before 21 December: the deleted pod waited to the end (700 s)
    assert old["pod start wait, total (s)"] == 722.0 and old["time pods had no machine to take them, pod-minutes"] == 12.666666666666666, old
    print("pod starts: 3 in the window (3 s, 5 s, 10 s until the end), the one before the window not counted; "
          "one pod with no machine to take it for 60 s")
    print("PASS test_pod_starts")


if __name__ == "__main__":
    main()
