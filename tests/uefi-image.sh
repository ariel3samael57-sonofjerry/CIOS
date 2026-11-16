#!/usr/bin/env bash
# Build the x86_64 UEFI image if needed and assert the boot banner on COM1.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

if [[ ! -f build/x86_64/cios.img || ! -f build/x86_64/cios.iso ]]; then
    make image
fi

./tools/boot-uefi.sh --check build/x86_64/cios.img
