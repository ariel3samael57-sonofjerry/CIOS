#!/bin/sh
# Host test: paper evolve stochastic %K/%D crossover pruning filter (job #2543).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/stoch_filter_test.c src/paper/krakenbot/stoch_filter.c -lm
"$out/t"
