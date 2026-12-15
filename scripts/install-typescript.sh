#!/bin/sh
# checksummed TS toolchain (paper/testnet only)
set -e
VER=5.4.5
URL=https://registry.npmjs.org/typescript/-/typescript-$VER.tgz
SHA=expected
curl -sL "$URL" -o ts.tgz
echo "$SHA  ts.tgz" | sha256sum -c -
tar -xzf ts.tgz
rm ts.tgz
echo "installed $VER (testnet only)"
