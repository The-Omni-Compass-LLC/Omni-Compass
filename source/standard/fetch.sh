#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
# The makers' own Kubernetes files of the seven standard web applications, fetched at the pinned commit and checked
# against the pinned git object of the exact file or folder (standard/sources.lock.json); a chart is rendered with the
# pinned helm. Anything that does not match stops the run: no source is ever substituted.
# Usage: bash standard/fetch.sh OUT_DIR     (writes OUT_DIR/<app>.yaml and OUT_DIR/SOURCES.json)
set -euo pipefail
OUT="${1:?OUT_DIR}"; mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
HERE="$(cd "$(dirname "$0")" && pwd)"; LOCK="$HERE/sources.lock.json"
HELM="${HELM:-helm}"
want_helm="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["helm"])' "$LOCK")"
have_helm="$("$HELM" version --template '{{.Version}}' 2>/dev/null || true)"
[ "$have_helm" = "$want_helm" ] || { echo "helm $want_helm is pinned; found '${have_helm:-none}' (HELM=$HELM)" >&2; exit 1; }
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
python3 - "$LOCK" > "$WORK/list" <<'PY'
import json, sys
for app, s in json.load(open(sys.argv[1]))["apps"].items():
    print(app, s["repo"], s["commit"], s["path"], s["kind"], s["git_object"])
PY
while read -r app repo commit path kind obj; do
  d="$WORK/$app"; mkdir -p "$d"
  git -C "$d" init -q
  for t in 1 2 3 4; do
    git -C "$d" -c gc.auto=0 fetch -q --depth 1 --filter=blob:none "https://github.com/$repo.git" "$commit" && break
    [ "$t" = 4 ] && { echo "$app: fetch of $repo@$commit failed" >&2; exit 1; }; sleep $((t * 5))
  done
  got="$(git -C "$d" rev-parse "$commit:$path")"
  [ "$got" = "$obj" ] || { echo "$app: $repo@$commit:$path is $got, pinned $obj" >&2; exit 1; }
  git -C "$d" -c gc.auto=0 checkout -q "$commit" -- "$path"
  case "$kind" in
    manifest) cp "$d/$path" "$OUT/$app.yaml" ;;
    manifest-dir) find "$d/$path" -type f \( -name '*.yaml' -o -name '*.yml' \) | LC_ALL=C sort | while read -r f; do cat "$f"; printf '\n---\n'; done > "$OUT/$app.yaml" ;;
    chart) "$HELM" template "$app" "$d/$path" --namespace "$app" > "$OUT/$app.yaml" ;;
    *) echo "$app: unknown kind $kind" >&2; exit 1 ;;
  esac
  echo "$app $repo@$commit:$path ($kind) object $obj sha256 $(sha256sum "$OUT/$app.yaml" | cut -c1-64)"
done < "$WORK/list" | tee "$OUT/SOURCES.txt"
python3 - "$LOCK" "$OUT" "$want_helm" > "$OUT/SOURCES.json" <<'PY'
import hashlib, json, os, sys
lock, out, helm = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
for app, s in lock["apps"].items():
    s["rendered_sha256"] = hashlib.sha256(open(os.path.join(out, app + ".yaml"), "rb").read()).hexdigest()
lock["helm_used"] = helm
print(json.dumps(lock, indent=1))
PY
