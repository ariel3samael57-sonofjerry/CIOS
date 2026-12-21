#!/bin/sh
set -eu

if [ ! -d "krakenbot" ]; then
    echo "Error: krakenbot directory not found" >&2
    exit 1
fi

find krakenbot -type f -name "*.py" -o -name "*.sh" | sort | while read -r file; do
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$file"
    else
        shasum -a 256 "$file"
    fi
done
