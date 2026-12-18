#!/usr/bin/env bash
# Prepare the selected pinned skills after validating their identities and approvals.
set -euo pipefail

ASK_RUNTIME="${ASK_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${ASK_ROOT:-$ASK_RUNTIME}"
MANIFEST="$ROOT/.agents/ask.local/skills/manifest.yaml"
if [[ ! -f "$MANIFEST" ]]; then
  MANIFEST="$ASK_RUNTIME/_ask/skills/manifest.yaml"
fi
exec python3 "$ASK_RUNTIME/_ask/scripts/distribution.py" \
  --root "$ROOT" \
  --manifest "$MANIFEST" \
  --pins "$ASK_RUNTIME/_ask/skills/dependency-pins.json"
