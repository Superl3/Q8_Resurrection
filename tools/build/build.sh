#!/usr/bin/env bash
# Trusted local development compilation; no installer or publication.
set -eo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 3 ]] || { echo "usage: $0 graph|audio|rom WORKSPACE NEW_REPORT_DIR"; exit 2; }
kind=$1; workspace=$(realpath "$2"); report=$(realpath -m "$3")
case "$kind" in graph|audio|rom) ;; *) exit 2;; esac
[[ -d "$workspace/.repo" && -f "$workspace/build/envsetup.sh" && -f "$workspace/device/lge/anna/AndroidProducts.mk" ]] || { echo "BLOCKED: Android source checkout/device missing"; exit 2; }
[[ ! -e "$report" && "$report" != "$root/"* && "$report" != "$workspace/"* ]] || exit 2
mkdir -p "$report"
cd "$workspace"
git -C "$root" rev-parse HEAD > "$report/project.sha"
repo manifest -r -o "$report/actual-manifest.xml"
# Separate local ANNA device project is not listed in repo manifest.
git -C device/lge/anna rev-parse HEAD > "$report/device.sha"
[[ -z $(git -C device/lge/anna status --porcelain) ]] || { echo "Commit actual device changes first"; exit 2; }
# The actual downstream revisions are captured, never inferred from upstream pins.
for p in kernel/lge/msm8996 hardware/lge hardware/qcom-caf/msm8996/audio device/lge/msm8996-common device/lge/v20-common; do
  printf '%s %s\n' "$p" "$(git -C "$p" rev-parse HEAD)"
  [[ -z $(git -C "$p" status --porcelain) ]] || { echo "Commit actual changes in $p first" >&2; exit 2; }
done > "$report/component-revisions.txt"
export ANNA_BUILD_LANE=development
source build/envsetup.sh
lunch lineage_anna-userdebug > "$report/lunch.log" 2>&1 || { echo "BLOCKED: real lunch/product error; see lunch.log"; exit 2; }
case "$kind" in
  graph) targets=(nothing);;
  audio) targets=(audio.primary.msm8996 audio_amplifier.lge vendor.lge.hardware.audio.dac.control@2.0-service);;
  rom) targets=(droid);; # no bacon/otapackage signing or release step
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
  echo "Target completed: $kind; inspect artifacts and exact downstream identities before BUILD_VERIFIED."
fi
echo "Development outputs local only; installation NOT AUTHORIZED"
