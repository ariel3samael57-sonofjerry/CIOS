#!/bin/sh
# Host test: MACD divergence detector for paper Kraken-bot backtests (no network).
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=c11 -Wall -Wextra -Werror -O2 -o "$out/t" tests/macd_divergence_test.c src/paper/krakenbot/macd_divergence.c -lm
"$out/t"
