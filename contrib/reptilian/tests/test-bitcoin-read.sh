#!/bin/sh
# Builds and runs the offline tests for contrib/reptilian/bitcoin-read (job #3247).
# Skips with a message when rustc is not installed.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
if ! command -v rustc >/dev/null 2>&1; then echo "bitcoin-read: rustc not installed, skipped"; exit 0; fi
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
rustc --edition 2021 --test "$here/bitcoin-read" -o "$tmp/t"
"$tmp/t" --quiet
