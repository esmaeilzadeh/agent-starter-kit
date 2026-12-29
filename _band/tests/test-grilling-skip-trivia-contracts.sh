#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
for f in .agents/band/stages/01-grill.md .agents/band/stages/00-explore.md _band/spec/03-policies-skills-context.md; do
  grep -q 'canonical source' "$f"
  grep -Eq 'unknown revision|revision unknown|label it unknown' "$f"
  grep -q 'official sources and passing scans can contain harmful instructions' "$f"
  grep -Eq 'independent(ly)?.*install|install.*independent' "$f"
done
grep -q 'selectable choices' .agents/band/stages/01-grill.md
grep -q "I'll assume" .agents/band/stages/01-grill.md || grep -q 'I’ll assume' .agents/band/stages/01-grill.md
grep -q '0016' _band/docs/adr/0007-grilling-expanded-qa-before-resolution.md
[[ -f _band/docs/adr/0016-grilling-load-bearing-and-skill-before.md ]]
echo "PASS: grilling contracts preserve intent choices, assumptions, and user-managed skill guidance"
