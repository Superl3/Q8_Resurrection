#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# One offline Kbuild recipe; never packages boot/recovery/OTA images.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 7 ]] || { echo "usage: $0 reference|diagnostic|dap KERNEL_CHECKOUT NEW_OUT CLANG_CHECKOUT GCC64_CHECKOUT GCC32_CHECKOUT config|dtbs|vmlinux|objects" >&2; exit 2; }
profile=$1; src=$(realpath "$2"); out=$(realpath -m "$3")
clang=$(realpath "$4"); gcc64=$(realpath "$5"); gcc32=$(realpath "$6"); target=$7
case "$profile" in reference|diagnostic|dap) ;; *) exit 2;; esac
case "$target" in config|dtbs|vmlinux|objects) ;; *) exit 2;; esac
check() {
    [[ $(git -C "$1" rev-parse HEAD) == "$2" && -z $(git -C "$1" status --porcelain) ]] || {
        echo "BLOCKED: wrong revision or dirty checkout: $1" >&2; exit 2;
    }
}
pin=d06f8fdaba1f951e917c71965605dd3fd4dc8734
[[ -z $(git -C "$root" status --porcelain) ]] || { echo "Commit project source first" >&2; exit 2; }
check "$src" "$pin"
check "$clang" 54220fd601050b350b2af7adc913089ebf0e7aed
check "$gcc64" 5e030eafe024784a73cdf47e6936ac0dbfc763dc
check "$gcc32" 111258a10e017f067b27e6cfcea7619d753f3309
[[ ! -e "$out" && "$out" != "$src" && "$out" != "$src/"* && "$out" != "$root/"* ]] || { echo "Use a new external output directory" >&2; exit 2; }
export PATH="$clang/bin:$gcc64/bin:$gcc32/bin:$PATH"
export ARCH=arm64 KBUILD_BUILD_USER=q8 KBUILD_BUILD_HOST=offline KBUILD_BUILD_VERSION=1 LC_ALL=C TZ=UTC
export KBUILD_BUILD_TIMESTAMP="$(git -C "$src" show -s --format=%cD "$pin")"
for tool in bison flex bc m4 make dtc; do command -v "$tool" >/dev/null || { echo "BLOCKED: missing $tool" >&2; exit 2; }; done
mkdir -p "$out"
# Log through tee, preserve command exit status (including failure).
exec > >(tee "$out/build.log") 2>&1
work="$out/source"
git -C "$src" worktree add --detach "$work" "$pin"
patches=()
if [[ "$profile" != reference ]]; then
  while IFS= read -r rel; do
    [[ -z "$rel" || "$rel" == \#* ]] && continue
    [[ "$rel" == kernel/anna/* && "$rel" != *..* && -f "$root/$rel" ]] || exit 2
    patches+=("$root/$rel")
  done < "$root/kernel/anna/series"
  (( ${#patches[@]} > 0 ))
  for patch in "${patches[@]}"; do
    git -C "$work" apply --check "$patch"
    git -C "$work" apply "$patch"
  done
  git -C "$work" add -A
  # Same upstream + same ordered public patch content = same downstream commit.
  GIT_AUTHOR_DATE=2000-01-01T00:00:00Z GIT_COMMITTER_DATE=2000-01-01T00:00:00Z \
    git -C "$work" -c user.name=Q8-Development -c user.email=q8-dev@localhost -c commit.gpgsign=false commit -qm "ANNA development candidate patch series"
fi
[[ -z $(git -C "$work" status --porcelain) ]]
kout="$out/kbuild"
mkdir "$kout"
frags=()
if [[ "$profile" == reference ]]; then
  frags=("$work/arch/arm64/configs/vendor/lge/lge_elsa_common.config" "$work/arch/arm64/configs/vendor/lge/h918.config")
else
  frags=("$root/kernel/anna/anna-selection.config" "$root/kernel/anna/candidates/hardware-candidate.config")
  if [[ "$profile" == dap ]]; then
    frags+=("$root/kernel/anna/anna-audio.config")
  else
    frags+=("$root/kernel/anna/anna-diagnostic.config")
  fi
fi
m=(make -C "$work" O="$kout" ARCH=arm64 CC="$clang/bin/clang" CROSS_COMPILE="$gcc64/bin/aarch64-linux-android-" CROSS_COMPILE_ARM32="$gcc32/bin/arm-linux-androideabi-" CLANG_TRIPLE=aarch64-linux-gnu-)
{
  echo "profile=$profile"; echo "target=$target"; echo "project_commit=$(git -C "$root" rev-parse HEAD)"
  echo "upstream_kernel=$pin"; echo "downstream_kernel=$(git -C "$work" rev-parse HEAD)"; echo "downstream_tree=$(git -C "$work" rev-parse HEAD^{tree})"
  echo "clang=$(git -C "$clang" rev-parse HEAD)"; echo "gcc64=$(git -C "$gcc64" rev-parse HEAD)"; echo "gcc32=$(git -C "$gcc32" rev-parse HEAD)"
  "$clang/bin/clang" --version
  python3 "$gcc64/bin/aarch64-linux-android-gcc" --version
  python3 "$gcc32/bin/arm-linux-androideabi-gcc" --version
  sha256sum "${frags[@]}" "${patches[@]}"
  if [[ "$profile" != reference ]]; then sha256sum "$root/kernel/anna/series"; fi
} > "$out/inputs.txt"
printf 'int q8_link_probe;\n' | "$clang/bin/clang" --target=arm-linux-gnueabi --gcc-toolchain="$gcc32" -fuse-ld=bfd -nostdlib -shared -x c - -o "$out/arm32-probe.so"
readelf -h "$out/arm32-probe.so" | grep -qE 'Machine: +ARM$'
"${m[@]}" vendor/lge/lge_msm8996_defconfig
normalized=()
for i in "${!frags[@]}"; do
  dest="$out/fragment-$i.config"
  python3 "$root/tools/kernel/config_diff.py" normalize "${frags[$i]}" > "$dest"
  normalized+=("$dest")
done
(cd "$work"; bash scripts/kconfig/merge_config.sh -m -O "$kout" "$kout/.config" "${normalized[@]}")
"${m[@]}" olddefconfig
cp "$kout/.config" "$out/resolved.config"
if [[ "$profile" == reference ]]; then
  python3 "$root/tools/kernel/config_diff.py" require "$kout/.config" "$root/kernel/anna/reference-required.config"
else
  python3 "$root/tools/kernel/config_diff.py" require "$kout/.config" "${frags[@]}" --anna
fi
# Kconfig snapshot can be committed as the Android kernel defconfig; it is
# resolved by this same pinned recipe, never a guessed board profile.
if [[ "$target" == config ]]; then
  sha256sum "$out/resolved.config" > "$out/artifacts.sha256"
  echo "STATIC_VERIFIED: Kconfig resolved; no kernel compile"
  exit 0
fi
"${m[@]}" -j"${JOBS:-8}" dtbs
mapfile -t dtbs < <(find "$kout/arch/arm64/boot/dts" -type f -name '*.dtb' | sort)
(( ${#dtbs[@]} > 0 ))
if [[ "$profile" != reference ]]; then
  mapfile -t dtbs < <(find "$kout/arch/arm64/boot/dts" -type f -name 'msm8996*anna*.dtb' | sort)
  (( ${#dtbs[@]} > 0 ))
fi
if [[ "$profile" == dap ]]; then
  # Structure only. The strict stock comparison remains an installation check.
  for i in "${!dtbs[@]}"; do
    python3 "$root/tools/kernel/dtb_audio_gate.py" "${dtbs[$i]}" > "$out/dap-dtb-$i.json"
  done
fi
artifacts=("$out/resolved.config" "${dtbs[@]}")
# Real target compilation, not a dummy host program. Objects target is a fast
# compile probe of the board-specific MSM8996 audio machine driver.
case "$target" in
  objects)
    objects=(sound/soc/msm/msm8996.o)
    if [[ "$profile" == dap ]]; then
      objects+=(sound/soc/codecs/es9218.o)
    fi
    "${m[@]}" -j"${JOBS:-8}" "${objects[@]}"
    for object in "${objects[@]}"; do
      test -s "$kout/$object"
      readelf -h "$kout/$object" > "$out/$(basename "$object").elf.txt"
      grep -qE 'Machine: +AArch64$' "$out/$(basename "$object").elf.txt"
      artifacts+=("$kout/$object")
    done;;
  vmlinux)
    "${m[@]}" -j"${JOBS:-8}" vmlinux
    test -s "$kout/vmlinux"
    artifacts+=("$kout/vmlinux");;
esac
sha256sum "${artifacts[@]}" > "$out/artifacts.sha256"
echo "BUILD_VERIFIED: $profile $target only; installation NOT AUTHORIZED; device NOT_EXERCISED"
