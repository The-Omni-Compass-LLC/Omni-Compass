# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Read the archived Azure pod watches offline, preserving the published scoring clock."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
TUNING = "45500458659"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def observe(folder, tuning):
    root = folder.parents[1] if tuning else folder
    sums = root / ("SHA256SUMS_ALL.txt" if tuning else "SHA256SUMS.txt")
    digests = {name.removeprefix("./"): h for h, name in
               (line.split(maxsplit=1) for line in sums.read_text().splitlines() if line.strip())}

    def read(name):
        path = folder / name
        data = path.read_bytes()
        check(sha256(data).hexdigest() == digests[path.relative_to(root).as_posix()], path)
        return data.decode("utf-8")

    start, end = (int(read(f"window_{edge}.txt")) for edge in ("start", "end"))
    check(start < end, folder)
    if tuning:
        validation = json.loads(read("pod_watch_validation.json"))
        check(validation["complete"] and validation["started_at"] <= start
              and validation["ended_at"] >= end, folder)
        if "compass10" in folder.name:
            check(int(read("omni_interval.txt")) == 10, "unexpected override")
            times = [r["time"] for r in map(json.loads, read("audit.jsonl").splitlines()) if "decision" in r]
            print(f"v27: {len(times)} decisions; {(times[-1] - times[0])/(len(times)-1):.3f} seconds apart on average")

    def seconds(s):
        return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())

    pods = {}
    for line in read("pod_watch.json").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        check(event.get("type") != "ERROR", folder)
        obj = event.get("object", event)
        meta = obj.get("metadata", {})
        if not meta.get("uid") or not meta.get("creationTimestamp"):
            continue
        if tuning and (meta.get("labels") or {}).get("app") == "omni-headroom":
            continue
        created = seconds(meta["creationTimestamp"])
        if not start <= created <= end:
            continue
        pod = pods.setdefault(meta["uid"], {"created": created})
        if event.get("type") == "DELETED":
            pod["deleted"] = True
        if meta.get("deletionTimestamp"):
            pod["deletion_stamp"] = seconds(meta["deletionTimestamp"])
        for cond in obj.get("status", {}).get("conditions") or []:
            if cond.get("type") == "Ready" and cond.get("status") == "True" and cond.get("lastTransitionTime"):
                pod.setdefault("ready", seconds(cond["lastTransitionTime"]))

    amounts = Counter()
    for pod in pods.values():
        ready = pod.get("ready", end + 1)
        wait = max(0, min(ready, end) - pod["created"])
        amounts["created"] += 1
        amounts["total_s"] += wait
        group = "ready" if ready <= end else "no_ready"
        amounts[group] += 1
        amounts[group + "_s"] += wait
        if ready > end and pod.get("deleted") and pod.get("deletion_stamp", end + 1) <= end:
            amounts["deleted_no_ready"] += 1
            amounts["deleted_score_s"] += wait
            amounts["to_deletion_stamp_s"] += max(0, pod["deletion_stamp"] - pod["created"])
    return amounts


def audit(archive):
    table = json.loads((HERE.parents[1] / "source/results/live/V26_AKS_WORK_METER.json").read_text())
    totals = {"native": Counter(), "compass": Counter()}
    for run in [r["run"] for r in table["runs"]] + [TUNING]:
        path = "run-" + run
        agg = json.loads((HERE / path / "live-reps-aks/LIVE_REPS.json").read_text())
        tuning = run == TUNING
        arms = ("native", "compass10" if tuning else "compass")
        ids = set.intersection(*(set(agg["repetitions"][a]) for a in arms))
        check(len(ids) == (1 if tuning else 10), run)
        for arm in arms:
            items = [observe(archive / path / f"aks-{i}" / f"bench-{arm}-{i}", tuning)
                     for i in sorted(ids, key=int)]
            gauges = {"pods started": [d["created"] for d in items],
                      "pod start wait, total (s)": [d["total_s"] for d in items],
                      "pod start wait, mean (s)": [d["total_s"]/d["created"] for d in items]}
            for key, series in gauges.items():
                # A and C also contain unmatched arms. Use only the paired means.
                expected = agg["paired"][arms[1]][key]["native" if arm == "native" else "omni"]
                check(isclose(mean(series), expected, abs_tol=1e-10, rel_tol=1e-10),
                      f"{run}/{arm}: {key}")
            combined = sum(items, Counter())
            print(run, arm, dict(combined))
            if not tuning:
                totals[arm].update(combined)
    for arm, items in totals.items():
        print("v26 pooled", arm, dict(items))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    audit(parser.parse_args().archive)

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
