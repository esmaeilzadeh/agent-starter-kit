#!/usr/bin/env bash
# Verify workstream preconditions before delegated implement/review/refactor.
set -euo pipefail

BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
cd "$ROOT"

if [[ $# -lt 1 || -z "${1:-}" ]]; then
  echo "usage: check-workstream.sh <work-id> [--allow-dirty] [--acceptance] [--implementation]" >&2
  exit 2
fi
WORK_ID="$1"
ALLOW_DIRTY=0
ACCEPTANCE=0
IMPLEMENTATION=0
shift || true
for arg in "$@"; do
  case "$arg" in
    --allow-dirty) ALLOW_DIRTY=1 ;;
    --acceptance) ACCEPTANCE=1 ;;
    --implementation) IMPLEMENTATION=1 ;;
    *) echo "unknown arg: $arg" >&2; exit 2 ;;
  esac
done

# Document refusal must precede branch/cleanliness/completion-policy refusals.
if [[ -f "$BAND_RUNTIME/_band/scripts/engineering_model/workflow.py" ]]; then
  PYTHONPATH="$BAND_RUNTIME/_band/scripts${PYTHONPATH:+:$PYTHONPATH}" \
    python3 -m engineering_model.workflow --root "$ROOT" --work-id "$WORK_ID"
else
  echo 'EM007_ADMISSION: workstreams require the shared document workflow module and Engineering Model' >&2
  exit 1
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
EXPECTED="agent/${WORK_ID}"
if [[ "$BRANCH" != "$EXPECTED" ]]; then
  echo "check-workstream: branch '${BRANCH}' is not dedicated to work-id '${WORK_ID}' (expected '${EXPECTED}')" >&2
  exit 1
fi

if [[ "$ACCEPTANCE" -eq 1 ]]; then
  exec "$BAND_RUNTIME/_band/scripts/traceability.sh" --root "$ROOT" check-acceptance "$WORK_ID"
fi

if [[ "$ALLOW_DIRTY" -eq 0 ]]; then
  "$BAND_RUNTIME/_band/scripts/check-clean-worktree.sh"
fi

WS="work/${WORK_ID}"
if [[ ! -d "$WS" ]]; then
  echo "check-workstream: missing workstream dir ${WS}" >&2
  exit 1
fi

# Accepted spec: prefer specs/current/* or STATUS CURRENT in specs
SPEC_OK=0
if compgen -G "specs/current/*" > /dev/null; then
  SPEC_OK=1
fi
if [[ "$SPEC_OK" -eq 0 ]]; then
  while IFS= read -r -d '' f; do
    if grep -qiE '^## Status[[:space:]]*$' "$f" 2>/dev/null; then
      # next non-empty line
      st=$(awk 'BEGIN{s=0} /^## Status/{s=1;next} s && NF{print; exit}' "$f")
      if echo "$st" | grep -qiE 'CURRENT|ACCEPTED'; then
        SPEC_OK=1
        break
      fi
    fi
  done < <(find specs -type f -name '*.md' -print0 2>/dev/null || true)
fi
if [[ "$SPEC_OK" -eq 0 ]]; then
  echo "check-workstream: default path incomplete — no accepted specification under specs/current/ (or Status CURRENT)." >&2
  echo "check-workstream: guidance, not a lock. On-path: prepare the spec from accepted defaults, then re-run. Off-path only if the human explicitly left the band." >&2
  exit 1
fi

if [[ ! -f "${WS}/plan.md" ]]; then
  echo "check-workstream: default path incomplete — missing plan ${WS}/plan.md." >&2
  echo "check-workstream: guidance, not a lock. On-path: prepare the plan from accepted defaults, then re-run." >&2
  exit 1
fi

if ! python3 "$BAND_RUNTIME/_band/scripts/intent-confirmation.py" validate --root "$ROOT" --work-id "$WORK_ID"; then
  echo "check-workstream: human confirmation of the complete intent and assumptions is required before implementation." >&2
  exit 1
fi

if [[ -f "${WS}/review.md" ]] && ! grep -qiE '^## Model' "${WS}/review.md"; then
  echo "check-workstream: warning — ${WS}/review.md has no ## Model record" >&2
fi
if [[ -f "${WS}/spec-challenge.md" ]] && ! grep -qiE '^## Model' "${WS}/spec-challenge.md"; then
  echo "check-workstream: warning — ${WS}/spec-challenge.md has no ## Model record" >&2
fi

if [[ "$IMPLEMENTATION" -eq 1 ]]; then
  python3 "$BAND_RUNTIME/_band/scripts/orchestrator-handoff.py" preflight --work-id "$WORK_ID"
fi

echo "check-workstream: ok work-id=${WORK_ID} branch=${BRANCH}"
exit 0
