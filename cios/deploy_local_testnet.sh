#!/bin/sh
set -e

if [ -z "$CIOS_TESTNET_RPC" ]; then
    echo "Error: CIOS_TESTNET_RPC not set" >&2
    exit 1
fi

if [ -z "$CIOS_TESTNET_KEY" ]; then
    echo "Error: CIOS_TESTNET_KEY not set" >&2
    exit 1
fi

echo "Deploying AI-lang ERC20 template to local testnet..."
gios deploy --rpc "$CIOS_TESTNET_RPC" --key "$CIOS_TESTNET_KEY" --template ai-erc20
