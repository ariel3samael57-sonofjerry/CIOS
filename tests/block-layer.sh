#!/bin/sh
# Host test: kernel/block.c slice B (flush/discard, async ring, AIFS 4K shim). No QEMU.
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=gnu11 -Wall -Wextra -Werror -O2 -Ikernel/include -o "$out/t" tests/block_layer_test.c kernel/block.c
"$out/t"
