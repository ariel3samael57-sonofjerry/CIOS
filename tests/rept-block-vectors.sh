#!/bin/sh
# Job #793: Reptilian local-chain block validation test vectors.
set -eu
cd "$(dirname "$0")/../contrib/reptilian"
export PATH="$HOME/.cargo/bin:$PATH"
cargo test -q -p rept-chain --test block_validation_vectors >/dev/null 2>&1
echo "rept block vectors: ok"
