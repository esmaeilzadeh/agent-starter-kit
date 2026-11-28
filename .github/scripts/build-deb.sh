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
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
package="$scratch/package"
mkdir "$package"
chmod 0755 "$package"
payload="$package/usr/share/askit/$version"
mkdir -p "$package/DEBIAN" "$package/usr/bin" "$payload"

# Build a fresh runtime history so excluded source files cannot ride in Git objects.
snapshot="$scratch/runtime"
mkdir "$snapshot"
mapfile -t runtime_paths < <(git show "$commit:_ask/scripts/client-runtime-paths.txt")
mapfile -t runtime_files < <(git ls-tree -r --name-only "$commit" -- askit "${runtime_paths[@]}")
git archive "$commit" -- "${runtime_files[@]}" | tar -x -C "$snapshot"
rm -f "$snapshot/_ask/scripts/engineering_model/benchmark.py" \
  "$snapshot/.agents/ask/workflow_refs/benchmark.py" \
  "$snapshot/_ask/ui/benchmark_workbench.py" \
  "$snapshot/_ask/ui/workbench_tests.py" "$snapshot/_ask/ui/requirements-test.txt"
printf '%s\n' "$tag" > "$snapshot/release-version"
printf '%s\n' "$commit" > "$snapshot/release-source-commit"
printf 'release-version\nrelease-source-commit\n' >> "$snapshot/_ask/scripts/client-runtime-paths.txt"
export SOURCE_DATE_EPOCH="$(git show -s --format=%ct "$commit")"
export GIT_AUTHOR_DATE="@$SOURCE_DATE_EPOCH +0000" GIT_COMMITTER_DATE="@$SOURCE_DATE_EPOCH +0000"
git init -q "$snapshot"
git -C "$snapshot" config user.name 'AskIt release builder'
git -C "$snapshot" config user.email 'release@askit.invalid'
git -C "$snapshot" config commit.gpgsign false
git -C "$snapshot" config core.hooksPath /dev/null
git -C "$snapshot" add --force .
git -C "$snapshot" commit -qm "AskIt $tag runtime from $commit"
git -C "$snapshot" -c tag.gpgsign=false tag -a "$tag" -m "AskIt $tag runtime"
git -C "$snapshot" bundle create "$payload/runtime.bundle" "refs/tags/$tag"
cp "$snapshot/askit" "$payload/askit"
git -C "$snapshot" rev-parse HEAD > "$payload/release-commit"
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

artifact="$out/askit_${version}_all.deb"
dpkg-deb --root-owner-group --build "$package" "$artifact" >&2
printf '%s\n' "$artifact"
