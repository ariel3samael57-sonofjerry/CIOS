#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v cargo >/dev/null 2>&1 || { echo "Rust/Cargo is required. Install rustup from https://rustup.rs/ and rerun ./setup.sh" >&2; exit 1; }
echo "Building Reptilian CLI (release mode)..."
cargo build --release --bin rept
printf '\nBuild complete. Try:\n  ./reptil repl\n  ./reptil run examples/hello.rep\n  ./reptil check examples/hello.rep\n'
