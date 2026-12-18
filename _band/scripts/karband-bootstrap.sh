#!/usr/bin/env bash
# Overlay the kit into the current git repo. karband calls this only after confirm.
# Env: KARBAND_ROOT  KARBAND_INSTALL_FLAGS (default --skip-prepare)
set -euo pipefail

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "karband: Karband is not applicable in a non-git folder" >&2
  exit 1
fi

TARGET="$(git rev-parse --show-toplevel)"
KIT="${KARBAND_ROOT:-}"
if [[ -z "$KIT" && -x "${KARBAND_DIR:-}/band" && -x "${KARBAND_DIR:-}/_band/scripts/install-band.sh" ]]; then
  KIT="$KARBAND_DIR"
fi
if [[ -z "$KIT" && -x "${XDG_DATA_HOME:-$HOME/.local/share}/karband/band/band" ]]; then
  KIT="${XDG_DATA_HOME:-$HOME/.local/share}/karband/band"
fi
if [[ -z "$KIT" ]]; then
  echo "karband: no Karband cache. Follow README.md's reviewed full-commit installation steps." >&2
  exit 1
fi

CACHE="${XDG_DATA_HOME:-$HOME/.local/share}/karband/band"
if [[ -d "$CACHE" && "$(cd "$CACHE" && pwd -P)" == "$(cd "$KIT" && pwd -P)" ]]; then
  "$KIT/karband" verify-release-cache
fi

# shellcheck disable=SC2086
"$KIT/band" install ${KARBAND_INSTALL_FLAGS:---skip-prepare} "$TARGET"

if [[ ! -f "$TARGET/.band/binding.json" ]]; then
  echo "karband: installation did not produce repository bindings" >&2
  exit 1
fi
