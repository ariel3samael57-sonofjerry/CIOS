#!/bin/sh
# Host test: Kraken-bot Calmar fitness metric (paper only, no network).
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=c11 -Wall -Wextra -Werror -O2 -o "$out/t" tests/krakenbot_fitness_calmar_test.c krakenbot/fitness.c -lm
"$out/t"
