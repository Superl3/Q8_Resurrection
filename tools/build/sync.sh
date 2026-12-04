#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Development only: no release profile, vendor approval or device access.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 2 || $# == 3 ]] || { echo "usage: $0 init|components|sync|locked WORKSPACE [RESOLVED_BASE_XML]"; exit 2; }
mode=$1; mkdir -p "$2"; workspace=$(realpath "$2")
if [[ "$mode" == locked && $# == 3 ]]; then lock=$(realpath "$3"); fi
[[ "$workspace" != "$root" && "$workspace" != "$root/"* ]] || exit 2
command -v repo >/dev/null || { echo "BLOCKED: install official repo launcher in user space"; exit 2; }
cd "$workspace"
# WSL: df is virtual; operator must separately verify physical VHD backing
# space. Do not start an Android sync on /mnt/c or /mnt/d (DrvFs).
[[ $(stat -f -c %T .) == ext2/ext3 ]] || { echo "BLOCKED: use a native Linux ext4 checkout"; exit 2; }
pin=05181905a9103bc867995b7fe95cac624ce7ec11
repo_pin=83eb32ef8758d5f89bdc7237b7513e40cadd1409
repo_tag=v2.74.1
case "$mode" in
  init)
    [[ $# == 2 && ! -e .repo ]]
    repo init -u https://github.com/LineageOS/android.git -b "$pin" --no-clone-bundle --repo-rev="$repo_tag"
    [[ $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
    [[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
    mkdir -p .repo/local_manifests
    cp "$root/manifests/local/anna.xml" .repo/local_manifests/anna.xml
    echo "Initialized pinned manifest + component refs. Verify backing disk before sync."
    exit 0;;
  components|sync)
    [[ $# == 2 && -d .repo && $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
    [[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
    cmp .repo/local_manifests/anna.xml "$root/manifests/local/anna.xml"
    [[ ! -e .q8-base-resolved.xml ]] || { echo "Base lock already exists; use a fresh workspace for sync"; exit 2; }
    # Prevent resetting local downstream sources in a partial checkout.
    for p in hardware/lge hardware/qcom-caf/msm8996/audio kernel/lge/msm8996 device/lge/msm8996-common device/lge/v20-common hardware/sony/timekeep; do
      [[ -e "$p/.git" ]] || continue
      expected=$(python3 - "$root/manifests/local/anna.xml" "$p" <<'PY'
import sys,xml.etree.ElementTree as E
print(next(x.get("revision") for x in E.parse(sys.argv[1]).getroot() if x.get("path")==sys.argv[2]))
PY
)
      [[ "$(git -C "$p" rev-parse HEAD)" == "$expected" && -z "$(git -C "$p" status --porcelain)" ]] || { echo "BLOCKED: local downstream or dirty project: $p; preserve it, sync a fresh base"; exit 2; }
    done
    if [[ "$mode" == components ]]; then
      repo sync -c --no-manifest-update --fail-fast -j"${SYNC_JOBS:-2}" device/lge/msm8996-common device/lge/v20-common hardware/lge hardware/qcom-caf/msm8996/audio hardware/sony/timekeep
      echo "Five component sources synced; not a full manifest lock or Android build."
      exit 0
    fi;;
  locked)
    [[ $# == 3 && ! -e .repo ]]
    # Lock exported from a successfully synced pristine base workspace.
    python3 - "$lock" <<'PY'
import sys,re,xml.etree.ElementTree as E
r=E.parse(sys.argv[1]).getroot()
assert r.tag=="manifest"
assert r.findall("project") and all(re.fullmatch(r"[0-9a-f]{40}",p.get("revision","")) for p in r.findall("project"))
assert not r.findall("include") and not r.findall("extend-project") and not r.findall("remove-project")
paths={p.get("path",p.get("name")) for p in r.findall("project")}
assert {"build/make","build/soong","frameworks/base","vendor/lineage","kernel/lge/msm8996","hardware/lge","hardware/qcom-caf/msm8996/audio"} <= paths, "partial lock is not a full Android base"
assert all("://" in x.get("fetch","") for x in r.findall("remote"))
PY
    git init -q -b q8-lock .q8-lock-source
    cp "$lock" .q8-lock-source/default.xml
    git -C .q8-lock-source add default.xml
    git -C .q8-lock-source -c user.name=Q8-lock -c user.email=q8-lock@localhost -c commit.gpgsign=false commit -qm "Resolved development base"
    repo init -u "file://$workspace/.q8-lock-source" -b q8-lock --no-clone-bundle --repo-rev="$repo_tag";;
  *) exit 2;;
esac
# A full sync is an explicit command, never launched by init or build.
[[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
# Full sync is allowed only on sufficient physical backing space. WSL's df
# alone is not sufficient; confirm the Windows VHD backing volume first.
avail=$(df -PB1 . | awk 'END {print $4}')
(( avail >= 400000000000 )) || { echo "BLOCKED: insufficient Linux filesystem free space"; exit 2; }
# Read the actual Windows physical VHD backing space, not just virtual df.
# This supports the distro root filesystem (including a distro on D:).
# A separate mounted VHD needs an independently measured setup.
if grep -qi microsoft /proc/sys/kernel/osrelease; then
  [[ $(findmnt -n -o SOURCE --target .) == "$(findmnt -n -o SOURCE --target /)" ]] || { echo "BLOCKED: non-root WSL filesystem backing not identified"; exit 2; }
  [[ ${WSL_DISTRO_NAME:-} =~ ^[A-Za-z0-9._-]+$ ]] || { echo "BLOCKED: unknown WSL distro"; exit 2; }
  ps=$(command -v powershell.exe || true)
  [[ -n "$ps" ]] || ps=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
  [[ -x "$ps" ]] || { echo "BLOCKED: cannot inspect Windows backing volume"; exit 2; }
  ps_script='$ErrorActionPreference="Stop"; $d=@(Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss\*" | Where-Object {$_.DistributionName -eq "'$WSL_DISTRO_NAME'"}); if($d.Count -ne 1){throw "Unknown distro"}; if($d[0].BasePath -match "([A-Za-z]):\\"){(Get-PSDrive -Name $Matches[1]).Free}else{throw "Unknown volume"}'
  physical=$("$ps" -NoProfile -NonInteractive -Command "$ps_script" | tr -d '\000\r\n')
  [[ "$physical" =~ ^[0-9]+$ ]] || { echo "BLOCKED: invalid Windows capacity reading"; exit 2; }
  echo "Windows backing free bytes: $physical"
  (( physical >= 400000000000 )) || { echo "BLOCKED: insufficient physical VHD backing space"; exit 2; }
fi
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
