#!/bin/sh
# DRIVERS D10 P0: fb_put_pixel must address y*pitch + 4*x (host test).
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/fb-put-pixel.$$"
trap 'rm -f "$out"' EXIT
${CC:-cc} -O0 -w -fno-builtin -o "$out" tests/fb_put_pixel_test.c kernel/fb.c
"$out"
