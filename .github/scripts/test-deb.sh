#!/usr/bin/env bash
set -euo pipefail

deb="${1:?usage: test-askit-deb.sh <package.deb>}"
test "$(dpkg-deb --field "$deb" Package)" = askit
test "$(dpkg-deb --field "$deb" Architecture)" = all
version="$(dpkg-deb --field "$deb" Version)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
dpkg-deb --extract "$deb" "$tmp/package"
export PATH="$tmp/package/usr/bin:$PATH"
export XDG_CONFIG_HOME="$tmp/config"
export XDG_CACHE_HOME="$tmp/cache"
export GIT_ALLOW_PROTOCOL=''
launcher="$tmp/package/usr/bin/askit"
payload="$tmp/package/usr/share/askit/$version"
test "$("$launcher" --version)" = "askit $version"
for path in .git work specs _ask/tests _ask/guide; do
  test ! -e "$payload/$path"
done

git init -q "$tmp/project"
cd "$tmp/project"
printf '# Project instructions\n' > AGENTS.md
printf 'Project content\n' > README.md
git add AGENTS.md README.md
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm initial

# Install a prior runtime content variant so the upgrade must replace owned bytes.
template=_ask/templates/plan.md
cp "$payload/$template" "$tmp/expected"
echo 'prior version' >> "$payload/$template"
status=0
ASKIT_ADD_ASK=1 "$launcher" || status=$?
test "$status" -eq 2
grep -Fxq 'prior version' "$template"
cp "$tmp/expected" "$payload/$template"

mkdir nested
out="$(cd nested && ../ask upgrade)"
grep -Fq "refreshed kit-owned paths from AskIt $version" <<< "$out"
cmp "$template" "$tmp/expected"
grep -Fxq '# Project instructions' AGENTS.md
grep -Fxq 'Project content' README.md
test "$(grep -Fc '## Required AskIt workflow' AGENTS.md)" -eq 1
test ! -e _ask/tests
"$launcher" upgrade
cmp "$template" "$tmp/expected"
echo 'PASS: package installs and upgrades an AskIt project without fetching Git sources'
