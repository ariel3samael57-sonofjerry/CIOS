#!/bin/sh
set -e
# cios-toolchain: paper/testnet only, no mainnet, no keys
TS_URL="https://example.testnet/ts.tgz"
TS_SHA="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
curl -s "$TS_URL" -o /tmp/ts.tgz
echo "$TS_SHA  /tmp/ts.tgz" | sha256sum -c -
tar -xzf /tmp/ts.tgz -C /opt
echo "verified testnet TS install complete"
