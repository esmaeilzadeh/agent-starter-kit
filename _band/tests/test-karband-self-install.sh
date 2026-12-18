#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HOME="$(mktemp -d)"
export HOME
trap 'rm -rf "$HOME"' EXIT
unset XDG_CACHE_HOME XDG_CONFIG_HOME XDG_DATA_HOME
export KARBAND_SKIP_COMPLETION_INSTALL=1

REF="$(git -C "$ROOT" rev-parse HEAD)"

# The legacy no-argument invocation directs users to the pinned install.
code=0
out="$(env -u KARBAND_REF -u KARBAND_COMMIT bash -s <"$ROOT/karband" 2>&1)" || code=$?
[[ "$code" -eq 2 ]]
[[ "$out" == *"full expected commit is required"* ]]
[[ "$out" == *"#install-karband"* ]]
[[ ! -e "$HOME/.local/bin/karband" ]]

# Exercise the installer entry point with a pinned source revision.
source_repo="$HOME/source.git"
git clone -q --bare --shared "$ROOT" "$source_repo"
git -C "$source_repo" config uploadpack.allowFilter true
bash -s -- --source "$source_repo" --ref "$REF" --expected-commit "$REF" \
  --prefix "$HOME/.local" <"$ROOT/karband"

[[ -L "$HOME/.local/bin/karband" ]]
[[ -x "$HOME/.local/bin/karband" ]]
[[ "$(git -C "$HOME/.local/share/karband/band" rev-parse --is-shallow-repository)" == true ]]
cache="$HOME/.local/share/karband/band"
test -f "$cache/_band/scripts/install-band.sh"
test ! -e "$cache/work"
test ! -e "$cache/_band/tests"
git -C "$cache" rev-list --objects --missing=print HEAD | grep '^?' >/dev/null
record="$HOME/.config/karband/trusted-releases.json"
record_identity="$(stat -c '%d:%i:%y' "$record")"
"$HOME/.local/bin/karband" verify-release-cache
[[ "$(stat -c '%d:%i:%y' "$record")" == "$record_identity" ]]
touch "$cache/.git/index.lock"
"$HOME/.local/bin/karband" verify-release-cache
test -f "$cache/.git/index.lock"
rm -- "$cache/.git/index.lock"
git -C "$cache" update-index --chmod=-x -- karband
code=0
out="$("$HOME/.local/bin/karband" verify-release-cache 2>&1)" || code=$?
[[ "$code" -ne 0 && "$out" == *'cached release is modified'* ]]
git -C "$cache" update-index --chmod=+x -- karband
git -C "$cache" show HEAD:README.md > "$cache/README.md"
if "$HOME/.local/bin/karband" verify-release-cache; then
  echo 'FAIL: cached release accepted a file outside the runtime list' >&2
  exit 1
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$HOME" "$TMP"' EXIT
cd "$TMP"
set +e
out="$("$ROOT/karband" status 2>&1)"
code=$?
set -e
[[ "$code" -ne 0 ]]
printf '%s\n' "$out" | grep -qi 'non-git'
! printf '%s\n' "$out" | grep -q start-work

out="$("$ROOT/karband" self-install --help)"
printf '%s\n' "$out" | grep -q self-install

echo "PASS: karband self-install verifies and installs a pinned source revision"
