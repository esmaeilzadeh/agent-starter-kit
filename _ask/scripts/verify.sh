#!/usr/bin/env bash
# Run the language-neutral CheckPlan. Logic lives in .agents/ask/verification/.
set -euo pipefail

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  cat <<'EOF'
Usage: ./ask verify [--fresh]

Retain repository verification results when only generated reports/logs changed.
--fresh executes the CheckPlan even when retained evidence still applies.

Checks run as trusted account-local code with filesystem and network access.
Run untrusted changes in isolated CI.
EOF
  exit 0
fi

ASK_RUNTIME="${ASK_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${ASK_ROOT:-$ASK_RUNTIME}"
export ASK_ROOT="${ASK_ROOT:-$ROOT}"
exec python3 "$ASK_RUNTIME/.agents/ask/verification/run.py" "$@"
