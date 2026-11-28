#!/usr/bin/env bash
set -euo pipefail
umask 022
cd "$(dirname "$0")/../.."

tag="${1:?usage: build-deb.sh vMAJOR.MINOR.PATCH [output-directory]}"
if [[ ! "$tag" =~ ^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]] ||
   [[ "$(git cat-file -t "refs/tags/$tag" 2>/dev/null)" != tag ]]; then
  echo 'build-deb: expected an annotated vMAJOR.MINOR.PATCH tag' >&2
  exit 2
fi
version="${tag#v}"
commit="$(git rev-parse "refs/tags/$tag^{commit}")"
out="${2:-.}"
mkdir -p "$out"
out="$(cd "$out" && pwd -P)"
package="$(mktemp -d)"
trap 'rm -rf "$package"' EXIT
chmod 0755 "$package"
payload="$package/usr/share/askit/$version"
mkdir -p "$package/DEBIAN" "$package/usr/bin" "$payload"

# The package seeds the same independent Git checkout as the Git installer.
git bundle create "$payload/runtime.bundle" "refs/tags/$tag"
git show "$commit:askit" > "$payload/askit"
chmod 0755 "$payload/askit"
printf '%s\n' "$commit" > "$payload/release-commit"
printf '%s\n' "$tag" > "$payload/release-tag"
ln -s "../share/askit/$version/askit" "$package/usr/bin/askit"

cat > "$package/DEBIAN/control" <<EOF
Package: askit
Version: $version
Architecture: all
Section: devel
Priority: optional
Maintainer: AskIt maintainers <esmaeilzadeh@users.noreply.github.com>
Depends: bash, git, python3 (>= 3.11), rsync, util-linux
Homepage: https://github.com/esmaeilzadeh/agent-starter-kit
Description: Agent Starter Kit launcher and project workflow runtime
 Maintains shared workflow defaults and explicit local repository bindings.
EOF

export SOURCE_DATE_EPOCH="$(git show -s --format=%ct "$commit")"
artifact="$out/askit_${version}_all.deb"
dpkg-deb --root-owner-group --build "$package" "$artifact" >&2
printf '%s\n' "$artifact"
