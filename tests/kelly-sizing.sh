#!/bin/sh
# Host test: paper position sizing, Kelly criterion variants (job #2545).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/kelly_sizing_test.c src/paper/krakenbot/kelly_sizing.c -lm
"$out/t"
