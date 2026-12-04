#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Offline V20 compile control using M1 pins. Never an ANNA build or boot image.
set -euo pipefail
[[ $# == 5 ]] || { echo "usage: $0 KERNEL_CHECKOUT NEW_OUT CLANG_CHECKOUT GCC64_CHECKOUT GCC32_CHECKOUT" >&2; exit 2; }
root=$(cd "$(dirname "$0")/../.." && pwd)
src=$(realpath "$1")
out=$(realpath -m "$2")
clang=$(realpath "$3")
gcc64=$(realpath "$4")
gcc32=$(realpath "$5")
check() {
    [[ $(git -C "$1" rev-parse HEAD) == "$2" && -z $(git -C "$1" status --porcelain) ]] || {
        echo "BLOCKED: wrong revision or dirty pinned checkout: $1" >&2; exit 2;
    }
}
check "$src" d06f8fdaba1f951e917c71965605dd3fd4dc8734
check "$clang" 54220fd601050b350b2af7adc913089ebf0e7aed
check "$gcc64" 5e030eafe024784a73cdf47e6936ac0dbfc763dc
check "$gcc32" 111258a10e017f067b27e6cfcea7619d753f3309
export PATH="$clang/bin:$gcc64/bin:$gcc32/bin:$PATH"
export CC="$clang/bin/clang"
export CROSS_COMPILE="$gcc64/bin/aarch64-linux-android-"
export CROSS_COMPILE_ARM32="$gcc32/bin/arm-linux-androideabi-"
export CLANG_TRIPLE=aarch64-linux-gnu-
# Preserve actual GCC directory layout: vdso32 uses --gcc-toolchain
# computed from the ARM32 linker path. A flattened wrapper directory
# makes clang select the host x86 linker. Only invoke legacy Python
# compiler wrappers explicitly with python3 for the version probes.
"$CC" --version
python3 "${CROSS_COMPILE}gcc" --version
python3 "${CROSS_COMPILE_ARM32}gcc" --version
for tool in bison flex bc m4 make dtc; do command -v "$tool" >/dev/null || { echo "BLOCKED: host dependency missing: $tool" >&2; exit 2; }; done
# Fail fast if Clang cannot link a real AArch32 object using the locked GCC layout.
probe=$(mktemp -d)
trap 'rm -f "$probe/link.so"; rmdir "$probe"' EXIT
printf 'int q8_link_probe;\n' | "$CC" --target=arm-linux-gnueabi --gcc-toolchain="$gcc32" -fuse-ld=bfd -nostdlib -shared -x c - -o "$probe/link.so"
readelf -h "$probe/link.so" | grep -E 'Class:|Machine:'
readelf -h "$probe/link.so" | grep -qE 'Class: +ELF32'
readelf -h "$probe/link.so" | grep -qE 'Machine: +ARM$'
bash "$root/tools/kernel/build_kernel.sh" reference "$src" "$out"
