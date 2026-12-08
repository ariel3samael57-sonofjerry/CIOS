#!/bin/sh
set -e
URL="$1"
FILE="$(basename "$URL")"
curl -fsSL "$URL" -o "$FILE"
echo "$(sha256sum "$FILE" | cut -d' ' -f1)  $FILE" | sha256sum -c -
tar -xzf "$FILE"
rm "$FILE"
