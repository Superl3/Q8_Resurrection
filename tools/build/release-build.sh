#!/usr/bin/env bash
set -euo pipefail
unset ANNA_BUILD_LANE # legacy development variable, no longer used
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 4 ]] || { echo "usage: build.sh kernel|device|audio|rom WORKSPACE LOCAL_REPORT_DIR PRIVATE_VENDOR_HASH_JSON"; exit 2; }
kind=$1
case "$kind" in kernel|device|audio|rom) ;; *) exit 2;; esac
workspace=$(cd "$2" && pwd)
mkdir -p "$3"
report=$(cd "$3" && pwd)
vendor_manifest=$(realpath "$4")
[[ "$report" != "$root" && "$report" != "$root/"* && "$workspace" != "$root" && "$workspace" != "$root/"* && "$vendor_manifest" != "$root/"* ]] || { echo "BLOCKED: local paths must be outside public repo"; exit 2; }
[[ ! -e "$report/build.log" ]] || { echo "BLOCKED: use a fresh report directory"; exit 2; }
python3 "$root/tools/build/gate.py" --workspace "$workspace" --vendor-manifest "$vendor_manifest"
lunch_target=$(python3 "$root/tools/build/gate.py" --field lunch)
kernel_target=$(python3 "$root/tools/build/gate.py" --field kernel_target)
rom_target=$(python3 "$root/tools/build/gate.py" --field rom_target)
audio_list=$(python3 "$root/tools/build/gate.py" --field audio_modules)
mapfile -t audio_modules <<< "$audio_list"
git -C "$root" rev-parse HEAD > "$report/project.sha"
sha256sum "$root/manifests/resolved.xml" > "$report/manifest.sha256"
cd "$workspace"
set +u
source build/envsetup.sh
[[ "$lunch_target" != lineage_anna_dev-* ]] || { echo "BLOCKED: development product is not a release"; exit 2; }
lunch "$lunch_target" > "$report/lunch.log" 2>&1 || { echo "BLOCKED: lunch failed; see local lunch.log"; exit 2; }
set -u
case "$kind" in
  kernel) targets=("$kernel_target");;
  device) targets=(nothing);;
  audio) targets=("${audio_modules[@]}");;
  rom) targets=("$rom_target");;
esac
printf '%s\n' "${targets[@]}" > "$report/targets.txt"
touch "$report/start"
set +e
set +u
m "${targets[@]}" > "$report/build.log" 2>&1
rc=$?
set -u
set -e
if [[ "$rc" != 0 ]]; then
  python3 "$root/tools/diagnostics/diagnose.py" failure "$report/build.log" > "$report/failure.json"
  echo "BLOCKED: build exit $rc; raw log and summary remain local"
  exit "$rc"
fi
if [[ "$kind" == device ]]; then
  echo "STATIC_VERIFIED: build graph generated; no compilation claim"
elif [[ "$kind" == rom ]]; then
  set +u
  product_out=$(get_build_var PRODUCT_OUT)
  set -u
  [[ -d "$product_out" ]] || { echo "BLOCKED: no product output"; exit 2; }
  find "$product_out" -maxdepth 1 -type f -name '*.zip' -newer "$report/start" -print0 | sort -z | xargs -0 -r sha256sum > "$report/artifacts.sha256"
  [[ -s "$report/artifacts.sha256" ]] || { echo "BLOCKED: no newly produced ROM ZIP"; exit 2; }
  echo "BUILD_VERIFIED: ROM target completed; artifact hashes local; device NOT_EXERCISED"
else
  echo "BUILD_VERIFIED: requested build target exited successfully (may be incremental); device NOT_EXERCISED"
fi
