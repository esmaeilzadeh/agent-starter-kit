#!/usr/bin/env bash
# Refresh kit-owned files from the runtime alongside the trusted launcher.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/../.." && pwd -P)"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
PREPARE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) ROOT="$(cd "${2:?missing target directory}" && pwd -P)"; shift 2 ;;
    --prepare) PREPARE=1; shift ;;
    --skip-prepare) PREPARE=0; shift ;;
    -h|--help) echo 'Usage: askit upgrade [--prepare]'; exit 0 ;;
    *) echo "askit upgrade: unknown argument $1. Install the desired AskIt package first, then run askit upgrade." >&2; exit 2 ;;
  esac
done
if [[ -z "$ROOT" || "$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null || true)" != "$ROOT" ]]; then
  echo "upgrade-kit: target must be a Git repository root: $ROOT" >&2
  exit 2
fi
if [[ -x "$ROOT/askit" && -f "$ROOT/_ask/OWNED-PATHS.md" ]]; then
  echo 'upgrade-kit: update the AskIt source checkout with Git.' >&2
  exit 2
fi

refresh_paths=()
while IFS= read -r rel; do
  case "$rel" in
    .gitignore|.cursor|.codex/hooks.json|.ask.env.example|.ask/README.md) ;;
    *) refresh_paths+=("$rel") ;;
  esac
done < "$KIT/_ask/scripts/client-runtime-paths.txt"
refresh_paths+=(.cursor/hooks/access-preflight.sh .cursor/rules/starter-kit-bootstrap.mdc)

if [[ "${ASKIT_TRANSACTION_ACTIVE:-0}" != "1" ]]; then
  args=(python3 "$KIT/_ask/scripts/write-transaction.py" run --root "$ROOT")
  if [[ "$PREPARE" -eq 1 && "${SKIP_INSTALL:-0}" != 1 ]]; then
    args+=(--refresh-prepared-skills)
  fi
  for rel in \
    "${refresh_paths[@]}" .agents/ask.local .agents/skills \
    .cursor .codex/agents .codex/hooks.json .claude/agents .opencode/agents .gitignore \
    AGENTS.md AGENTS.override.md .claude/rules/askit.md; do
    args+=(--path "$rel")
  done
  args+=(--input-path .ask.env.example --input-path .ask/README.md)
  args+=(-- bash "$KIT/_ask/scripts/upgrade-kit.sh" --target "{target}")
  [[ "$PREPARE" -eq 0 ]] || args+=(--prepare)
  "${args[@]}"
  version='the local AskIt runtime'
  if [[ -f "$KIT/release-version" ]]; then
    version="AskIt $(<"$KIT/release-version")"
  fi
  echo "upgrade-kit: refreshed kit-owned paths from $version"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Migrate legacy project settings before replacing the stock kit trees.
bash "$KIT/_ask/scripts/copy-project-config.sh" "$ROOT" "$KIT/_ask/skills/manifest.yaml"

preserve=(_ask/skills/manifest.yaml _ask/bindings/models.yaml)
for rel in "${preserve[@]}"; do
  if [[ -f "$ROOT/$rel" ]]; then
    mkdir -p "$TMP/preserve/$(dirname "$rel")"
    cp -a "$ROOT/$rel" "$TMP/preserve/$rel"
  fi
done

for rel in "${refresh_paths[@]}"; do
  if [[ -d "$KIT/$rel" && -d "$ROOT/$rel" ]]; then
    rsync -a --delete --exclude __pycache__/ --exclude '*.pyc' "$KIT/$rel/" "$ROOT/$rel/"
  else
    mkdir -p "$(dirname "$ROOT/$rel")"
    rm -rf "$ROOT/$rel"
    cp -a "$KIT/$rel" "$ROOT/$rel"
  fi
done

for rel in "${preserve[@]}"; do
  if [[ -f "$TMP/preserve/$rel" ]]; then
    cp -a "$TMP/preserve/$rel" "$ROOT/$rel"
  fi
done

if [[ "$PREPARE" -eq 1 ]]; then
  SKIP_INSTALL="${SKIP_INSTALL:-0}" "$ROOT/_ask/skills/prepare-skills.sh"
fi
(cd "$ROOT" && ASK_ROOT="$ROOT" ASK_WORK_ID= ./_ask/scripts/sync-cursor-binding.sh)
python3 "$ROOT/_ask/scripts/client-hooks.py" "$ROOT"
python3 "$KIT/_ask/scripts/client_ignores.py" "$ROOT" "$KIT"
