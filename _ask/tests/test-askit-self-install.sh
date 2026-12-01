#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HOME="$(mktemp -d)"
export HOME
trap 'rm -rf "$HOME"' EXIT
unset XDG_CACHE_HOME XDG_CONFIG_HOME XDG_DATA_HOME
export ASKIT_SKIP_COMPLETION_INSTALL=1

REF="$(git -C "$ROOT" rev-parse HEAD)"

# The legacy no-argument invocation directs users to the pinned install.
code=0
out="$(env -u KIT_REF -u KIT_COMMIT bash -s <"$ROOT/askit" 2>&1)" || code=$?
[[ "$code" -eq 2 ]]
[[ "$out" == *"full expected commit is required"* ]]
[[ "$out" == *"#install-askit"* ]]
[[ ! -e "$HOME/.local/bin/askit" ]]

# Exercise the installer entry point with a pinned source revision.
source_repo="$HOME/source.git"
git clone -q --bare --shared "$ROOT" "$source_repo"
git -C "$source_repo" config uploadpack.allowFilter true
bash -s -- --source "$source_repo" --ref "$REF" --expected-commit "$REF" \
  --prefix "$HOME/.local" <"$ROOT/askit"

[[ -L "$HOME/.local/bin/askit" ]]
[[ -x "$HOME/.local/bin/askit" ]]
[[ "$(git -C "$HOME/.local/share/askit/kit" rev-parse --is-shallow-repository)" == true ]]
cache="$HOME/.local/share/askit/kit"
test -f "$cache/_ask/scripts/install-kit.sh"
test ! -e "$cache/work"
test ! -e "$cache/_ask/tests"
git -C "$cache" rev-list --objects --missing=print HEAD | grep '^?' >/dev/null
record="$HOME/.config/askit/trusted-releases.json"
record_identity="$(stat -c '%d:%i:%y' "$record")"
"$HOME/.local/bin/askit" verify-release-cache
[[ "$(stat -c '%d:%i:%y' "$record")" == "$record_identity" ]]
touch "$cache/.git/index.lock"
"$HOME/.local/bin/askit" verify-release-cache
test -f "$cache/.git/index.lock"
rm -- "$cache/.git/index.lock"
git -C "$cache" update-index --chmod=-x -- askit
code=0
out="$("$HOME/.local/bin/askit" verify-release-cache 2>&1)" || code=$?
[[ "$code" -ne 0 && "$out" == *'cached release is modified'* ]]
git -C "$cache" update-index --chmod=+x -- askit
git -C "$cache" show HEAD:README.md > "$cache/README.md"
if "$HOME/.local/bin/askit" verify-release-cache; then
  echo 'FAIL: cached release accepted a file outside the runtime list' >&2
  exit 1
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$HOME" "$TMP"' EXIT
cd "$TMP"
set +e
out="$("$ROOT/askit" status 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
printf '%s\n' "$out" | grep -qi 'non-git'
! printf '%s\n' "$out" | grep -q start-work

out="$("$ROOT/askit" self-install --help)"
printf '%s\n' "$out" | grep -q self-install

echo "PASS: askit self-install verifies and installs a pinned source revision"
