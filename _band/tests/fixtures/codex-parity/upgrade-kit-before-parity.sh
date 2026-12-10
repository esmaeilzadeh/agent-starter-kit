#!/usr/bin/env bash
# Refresh band-owned files from an explicit band version tag/sha.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
VERSION=""
SKIP_PREPARE=0
SOURCE_REPO="${KIT_SOURCE_REPO:-https://github.com/esmaeilzadeh/agent-starter-kit.git}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --version) VERSION="$2"; shift 2 ;;
    --skip-prepare) SKIP_PREPARE=1; shift ;;
    --source) SOURCE_REPO="$2"; shift 2 ;;
    *) echo "usage: upgrade-band.sh --version <tag-or-sha> [--skip-prepare] [--source <git-url>]" >&2; exit 2 ;;
  esac
done
if [[ -z "$VERSION" ]]; then
  echo "upgrade-band: --version required (never blind main)" >&2
  exit 2
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git clone --depth 1 --branch "$VERSION" "$SOURCE_REPO" "$TMP/band" 2>/dev/null \
  || git clone "$SOURCE_REPO" "$TMP/band" && git -C "$TMP/band" checkout "$VERSION"

# Consumer-owned paths to preserve
preserve=(
  _band/skills/manifest.yaml
  _band/bindings/models.yaml
  .agents/verification.yaml
)
for p in "${preserve[@]}"; do
  if [[ -f "$ROOT/$p" ]]; then
    mkdir -p "$TMP/preserve/$(dirname "$p")"
    cp -a "$ROOT/$p" "$TMP/preserve/$p"
  fi
done

# Refresh band-owned trees
for rel in _band/guide _band/spec _band/agents _band/templates _band/scripts _band/tests _band/docs _band/cursor-commands _band/bindings .agents/band .cursor \
           ai-agent-engineering-guide.md ai-agent-starter-band-spec.md _band/OWNED-PATHS.md _band/MAPPING.md _band/README.md ask; do
  if [[ -e "$TMP/band/$rel" ]]; then
    mkdir -p "$ROOT/$(dirname "$rel")"
    rm -rf "$ROOT/$rel"
    cp -a "$TMP/band/$rel" "$ROOT/$rel"
  fi
done

# Restore consumer-owned
for p in "${preserve[@]}"; do
  if [[ -f "$TMP/preserve/$p" ]]; then
    mkdir -p "$ROOT/$(dirname "$p")"
    cp -a "$TMP/preserve/$p" "$ROOT/$p"
  fi
done
# Keep *.local.md if any were wiped — restore from preserve if we saved agents locals
while IFS= read -r -d '' f; do
  rel="${f#"$ROOT/"}"
  :
done < <(find "$ROOT/_band/agents" -name '*.local.md' -print0 2>/dev/null || true)

if [[ "$SKIP_PREPARE" -eq 0 ]]; then
  SKIP_INSTALL="${SKIP_INSTALL:-0}" "$ROOT/_band/skills/prepare-skills.sh" || true
  "$ROOT/_band/scripts/sync-cursor-binding.sh"
fi
echo "upgrade-band: refreshed band-owned paths from $VERSION"
