#!/usr/bin/env bash
set -euo pipefail
BAND_RUNTIME="${BAND_RUNTIME:-$(cd "$(dirname "$0")/../.." && pwd)}"
ROOT="${BAND_ROOT:-$BAND_RUNTIME}"
cd "$ROOT"
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  export PYTHONPATH="$BAND_RUNTIME/_band/scripts${PYTHONPATH:+:$PYTHONPATH}"
  exec python3 -m engineering_model --help
fi
if [[ "${1:-}" != "validate" && "${1:-}" != "admit" && "${1:-}" != "show" && "${1:-}" != "edit" && "${1:-}" != "watch" && "${1:-}" != "context" && "${1:-}" != "migrate" ]]; then
  echo "usage: ./band model {validate|admit|show|edit|watch|context|migrate} --work-id <work-id>" >&2
  exit 2
fi
export PYTHONPATH="$BAND_RUNTIME/_band/scripts${PYTHONPATH:+:$PYTHONPATH}"
exec python3 -m engineering_model "$@"
