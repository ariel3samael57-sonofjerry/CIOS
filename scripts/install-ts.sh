#!/bin/sh
set -e
URL="https://example.com/ts.tar.gz"
SHA="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
curl -s "$URL" -o /tmp/ts.tar.gz
echo "$SHA  /tmp/ts.tar.gz" | sha256sum -c -
tar -xzf /tmp/ts.tar.gz -C /usr/local
rm /tmp/ts.tar.gz
#!/bin/sh
set -e
cios-toolchain install typescript@5.4.5 --allowed-only --no-mainnet
