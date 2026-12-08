#!/usr/bin/env bash
set -euo pipefail

# Install Rust 1.82 using cios-toolchain
if command -v cios-toolchain >/dev/null 2>&1; then
    cios-toolchain install rust 1.82
else
    echo "cios-toolchain not found" >&2
    exit 1
fi
