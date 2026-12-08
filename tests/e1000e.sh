#!/bin/sh
# Host-side e1000e probe, MAC, reset and link checks. QEMU is not needed.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
cc -std=c11 -Wall -Wextra -Werror -Ikernel/include \
    -o build/e1000e-test tests/e1000e.c kernel/e1000e.c
./build/e1000e-test
