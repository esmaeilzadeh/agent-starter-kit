#!/usr/bin/env bash
# Public workflow-reference command surface.
set -euo pipefail
BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
export PYTHONPATH="$BAND_RUNTIME/.agents/band${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m workflow_refs "$@"
