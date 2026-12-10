#!/usr/bin/env bash
# Prepare the selected pinned skills after validating their identities and approvals.
set -euo pipefail

BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
MANIFEST="$ROOT/.agents/band.local/skills/manifest.yaml"
if [[ ! -f "$MANIFEST" ]]; then
  MANIFEST="$BAND_RUNTIME/_band/skills/manifest.yaml"
fi
exec python3 "$BAND_RUNTIME/_band/scripts/distribution.py" \
  --root "$ROOT" \
  --manifest "$MANIFEST" \
  --pins "$BAND_RUNTIME/_band/skills/dependency-pins.json"
