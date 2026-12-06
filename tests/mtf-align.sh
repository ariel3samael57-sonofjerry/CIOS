#!/bin/sh
# Host test: multi-timeframe alignment check for paper backtest reports (job #2549).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/mtf_align_test.c src/paper/krakenbot/mtf_align.c -lm
"$out/t"
