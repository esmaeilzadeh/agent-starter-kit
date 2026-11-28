#!/usr/bin/env bash
# Refresh bindings without copying the runtime into the project.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/../.." && pwd -P)"
ROOT="$(git rev-parse --show-toplevel)"
args=(--skip-prepare)
for arg in "$@"; do
  case "$arg" in
    --prepare) args=() ;;
    --skip-prepare) args=(--skip-prepare) ;;
    --dry-run) args+=(--dry-run) ;;
    *) echo "askit upgrade: unknown argument $arg. Usage: askit upgrade [--prepare] [--dry-run]" >&2; exit 2 ;;
  esac
done
exec python3 "$KIT/_ask/scripts/shared-binding.py" upgrade --root "$ROOT" "${args[@]}"
