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
command -v git-lfs >/dev/null || { echo "BLOCKED: install Git LFS in user space; genuine upstream prebuilt objects are required"; exit 2; }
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
    repo init -u https://github.com/LineageOS/android.git -b "$pin" --no-clone-bundle --no-tags --depth=1 --partial-clone --clone-filter=blob:none --git-lfs --repo-rev="$repo_tag"
    [[ $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
    [[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
    mkdir -p .repo/local_manifests
    cp "$root/manifests/local/anna.xml" .repo/local_manifests/anna.xml
    echo "Initialized pinned manifest + component refs. Verify backing disk before sync."
    exit 0;;
  components|sync)
    [[ $# == 2 && -d .repo ]]
    [[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
    if [[ -e .q8-lock-source/default.xml ]]; then
      [[ "$mode" == sync ]]
      cmp .repo/manifests/default.xml .q8-lock-source/default.xml
    else
      [[ $(git -C .repo/manifests rev-parse HEAD) == "$pin" ]]
      cmp .repo/local_manifests/anna.xml "$root/manifests/local/anna.xml"
    fi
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
      python3 "$root/tools/build/sync_budget.py" --run repo sync -c --no-tags --no-manifest-update --fail-fast -j"${SYNC_JOBS:-2}" device/lge/msm8996-common device/lge/v20-common hardware/lge hardware/qcom-caf/msm8996/audio hardware/sony/timekeep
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
    repo init -u "file://$workspace/.q8-lock-source" -b q8-lock --no-clone-bundle --no-tags --depth=1 --partial-clone --clone-filter=blob:none --git-lfs --repo-rev="$repo_tag";;
  *) exit 2;;
esac
# Full sync remains explicit; shallow project fetch and safe resumable batches.
[[ $(git -C .repo/repo rev-parse HEAD) == "$repo_pin" ]]
[[ $(git -C .repo/manifests config --get repo.depth) == 1 ]] || {
  echo "BLOCKED: use repo init --depth=1 on this dedicated workspace"; exit 2;
}
python3 "$root/tools/build/sync_budget.py" --batch "${SYNC_BATCH_SIZE:-32}" --jobs "${SYNC_JOBS:-4}" --max-batches "${SYNC_BATCH_LIMIT:-0}" --seconds "${SYNC_SECONDS:-0}"
# Existing shallow checkouts may have been initialized with --no-git-lfs.
# Hydrate real upstream LFS objects; a successful Git sync can leave pointers.
python3 "$root/tools/build/sync_budget.py" --run repo forall -j2 -e -c '
    if git grep -q -F filter=lfs -- .gitattributes ":(glob)**/.gitattributes"; then
      git lfs install --local --skip-repo --force &&
      git lfs pull &&
      git lfs fsck &&
      git lfs ls-files | awk '"'"'$2 == "-" {bad=1} END {exit bad}'"'"'
    fi
'
# Never export a full lock for a partial checkout or dirty base.
repo forall -e -c 'test -z "$(git status --porcelain)"' >/dev/null
repo manifest -r -o .q8-base-resolved.tmp.xml
# The official manifest uses relative GitHub remote ".."; make the lock
# portable when bootstrapping from a local manifest repository.
python3 - .q8-base-resolved.tmp.xml <<'PY'
import sys,re,subprocess,xml.etree.ElementTree as E
p=sys.argv[1]; t=E.parse(p)
wanted=set(subprocess.check_output(["repo","list","-a","-p"],text=True).splitlines())
projects={x.get("path",x.get("name")):x for x in t.getroot().findall("project")}
assert wanted == set(projects), "resolved manifest project set mismatch"
for path,x in projects.items():
    rev=x.get("revision","")
    assert re.fullmatch("[0-9a-f]{40}",rev) and subprocess.check_output(["git","-C",path,"rev-parse","HEAD"],text=True).strip()==rev, path
for r in t.getroot().findall("remote"):
    if r.get("fetch")=="..": r.set("fetch","https://github.com/")
t.write(p,encoding="utf-8",xml_declaration=True)
PY
mv .q8-base-resolved.tmp.xml .q8-base-resolved.xml
sha256sum .q8-base-resolved.xml
if [[ ! -e "$workspace/device/lge/anna" ]]; then
  bash "$root/tools/build/prepare-device.sh" "$workspace"
fi
echo "Base sync completed; no compiler or install authorization implied."
