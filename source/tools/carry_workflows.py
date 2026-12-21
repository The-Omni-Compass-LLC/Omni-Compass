# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""Carry the paid places' workflows to this repository's active workflows, changed only where this repository differs.

The three clouds' sets (aks-metered, gke-metered, eks-metered), their $0 check (cloud-check) and the chip on Lambda
(lambda-gpu) stand in source/.github/workflows/, where GitHub runs nothing. This tool writes each one to .github/workflows/
under the same name, with every measurement, ceiling, guard and give-back as it stands there. What changes, and only that:

  1. each job starts by reading the triggering snapshot (this repository uses SHA-256 object names, which actions/checkout
     cannot read), and every command runs in source/, the project's own root; each actions/checkout step goes;
  2. files handed in or out (artifact paths, the legal attach's paths) are named from the workspace, so source/ is added;
  3. the legal attach runs source/tools/artifact_legal.py, the same code the steps carried inline, and the legal files beside
     a run's files are copied from the snapshot's top, where they stand;
  4. each workflow can also be called by another (workflow_call, the same inputs, every one a string), so one button can run
     every place from one commit (.github/workflows/one-engine.yml); github.event.inputs reads inputs; no push trigger;
  5. lambda-gpu ships the snapshot whole to the card (the run's freeze checks read git, whose record is at the top), runs in
     source/ through the link omni, and refuses to start when the card's git does not read the commit shipped; its
     artifacts carry the test's name, so the one-card and the eight-card tests can run in one run.

Usage: python3 tools/carry_workflows.py            write .github/workflows/<name> for every carried workflow
       python3 tools/carry_workflows.py --check    exit 1 when any written file differs from what this tool makes
Our own code; no outside party has reviewed it.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "source" / ".github" / "workflows"
DST = ROOT / ".github" / "workflows"
CARRIED = ("aks-metered.yml", "gke-metered.yml", "eks-metered.yml", "cloud-check.yml", "lambda-gpu.yml")

SNAPSHOT = """\
      - name: Read the triggering snapshot
        shell: bash
        working-directory: ${{ github.workspace }}
        run: |
          set -euo pipefail
          git init -q --object-format=sha256
          git fetch -q --no-tags --no-recurse-submodules --depth=1 "https://github.com/$GITHUB_REPOSITORY.git" "$GITHUB_SHA"
          git checkout -q --detach FETCH_HEAD
          test "$(git rev-parse HEAD)" = "$GITHUB_SHA\""""

DEFAULTS = "defaults:\n  run:\n    working-directory: source   # the project's own root in this repository; the snapshot is read at the top"

LEGAL_COPY_RUN = ("        working-directory: ${{ github.workspace }}\n"
                  "        run: mkdir -p _legal && cp README.md LICENSE NOTICE DISCLOSURES.md PATENTS.md TRADEMARKS.md _legal/")

# lambda-gpu: the code goes to the card with its git record, which in this repository stands at the top, not in source/
LAMBDA_SWAPS = (
    ("          git config --local --unset-all 'http.https://github.com/.extraheader' || true\n"
     "          tar czf \"$RUNNER_TEMP/omni.tgz\" --exclude=./key --exclude=./key.pub --exclude=./keycheck.txt --exclude=./keyname.txt --exclude=./plan.txt .\n",
     "          # this repository keeps the project in source/ and its git record at the top: the card gets the snapshot whole and\n"
     "          # runs in source/ through the link omni, so every path the run and its watch use is the same as before\n"
     "          git -C \"$GITHUB_WORKSPACE\" config --local --unset-all 'http.https://github.com/.extraheader' || true\n"
     "          tar czf \"$RUNNER_TEMP/omni.tgz\" -C \"$GITHUB_WORKSPACE\" --exclude=./source/key --exclude=./source/key.pub --exclude=./source/keycheck.txt --exclude=./source/keyname.txt --exclude=./source/plan.txt --exclude=./source/omni.tgz .\n"),
    ("          timeout 300 $SSH \"mkdir -p omni && tar xzf omni.tgz -C omni && echo $GITHUB_SHA > omni/COMMIT\"\n",
     "          timeout 600 $SSH \"mkdir -p omni_repo && tar xzf omni.tgz -C omni_repo && ln -sfn omni_repo/source omni && echo $GITHUB_SHA > omni/COMMIT\"\n"
     "          # the card's own git must read the commit shipped (SHA-256 object names), or the run's freeze checks could not: refused\n"
     "          # here, before anything starts, and the step below gives the machine back\n"
     "          card=$(timeout 120 $SSH \"git --version; cd omni && git -c safe.directory='*' rev-parse HEAD\" | tr '\\n' ' ')\n"
     "          echo \"the card: $card\" | tee -a \"$GITHUB_STEP_SUMMARY\"\n"
     "          case \"$card\" in *\"$GITHUB_SHA\"*) ;; *) echo \"::error::the card's git does not read commit $GITHUB_SHA: nothing started\"; exit 1;; esac\n"),
    ("          { echo \"The results are this run's artifacts (lambda-gpu-watch*-${{ github.run_id }}); the archive bot lands them in\"\n"
     "            echo \"the repository when the run id is added to .github/archive_request.txt.\"; } >> \"$GITHUB_STEP_SUMMARY\"\n",
     "          { echo \"The results are this run's artifacts (lambda-gpu-${OC_IN_TEST}-watch*-${GITHUB_RUN_ID}), kept 90 days; a run\"\n"
     "            echo \"started from one-engine.yml also saves them, with its sums signed, on the branch receipts.\"; } >> \"$GITHUB_STEP_SUMMARY\"\n"),
    ('"lambda-gpu-${{ github.job }}-${{ github.run_id }}"', '"lambda-gpu-${{ inputs.test }}-${{ github.job }}-${{ github.run_id }}"'),
)

INPUT = re.compile(r"^      ([a-z_]+): \{(.*)\}\s*$")
STEP = re.compile(r"^      - ")
SHALLOW = re.compile(r"^ {0,5}\S")
COMMENT = re.compile(r"^ {0,6}#")


# A run's inputs reach a shell line through the environment, never pasted into it (zizmor's template-injection audit,
# a high finding, stops a push in verify-record): each carried workflow names the inputs its shell lines read once,
# under its own env, and the lines read the variable.
INPUT_ENV = {
    "aks-metered": (("OC_IN_REPS", "${{ inputs.reps || '5' }}"), ("OC_IN_STOP_LOOKS", "${{ inputs.stop_looks }}")),
    "gke-metered": (("OC_IN_REPS", "${{ inputs.reps || '5' }}"), ("OC_IN_STOP_LOOKS", "${{ inputs.stop_looks }}")),
    "eks-metered": (("OC_IN_REPS", "${{ inputs.reps || '5' }}"), ("OC_IN_STOP_LOOKS", "${{ inputs.stop_looks }}")),
    "lambda-gpu": (("OC_IN_TEST", "${{ inputs.test }}"),),
}
INPUT_SWAPS = (
    ("python3 -c \"import json; print(json.dumps(list(range(1, ${{ inputs.reps || '5' }} + 1))))\"",
     "python3 -c 'import json, os; print(json.dumps(list(range(1, int(os.environ[\"OC_IN_REPS\"]) + 1))))'"),
    ('"${{ inputs.stop_looks }}"', '"$OC_IN_STOP_LOOKS"'),
)


def at_source(p: str) -> str:
    """A path read from the workspace, for a file the project's commands make in source/."""
    neg = p.startswith("!")
    q = p[1:] if neg else p
    if q.startswith(("${{", "/", "$", "~", "_legal/", "source/")) or not q:
        return p
    return ("!" if neg else "") + "source/" + q


def triggers(lines: list[str], secrets: list[str]) -> list[str]:
    """The on: block: the dispatch kept, the same inputs offered to a caller, push and schedule dropped; the secrets the
    workflow reads named, so a caller hands over those and no others (never every secret it holds)."""
    out, inputs, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"^  (push|schedule|pull_request):", line):
            i += 1
            while i < len(lines) and (not lines[i].strip() or lines[i].startswith("    ")):
                i += 1
            continue
        m = INPUT.match(line)
        if m:
            inputs.append((m.group(1), m.group(2)))
        out.append(line)
        i += 1
    assert inputs, "a carried workflow has dispatch inputs"
    out.append("  workflow_call:   # one-engine.yml runs every place from one commit through these; each input as the dispatch offers it")
    out.append("    inputs:")
    for name, body in inputs:
        out.append(f"      {name}: {{{body}, type: string, required: false}}")
    if secrets:
        out.append("    secrets:")
        out += [f"      {k}: {{required: false}}" for k in secrets]
    return out


STEP_VALUE = re.compile(r"\$\{\{\s*(matrix\.[\w-]+|job\.status|steps\.[\w-]+\.outputs\.[\w-]+|needs\.[\w-]+\.outputs\.[\w-]+)\s*\}\}")


def env_indirect(block: list[str]) -> list[str]:
    """A step's shell reads a matrix value, the job's status or another step's output from its own environment, never
    pasted into the script (zizmor's template-injection audit; verify-record's scan stops a push on any finding)."""
    at = next((k for k, ln in enumerate(block) if re.match(r"^        run:", ln)), None)
    if at is None:
        return block
    end = at + 1
    while end < len(block) and (not block[end].strip() or len(block[end]) - len(block[end].lstrip()) > 8):
        end += 1
    names = {}
    def name(m):
        expr = m.group(1)
        names[expr] = "OC_" + re.sub(r"\W", "_", expr).upper()
        return "${" + names[expr] + "}"
    body = [STEP_VALUE.sub(name, ln) for ln in block[at:end]]
    if not names:
        return block
    for ln in block[at:end]:                                  # a value inside single quotes would stop expanding
        for m in STEP_VALUE.finditer(ln):
            assert ln[:m.start()].count("'") % 2 == 0, f"a step value inside single quotes: {ln.strip()[:80]!r}"
    out = block[:at] + body + block[end:]
    pairs = [(n, e) for e, n in sorted(names.items())]
    k = next((k for k, ln in enumerate(out) if re.match(r"^        env:", ln)), None)
    if k is None:
        r = next(k for k, ln in enumerate(out) if re.match(r"^        run:", ln))
        return out[:r] + ["        env:"] + [f"          {n}: ${{{{ {e} }}}}" for n, e in pairs] + out[r:]
    if re.match(r"^        env:\s*\{", out[k]):
        out[k] = out[k].replace("{", "{" + "".join(f'{n}: "${{{{ {e} }}}}", ' for n, e in pairs), 1)
        return out
    assert re.match(r"^        env:\s*$", out[k]), f"an env this tool does not read: {out[k].strip()[:80]!r}"
    return out[:k + 1] + [f"          {n}: ${{{{ {e} }}}}" for n, e in pairs] + out[k + 1:]


def step(block: list[str], stem: str) -> list[str]:
    """One step, carried."""
    text = "\n".join(block)
    if re.search(r"uses: actions/checkout@", text):
        if re.search(r"^\s+path: _legal\s*$", text, re.M):   # the legal files beside a run's files: copied from the top
            keep = [ln for ln in block if re.match(r"^      - name: |^        if: ", ln)]
            return keep + LEGAL_COPY_RUN.split("\n")
        return []                                           # the job's first step has read the snapshot already
    out = []
    if "shell: python" in text and "Attach the exact legal bundle" in text:
        it = iter(block)
        for ln in it:
            if ln.strip() == "shell: python":
                continue
            if ln.strip() == "run: |":                       # the inline copy of tools/artifact_legal.py
                break
            out.append(ln)
        block = out + ["        run: python3 tools/artifact_legal.py   # the same code, from source/tools/"]
        out = []
    uploads = re.search(r"uses: actions/(upload|download)-artifact@", text) is not None
    paths_at = None                                         # indentation of a path list being read, if any
    for ln in block:
        indent = len(ln) - len(ln.lstrip())
        if paths_at is not None:
            if ln.strip() and indent > paths_at:
                out.append(" " * indent + at_source(ln.strip()))
                continue
            paths_at = None
        if re.match(r"^\s+OMNI_EXPORT_PATHS: \|\s*$", ln) or (uploads and re.match(r"^\s+path: \|\s*$", ln)):
            paths_at = indent
            out.append(ln)
            continue
        if uploads:
            m = re.match(r"^(\s+path: )\"?([^\"]+?)\"?\s*$", ln)
            if m and not m.group(2).startswith("|"):
                ln = f'{m.group(1)}"{at_source(m.group(2))}"'
            if re.search(r"with: \{", ln):                    # the flow form: {name: ..., path: ..., ...}
                ln = re.sub(r"(path: )\"([^\"]*)\"", lambda x: f'{x.group(1)}"{at_source(x.group(2).strip())}"', ln)
                ln = re.sub(r"(path: )(?![\"$])([^,}]+)", lambda x: f'{x.group(1)}"{at_source(x.group(2).strip())}"', ln)
            ln = re.sub(r"^(\s+name: )legal-notice\s*$",
                        lambda x: x.group(1) + ("legal-notice-lambda-${{ inputs.test }}" if stem == "lambda-gpu" else f"legal-notice-{stem}"),
                        ln)
        out.append(ln)
    return env_indirect(out)


def carry(name: str, text: str) -> str:
    stem = name[:-4]
    text = text.replace("toJSON(github.event.inputs)", "toJSON(inputs)").replace("github.event.inputs.", "inputs.")
    if stem == "lambda-gpu":
        for old, new in LAMBDA_SWAPS:
            assert text.count(old) >= 1, f"lambda-gpu: a line this tool changes has moved: {old[:80]!r}"
            text = text.replace(old, new)
    if stem in INPUT_ENV:
        for old, new in INPUT_SWAPS:
            text = text.replace(old, new)
        assert text.count("\nenv:\n") == 1, f"{name}: one workflow env expected"
        text = text.replace("\nenv:\n", "\nenv:\n" + "".join(f"  {k}: {v}\n" for k, v in INPUT_ENV[stem]), 1)
    lines = text.split("\n")
    # the header: the file's own notice, then where it comes from
    head = 0
    while head < len(lines) and lines[head].startswith("#"):
        head += 1
    out = lines[:head] + [f"# Carried from source/.github/workflows/{name} by source/tools/carry_workflows.py: edit it there, then run",
                          "# the tool (its --check, in verify-record, fails a copy that differs)."]
    i = head
    while i < len(lines):
        line = lines[i]
        if line.startswith("on:"):
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].startswith(" ") or lines[j].startswith("#")):
                j += 1
            block = lines[i + 1:j]
            while block and (not block[-1].strip() or block[-1].startswith("#")):
                j -= 1
                block = lines[i + 1:j]
            out += [line] + triggers(block, sorted(set(re.findall(r"secrets\.([A-Z][A-Z0-9_]*)", text)) - {"GITHUB_TOKEN"}))
            i = j
            continue
        if line.startswith("jobs:"):
            assert not any(ln.startswith("defaults:") for ln in lines), f"{name}: has defaults already"
            out += DEFAULTS.split("\n") + [line]
            i += 1
            continue
        if re.match(r"^    steps:\s*$", line):
            out += [line] + SNAPSHOT.split("\n")
            i += 1
            continue
        if STEP.match(line):
            j = i + 1
            while j < len(lines) and not (STEP.match(lines[j]) or SHALLOW.match(lines[j]) or COMMENT.match(lines[j])):
                j += 1
            blk = lines[i:j]
            tail = []
            while blk and not blk[-1].strip():               # blank lines after a step stay where they were
                tail.insert(0, blk.pop())
            out += step(blk, stem) + tail
            i = j
            continue
        out.append(line)
        i += 1
    result = "\n".join(out)
    for bad in ("github.event.inputs", "actions/checkout@", "shell: python"):
        assert bad not in result, f"{name}: {bad} left"
    for k, _ in INPUT_ENV.get(stem, ()):
        assert f"${k}" in result or f"${{{k}}}" in result or f'"{k}"' in result, f"{name}: {k} set and never read"
    return result


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    check = "--check" in argv
    bad = 0
    for name in CARRIED:
        made = carry(name, (SRC / name).read_text())
        target = DST / name
        if check:
            if not target.is_file() or target.read_text() != made:
                print(f"DIFFERS: .github/workflows/{name} is not what source/tools/carry_workflows.py makes from source/.github/workflows/{name}")
                bad = 1
        else:
            target.write_text(made)
            print(f"wrote .github/workflows/{name}")
    if check and not bad:
        print(f"carried workflows: {len(CARRIED)} match their source")
    return bad


if __name__ == "__main__":
    sys.exit(main())
