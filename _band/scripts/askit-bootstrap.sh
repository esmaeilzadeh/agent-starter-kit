#!/usr/bin/env bash
# Overlay the band into the current git repo. karband calls this only after confirm.
# Env: KARBAND_KIT_ROOT  KARBAND_INSTALL_FLAGS (default --skip-prepare)
set -euo pipefail

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "karband: ask is not applicable in a non-git folder" >&2
  exit 1
fi

TARGET="$(git rev-parse --show-toplevel)"
BAND="${KARBAND_KIT_ROOT:-}"
if [[ -z "$BAND" && -x "${KARBAND_DIR:-}/ask" && -x "${KARBAND_DIR:-}/_band/scripts/install-band.sh" ]]; then
  BAND="$KARBAND_DIR"
fi
if [[ -z "$BAND" && -x "${XDG_DATA_HOME:-$HOME/.local/share}/karband/band/ask" ]]; then
  BAND="${XDG_DATA_HOME:-$HOME/.local/share}/karband/band"
fi
if [[ -z "$BAND" ]]; then
  echo "karband: no band cache. Follow README.md's reviewed full-commit installation steps." >&2
  exit 1
fi

CACHE="${XDG_DATA_HOME:-$HOME/.local/share}/karband/band"
if [[ -d "$CACHE" && "$(cd "$CACHE" && pwd -P)" == "$(cd "$BAND" && pwd -P)" ]]; then
  "$BAND/karband" verify-release-cache
fi

# shellcheck disable=SC2086
"$BAND/ask" install ${KARBAND_INSTALL_FLAGS:---skip-prepare} "$TARGET"

if [[ ! -f "$TARGET/.band/binding.json" ]]; then
  echo "karband: installation did not produce repository bindings" >&2
  exit 1
fi
