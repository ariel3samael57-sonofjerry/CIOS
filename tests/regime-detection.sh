#!/bin/sh
# Host test: dual EMA slope + ADX regime filter for paper evolve (no network).
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=c11 -Wall -Wextra -Werror -O2 -o "$out/t" tests/regime_detection_test.c src/regime_detection.c -lm
"$out/t"
