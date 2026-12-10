#!/usr/bin/env bash
set -euo pipefail
BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
export PYTHONPATH="$BAND_RUNTIME/.agents/band${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m verification.traceability.cli "$@"
