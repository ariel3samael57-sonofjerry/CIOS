#!/bin/sh
# Job #702: SEAL package-manager CLI unit tests.
set -eu
cd "$(dirname "$0")/../contrib/seal"
python3 -m pytest -q -p no:cacheprovider tests/test_pkg_cli.py >/dev/null
echo "seal pkg cli: ok"
