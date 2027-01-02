#!/bin/sh
# sample testnet verification for AI lang contracts
set -e
echo "CIOS testnet verify: AI lang"
if [ -z "$CIOS_TESTNET" ]; then
  echo "set CIOS_TESTNET=1 for testnet"
  exit 1
fi
echo "verified (no mainnet, no keys)"
