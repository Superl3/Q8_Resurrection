#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Trusted local Android development; no release signing or installation.
set -eo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 3 ]] || { echo "usage: $0 graph|audio|rom WORKSPACE NEW_REPORT_DIR"; exit 2; }
kind=$1; workspace=$(realpath "$2"); report=$(realpath -m "$3")
case "$kind" in graph|audio|rom) ;; *) exit 2;; esac
[[ -d "$workspace/.repo" && -s "$workspace/.q8-base-resolved.xml" && -f "$workspace/build/envsetup.sh" && -f "$workspace/device/lge/anna/AndroidProducts.mk" ]] || { echo "BLOCKED: full Android source checkout/device missing"; exit 2; }
[[ ! -e "$report" && "$report" != "$root" && "$report" != "$root/"* && "$report" != "$workspace" && "$report" != "$workspace/"* ]] || exit 2
[[ -z $(git -C "$root" status --porcelain) ]] || { echo "Commit project source first"; exit 2; }
cd "$workspace"
# Real compiler outputs share the measured native Linux/VHD volume. No cache
# or externally redirected output on this development invocation.
export OUT_DIR="$workspace/out"
unset OUT_DIR_COMMON_BASE USE_CCACHE CCACHE_DIR CCACHE_EXEC
if [[ "${Q8_STORAGE_GUARD_ACTIVE:-}" != 1 ]]; then
  export Q8_STORAGE_GUARD_ACTIVE=1
  exec python3 "$root/tools/build/sync_budget.py" --run bash "$root/tools/build/build.sh" "$kind" "$workspace" "$report"
fi
mkdir -p "$report"
git -C "$root" rev-parse HEAD > "$report/project.sha"
repo version > "$report/repo-version.txt"
# Actual manifest is a build record, not a fetchable lock if downstream
# commits are local. Reproduce from the pristine base lock + patch replay.
repo manifest -r -o "$report/actual-manifest.xml"
repo forall -e -c 'test -z "$(git status --porcelain --untracked-files=normal)" || { echo "dirty: $REPO_PATH"; exit 1; }' > "$report/source-cleanliness.txt" 2>&1
for p in device/lge/anna kernel/lge/msm8996 hardware/lge hardware/qcom-caf/msm8996/audio device/lge/msm8996-common device/lge/v20-common; do
  [[ -d "$p" && $(git -C "$p" rev-parse --show-toplevel) == "$workspace/$p" ]] || { echo "Missing project: $p" >&2; exit 2; }
  printf '%s %s %s\n' "$p" "$(git -C "$p" rev-parse HEAD)" "$(git -C "$p" rev-parse HEAD^{tree})"
  [[ -z $(git -C "$p" status --porcelain) ]] || { echo "Commit actual changes in $p first" >&2; exit 2; }
done > "$report/component-revisions.txt"
if [[ "$kind" == rom ]]; then
  # Actual inputs, not an approval file. A graph/targeted source compile does
  # not require an installable partition layout or private runtime copies.
  for p in board-development.mk product-development.mk; do
    [[ -s "device/lge/anna/config/$p" ]] || { echo "BLOCKED: missing actual W5 $p"; exit 2; }
  done
fi
# Lineage 22.2 requires product-release-variant. Its public lunch also calls
# roomservice (may sync moving dependencies); use the underlying real lunch
# implementation with the release name defined by the synced vendor tree.
source build/envsetup.sh
source vendor/lineage/vars/aosp_target_release
[[ -n "$aosp_target_release" ]] && declare -F _lunch_meat >/dev/null
printf 'lineage_anna_dev-%s-userdebug\n' "$aosp_target_release" > "$report/lunch-target.txt"
_lunch_meat lineage_anna_dev "$aosp_target_release" userdebug > "$report/lunch.log" 2>&1 || { echo "BLOCKED: real lunch/product error; see lunch.log"; exit 2; }
[[ "$TARGET_PRODUCT" == lineage_anna_dev && "$TARGET_BUILD_VARIANT" == userdebug ]]
case "$kind" in
  graph) targets=(nothing);;
  audio) targets=(audio.primary.msm8996 audio_amplifier.lge vendor.lge.hardware.audio.dac.control@2.0-service android.hardware.audio.service.lge_msm8996);;
  rom) targets=(droid);;
esac
printf '%s\n' "${targets[@]}" > "$report/targets.txt"
set +e
m -j"${JOBS:-6}" "${targets[@]}" > "$report/build.log" 2>&1
rc=$?
set -e
echo "$rc" > "$report/exit-code"
if (( rc )); then
  python3 "$root/tools/diagnostics/diagnose.py" failure "$report/build.log" > "$report/failure.json" || true
  echo "BLOCKED: Android target exit $rc; see private log"
  exit "$rc"
fi
if [[ "$kind" == graph ]]; then
  echo "STATIC_VERIFIED: graph only"
else
  product_out=$(get_build_var PRODUCT_OUT)
  [[ -d "$product_out" ]]
  find "$product_out" -type f \( -name audio.primary.msm8996.so -o -name audio_amplifier.lge.so -o -name vendor.lge.hardware.audio.dac.control@2.0-service -o -name android.hardware.audio.service.lge_msm8996 -o -name system.img -o -name vendor.img \) -print0 | sort -z | xargs -0 -r sha256sum > "$report/artifacts.sha256"
  echo "Target completed: $kind; inspect actual artifact coverage before BUILD_VERIFIED."
fi
echo "Development outputs local only; installation NOT AUTHORIZED"
