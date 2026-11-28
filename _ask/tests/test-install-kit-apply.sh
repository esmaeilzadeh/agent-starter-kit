#!/usr/bin/env bash
set -euo pipefail
unset ASK_ROOT ASK_RUNTIME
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
SKIP_INSTALL=1 "$ROOT/_ask/scripts/install-kit.sh" --skip-prepare "$TMP"
test ! -e _ask
test ! -e .agents/ask
test -f .ask/binding.json
test -x ask
cmp "$ROOT/_ask/skills/manifest.yaml" .agents/ask.local/skills/manifest.yaml
grep -qx consumer docs/README.md
grep -qx 'client instructions' AGENTS.md
grep -qx 'consumer-cache/' .gitignore
for path in ask .ask/binding.json AGENTS.md .agents/skills/kit-00-explore/SKILL.md \
    .cursor/hooks.json .codex/hooks.json .cursor/commands/20-deploy.md \
    .cursor/rules/local/client.mdc .codex/agents/client.toml .agents/verification.yaml \
    .agents/ask.local/stages/00-explore.md work/demo/plan.md; do
  if git check-ignore --no-index -q "$path"; then
    echo "FAIL: portable binding or client path ignored: $path" >&2; exit 1
  fi
done
for path in .ask.env work/demo/inner-loop/state.lock work/demo/traceability/runs/run/stdout.log; do
  git check-ignore --no-index -q "$path"
done
ASK_ROOT="$TMP" "$ROOT/ask" sync >/dev/null
"$ROOT/askit" upgrade >/dev/null
"$ROOT/askit" session > "$TMP/session-output"
grep -q 'AskIt session instructions' "$TMP/session-output"
grep -qx 'client instructions' AGENTS.md
echo 'PASS: binding-only install/refresh preserves product files and unrelated adapters'
