#!/bin/sh
# Host test: DRIVERS D4 slice A MSI/MSI-X allocator + programming (job #2496).
set -e
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
${CC:-cc} -std=c11 -Wall -Wextra -Werror -O1 -o "$out/t" tests/msi_test.c kernel/msi.c
"$out/t"
