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
arch="$(dpkg --print-architecture)"
if [[ "$arch" != amd64 ]]; then
  echo 'build-deb: bundled Python currently supports amd64 only' >&2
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
payload="$package/usr/share/karband/$version"
mkdir -p "$package/DEBIAN" "$package/usr/bin" "$payload"

# Build a fresh runtime history so excluded source files cannot ride in Git objects.
snapshot="$scratch/runtime"
mkdir "$snapshot"
mapfile -t runtime_paths < <(git show "$commit:_band/scripts/client-runtime-paths.txt")
mapfile -t runtime_files < <(git ls-tree -r --name-only "$commit" -- karband "${runtime_paths[@]}")
git archive "$commit" -- "${runtime_files[@]}" | tar -x -C "$snapshot"
rm -f "$snapshot/_band/scripts/engineering_model/benchmark.py" \
  "$snapshot/.agents/band/workflow_refs/benchmark.py" \
  "$snapshot/_band/ui/benchmark_workbench.py" \
  "$snapshot/_band/ui/requirements-test.txt"
printf '%s\n' "$tag" > "$snapshot/release-version"
printf '%s\n' "$commit" > "$snapshot/release-source-commit"
printf 'release-version\nrelease-source-commit\n' >> "$snapshot/_band/scripts/client-runtime-paths.txt"
export SOURCE_DATE_EPOCH="$(git show -s --format=%ct "$commit")"
export GIT_AUTHOR_DATE="@$SOURCE_DATE_EPOCH +0000" GIT_COMMITTER_DATE="@$SOURCE_DATE_EPOCH +0000"
git init -q "$snapshot"
git -C "$snapshot" config user.name 'Karband release builder'
git -C "$snapshot" config user.email 'release@karband.invalid'
git -C "$snapshot" config commit.gpgsign false
git -C "$snapshot" config core.hooksPath /dev/null
git -C "$snapshot" add --force .
git -C "$snapshot" commit -qm "Karband $tag runtime from $commit"
git -C "$snapshot" -c tag.gpgsign=false tag -a "$tag" -m "Karband $tag runtime"
git -C "$snapshot" bundle create "$payload/runtime.bundle" "refs/tags/$tag"
cp "$snapshot/karband" "$payload/karband"
git -C "$snapshot" rev-parse HEAD > "$payload/release-commit"
printf '%s\n' "$tag" > "$payload/release-tag"
ln -s "../share/karband/$version/karband" "$package/usr/bin/karband"

# Pin the upstream portable interpreter and verify it before unpacking.
python_name=cpython-3.12.16+20261124-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz
python_sha=7e1adaea26c959d13aa1120be1ae62a1ea1bb52adcb382679fffe9217e22adff
cache="${KARBAND_BUILD_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/karband/build}"
mkdir -p "$cache"
archive="$cache/$python_name"
if ! echo "$python_sha  $archive" | sha256sum --check --status; then
  curl --fail --location --retry 3 --connect-timeout 20 \
    "https://github.com/esmaeilzadeh/agent-starter-kit" \
    -o "$scratch/python.tar.gz"
  echo "$python_sha  $scratch/python.tar.gz" | sha256sum --check >&2
  mv "$scratch/python.tar.gz" "$archive"
fi
mkdir -p "$package/usr/lib/karband"
tar -xzf "$archive" -C "$package/usr/lib/karband"
python_root="$package/usr/lib/karband/python"
# Remove upstream development payload; keep unittest for client checks and licenses.
rm -rf "$python_root/include" "$python_root/share/man" "$python_root/lib/pkgconfig" \
  "$python_root/lib/python3.12/test" "$python_root/lib/python3.12/idlelib" \
  "$python_root/lib/python3.12/tkinter/test" "$python_root/lib/python3.12/ensurepip" \
  "$python_root/lib/python3.12/site-packages" "$python_root/lib/python3.12/config-"*
rm -f "$python_root/bin/idle"* "$python_root/bin/pip"* "$python_root/bin/"*-config
find "$python_root" -type d -name __pycache__ -prune -exec rm -rf {} +
find "$python_root/lib" -maxdepth 2 -name '*.a' -delete
mkdir -p "$package/usr/share/doc/karband"
git show "$commit:.github/python-runtime-copyright" > "$package/usr/share/doc/karband/copyright"
ln -s ../../../lib/karband/python "$payload/python"
PYTHONDONTWRITEBYTECODE=1 "$python_root/bin/python3" -I -B -c \
  'import ssl, sqlite3, bz2, lzma, ctypes, unittest; print("Bundled Python ready")' >&2

cat > "$package/DEBIAN/control" <<EOF
Package: karband
Version: $version
Architecture: $arch
Section: devel
Priority: optional
Maintainer: Karband maintainers <esmaeilzadeh@users.noreply.github.com>
Depends: bash, git, libc6 (>= 2.28), libcrypt1, rsync, util-linux
Homepage: https://github.com/astral-sh/python-build-standalone/releases/download/20261124/${python_name/+/%2B}
Description: Agent Starter Band launcher and project workflow runtime
 Maintains shared workflow defaults and explicit local repository bindings.
EOF

artifact="$out/karband_${version}_${arch}.deb"
dpkg-deb --root-owner-group --build "$package" "$artifact" >&2
printf '%s\n' "$artifact"
