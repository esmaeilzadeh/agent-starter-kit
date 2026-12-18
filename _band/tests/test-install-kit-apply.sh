#!/usr/bin/env bash
set -euo pipefail
unset BAND_ROOT BAND_RUNTIME
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
mkdir -p docs .cursor/commands .cursor/rules/local .codex/agents
printf 'consumer\n' > docs/README.md
printf 'consumer-cache/\n' > .gitignore
printf 'client instructions\n' > AGENTS.md
touch .cursor/commands/20-deploy.md .cursor/rules/local/client.mdc .codex/agents/client.toml
SKIP_INSTALL=1 "$ROOT/_band/scripts/install-band.sh" --skip-prepare "$TMP"
test ! -e _band
test ! -e .agents/band
test -f .band/binding.json
test -x band
cmp "$ROOT/_band/skills/manifest.yaml" .agents/band.local/skills/manifest.yaml
grep -qx consumer docs/README.md
grep -qx 'client instructions' AGENTS.md
grep -qx 'consumer-cache/' .gitignore
for path in band .band/binding.json AGENTS.md .agents/skills/band-00-explore/SKILL.md \
    .cursor/hooks.json .codex/hooks.json .cursor/commands/20-deploy.md \
    .cursor/rules/local/client.mdc .codex/agents/client.toml .agents/verification.yaml \
    .agents/band.local/stages/00-explore.md work/demo/plan.md; do
  if git check-ignore --no-index -q "$path"; then
    echo "FAIL: portable binding or client path ignored: $path" >&2; exit 1
  fi
done
for path in .band.env work/demo/inner-loop/state.lock work/demo/traceability/runs/run/stdout.log; do
  git check-ignore --no-index -q "$path"
done
BAND_ROOT="$TMP" "$ROOT/band" sync >/dev/null
"$ROOT/karband" upgrade >/dev/null
"$ROOT/karband" session > "$TMP/session-output"
grep -q 'Karband session instructions' "$TMP/session-output"
grep -qx 'client instructions' AGENTS.md
echo 'PASS: binding-only install/refresh preserves product files and unrelated adapters'
