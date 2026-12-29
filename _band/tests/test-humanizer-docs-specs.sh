#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
for f in .agents/band/stages/02-spec.md .agents/band/stages/03-spec-challenge.md .agents/band/stages/04-spec-change.md .cursor/rules/humanizer-docs-specs.mdc .cursor/rules/writing-for-agents-machine-docs.mdc; do
  if rg -q 'follow it in embedded mode|prepare it with|/skills/(humanizer|writing-for-agents)/SKILL.md' "$f"; then
    echo "FAIL: $f requires a community skill" >&2
    exit 1
  fi
done
echo "PASS: documentation guidance requires no community skills"
