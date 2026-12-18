#!/usr/bin/env bash
set -euo pipefail
unset BAND_ROOT BAND_RUNTIME BAND_TRACEABILITY_RUNTIME_ROOT
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add README.md && git commit -q -m init
mkdir -p _band/scripts results/demo .agents/band
cp "$ROOT/_band/scripts/check-clean-worktree.sh" "$ROOT/_band/scripts/record-run.sh" _band/scripts/
cp -a "$ROOT/_band/scripts/inner_loop" _band/scripts/
mkdir -p .agents/band/workflow_refs
cp "$ROOT"/.agents/band/workflow_refs/*.py .agents/band/workflow_refs/
chmod +x _band/scripts/*.sh
echo "lr: 0.1" > results/demo/config.yaml
git add _band results .agents && git commit -q -m cfg
sha="$(git rev-parse HEAD)"
./_band/scripts/record-run.sh --run-id demo --commit-sha "$sha" --metric 0.91
test -f results/demo/run_manifest.json
grep -q 'repository-runs/run/1@1' results/demo/run_manifest.json
! grep -q "$sha" results/demo/run_manifest.json
grep -q '0.91' results/demo/summary.json
grep -q demo results/RUN_REGISTRY.md
grep -q "$sha" results/references/integrity.json
grep -q 'source_bindings' results/references/integrity.json
# Dirty worktree and missing SHA still refuse.
set +e
./_band/scripts/record-run.sh --run-id dirty --commit-sha "$sha" --metric 0.1 >/dev/null 2>&1
code=$?
./_band/scripts/record-run.sh --run-id missing-sha --metric 0.1 >/dev/null 2>&1
missing_code=$?
set -e
[[ "$code" -ne 0 && "$missing_code" -ne 0 ]]
git add results && git commit -q -m "record run fixture"
clean_sha="$(git rev-parse HEAD)"
# SHA != HEAD and missing config still refuse after a clean checkpoint.
set +e
./_band/scripts/record-run.sh --run-id wrong-sha --commit-sha deadbeef --metric 0.1 >/dev/null 2>&1
wrong_code=$?
./_band/scripts/record-run.sh --run-id missing-config --commit-sha "$clean_sha" --metric 0.1 >/dev/null 2>&1
config_code=$?
set -e
[[ "$wrong_code" -ne 0 && "$config_code" -ne 0 ]]
echo "PASS: record-run writes manifest and refuses SHA ≠ HEAD"
