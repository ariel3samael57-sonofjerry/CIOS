#!/bin/sh
set -e
VERSION=$(curl -s https://api.github.com/repos/rust-lang/rust-analyzer/releases/latest | grep tag_name | cut -d '"' -f 4)
curl -L https://github.com/rust-lang/rust-analyzer/releases/download/$VERSION/rust-analyzer-x86_64-unknown-linux-gnu.gz | gunzip -c > /usr/local/bin/rust-analyzer
chmod +x /usr/local/bin/rust-analyzer
echo "rust-analyzer $VERSION installed via cios-toolchain"
