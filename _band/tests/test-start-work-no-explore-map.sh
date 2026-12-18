#!/usr/bin/env bash
# start-work must not seed explore-map.md (00 creates it; real skip leaves none)
set -euo pipefail
unset BAND_ROOT BAND_RUNTIME BAND_TRACEABILITY_RUNTIME_ROOT
export PYTHONDONTWRITEBYTECODE=1
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q -b main "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo x > README.md
git add README.md && git commit -q -m init
mkdir -p _band/scripts _band/templates
cp "$ROOT/_band/scripts/check-clean-worktree.sh" "$ROOT/_band/scripts/access-check.sh" "$ROOT/_band/scripts/start-work.sh" _band/scripts/
cp -r "$ROOT/_band/scripts/inner_loop" _band/scripts/
chmod +x _band/scripts/*.sh
cp "$ROOT/_band/templates/"*.md "$ROOT/_band/templates/"*.json _band/templates/ 2>/dev/null || \
  cp "$ROOT/_band/templates/"* _band/templates/
git add _band && git commit -q -m kit
git branch develop
./_band/scripts/start-work.sh demo
common="$(git rev-parse --git-common-dir)"
[[ "$common" == /* ]] || common="$PWD/$common"
test -f "$common/band-locks/references.lock"
test -f "$common/ask-locks/references.lock"
if [[ -e work/demo/explore-map.md ]]; then
  echo "FAIL: start-work must not seed explore-map.md" >&2
  exit 1
fi
test -f work/demo/intent.md
echo "PASS: start-work does not seed explore-map.md"
