#!/usr/bin/env bash
set -euo pipefail
deb="${1:?usage: test-deb.sh <package.deb>}"
test "$(dpkg-deb --field "$deb" Package)" = askit
test "$(dpkg-deb --field "$deb" Architecture)" = all
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
dpkg-deb --extract "$deb" "$tmp/package"
export XDG_CONFIG_HOME="$tmp/config"
export XDG_DATA_HOME="$tmp/data"
export ASKIT_PREFIX="$tmp/prefix"
export PATH="$tmp/prefix/bin:$tmp/package/usr/bin:$PATH"
export GIT_ALLOW_PROTOCOL=file
launcher="$tmp/package/usr/bin/askit"
"$launcher" --version
test -d "$tmp/data/askit/kit/.git"
test -f "$tmp/data/askit/kit/_ask/scripts/shared-binding.py"
git init -q "$tmp/project"
cd "$tmp/project"
printf '# Project instructions\n' > AGENTS.md
printf 'Project content\n' > README.md
"$launcher" install --skip-prepare "$PWD"
test ! -e _ask
test ! -e .agents/ask
test -f .ask/binding.json
grep -Fxq '# Project instructions' AGENTS.md
"$launcher" session > "$tmp/session"
grep -Fq 'AskIt session instructions' "$tmp/session"
cp AGENTS.md "$tmp/instructions"
"$launcher" upgrade
cmp AGENTS.md "$tmp/instructions"
echo 'PASS: package seeds one shared Git checkout and binds a project offline'
