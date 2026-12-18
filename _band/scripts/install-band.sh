#!/usr/bin/env bash
# Explicitly bind one client repository to the shared installation.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/../.." && pwd -P)"
if [[ $# -eq 0 ]]; then echo 'Usage: karband install [--skip-prepare] [--dry-run] <repository>' >&2; exit 2; fi
target="${!#}"
args=("${@:1:$#-1}")
exec python3 "$KIT/_band/scripts/shared-binding.py" install "${args[@]}" --root "$target"
