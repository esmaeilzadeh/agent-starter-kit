#!/usr/bin/env bash
# Seed the tracked project overlay from legacy files or the band defaults.
set -euo pipefail

target="$1"
default_manifest="$2"
root="$(cd "$target" && pwd -P)"
kit_root="$(cd "$(dirname "$0")/../.." && pwd -P)"
if [[ "${KARBAND_TRANSACTION_ACTIVE:-0}" != "1" ]]; then
  exec python3 "$kit_root/_band/scripts/write-transaction.py" run \
    --root "$root" --path .agents/band.local \
    --input-path _band/skills/manifest.yaml --input-path _band/bindings/models.yaml \
    --input-path _band/agents -- \
    bash "$kit_root/_band/scripts/copy-project-config.sh" \
      "{target}" "$default_manifest" "$kit_root"
fi
kit_root="${3:-$kit_root}"
project="$target/.agents/band.local"

copy_if_missing() {
  if [[ -f "$1" && ! -e "$2" && ! -L "$2" ]]; then
    mkdir -p "$(dirname "$2")"
    cp "$1" "$2"
  fi
}

copy_if_missing "$target/_band/skills/manifest.yaml" "$project/skills/manifest.yaml"
copy_if_missing "$default_manifest" "$project/skills/manifest.yaml"
copy_if_missing "$kit_root/_band/skills/manifest.yaml" "$project/skills/manifest.yaml"
copy_if_missing "$target/_band/bindings/models.yaml" "$project/bindings/models.yaml"
copy_if_missing "$kit_root/_band/bindings/models.yaml" "$project/bindings/models.yaml"
for legacy in "$target"/_band/agents/[0-9][0-9]-*.local.md; do
  copy_if_missing "$legacy" "$project/stages/$(basename "$legacy" .local.md).md"
done
