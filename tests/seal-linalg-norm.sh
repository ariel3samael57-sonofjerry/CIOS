#!/bin/sh
# Job #2665: build and run the SEAL linalg norm test harness.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/seal-linalg-norm.$$"
trap 'rm -f "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O2 -o "$out" \
    tests/seal_linalg_norm_test.c seal/linalg.c -lm
"$out"
