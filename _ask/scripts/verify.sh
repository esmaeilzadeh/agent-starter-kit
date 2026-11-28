#!/usr/bin/env bash
# Run the language-neutral CheckPlan. Logic lives in .agents/ask/verification/.
set -euo pipefail

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  cat <<'EOF'
Usage: ./ask verify

Checks run as trusted account-local code with filesystem and network access.
Run untrusted changes in isolated CI.
EOF
  exit 0
fi
if (($#)); then echo 'verify: unsupported argument' >&2; exit 2; fi

ASK_RUNTIME="${ASK_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${ASK_ROOT:-$ASK_RUNTIME}"
export ASK_ROOT="${ASK_ROOT:-$ROOT}"
exec python3 "$ASK_RUNTIME/.agents/ask/verification/run.py"
