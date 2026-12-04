#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 1 ]] || { echo "usage: sync.sh WORKSPACE"; exit 2; }
python3 "$root/tools/build/gate.py"
command -v repo >/dev/null || { echo "BLOCKED: install repo"; exit 2; }
mkdir -p "$1"
workspace=$(cd "$1" && pwd)
[[ "$workspace" != "$root" && "$workspace" != "$root/"* ]] || { echo "BLOCKED: workspace must be outside project"; exit 2; }
manifest_dir="$workspace/.q8-manifest-lock"
if [[ -e "$workspace/.repo" || -e "$manifest_dir" ]]; then
  echo "BLOCKED: existing workspace; use repo sync in already verified workspace, or initialize fresh directory"
  exit 2
fi
git init -b q8-lock "$manifest_dir"
cp "$root/manifests/resolved.xml" "$manifest_dir/default.xml"
git -C "$manifest_dir" add default.xml
git -C "$manifest_dir" -c user.name=Q8-lock -c user.email=q8-lock@localhost commit -m "Approved immutable manifest"
cd "$workspace"
repo init -u "file://$manifest_dir" -b q8-lock --no-clone-bundle
repo sync -c --fail-fast -j4
repo manifest -r -o "$workspace/.q8-resolved.xml"
echo "Sync completed; not a build. Gate checks exact revisions after private vendor setup."
