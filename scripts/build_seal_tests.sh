#!/bin/sh
set -eu

if [ "${CIOS_REMOTE:-0}" != "1" ]; then
    echo "SEAL native tests require remote T4 environment" >&2
    exit 1
fi

CC="${CC:-gcc}"
CFLAGS="${CFLAGS:--O2 -std=c11 -Wall -Wextra}"

mkdir -p build/seal

$CC $CFLAGS -Iinclude -Isrc/seal -o build/seal/test_seal src/seal/test_seal.c

echo "SEAL native tests built successfully"
