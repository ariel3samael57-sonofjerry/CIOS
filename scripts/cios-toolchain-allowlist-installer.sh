#!/bin/sh
# CIOS toolchain allowlist installer skeleton
set -eu
ALLOWLIST="/etc/cios/toolchain.allow"
mkdir -p "$(dirname "$ALLOWLIST")"
echo "gcc clang rustc" > "$ALLOWLIST"
echo "installed allowlist"
