#!/bin/sh
set -e
ALLOW=allowlist.txt
SUM=allowlist.sha256
if [ -f "$ALLOW" ] && [ -f "$SUM" ]; then
	sha256sum -c "$SUM" >/dev/null
fi
cat "$ALLOW" 2>/dev/null || true
