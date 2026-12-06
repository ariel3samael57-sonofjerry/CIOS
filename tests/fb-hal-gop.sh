#!/bin/sh
# Job #2501: D10 slice A host test + freestanding x86_64 compile of fb_hal.c.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/fb-hal-gop.$$"
trap 'rm -f "$out" "$out.o"' EXIT
${CC:-cc} -std=gnu11 -Wall -Wextra -Werror -O2 -Ikernel/include -o "$out" tests/fb_hal_gop_test.c kernel/fb_hal.c
"$out"
${CC:-cc} -std=gnu11 -ffreestanding -fno-stack-protector -fno-pie -mno-red-zone -m64 \
    -Wall -Wextra -Werror -O2 -mno-sse -mno-sse2 -mno-mmx -Ikernel/include \
    -c kernel/fb_hal.c -o "$out.o"
echo "fb_hal.c freestanding compile: ok"
