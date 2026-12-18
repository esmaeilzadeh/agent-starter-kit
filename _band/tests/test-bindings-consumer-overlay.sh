#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git init -q "$TMP"
cd "$TMP"
git config user.email t@e.com
git config user.name t
echo init > README.md
git add README.md && git commit -q -m init
mkdir -p _band/{bindings,skills,agents}
echo 'canary: keep-me' > _band/bindings/models.yaml
cp "$ROOT/_band/skills/manifest.yaml" _band/skills/manifest.yaml
echo '# project pins' >> _band/skills/manifest.yaml
echo 'project stage override' > _band/agents/01-grill.local.md
SKIP_INSTALL=1 "$ROOT/_band/scripts/install-band.sh" --skip-prepare "$TMP"
cmp _band/bindings/models.yaml .agents/band.local/bindings/models.yaml
cmp _band/skills/manifest.yaml .agents/band.local/skills/manifest.yaml
cmp _band/agents/01-grill.local.md .agents/band.local/stages/01-grill.md
grep -q 'karband stage 01-grill' .cursor/commands/01-grill.md
"$ROOT/karband" stage 01-grill > "$TMP/stage.md"
grep -q 'project stage override' "$TMP/stage.md"
git add .agents/band.local
printf 'codex:\n  01-grill: gpt-6.1-sol\n' > .agents/band.local/bindings/models.yaml
SKIP_INSTALL=1 "$ROOT/_band/scripts/install-band.sh" --skip-prepare "$TMP"
grep -qx '  01-grill: gpt-6.1-sol' .agents/band.local/bindings/models.yaml
grep -qx 'model = "gpt-6.1-sol"' .codex/agents/band-01-grill.toml
echo "PASS: install-band migrates legacy project configuration and preserves tracked overrides"
