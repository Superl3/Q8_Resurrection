#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[[ $# == 5 ]] || { echo "usage: $0 KERNEL OUT CLANG GCC64 GCC32"; exit 2; }
exec bash "$root/tools/kernel/build_kernel.sh" reference "$@" vmlinux
