#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Development only: no release profile, vendor approval or device access.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 2 || $# == 3 ]] || { echo "usage: $0 init|sync|locked WORKSPACE [RESOLVED_BASE_XML]"; exit 2; }
mode=$1; mkdir -p "$2"; workspace=$(realpath "$2")
[[ "$workspace" != "$root" && "$workspace" != "$root/"* ]] || exit 2
command -v repo >/dev/null || { echo "BLOCKED: install official repo launcher in user space"; exit 2; }
cd "$workspace"
# WSL: df is virtual; operator must separately verify physical VHD backing
# space. Do not start an Android sync on /mnt/c or /mnt/d (DrvFs).
[[ $(stat -f -c %T .) == ext2/ext3 ]] || { echo "BLOCKED: use a native Linux ext4 checkout"; exit 2; }
pin=05181905a9103bc867995b7fe95cac624ce7ec11
case "$mode" in
  init)
    [[ $# == 2 && ! -e .repo ]]
    repo init -u https://github.com/LineageOS/android.git -b "$pin" --no-clone-bundle
    [[ $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
    mkdir -p .repo/local_manifests
    cp "$root/manifests/local/anna.xml" .repo/local_manifests/anna.xml
    echo "Initialized pinned manifest + component refs. Verify backing disk before sync."
    exit 0;;
  sync)
    [[ $# == 2 && -d .repo && $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
    cmp .repo/local_manifests/anna.xml "$root/manifests/local/anna.xml";;
  locked)
    [[ $# == 3 && ! -e .repo ]]
    lock=$(realpath "$3")
    # Lock exported from a successfully synced pristine base workspace.
    python3 - "$lock" <<'PY'
import sys,re,xml.etree.ElementTree as E
r=E.parse(sys.argv[1]).getroot()
assert r.tag=="manifest"
assert r.findall("project") and all(re.fullmatch(r"[0-9a-f]{40}",p.get("revision","")) for p in r.findall("project"))
assert not r.findall("include")
assert all("://" in x.get("fetch","") for x in r.findall("remote"))
PY
    git init -q -b q8-lock .q8-lock-source
    cp "$lock" .q8-lock-source/default.xml
    git -C .q8-lock-source add default.xml
    git -C .q8-lock-source -c user.name=Q8-lock -c user.email=q8-lock@localhost -c commit.gpgsign=false commit -qm "Resolved development base"
    repo init -u "file://$workspace/.q8-lock-source" -b q8-lock --no-clone-bundle;;
  *) exit 2;;
esac
# A full sync is an explicit command, never launched by init or build.
repo sync -c --no-manifest-update --fail-fast -j"${SYNC_JOBS:-4}"
repo manifest -r -o .q8-base-resolved.xml
# The official manifest uses relative GitHub remote ".."; make the lock
# portable when bootstrapping from a local manifest repository.
python3 - .q8-base-resolved.xml <<'PY'
import sys,xml.etree.ElementTree as E
p=sys.argv[1]; t=E.parse(p)
for r in t.getroot().findall("remote"):
    if r.get("fetch")=="..": r.set("fetch","https://github.com/")
t.write(p,encoding="utf-8",xml_declaration=True)
PY
sha256sum .q8-base-resolved.xml
if [[ ! -e "$workspace/device/lge/anna" ]]; then
  bash "$root/tools/build/prepare-device.sh" "$workspace"
fi
echo "Base sync completed; no compiler or install authorization implied."
