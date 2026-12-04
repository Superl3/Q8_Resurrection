#!/usr/bin/env bash
# B must approve exact source/config/toolchain. This does not merge config fragments.
set -euo pipefail
[[ $# == 6 ]] || { echo "usage: kernel-standalone.sh SOURCE OUT EXPECTED_SHA DEFCONFIG CROSS_COMPILE CROSS_COMPILE_ARM32"; exit 2; }
src=$(cd "$1" && pwd)
mkdir -p "$2"
out=$(cd "$2" && pwd)
sha=$3
config=$4
cross=$5
cross32=$6
[[ "$sha" =~ ^[0-9a-f]{40}$ && "$(git -C "$src" rev-parse HEAD)" == "$sha" ]] || { echo "BLOCKED: kernel revision mismatch"; exit 2; }
[[ -z "$(git -C "$src" status --porcelain)" ]] || { echo "BLOCKED: dirty kernel"; exit 2; }
[[ "$config" =~ ^[A-Za-z0-9_/-]+defconfig$ && "$config" != *..* && -f "$src/arch/arm64/configs/$config" ]] || { echo "BLOCKED: defconfig absent"; exit 2; }
[[ -x "$cross"gcc && -x "$cross32"gcc ]] || { echo "BLOCKED: GCC toolchain missing"; exit 2; }
args=(-C "$src" "O=$out" ARCH=arm64 "CROSS_COMPILE=$cross" "CROSS_COMPILE_ARM32=$cross32")
make "${args[@]}" "$config"
make "${args[@]}" -j"$(nproc)" Image.gz-dtb
[[ -s "$out/arch/arm64/boot/Image.gz-dtb" ]] || { echo "BLOCKED: expected image missing"; exit 2; }
sha256sum "$out/arch/arm64/boot/Image.gz-dtb"
echo "BUILD_VERIFIED: standalone kernel target only; fragments, boot, DAC NOT_EXERCISED"
