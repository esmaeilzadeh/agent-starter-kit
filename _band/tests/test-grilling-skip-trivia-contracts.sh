#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
for f in .agents/band/stages/01-grill.md .agents/band/stages/00-explore.md _band/spec/03-policies-skills-context.md; do
  grep -q 'selectable choices' "$f"
  grep -q 'prepare only selected' "$f"
  grep -q 'manifest' "$f"
done
grep -q "I'll assume" .agents/band/stages/01-grill.md || grep -q 'I’ll assume' .agents/band/stages/01-grill.md
grep -q '0016' _band/docs/adr/0007-grilling-expanded-qa-before-resolution.md
[[ -f _band/docs/adr/0016-grilling-load-bearing-and-skill-before.md ]]
echo "PASS: grilling-skip-trivia contracts mention band-before-prepare, assume-list, ADR 0016"
