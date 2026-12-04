#!/usr/bin/env bash
# Offline build only; never produces a flashable boot image.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/../.." && pwd)
pin=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$root/kernel/anna/source-candidate.json")
usage() { echo "usage: $0 reference|anna KERNEL_GIT_DIR NEW_OUT_DIR [REVIEWED_HARDWARE_PATCH SHA256 HARDWARE_CONFIG SHA256]" >&2; exit 2; }
[[ $# -ge 3 ]] || usage
mode=$1; src=$(realpath "$2"); out=$(realpath -m "$3")
[[ "$mode" == reference || "$mode" == anna ]] || usage
[[ "$mode" == reference && $# == 3 || "$mode" == anna && $# == 7 ]] || usage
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
  hardware=$(realpath "$4"); hwconfig=$(realpath "$6")
  [[ $5 =~ ^[0-9a-f]{64}$ && $7 =~ ^[0-9a-f]{64}$ ]] || usage
  [[ $(sha256sum "$hardware" | cut -d' ' -f1) == "$5" ]] || { echo "Hardware patch hash mismatch"; exit 2; }
  [[ $(sha256sum "$hwconfig" | cut -d' ' -f1) == "$7" ]] || { echo "Hardware config hash mismatch"; exit 2; }
  git -C "$work" apply --check "$hardware"
  git -C "$work" apply "$hardware"
  compgen -G "$work/arch/arm64/boot/dts/lge/anna/x800l/*.dts" >/dev/null || { echo "BLOCKED: no X800L DTS"; exit 2; }
  frags=("$root/kernel/anna/anna-selection.config" "$hwconfig")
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
audio=0
if [[ "$mode" == anna ]] && grep -qx CONFIG_SND_SOC_ES9018=y "$kout/.config"; then
  audio=1
  : "${ANNA_STOCK_DTB:?Selected stock X800L DTB required for audio-enabled anna}"
  : "${ANNA_STOCK_DTB_SHA256:?SHA256 of selected stock X800L DTB required}"
  [[ "$ANNA_STOCK_DTB_SHA256" =~ ^[0-9a-f]{64}$ ]] || usage
  [[ $(sha256sum "$ANNA_STOCK_DTB" | cut -d' ' -f1) == "$ANNA_STOCK_DTB_SHA256" ]] || { echo "Stock DTB hash mismatch"; exit 2; }
  printf 'stock_dtb_sha256=%s\n' "$ANNA_STOCK_DTB_SHA256" >> "$out/inputs.txt"
fi
"${m[@]}" -j"${JOBS:-$(nproc)}" dtbs
mapfile -t dtbs < <(find "$kout/arch/arm64/boot/dts" -type f -name '*.dtb' | sort)
(( ${#dtbs[@]} > 0 )) || { echo "BLOCKED: no compiled DTBs"; exit 1; }
if (( audio )); then
  for i in "${!dtbs[@]}"; do
    python3 "$root/tools/kernel/dtb_audio_gate.py" "${dtbs[$i]}" --stock "$ANNA_STOCK_DTB" > "$out/audio-dtb-gate-$i.json"
  done
fi
"${m[@]}" -j"${JOBS:-$(nproc)}" Image.gz-dtb
image="$kout/arch/arm64/boot/Image.gz-dtb"
test -s "$image"
sha256sum "$out/resolved.config" "$image" "${dtbs[@]}" > "$out/artifact-sha256.txt"
python3 "$root/tools/kernel/dtb_diff.py" scan "$image" > "$out/appended-dtbs.json"
echo "Build completed for $mode; not bootable or hardware-verified."
