#!/bin/sh
# Job #2489: host test of the uterm terminal model, plus a freestanding
# compile of userland/uterm.c (the ring-3 build inputs).
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/uterm-core.$$"
trap 'rm -f "$out" "$out.o"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O2 -o "$out" tests/uterm_core_test.c
"$out"
${CC:-cc} -std=gnu11 -ffreestanding -fno-stack-protector -fno-pic -mno-red-zone \
    -nostdlib -Wall -Werror -O2 -Iuserland -c userland/uterm.c -o "$out.o"
echo "uterm.c freestanding compile: ok"
