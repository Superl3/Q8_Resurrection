#!/usr/bin/env bash
# Deterministic device-only git commit from the exact public monorepo tree.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 1 ]]
workspace=$(realpath "$1"); dest="$workspace/device/lge/anna"
[[ -d "$workspace/.repo" && ! -e "$dest" ]] || { echo "BLOCKED: use a fresh device path; do not overwrite a checkout"; exit 2; }
project=$(git -C "$root" rev-parse HEAD)
tree=$(git -C "$root" rev-parse "$project:device/lge/anna")
sha=$(GIT_AUTHOR_DATE=2000-01-01T00:00:00Z GIT_COMMITTER_DATE=2000-01-01T00:00:00Z git -C "$root" -c user.name=Q8-Development -c user.email=q8-dev@localhost -c commit.gpgsign=false commit-tree "$tree" -m "ANNA device source snapshot")
mkdir -p "$dest"
git -C "$dest" init -q
git -C "$dest" fetch -q "$root" "$sha"
git -C "$dest" checkout -q --detach "$sha"
printf 'project=%s\ndevice_tree=%s\ndevice_commit=%s\n' "$project" "$tree" "$sha" > "$workspace/.q8-device-source.txt"
cat "$workspace/.q8-device-source.txt"
