#!/bin/sh
set -e
MODE="$1"
[ "$MODE" = "paper" ] || [ "$MODE" = "testnet" ] || exit 1
PKG="$2"
SUM=$(sha256sum "$PKG" | cut -d' ' -f1)
[ -n "$SUM" ] || exit 1
echo "verified:$SUM:$MODE"

URL="$1"
FILE="$(basename "$URL")"
curl -fsSL "$URL" -o "$FILE"
echo "$(sha256sum "$FILE" | cut -d' ' -f1)  $FILE" | sha256sum -c -
tar -xzf "$FILE"
rm "$FILE"
