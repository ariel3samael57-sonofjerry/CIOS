#!/usr/bin/env bash
#
# Install Rust compiler version 1.74 using the allowed cios‑toolchain.
# This script respects the 2 GB tool budget and works on paper/testnet only.
#
set -euo pipefail

TOOLCHAIN_DIR="${HOME}/.cios/tools"
RUST_VERSION="1.74.0"
RUSTUP_HOME="${HOME}/.rustup"
CARGO_HOME="${HOME}/.cargo"

# Ensure the toolchain directory exists.
mkdir -p "${TOOLCHAIN_DIR}"

# Use the cios‑toolchain wrapper to fetch and install the requested Rust version.
if ! "${HOME}/cios/bin/cios-toolchain" install rust "${RUST_VERSION}"; then
    echo "Error: cios‑toolchain failed to install Rust ${RUST_VERSION}" >&2
    exit 1
fi

# Add Cargo bin to PATH for the current session.
export PATH="${CARGO_HOME}/bin:${PATH}"

# Verify installation.
if ! rustc --version | grep -q "${RUST_VERSION}"; then
    echo "Error: Rust ${RUST_VERSION} not found after installation" >&2
    exit 1
fi

echo "Rust ${RUST_VERSION} installed successfully."
