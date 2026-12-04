#!/usr/bin/env bash
# Offline build only; never produces a flashable boot image.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/../.." && pwd)
pin=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$root/kernel/anna/source-candidate.json")
usage() { echo "usage: $0 reference|anna KERNEL_GIT_DIR NEW_OUT_DIR [ANNA_CANDIDATE_PATCH SHA256 CONFIG SHA256]" >&2; exit 2; }
[[ $# -ge 3 ]] || usage
mode=$1; src=$(realpath "$2"); out=$(realpath -m "$3")
[[ "$mode" == reference || "$mode" == anna ]] || usage
[[ "$mode" == reference && $# == 3 || "$mode" == anna && ( $# == 3 || $# == 7 ) ]] || usage
[[ ! -e "$out" && "$out" != "$src" && "$out" != "$src/"* ]] || { echo "Use a new output directory outside source" >&2; exit 2; }
[[ $(git -C "$src" rev-parse HEAD) == "$pin" ]] || { echo "Wrong kernel HEAD; expected $pin" >&2; exit 2; }
[[ -z $(git -C "$src" status --porcelain) ]] || { echo "Use a clean source checkout" >&2; exit 2; }
: "${CROSS_COMPILE:?Set an explicit arm64 cross compiler prefix}"
: "${CC:?Set explicit compiler executable (no embedded arguments)}"
command -v "$CC" >/dev/null
command -v "${CROSS_COMPILE}ld" >/dev/null
mkdir -p "$out"
exec > >(tee "$out/build.log") 2>&1
tmp=$(mktemp -d)
work="$tmp/kernel"
cleanup() { git -C "$src" worktree remove --force "$work" || true; rmdir "$tmp" || true; }
trap cleanup EXIT
git -C "$src" worktree add --detach "$work" "$pin"
patches=("$root/kernel/anna/patches/0001-anna-board-selection.patch" "$root/kernel/anna/patches/0002-anna-es9218-of-binding.patch")
for patch in "${patches[@]}"; do
  git -C "$work" apply --check "$patch"
  git -C "$work" apply "$patch"
done
cfg="$work/arch/arm64/configs"
frags=()
if [[ "$mode" == reference ]]; then
  frags=("$cfg/vendor/lge/lge_elsa_common.config" "$cfg/vendor/lge/h918.config")
else
  candidate="$root/kernel/anna/candidates"
  if [[ $# == 7 ]]; then
    hardware=$(realpath "$4"); hwconfig=$(realpath "$6")
    [[ $5 =~ ^[0-9a-f]{64}$ && $7 =~ ^[0-9a-f]{64}$ ]] || usage
    [[ $(sha256sum "$hardware" | cut -d' ' -f1) == "$5" ]] || { echo "Hardware patch hash mismatch"; exit 2; }
    [[ $(sha256sum "$hwconfig" | cut -d' ' -f1) == "$7" ]] || { echo "Hardware config hash mismatch"; exit 2; }
  else
    hardware="$candidate/0003-x800l-historical-dts-candidate.patch"
    hwconfig="$candidate/hardware-candidate.config"
  fi
  # The W2 correction is scoped to the exact historical ANNA candidate.
  cmp -s "$hardware" "$candidate/0003-x800l-historical-dts-candidate.patch" || {
    echo "BLOCKED: this development profile requires the pinned ANNA DTS candidate"; exit 2;
  }
  patches+=("$hardware" "$candidate/0004-anna-main-panel-pm.patch"
            "$candidate/0005-anna-es9218-chip-id.patch"
            "$candidate/0006-anna-sec-mi2s-sleep-bias.patch"
            "$candidate/0007-anna-otp-v18-core.patch"
            "$candidate/0008-anna-reject-unported-charger.patch"
            "$candidate/0009-anna-otp-main-actuator.patch"
            "$candidate/0010-anna-stock-power-display-dt.patch")
  for patch in "${patches[@]:2}"; do
    git -C "$work" apply --check "$patch"
    git -C "$work" apply "$patch"
  done
  compgen -G "$work/arch/arm64/boot/dts/lge/anna/x800l/*.dts" >/dev/null || { echo "BLOCKED: no X800L DTS"; exit 2; }
  frags=("$root/kernel/anna/anna-selection.config" "$root/kernel/anna/anna-audio.config" "$hwconfig")
  # Record/recreate the exact downstream source commit, without publishing a kernel fork.
  git -C "$work" add -A
  tree=$(git -C "$work" write-tree)
  stamp=$(git -C "$work" show -s --format=%cI "$pin")
  source_commit=$(GIT_AUTHOR_NAME="Q8 Resurrection" GIT_AUTHOR_EMAIL="q8@invalid.example" \
    GIT_COMMITTER_NAME="Q8 Resurrection" GIT_COMMITTER_EMAIL="q8@invalid.example" \
    GIT_AUTHOR_DATE="$stamp" GIT_COMMITTER_DATE="$stamp" \
    git -C "$work" commit-tree "$tree" -p "$pin" -m "ANNA W2-W3 development patch series")
  git -C "$work" checkout --detach "$source_commit"
  [[ -z $(git -C "$work" status --porcelain) ]] || { echo "BLOCKED: dirty downstream source"; exit 2; }
  printf 'kernel_base=%s\nkernel_tree=%s\nkernel_commit=%s\n' "$pin" "$tree" "$source_commit" > "$out/source-lock.txt"

fi
mkdir "$out/kbuild"
kout="$out/kbuild"
export ARCH=arm64
export KBUILD_BUILD_USER=q8 KBUILD_BUILD_HOST=offline
export KBUILD_BUILD_TIMESTAMP="$(git -C "$work" show -s --format=%cD "$pin")"
export KBUILD_BUILD_VERSION=1
export LC_ALL=C TZ=UTC
m=(make -C "$work" O="$kout" ARCH=arm64 CC="$CC" CROSS_COMPILE="$CROSS_COMPILE")
[[ -z "${CROSS_COMPILE_ARM32:-}" ]] || m+=(CROSS_COMPILE_ARM32="$CROSS_COMPILE_ARM32")
[[ -z "${CLANG_TRIPLE:-}" ]] || m+=(CLANG_TRIPLE="$CLANG_TRIPLE")
{
  echo "mode=$mode"
  echo "kernel_commit=$pin"
  echo "build_timestamp=$KBUILD_BUILD_TIMESTAMP"
  "$CC" --version
  "${CROSS_COMPILE}ld" --version
  for tool in "$CC" "${CROSS_COMPILE}gcc" "${CROSS_COMPILE}ld" "${CROSS_COMPILE_ARM32:-}gcc" "${CROSS_COMPILE_ARM32:-}ld"; do
    exe=$(command -v "$tool")
    sha256sum "$exe"
    git -C "$(dirname "$(realpath "$exe")")" rev-parse HEAD 2>/dev/null || true
  done
  sha256sum "${patches[@]}" "${frags[@]}" "$(command -v "$CC")"
  if [[ "$mode" == anna ]]; then sha256sum "$hardware" "$hwconfig"; fi
} > "$out/inputs.txt"
"${m[@]}" vendor/lge/lge_msm8996_defconfig
# Upstream fragments can contain inline comments after assignments.
normalized=()
for i in "${!frags[@]}"; do
  dest="$out/fragment-$i.config"
  python3 "$root/tools/kernel/config_diff.py" normalize "${frags[$i]}" > "$dest"
  normalized+=("$dest")
done
(cd "$work"; bash scripts/kconfig/merge_config.sh -m -O "$kout" "$kout/.config" "${normalized[@]}")
"${m[@]}" olddefconfig
cp "$kout/.config" "$out/resolved.config"
if [[ "$mode" == anna ]]; then
  python3 "$root/tools/kernel/config_diff.py" require "$kout/.config" "${frags[@]}" --anna
else
  python3 "$root/tools/kernel/config_diff.py" require "$kout/.config" "$root/kernel/anna/reference-required.config"
fi
# Build verification is independent of static stock matching and install approval.
"${m[@]}" -j"${JOBS:-$(nproc)}" dtbs
mapfile -t dtbs < <(find "$kout/arch/arm64/boot/dts" -type f -name '*.dtb' | sort)
(( ${#dtbs[@]} > 0 )) || { echo "BLOCKED: no compiled DTBs"; exit 1; }
if [[ "$mode" == anna ]]; then
  "${m[@]}" -j"${JOBS:-$(nproc)}" vmlinux Image.gz
  image="$kout/arch/arm64/boot/Image.gz"
  test -s "$kout/vmlinux"
  test -s "$image"
  nm="${CROSS_COMPILE}nm"
  for sym in mdss_dsi_ctrl_shutdown lge_panel_power_off lge_panel_power_on mdss_dsi_panel_power_on mdss_dsi_panel_power_off mdss_dsi_panel_reset mdss_dsi_panel_on mdss_dsi_panel_off; do
    "$nm" --defined-only "$kout/vmlinux" | awk -v sym="$sym" '$3==sym {print; n++} END {exit n!=1}'
  done | tee "$out/hplus-symbols.txt"
  "$nm" --defined-only "$kout/drivers/video/fbdev/msm/lge/hplus/lge_mdss_dsi_hplus.o" "$kout/drivers/video/fbdev/msm/lge/hplus/lge_mdss_dsi_panel_hplus.o" > "$out/hplus-object-symbols.txt"
  sha256sum "$out/resolved.config" "$kout/vmlinux" "$image" "${dtbs[@]}" > "$out/artifact-sha256.txt"
  echo "BUILD_VERIFIED: ANNA vmlinux, Image.gz and individual DTBs; NOT installable"
  if grep -qx 'CONFIG_LGE_ANNA_OTP=y' "$out/resolved.config"; then
    echo "ANNA main-only OTP actuator built; parallel/high-voltage/suspend charging intentionally held; NOT installable"
  else
    echo "BLOCKED: ANNA SMBCHG probe intentionally rejected (no integrated actuator)"
  fi
  if [[ -n "${ANNA_STOCK_DIR:-}" ]]; then
    if python3 "$root/tools/kernel/dtb_set_gate.py" "$kout/arch/arm64/boot/dts" "$ANNA_STOCK_DIR" --stock-manifest "$root/kernel/anna/candidates/stock-comparison.json" > "$out/audio-dtb-set.json"; then
      echo "Audio DT structure matched (not install approval)"
    else
      echo "BLOCKED: audio DT structural equivalence; build evidence retained"
    fi
  fi
  echo "BLOCKED: ANNA installation; no appended DTB/boot/recovery package"
else
  "${m[@]}" -j"${JOBS:-$(nproc)}" Image.gz-dtb
  image="$kout/arch/arm64/boot/Image.gz-dtb"
  test -s "$image"
  sha256sum "$out/resolved.config" "$image" "${dtbs[@]}" > "$out/artifact-sha256.txt"
  python3 "$root/tools/kernel/dtb_diff.py" scan "$image" > "$out/appended-dtbs.json"
  echo "Build completed for reference; not bootable or hardware-verified."
fi
