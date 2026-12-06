#!/bin/sh
# Job #327: Reptilian EIP-55 checksummed address validation (rept-crypto).
set -eu
cd "$(dirname "$0")/../contrib/reptilian"
export PATH="$HOME/.cargo/bin:$PATH"
cargo test -q -p rept-crypto address:: >/dev/null
echo "rept address: ok"
