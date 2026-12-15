#!/bin/sh
set -e
URL="https://registry.npmjs.org/typescript/-/typescript-5.5.4.tgz"
SHA="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
curl -fsSL "$URL" -o ts.tgz
echo "$SHA  ts.tgz" | sha256sum -c -
tar -xzf ts.tgz --strip-components=1 -C /opt/ts
rm ts.tgz
echo "TypeScript 5.5 installed (paper/testnet only)"
