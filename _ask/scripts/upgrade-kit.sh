#!/usr/bin/env bash
# Refresh kit-owned files from an explicit kit version tag/sha.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd -P)"
SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/$(basename "${BASH_SOURCE[0]}")"
VERSION=""
EXPECTED_COMMIT=""
SKIP_PREPARE=0
SOURCE_REPO="${KIT_SOURCE_REPO:-https://github.com/esmaeilzadeh/agent-starter-kit.git}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --version) VERSION="$2"; shift 2 ;;
    --expected-commit) EXPECTED_COMMIT="$2"; shift 2 ;;
    --target) ROOT="$(cd "$2" && pwd -P)"; shift 2 ;;
    --skip-prepare) SKIP_PREPARE=1; shift ;;
    --source) SOURCE_REPO="$2"; shift 2 ;;
    *) echo "usage: upgrade-kit.sh --version <tag-or-sha> [--target <consumer-repo>] [--skip-prepare] [--source <git-url>]" >&2; exit 2 ;;
  esac
done
if [[ -z "$VERSION" ]]; then
  echo "upgrade-kit: --version required (never blind main)" >&2
  exit 2
fi
if [[ -z "$EXPECTED_COMMIT" && "$VERSION" =~ ^[0-9a-f]{40}$ ]]; then
  EXPECTED_COMMIT="$VERSION"
fi
if [[ ! "$EXPECTED_COMMIT" =~ ^[0-9a-f]{40}$ ]]; then
  echo "upgrade-kit: a full expected commit is required (--expected-commit or a full-SHA --version)" >&2
  exit 2
fi

if [[ "$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null || true)" != "$ROOT" ]]; then
  echo "upgrade-kit: target must be a Git repository root: $ROOT" >&2
  exit 2
fi

runtime_paths=()
while IFS= read -r rel; do
  runtime_paths+=("$rel")
done < "$(dirname "$SCRIPT_PATH")/client-runtime-paths.txt"
refresh_paths=()
for rel in "${runtime_paths[@]}"; do
  case "$rel" in
    .gitignore|.cursor|.codex/hooks.json|.ask.env.example|.ask/README.md) ;;
    *) refresh_paths+=("$rel") ;;
  esac
done
refresh_paths+=(.cursor/hooks/access-preflight.sh .cursor/rules/starter-kit-bootstrap.mdc)
SOURCE_CHECKOUT=0
if [[ -x "$ROOT/askit" && -f "$ROOT/_ask/OWNED-PATHS.md" ]]; then
  SOURCE_CHECKOUT=1
  refresh_paths+=(_ask/guide _ask/spec _ask/tests _ask/docs _ask/OWNED-PATHS.md
    _ask/MAPPING.md _ask/README.md ai-agent-engineering-guide.md ai-agent-starter-kit-spec.md)
fi

if [[ "${ASKIT_TRANSACTION_ACTIVE:-0}" != "1" ]]; then
  args=(python3 "$(dirname "$SCRIPT_PATH")/write-transaction.py" run --root "$ROOT")
  if [[ "$SKIP_PREPARE" -eq 0 && "${SKIP_INSTALL:-0}" != 1 ]]; then
    args+=(--refresh-prepared-skills)
  fi
  for rel in \
    "${refresh_paths[@]}" .agents/ask.local .agents/skills \
    .cursor .codex/agents .codex/hooks.json .claude/agents .opencode/agents .gitignore \
    AGENTS.md AGENTS.override.md .claude/rules/askit.md; do
    args+=(--path "$rel")
  done
  args+=(--input-path askit --input-path .ask.env.example --input-path .ask/README.md)
  args+=(-- bash "$SCRIPT_PATH" --version "$VERSION" --target "{target}")
  [[ -z "$EXPECTED_COMMIT" ]] || args+=(--expected-commit "$EXPECTED_COMMIT")
  [[ "$SKIP_PREPARE" -eq 0 ]] || args+=(--skip-prepare)
  args+=(--source "$SOURCE_REPO")
  exec "${args[@]}"
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
if [[ -d "$SOURCE_REPO" ]]; then
  SOURCE_REPO="$(cd "$SOURCE_REPO" && pwd -P)"
