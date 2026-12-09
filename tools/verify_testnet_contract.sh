#!/usr/bin/env sh
#
# verify_testnet_contract.sh - Verify a smart contract on the local testnet VM.
#
# Usage: ./verify_testnet_contract.sh <contract.bin>
#
# Exits with status 0 if verification succeeds, non-zero otherwise.

set -eu

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <contract.bin>" >&2
    exit 1
fi

CONTRACT="$1"

if [ ! -f "$CONTRACT" ]; then
    echo "Error: contract file not found: $CONTRACT" >&2
    exit 2
fi

# Assume the local VM binary is at ./cios_vm and supports --verify flag.
if ! ./cios_vm --verify "$CONTRACT"; then
    echo "Verification failed for $CONTRACT" >&2
    exit 3
fi

echo "Verification succeeded for $CONTRACT"
exit 0
