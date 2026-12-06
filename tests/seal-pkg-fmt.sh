#!/bin/sh
# Job #2554: SEAL Seal.toml formatter skeleton tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider contrib/seal/tests/test_pkg_format.py >/dev/null
echo "seal pkg fmt: ok"