fi
TMP_KIT="$TMP/kit"
git init -q "$TMP_KIT"
git -C "$TMP_KIT" remote add -- origin "$SOURCE_REPO"
if git -C "$TMP_KIT" fetch --depth 1 --no-tags --filter=blob:none origin "$VERSION"; then
  FETCHED_REF=FETCH_HEAD
else
  TMP_KIT="$TMP/fallback"
  if ! git clone --no-checkout -- "$SOURCE_REPO" "$TMP_KIT"; then
    echo "upgrade-kit: unable to fetch selected source revision $VERSION" >&2
    exit 1
  fi
  FETCHED_REF="$VERSION"
fi
ACTUAL_COMMIT="$(git -C "$TMP_KIT" rev-parse --verify "$FETCHED_REF^{commit}" 2>/dev/null || true)"
if [[ "$ACTUAL_COMMIT" != "$EXPECTED_COMMIT" ]]; then
  echo "upgrade-kit: release revision mismatch (expected $EXPECTED_COMMIT, fetched $ACTUAL_COMMIT)" >&2
  exit 1
fi
if [[ "$SOURCE_CHECKOUT" -eq 0 ]]; then
  printf '/%s\n' "${runtime_paths[@]}" | git -C "$TMP_KIT" sparse-checkout set --no-cone --stdin
fi
git -C "$TMP_KIT" checkout -q --detach "$ACTUAL_COMMIT"
if [[ -n "$(git -C "$TMP_KIT" status --porcelain --untracked-files=all)" ]]; then
  echo "upgrade-kit: fetched release working tree is not clean" >&2
  exit 1
fi

# Copy legacy settings before refreshing the kit trees.
if [[ -f "$TMP_KIT/_ask/scripts/copy-project-config.sh" ]]; then
  bash "$TMP_KIT/_ask/scripts/copy-project-config.sh" "$ROOT" "$TMP_KIT/_ask/skills/manifest.yaml"
fi

# Consumer-owned paths to preserve
preserve=(
  _ask/skills/manifest.yaml
  _ask/bindings/models.yaml
  .agents/verification.yaml
)
for p in "${preserve[@]}"; do
  if [[ -f "$ROOT/$p" ]]; then
    mkdir -p "$TMP/preserve/$(dirname "$p")"
    cp -a "$ROOT/$p" "$TMP/preserve/$p"
  fi
done

# Refresh kit-owned trees
for rel in "${refresh_paths[@]}"; do
  if [[ -d "$TMP_KIT/$rel" && -d "$ROOT/$rel" ]]; then
    rsync -a --delete --exclude __pycache__/ --exclude '*.pyc' "$TMP_KIT/$rel/" "$ROOT/$rel/"
  elif [[ -e "$TMP_KIT/$rel" ]]; then
    mkdir -p "$ROOT/$(dirname "$rel")"
    rm -rf "$ROOT/$rel"
    cp -a "$TMP_KIT/$rel" "$ROOT/$rel"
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
done < <(find "$ROOT/_ask/agents" -name '*.local.md' -print0 2>/dev/null || true)

if [[ "$SKIP_PREPARE" -eq 0 ]]; then
  SKIP_INSTALL="${SKIP_INSTALL:-0}" "$ROOT/_ask/skills/prepare-skills.sh"
fi
"$ROOT/_ask/scripts/sync-cursor-binding.sh"
python3 "$ROOT/_ask/scripts/client-hooks.py" "$ROOT"
if [[ "$SOURCE_CHECKOUT" -eq 1 ]]; then
  python3 "$ROOT/_ask/scripts/sync-codex-skills.py" --update-ignore
  python3 "$ROOT/_ask/scripts/sync-codex-skills.py" --check-trackability
else
  python3 "$(dirname "$SCRIPT_PATH")/client_ignores.py" "$ROOT" "$TMP_KIT"
fi
echo "upgrade-kit: refreshed kit-owned paths from $VERSION"
