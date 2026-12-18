#!/usr/bin/env bash
# Prefer .agents/band/stages over _band/agents when both exist.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/_band/scripts" "$TMP/_band/agents" "$TMP/_band/cursor-commands"
mkdir -p "$TMP/.agents/band/stages"
mkdir -p "$TMP/.band"
cp "$ROOT/band" "$TMP/band"
printf '%s\n' '{"schema":"karband-binding/v1"}' > "$TMP/.band/binding.json"
cp "$ROOT/_band/scripts/sync-cursor-binding.sh" "$TMP/_band/scripts/"
cp "$ROOT/_band/scripts/sync-runtime-agents.py" "$TMP/_band/scripts/"
cp "$ROOT/_band/scripts/sync-codex-skills.py" "$TMP/_band/scripts/"
cp -a "$ROOT/_band/bindings" "$TMP/_band/bindings"
if [[ -d "$ROOT/.agents/band/bindings" ]]; then
  mkdir -p "$TMP/.agents/band/bindings"
  cp -a "$ROOT/.agents/band/bindings/." "$TMP/.agents/band/bindings/"
fi

printf '%s\n' 'old-canary-do-not-emit' > "$TMP/_band/agents/06-implement.md"
printf '%s\n' 'new-canary-from-agents-ask' > "$TMP/.agents/band/stages/06-implement.md"

(cd "$TMP" && BAND_ROOT="$TMP" ./band sync >/dev/null)

skill="$TMP/.cursor/skills/band-06-implement/SKILL.md"
grep -q 'new-canary-from-agents-ask' "$skill"
if grep -q 'old-canary-do-not-emit' "$skill"; then
  echo "FAIL: sync used _band/agents while .agents/band/stages existed" >&2
  exit 1
fi
grep -q '.agents/band/stages/06-implement.md' "$skill"

echo "PASS: sync prefers .agents/band/stages over _band/agents"
