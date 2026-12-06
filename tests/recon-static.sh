#!/bin/sh
# Job #2558: Recon static analysis pass tests (offline).
set -eu
cd "$(dirname "$0")/.."
python3 recon.py test
python3 -m pytest -q -p no:cacheprovider tests/test_recon_static.py >/dev/null
echo "recon static: ok"
