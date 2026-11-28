#!/usr/bin/env bash
# Overlay the kit into the current git repo. askit calls this only after confirm.
# Env: ASKIT_KIT_ROOT  ASKIT_INSTALL_FLAGS (default --skip-prepare)
set -euo pipefail

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "askit: ask is not applicable in a non-git folder" >&2
  exit 1
fi

TARGET="$(git rev-parse --show-toplevel)"
KIT="${ASKIT_KIT_ROOT:-}"
if [[ -z "$KIT" && -x "${ASKIT_DIR:-}/ask" && -x "${ASKIT_DIR:-}/_ask/scripts/install-kit.sh" ]]; then
  KIT="$ASKIT_DIR"
fi
if [[ -z "$KIT" && -x "${XDG_DATA_HOME:-$HOME/.local/share}/askit/kit/ask" ]]; then
  KIT="${XDG_DATA_HOME:-$HOME/.local/share}/askit/kit"
fi
if [[ -z "$KIT" ]]; then
  echo "askit: no kit cache. Follow README.md's reviewed full-commit installation steps." >&2
  exit 1
fi

CACHE="${XDG_DATA_HOME:-$HOME/.local/share}/askit/kit"
if [[ -d "$CACHE" && "$(cd "$CACHE" && pwd -P)" == "$(cd "$KIT" && pwd -P)" ]]; then
  "$KIT/askit" verify-release-cache
fi

# shellcheck disable=SC2086
"$KIT/ask" install ${ASKIT_INSTALL_FLAGS:---skip-prepare} "$TARGET"

if [[ ! -f "$TARGET/.ask/binding.json" ]]; then
  echo "askit: installation did not produce repository bindings" >&2
  exit 1
fi
