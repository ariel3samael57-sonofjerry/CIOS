#!/bin/sh
# Host test: paper krakenbot Donchian breakout detector (job #2547).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/donchian_test.c src/paper/krakenbot/donchian.c
"$out/t"
