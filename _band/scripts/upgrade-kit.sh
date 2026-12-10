#!/usr/bin/env bash
# Refresh bindings without copying the runtime into the project.
set -euo pipefail
BAND="$(cd "$(dirname "$0")/../.." && pwd -P)"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
args=(--skip-prepare)
while (($#)); do
  case "$1" in
    --target) ROOT="$(cd "${2:?target required}" && pwd -P)"; shift 2 ;;
    --prepare) args=(); shift ;;
    --skip-prepare) args=(--skip-prepare); shift ;;
    --dry-run) args+=(--dry-run); shift ;;
    *) echo "karband upgrade: unknown argument $1. Usage: karband upgrade [--prepare] [--dry-run]" >&2; exit 2 ;;
  esac
done
exec python3 "$BAND/_band/scripts/shared-binding.py" upgrade --root "$ROOT" "${args[@]}"
