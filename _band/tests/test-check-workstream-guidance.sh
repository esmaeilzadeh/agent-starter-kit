#!/usr/bin/env bash
set -euo pipefail
unset BAND_ROOT BAND_RUNTIME BAND_TRACEABILITY_RUNTIME_ROOT
export PYTHONDONTWRITEBYTECODE=1
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add README.md && git commit -q -m init
mkdir -p _band/scripts work/demo/inner-loop
cp "$ROOT/_band/scripts/check-clean-worktree.sh" "$ROOT/_band/scripts/check-workstream.sh" _band/scripts/
cp "$ROOT/_band/scripts/client_ignores.py" _band/scripts/
cp -r "$ROOT/_band/scripts/engineering_model" _band/scripts/
cp -r "$ROOT/_band/scripts/inner_loop" _band/scripts/
mkdir -p .agents
cp -r "$ROOT/.agents/band" .agents/
printf 'schema: band-inner-loop-tasks/v1\nwork_id: demo\ntasks:\n  - id: a\n    depends_on: []\n    owned_paths: [README.md]\n' > work/demo/inner-loop/tasks.yaml
python3 "$ROOT/_band/tests/traceability_support.py" seed-model "$TMP" demo
chmod +x _band/scripts/*.sh
printf 'work/demo/traceability/\nwork/demo/inner-loop/state.*\n__pycache__/\n' > .gitignore
git add . && git commit -q -m band
git checkout -q -b agent/demo
# no spec
python3 _band/scripts/inner_loop/__main__.py --root "$TMP" cas-init demo >/dev/null
set +e
output="$(./_band/scripts/check-workstream.sh demo 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
grep -q 'guidance, not a lock' <<<"$output" || { printf '%s\n' "$output" >&2; exit 1; }
grep -q 'default path incomplete' <<<"$output"
echo "PASS: check-workstream missing spec is guidance wording, not a padlock"
