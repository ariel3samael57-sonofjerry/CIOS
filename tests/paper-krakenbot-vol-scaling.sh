#!/bin/sh
# Job #2652 [KRAKEN], PAPER ONLY: volatility-scaled paper position sizing tests.
set -eu
cd "$(dirname "$0")/.."
out="${TMPDIR:-/tmp}/paper-kb-vol-scaling.$$"
trap 'rm -f "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O2 -o "$out" \
    tests/paper_krakenbot_vol_scaling_test.c src/paper/krakenbot/position_sizing.c
"$out"
