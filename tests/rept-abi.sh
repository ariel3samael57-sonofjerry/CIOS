#!/bin/sh
# Job #328: Reptilian ABI encode/decode subset (rept-crypto, offline tests).
set -eu
cd "$(dirname "$0")/../contrib/reptilian"
export PATH="$HOME/.cargo/bin:$PATH"
cargo test -q -p rept-crypto abi:: >/dev/null
echo "rept abi: ok"
