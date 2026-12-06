#!/bin/sh
# Host test: paper krakenbot CCI indicator (job #2553).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/cci_test.c src/paper/krakenbot/cci.c -lm
"$out/t"
