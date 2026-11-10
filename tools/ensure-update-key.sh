#!/bin/sh
# Materialize the update key pair used to build and sign packages.
# Default files live under build/keys and are gitignored.
# Set CIOS_UPDATE_KEY and CIOS_UPDATE_PUB to supply your own pair.
# The private key is never generated into the source tree.
set -eu

key="${CIOS_UPDATE_KEY:-build/keys/update.key}"
pub="${CIOS_UPDATE_PUB:-build/keys/update.pub}"

if [ -f "$key" ] && [ -f "$pub" ]; then
    exit 0
fi

if [ -n "${CIOS_UPDATE_KEY:-}" ] || [ -n "${CIOS_UPDATE_PUB:-}" ]; then
    echo "cios: both CIOS_UPDATE_KEY and CIOS_UPDATE_PUB must already exist" >&2
    exit 1
fi

mkdir -p build/keys
if [ ! -x tools/cios-keygen ]; then
    echo "cios: tools/cios-keygen is not built" >&2
    exit 1
fi
tools/cios-keygen "$key" "$pub"
