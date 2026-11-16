#!/bin/sh
# Host-side ENA descriptor and queue checks. QEMU has no ENA device.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
cc -std=c11 -Wall -Wextra -Werror -Ikernel/include \
    -o build/ena-desc-test tests/ena-desc.c kernel/ena_desc.c
./build/ena-desc-test
