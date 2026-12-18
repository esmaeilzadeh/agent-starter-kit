#!/usr/bin/env bash
# Create a dedicated work branch and workstream skeleton for <work-id>.
set -euo pipefail

usage='Usage: karband start-work <work-id>'
if [[ $# -eq 1 && ( "$1" == --help || "$1" == -h ) ]]; then
  printf '%s\n' "$usage"
  exit 0
fi
if [[ $# -ne 1 || -z "${1:-}" || "$1" == -* ]]; then
  printf '%s\n' "$usage" >&2
  exit 2
fi

BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
cd "$ROOT"

WORK_ID="$1"
BRANCH="agent/${WORK_ID}"

"$BAND_RUNTIME/_band/scripts/check-clean-worktree.sh"
"$BAND_RUNTIME/_band/scripts/access-check.sh"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "start-work: not a git repository" >&2
  exit 2
fi

TPL="$BAND_RUNTIME/_band/templates"
for required in intent.md plan.md review.md verification.json acceptance.md engineering-model.json; do
  if [[ ! -f "$TPL/$required" ]]; then
    echo "start-work: required template is missing: $TPL/$required" >&2
    exit 1
  fi
done

# Base new workstreams on develop. Fail closed if that branch is missing.
if git show-ref --verify --quiet refs/heads/develop; then
  BASE=develop
elif git show-ref --verify --quiet refs/remotes/origin/develop; then
  BASE=origin/develop
else
  echo "start-work: create a local 'develop' branch first (Git-flow integration branch)." >&2
  echo "start-work: refusing to branch from main/master." >&2
  exit 1
fi

# Owner refs are part of the project inventory. Serialize their publication
# with capture_project through the persistent Git-common-dir lock.
COMMON_DIR="$(git rev-parse --git-common-dir)"
if [[ "$COMMON_DIR" != /* ]]; then COMMON_DIR="$ROOT/$COMMON_DIR"; fi
mkdir -p "$COMMON_DIR/ask-locks" "$COMMON_DIR/band-locks"
exec {LEGACY_REF_LOCK_FD}>>"$COMMON_DIR/ask-locks/references.lock"
exec {REF_LOCK_FD}>>"$COMMON_DIR/band-locks/references.lock"
flock -x "$LEGACY_REF_LOCK_FD"
flock -x "$REF_LOCK_FD"
if git show-ref --verify --quiet "refs/heads/${BRANCH}"; then
  git checkout -q "$BRANCH"
else
  git checkout -q -b "$BRANCH" "$BASE"
fi
WS="work/${WORK_ID}"
mkdir -p "$WS"
# Seed from templates when missing
copy_tpl() {
  local src="$1" dest="$2"
  if [[ ! -e "$dest" ]]; then
    cp "$src" "$dest"
  fi
}
# explore-map.md is created only when 00 Explore runs (real skip leaves no map)
copy_tpl "$TPL/intent.md" "$WS/intent.md"
copy_tpl "$TPL/plan.md" "$WS/plan.md"
copy_tpl "$TPL/review.md" "$WS/review.md"
copy_tpl "$TPL/verification.json" "$WS/verification.json"
copy_tpl "$TPL/acceptance.md" "$WS/acceptance.md"
python3 - "$TPL/engineering-model.json" "$WS/engineering-model.json" "$WORK_ID" <<'PY'
import json
from pathlib import Path
import sys

template, destination, work_id = sys.argv[1:]
path = Path(destination)
if not path.exists() and not path.is_symlink():
    model = json.loads(Path(template).read_text(encoding="utf-8"))
    model["work_id"] = work_id
    model["nodes"][0]["title"] = work_id.replace("-", " ")
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(model, indent=2) + "\n")
PY

flock -u "$REF_LOCK_FD"
exec {REF_LOCK_FD}>&-

echo "start-work: work-id=${WORK_ID}"
echo "start-work: branch=$(git rev-parse --abbrev-ref HEAD)"
echo "start-work: HEAD=$(git rev-parse HEAD)"
echo "start-work: workstream=${WS}"
