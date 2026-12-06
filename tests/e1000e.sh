#!/bin/sh
# Host test: DRIVERS D12 slice A e1000e probe / MAC / reset / link (job #2503).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/e1000e_test.c kernel/e1000e.c
"$out/t"
