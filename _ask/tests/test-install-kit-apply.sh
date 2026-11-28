#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
mkdir -p docs
echo consumer > docs/README.md
echo init > README.md
echo 'consumer-cache/' > .gitignore
echo 'client instructions' > AGENTS.md
mkdir -p .cursor/commands .cursor/rules/local .codex/agents
touch .cursor/commands/20-deploy.md .cursor/rules/local/client.mdc .codex/agents/client.toml
git add . && git commit -q -m init
SKIP_INSTALL=1 "$ROOT/_ask/scripts/install-kit.sh" --skip-prepare "$TMP"
test -d "$TMP/_ask"
test -f "$TMP/_ask/scripts/check-clean-worktree.sh"
cmp "$ROOT/_ask/skills/manifest.yaml" .agents/ask.local/skills/manifest.yaml
git add .agents/ask.local/skills/manifest.yaml
test -d "$TMP/.cursor"
test -x "$TMP/ask"
grep -q consumer "$TMP/docs/README.md"
test ! -e "$TMP/scripts/check-clean-worktree.sh"
test ! -d "$TMP/_ask/tests"
for path in spec guide decisions .venv docs/research docs/demo README.md MAPPING.md OWNED-PATHS.md; do
  test ! -e "$TMP/_ask/$path"
done
test ! -e "$TMP/ai-agent-engineering-guide.md"
test ! -e "$TMP/ai-agent-starter-kit-spec.md"
test -z "$(find "$TMP/_ask" -name __pycache__ -o -name '*.pyc')"
for path in policies/workflow.md templates/plan.md scripts/inner_loop/__main__.py ui/streamlit_app.py docs/inner-loop-evidence.md docs/spec-test-traceability.md; do
  test -f "$TMP/_ask/$path"
done
test ! -e "$TMP/askit"
test ! -e "$TMP/install-askit.sh"
grep -qxF 'consumer-cache/' "$TMP/.gitignore"
git check-ignore -q _ask/scripts/check-clean-worktree.sh
for path in ask .agents/ask/stages/00-explore.md .agents/skills/kit-00-explore/SKILL.md \
    .cursor/commands/off-path.md .cursor/commands/00-explore.md \
    .cursor/hooks.json .cursor/hooks/access-preflight.sh .cursor/rules/starter-kit-bootstrap.mdc \
    .cursor/skills/kit-00-explore/SKILL.md .cursor/agents/kit-00-explore.md \
    .codex/agents/kit-00-explore.toml .claude/agents/kit-00-explore.md .opencode/agents/kit-00-explore.md \
    .ask.env.example .ask/README.md; do
  test -f "$path"
  git check-ignore -q "$path"
done
for path in AGENTS.md .cursor/commands/20-deploy.md .cursor/rules/local/client.mdc \
    .codex/agents/client.toml .agents/ask.local/stages/00-explore.md .agents/verification.yaml .ask/tracker.md \
    .ask/tracker-context.md .agents/skills/client-custom/SKILL.md \
    work/demo/inner-loop/state.json work/demo/inner-loop/results/task.json \
    work/demo/traceability/completion.json work/demo/traceability/runs/run/results.json; do
  if git check-ignore --no-index -q "$path"; then
    echo "FAIL: client-owned path ignored: $path" >&2
    exit 1
  fi
done
for path in .ask.env work/demo/inner-loop/state.lock work/demo/inner-loop/worker.log \
    work/demo/traceability/runs/run/stdout.log work/demo/traceability/runs/run/raw.json; do
  git check-ignore --no-index -q "$path"
done
grep -qx 'client instructions' AGENTS.md
git add -f ask
out="$(SKIP_INSTALL=1 "$ROOT/_ask/scripts/install-kit.sh" --skip-prepare "$TMP" 2>&1)"
printf '%s\n' "$out" | grep -q '1 kit paths are still tracked'
test "$(git ls-files -- ask)" = ask
git rm --cached -q -- ask
git check-ignore -q ask
test "$(grep -cxF '/_ask/' "$TMP/.gitignore")" -eq 1
test "$(grep -cxF '# BEGIN AskIt local installation' "$TMP/.gitignore")" -eq 1
"$TMP/ask" --help >/dev/null
"$TMP/ask" sync >/dev/null
mkdir -p _ask/ui/__pycache__
echo 'local workbench cache' > _ask/ui/__pycache__/workbench.pyc
revision="$(git -C "$ROOT" rev-parse HEAD)"
"$ROOT/_ask/scripts/upgrade-kit.sh" --version "$revision" --source "$ROOT" --skip-prepare --target "$TMP"
for path in tests guide spec OWNED-PATHS.md docs/demo docs/research; do
  test ! -e "$TMP/_ask/$path"
done
test -f "$TMP/_ask/ui/streamlit_app.py"
grep -qx 'local workbench cache' _ask/ui/__pycache__/workbench.pyc
grep -qx 'client instructions' AGENTS.md
echo "PASS: install-kit apply leaves docs/ intact and does not overlay root scripts/ or kit tests/"
