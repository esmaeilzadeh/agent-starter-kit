#!/usr/bin/env bash
# Public workflow-reference command surface.
set -euo pipefail
ASK_RUNTIME="${ASK_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${ASK_ROOT:-$ASK_RUNTIME}"
export PYTHONPATH="$ASK_RUNTIME/.agents/ask${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m workflow_refs "$@"
