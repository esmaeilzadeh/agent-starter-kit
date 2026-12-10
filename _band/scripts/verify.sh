#!/usr/bin/env bash
# Run the language-neutral CheckPlan. Logic lives in .agents/band/verification/.
set -euo pipefail

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  cat <<'EOF'
Usage: ./band verify [--fresh]

Retain repository verification results when only generated reports/logs changed.
--fresh executes the CheckPlan even when retained evidence still applies.

Checks run as trusted account-local code with filesystem and network access.
Run untrusted changes in isolated CI.
EOF
  exit 0
fi

BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
export BAND_ROOT="${BAND_ROOT:-$ROOT}"
exec python3 "$BAND_RUNTIME/.agents/band/verification/run.py" "$@"
