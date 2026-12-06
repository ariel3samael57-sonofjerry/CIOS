#!/bin/sh
# Job #2570: build and run paper position-correlation unit tests.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/cios-paper-correlation-test.$$"
trap 'rm -f "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O2 -o "$out" \
    cios/tests/test_paper_correlation.c cios/risk/paper_correlation.c -lm
"$out"
