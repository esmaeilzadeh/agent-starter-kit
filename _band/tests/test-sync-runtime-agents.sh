#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
TMP="$(mktemp -d)"
MODELS_PATH=".agents/band.local/bindings/models.yaml"
if [[ -e "$MODELS_PATH" || -L "$MODELS_PATH" ]]; then
  cp -a "$MODELS_PATH" "$TMP/models.yaml"
  touch "$TMP/models-present"
fi
OWNERSHIP_PATH="$(git rev-parse --git-path karband-transactions)/owned-files.json"
if [[ -f "$OWNERSHIP_PATH" ]]; then
  cp "$OWNERSHIP_PATH" "$TMP/owned-files.json"
  touch "$TMP/owned-files-present"
fi
PROJECTION_DIRS=(
  .cursor/agents
  .claude/agents
  .codex/agents
  .opencode/agents
)
for index in "${!PROJECTION_DIRS[@]}"; do
  projection_dir="${PROJECTION_DIRS[$index]}"
  if [[ -d "$projection_dir" ]]; then
    cp -a "$projection_dir" "$TMP/projection-$index"
    touch "$TMP/present-$index"
  fi
done

restore_projections() {
  rm -f "$MODELS_PATH"
  if [[ -e "$TMP/models-present" ]]; then
    cp -a "$TMP/models.yaml" "$MODELS_PATH"
  fi
  for index in "${!PROJECTION_DIRS[@]}"; do
    projection_dir="${PROJECTION_DIRS[$index]}"
    rm -rf "$projection_dir"
    if [[ -e "$TMP/present-$index" ]]; then
      cp -a "$TMP/projection-$index" "$projection_dir"
    fi
  done
  if [[ -e "$TMP/owned-files-present" ]]; then
    cp "$TMP/owned-files.json" "$OWNERSHIP_PATH"
  else
    rm -f "$OWNERSHIP_PATH"
  fi
  rm -rf "$TMP"
}
trap restore_projections EXIT

# Exercise unconfirmed runtime defaults independently of this project's consent.
mkdir -p "$(dirname "$MODELS_PATH")"
rm -f "$MODELS_PATH"
printf '# Unconfirmed fixture model defaults\n' > "$MODELS_PATH"

# Portable defaults and protocol must not name vendor slugs.
if grep -qiE 'grok|composer-|claude-|gpt-|sonnet|opus|haiku|fable|muse-' \
  .agents/band/bindings/models.defaults.yaml; then
  echo "FAIL: models.defaults.yaml contains a vendor slug" >&2
  exit 1
fi
if grep -qiE 'grok-|composer-|claude-sonnet|gpt-5|haiku|opus|fable' \
  .agents/band/stages/07-review.md; then
  echo "FAIL: 07-review.md contains a vendor slug" >&2
  exit 1
fi

./_band/scripts/sync-cursor-binding.sh >/dev/null

grep -q 'model: "grok-4.6"' .cursor/agents/band-07-review.md
grep -q 'readonly: true' .cursor/agents/band-07-review.md
grep -q 'model: "composer-2.5"' .cursor/agents/band-06-implement.md
grep -q 'model: "sonnet"' .claude/agents/band-07-review.md
grep -q 'model = "gpt-6-luna"' .codex/agents/band-06-implement.toml

test -f .opencode/agents/band-06-implement.md
grep -q '^description:' .opencode/agents/band-06-implement.md
grep -q '^mode: subagent$' .opencode/agents/band-06-implement.md
grep -q '^model:' .opencode/agents/band-06-implement.md
if grep -qE '^(tools|maxSteps):' .opencode/agents/band-06-implement.md; then
  echo "FAIL: OpenCode agent emits deprecated tools/maxSteps" >&2
  exit 1
fi
grep -q 'edit: deny' .opencode/agents/band-07-review.md

env -u BAND_WORK_ID BAND_RISK=HIGH python3 _band/scripts/sync-runtime-agents.py >/dev/null
grep -q 'model: "kimi-k3"' .cursor/agents/band-07-review.md
grep -q 'model = "gpt-6-astra"' .codex/agents/band-07-review.toml
env -u BAND_WORK_ID BAND_MODEL_07_REVIEW=thinking python3 _band/scripts/sync-runtime-agents.py >/dev/null
grep -q 'model: "grok-4.6"' .cursor/agents/band-07-review.md
grep -q 'model = "gpt-6.1-sol"' .codex/agents/band-07-review.toml
./_band/scripts/sync-cursor-binding.sh >/dev/null

if [[ "${ASK_SYNC_TEST_FORCE_FAILURE:-0}" == "1" ]]; then
  echo "FAIL: forced post-sync failure for cleanup verification" >&2
  exit 97
fi

env -u KARBAND_TRANSACTION_ACTIVE python3 -m unittest discover -s _band/tests -p test_codex_effort.py

echo "PASS: sync writes per-runtime Review/Implement models; defaults and 07-review have no slugs"
