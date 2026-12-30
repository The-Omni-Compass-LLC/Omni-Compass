# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0 All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
"""Run from source/ after building the C++ twins."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys

out = Path("../recovery").resolve()
manifest = json.loads((out / "seeds.json").read_text())
records = manifest["records"]
if [r["number"] for r in records] != list(range(257, 286)):
    raise ValueError("Incomplete historical manifest")


def replay(row):
    summary = dict(row, replay=True, snapshot=os.environ["GITHUB_SHA"])
    for name in ("engine", "core"):
        path = out / f"{name.upper()}_RUNS_500_{row['base']}.json"
        command = [sys.executable, f"tools/{name}_runs.py", "--runs", "500",
                   "--base", str(row["base"]), "--out", str(path)]
        subprocess.run(command + ["--cpp", f"cpp/build/oc_{name}_runs"], check=True)
        verify = ["--verify", "docs/engine/OMNI_COMPASS_LIVE_ENGINE.html"]
        subprocess.run(command + verify + (["--all"] if name == "engine" else []), check=True)
        data = json.loads(path.read_text())
        digest = data["digest"]
        match = digest[:16] == row["engine_prefix"] if name == "engine" else digest == row["core"]
        if not (match and data["cpp"]["same"] and data["page"]["same"]):
            raise ValueError(f"Mismatch in {path.name}")
        summary[name + "_replay_digest"] = digest
    (out / f"checked-{row['number']}.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Verified replay", row["number"], flush=True)


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(replay, records[int(os.environ["SHARD"])::4]))
