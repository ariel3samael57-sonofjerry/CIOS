#!/usr/bin/env bash
# Boot the UEFI image with a separate NVMe disk and require diskfs on it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

if [[ ! -f build/x86_64/cios.img ]]; then
    make image
fi
if [[ ! -x tools/mkfs.aifs ]]; then
    make tools/mkfs.aifs
fi
mkdir -p build
./tools/mkfs.aifs build/nvme-disk.img 4
./tools/boot-uefi.sh --check --nvme build/nvme-disk.img build/x86_64/cios.img
