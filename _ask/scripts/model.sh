#!/usr/bin/env bash
set -euo pipefail
ASK_RUNTIME="${ASK_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${ASK_ROOT:-$ASK_RUNTIME}"
cd "$ROOT"
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  export PYTHONPATH="$ASK_RUNTIME/_ask/scripts${PYTHONPATH:+:$PYTHONPATH}"
  exec python3 -m engineering_model --help
fi
if [[ "${1:-}" != "validate" && "${1:-}" != "admit" && "${1:-}" != "show" && "${1:-}" != "edit" && "${1:-}" != "watch" && "${1:-}" != "context" && "${1:-}" != "migrate" ]]; then
  echo "usage: ./ask model {validate|admit|show|edit|watch|context|migrate} --work-id <work-id>" >&2
  exit 2
fi
export PYTHONPATH="$ASK_RUNTIME/_ask/scripts${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m engineering_model "$@"
